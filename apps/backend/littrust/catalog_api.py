from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import distinct, func, select

from .dependencies import DB, Researcher, User
from .ingestion import cell, fold, publish_catalog
from .models import Book, DatasetImport
from .schemas import BookDetail, BookPage, CatalogOverview, ImportView, Suggestion

router = APIRouter(tags=["Catalogue"])
imports = APIRouter(prefix="/datasets", tags=["Imports bibliographiques"])


@router.get("/catalog/overview", response_model=CatalogOverview)
def overview(request: Request, db: DB) -> dict:
    books, authors, languages = db.execute(
        select(
            func.count(Book.id),
            func.count(distinct(Book.author)),
            func.count(distinct(Book.language)),
        )
    ).one()
    totals = db.execute(select(Book.genre, func.count()).group_by(Book.genre).order_by(Book.genre))
    return {
        "mode": request.app.state.settings.mode,
        "books": books,
        "authors": authors,
        "languages": languages,
        "genres": [{"genre": genre, "books": count} for genre, count in totals],
    }


@router.get("/books", response_model=BookPage)
def books(
    db: DB,
    q: Annotated[str, Query(max_length=200)] = "",
    genre: Annotated[str, Query(max_length=60)] = "",
    offset: Annotated[int, Query(ge=0, le=1_000_000)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 12,
) -> dict:
    filters = []
    if q.strip():
        filters.append(Book.search_text.contains(fold(" ".join(q.split())), autoescape=True))
    if genre:
        filters.append(Book.genre == genre)
    count = db.scalar(select(func.count(Book.id)).where(*filters))
    items = db.scalars(
        select(Book).where(*filters).order_by(Book.title, Book.id).offset(offset).limit(limit)
    ).all()
    return {"items": items, "total": count, "limit": limit, "offset": offset}


@router.get("/books/{book_id}", response_model=BookDetail)
def book_detail(book_id: int, db: DB) -> BookDetail:
    row = db.execute(
        select(Book, DatasetImport.source, DatasetImport.license)
        .join(DatasetImport)
        .where(Book.id == book_id)
    ).first()
    if row is None:
        raise HTTPException(404, "Livre introuvable.")
    book, source, license_name = row
    return BookDetail(
        id=book.id,
        title=book.title,
        author=book.author,
        genre=book.genre,
        language=book.language,
        year=book.year,
        description=book.description,
        url=book.url,
        source=source,
        license=license_name,
    )


@router.get("/recommendations/personalized", response_model=list[Suggestion])
def suggestions(account: User, db: DB) -> list[dict]:
    books_by_genre = db.scalars(
        select(Book).where(Book.genre.in_(account.genres)).order_by(Book.title, Book.id).limit(12)
    )
    return [{"book": book, "matched_genre": book.genre} for book in books_by_genre]


@imports.get("", response_model=list[ImportView])
def dataset_index(account: Researcher, db: DB) -> list:
    return list(
        db.scalars(
            select(DatasetImport)
            .where(DatasetImport.owner_id == account.id)
            .order_by(DatasetImport.created_at.desc(), DatasetImport.id)
            .limit(50)
        )
    )


@imports.get("/{dataset_id}/quality", response_model=ImportView)
def dataset_quality(dataset_id: str, account: Researcher, db: DB) -> DatasetImport:
    report = db.scalar(
        select(DatasetImport).where(
            DatasetImport.id == dataset_id, DatasetImport.owner_id == account.id
        )
    )
    if report is None:
        raise HTTPException(404, "Import introuvable.")
    return report


async def read_csv(request: Request) -> bytes:
    if request.headers.get("content-type", "").split(";", maxsplit=1)[0].lower() != "text/csv":
        raise HTTPException(415, "Ce point d’entrée accepte un CSV UTF-8.")
    return await request.body()


@imports.post(
    "/import",
    response_model=ImportView,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"text/csv": {"schema": {"type": "string", "format": "binary"}}},
        }
    },
)
def import_csv(
    account: Researcher,
    db: DB,
    data: Annotated[bytes, Depends(read_csv)],
    source: Annotated[str, Query(min_length=1, max_length=120)],
    license: Annotated[str, Query(min_length=1, max_length=160)],
    confirm_publication: bool = False,
) -> DatasetImport:
    if not confirm_publication:
        raise HTTPException(422, "Confirmez la publication des métadonnées.")
    try:
        source = cell(source, 120)
        license_name = cell(license, 160)
    except ValueError as exc:
        raise HTTPException(422, "La source ou la licence est invalide.") from exc
    return publish_catalog(db, data, source, license_name, account.id)
