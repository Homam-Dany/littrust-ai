import csv
import io
import json
import re
import unicodedata
from hashlib import sha256
from hmac import digest as hmac_digest
from time import time
from uuid import uuid4

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .lab_models import CorpusBatch, Observation, Study
from .lab_schemas import ImportMetadata, ObservationInput

OBS_LIMIT = 1000
FIELDS = tuple(ObservationInput.model_fields)
DIRECT_ID = re.compile(r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|https?://|(?:^|\s)@[\w.-]+")


def json_hash(value) -> str:
    return sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


def parse_rows(payload: bytes, media: str) -> list[tuple[int, dict]]:
    text = payload.decode("utf-8-sig")
    if media == "application/json":
        rows = json.loads(text)
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise ValueError("Le fichier JSON doit contenir un tableau d’objets.")
        return list(enumerate(rows, 1))

    reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
    header = reader.fieldnames or []
    if "text" not in header or len(header) != len(set(header)) or set(header) - set(FIELDS):
        raise ValueError("Colonnes CSV inconnues ou répétées, ou colonne text absente.")
    rows = []
    for row in reader:
        if None in row:
            row = {"text": "", "unexpected_columns": True}
        elif any(value is None for value in row.values()):
            row = {"text": "", "missing_columns": True}
        rows.append((reader.line_num, {key: value for key, value in row.items() if value != ""}))
    return rows


def check_row(raw: dict, kind: str) -> ObservationInput:
    rating_fields = (
        "declared_trust",
        "expertise_rating",
        "affinity_rating",
        "popularity_rating",
        "authenticity_rating",
    )
    if any(isinstance(raw.get(field), bool) for field in rating_fields):
        raise ValueError("Les mesures ordinales attendent des valeurs entières de 1 à 5.")
    if isinstance(raw.get("consulted_sources"), str):
        raw = {**raw, "consulted_sources": raw["consulted_sources"].split("|")}
    try:
        row = ObservationInput.model_validate(raw)
    except ValidationError as exc:
        # Report known field names only; input and custom column names may be sensitive.
        fields = sorted(
            {str(err["loc"][0]) for err in exc.errors() if err["loc"] and err["loc"][0] in FIELDS}
        )
        raise ValueError(
            "Champs invalides" + (f" · {', '.join(fields)}" if fields else ".")
        ) from None
    if not row.text.strip():
        raise ValueError("Commentaire vide.")
    public_fields = [row.text, row.publication_platform, row.book_title]
    if any(DIRECT_ID.search(value) for value in public_fields):
        raise ValueError(
            "Retirez les e-mails, identifiants sociaux et liens du texte ou des métadonnées."
        )
    if any(
        unicodedata.category(ch).startswith("C") and ch not in "\t\n\r"
        for value in public_fields
        for ch in value
    ):
        raise ValueError("Caractère de contrôle interdit.")
    if row.consent == "no" or (kind == "survey" and row.consent != "yes"):
        raise ValueError("Consentement du questionnaire manquant ou refusé.")
    if kind == "authorized_comments":
        questionnaire_values = (
            row.declared_trust,
            row.expertise_rating,
            row.affinity_rating,
            row.popularity_rating,
            row.authenticity_rating,
            row.reported_source,
        )
        if (
            row.age_band != "unknown"
            or row.consulted_sources
            or any(v is not None for v in questionnaire_values)
        ):
            raise ValueError(
                "Les commentaires publics seuls ne renseignent pas les mesures du questionnaire."
            )
    return row


def prepare_observation(
    row: ObservationInput, key: str, metadata: ImportMetadata
) -> tuple[str, dict]:
    values = row.model_dump(mode="json", exclude={"text", "participant_code"})
    if not row.consulted_sources:
        values.pop("consulted_sources")
    values["participant"] = (
        hmac_digest(bytes.fromhex(key), row.participant_code.encode(), "sha256").hex()
        if row.participant_code
        else None
    )
    normalized_text = " ".join(unicodedata.normalize("NFC", row.text).split()).casefold()
    normalized_values = {
        **values,
        "publication_platform": row.publication_platform.casefold(),
        "book_title": row.book_title.casefold(),
    }
    fingerprint = json_hash(
        [normalized_text, normalized_values, metadata.kind, metadata.questionnaire_version]
    )
    return fingerprint, values


def ingest(
    db: Session, study: Study, payload: bytes, media: str, metadata: ImportMetadata
) -> CorpusBatch:
    digest = sha256(payload).hexdigest()
    key = json_hash([digest, media, metadata.model_dump()])
    previous = db.scalar(
        select(CorpusBatch).where(CorpusBatch.study_id == study.id, CorpusBatch.import_key == key)
    )
    if previous:
        return previous

    quality = {
        "status": "accepted",
        "rows": 0,
        "inserted": 0,
        "duplicates": 0,
        "invalid": 0,
        "issues": [],
    }

    def issue(line: int, message: str):
        quality["status"] = "rejected"
        quality["invalid"] += 1
        if len(quality["issues"]) < 30:
            quality["issues"].append({"line": line, "message": message})

    rows = []
    try:
        rows = parse_rows(payload, media)
    except UnicodeDecodeError, json.JSONDecodeError, csv.Error, RecursionError:
        issue(0, "Fichier invalide ou encodage différent d’UTF-8.")
    except ValueError as exc:
        issue(0, str(exc))
    quality["rows"] = len(rows)
    if quality["status"] == "accepted" and not 1 <= len(rows) <= OBS_LIMIT:
        issue(0, f"Le fichier doit contenir entre 1 et {OBS_LIMIT} observations.")

    prepared = {}
    if quality["status"] == "accepted":
        for line, raw in rows:
            try:
                row = check_row(raw, metadata.kind)
            except ValueError as exc:
                issue(line, str(exc))
                continue
            fingerprint, declared = prepare_observation(row, study.pseudonym_key, metadata)
            if fingerprint in prepared:
                quality["duplicates"] += 1
            else:
                prepared[fingerprint] = (line, row.text, declared)

    if quality["status"] == "accepted":
        existing = set(
            db.scalars(
                select(Observation.fingerprint).where(
                    Observation.study_id == study.id, Observation.fingerprint.in_(prepared)
                )
            )
        )
        quality["duplicates"] += len(existing)
        prepared = {key: value for key, value in prepared.items() if key not in existing}
        current = db.scalar(
            select(func.count()).select_from(Observation).where(Observation.study_id == study.id)
        )
        if current + len(prepared) > OBS_LIMIT:
            issue(0, f"Limite de {OBS_LIMIT} observations par étude.")
    if quality["status"] == "accepted":
        quality["inserted"] = len(prepared)
        if prepared:
            study.last_analysis = None

    batch = CorpusBatch(
        id=uuid4().hex,
        study_id=study.id,
        number=study.revision,
        created_at=int(time()),
        sha256=digest,
        import_key=key,
        **metadata.model_dump(exclude={"approved"}),
        quality=quality,
    )
    db.add(batch)
    db.flush()
    if quality["status"] == "accepted":
        db.add_all(
            Observation(
                id=uuid4().hex,
                study_id=study.id,
                batch_id=batch.id,
                line=line,
                text=text,
                declared=declared,
                fingerprint=fingerprint,
            )
            for fingerprint, (line, text, declared) in prepared.items()
        )
    db.commit()
    return batch
