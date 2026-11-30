import csv
import io
import json
import re
import unicodedata
from datetime import UTC, datetime
from hashlib import sha256
from time import time
from uuid import uuid4

from pydantic import BaseModel, HttpUrl, TypeAdapter, ValidationError
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .config import MAX_BODY_BYTES
from .models import Book, DatasetImport, Installation
from .schemas import QualityReport, RowIssue

MAX_ROWS = 1000
MAX_ISSUES = 30
FIELDS = {
    "title": 200,
    "author": 160,
    "genre": 60,
    "language": 12,
    "year": 4,
    "description": 1500,
    "url": 500,
}
HTTP_URL = TypeAdapter(HttpUrl)


class BibliographicRow(BaseModel):
    title: str
    author: str
    genre: str
    language: str
    year: int
    description: str
    url: str

    @property
    def identity(self) -> str:
        return sha256(f"{fold(self.title)}\x00{fold(self.author)}".encode()).hexdigest()


def fold(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def cell(value: str, max_length: int, *, optional: bool = False) -> str:
    normalized = unicodedata.normalize("NFKC", value)
    if any(
        unicodedata.category(char).startswith("C") and char not in "\r\n\t" for char in normalized
    ):
        raise ValueError("caractère de contrôle")
    cleaned = " ".join(normalized.split())
    if (not cleaned and not optional) or len(cleaned) > max_length:
        raise ValueError(f"longueur invalide (maximum {max_length})")
    if cleaned.startswith(("=", "+", "-", "@")):
        raise ValueError("formule de tableur")
    return cleaned


def parse_row(values: list[str], headers: list[str]) -> BibliographicRow:
    if len(values) != len(headers):
        raise ValueError("nombre de colonnes incorrect")
    cleaned = {}
    for field, value in zip(headers, values, strict=True):
        try:
            cleaned[field] = cell(value, FIELDS[field], optional=field in {"description", "url"})
        except ValueError as exc:
            raise ValueError(f"{field} · {exc}") from exc
    year = cleaned["year"]
    if not re.fullmatch(r"[0-9]{1,4}", year) or not 1 <= int(year) <= datetime.now(UTC).year:
        raise ValueError("year · année hors plage")
    if not re.fullmatch(r"[a-zA-Z]{2,3}(?:-[a-zA-Z0-9]{2,8})?", cleaned["language"]):
        raise ValueError("language · code de langue invalide")
    if cleaned["url"]:
        try:
            url = HTTP_URL.validate_python(cleaned["url"])
        except ValidationError as exc:
            raise ValueError("url · lien HTTP(S) invalide") from exc
        if url.username or url.password or len(str(url)) > FIELDS["url"]:
            raise ValueError("url · lien non autorisé")
        cleaned["url"] = str(url)
    cleaned["language"] = cleaned["language"].lower()
    return BibliographicRow.model_validate(cleaned)


def read_catalog(payload: bytes) -> tuple[dict[str, BibliographicRow], QualityReport]:
    accepted: dict[str, BibliographicRow] = {}
    report = QualityReport(status="published", rows=0)

    def issue(line: int, message: str) -> None:
        report.status = "rejected"
        report.invalid += 1
        if len(report.issues) < MAX_ISSUES:
            report.issues.append(RowIssue(line=line, message=message))

    if len(payload) > MAX_BODY_BYTES:
        issue(0, "Fichier supérieur à 512 Kio.")
        return accepted, report
    try:
        decoded = payload.decode("utf-8-sig")
    except UnicodeDecodeError:
        issue(0, "Le fichier doit être encodé en UTF-8.")
        return accepted, report

    reader = csv.reader(io.StringIO(decoded, newline=""), strict=True)
    try:
        headers = next(reader, [])
        if len(headers) != len(FIELDS) or set(headers) != FIELDS.keys():
            issue(1, "Colonnes requises · " + ", ".join(FIELDS))
            return accepted, report
        while True:
            line_number = reader.line_num + 1
            values = next(reader, None)
            if values is None:
                break
            if not values:
                continue
            report.rows += 1
            if report.rows > MAX_ROWS:
                issue(line_number, "Plus de 1 000 lignes de données.")
                break
            try:
                row = parse_row(values, headers)
            except ValueError as exc:
                issue(line_number, str(exc))
                continue
            if row.identity in accepted:
                report.duplicates += 1
            else:
                accepted[row.identity] = row
    except csv.Error:
        issue(reader.line_num, "Structure CSV invalide.")
    if report.rows == 0 and report.status == "published":
        issue(1, "Le fichier ne contient aucune ligne de données.")
    return accepted, report


def publish_catalog(
    db: Session,
    payload: bytes,
    source: str,
    license_name: str,
    owner_id: int | None,
) -> DatasetImport:
    digest = sha256(payload).hexdigest()
    key = sha256(json.dumps([owner_id, digest, source, license_name]).encode()).hexdigest()
    rows, report = read_catalog(payload)

    # The first write serializes duplicate detection across imports, including concurrent retries.
    db.execute(
        update(Installation)
        .where(Installation.id == 1)
        .values(import_revision=Installation.import_revision + 1)
    )
    existing = db.scalar(select(DatasetImport).where(DatasetImport.idempotency_key == key))
    if existing is not None:
        db.rollback()
        return existing

    duplicates: set[str] = set()
    if report.status == "published":
        duplicates = set(db.scalars(select(Book.identity).where(Book.identity.in_(rows))))
        report.duplicates += len(duplicates)
        report.imported = len(rows) - len(duplicates)

    entry = DatasetImport(
        id=uuid4().hex,
        owner_id=owner_id,
        idempotency_key=key,
        sha256=digest,
        source=source,
        license=license_name,
        created_at=int(time()),
        quality=report.model_dump(),
    )
    db.add(entry)
    db.flush()
    if report.status == "published":
        db.add_all(
            Book(
                **row.model_dump(),
                identity=identity,
                import_id=entry.id,
                search_text=fold(f"{row.title} {row.author}"),
            )
            for identity, row in rows.items()
            if identity not in duplicates
        )
    db.commit()
    return entry
