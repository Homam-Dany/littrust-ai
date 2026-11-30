from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

Role = Literal["reader", "researcher", "admin"]


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: Annotated[str, StringConstraints(min_length=12, max_length=128)]


class Preferences(BaseModel):
    model_config = ConfigDict(extra="forbid")
    genres: list[Annotated[str, StringConstraints(min_length=1, max_length=60)]] = Field(
        max_length=12
    )

    @field_validator("genres")
    @classmethod
    def unique(cls, genres: list[str]) -> list[str]:
        return list(dict.fromkeys(genres))


class AccountView(Preferences):
    model_config = ConfigDict(from_attributes=True)
    email: str
    role: Role


class BookView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    author: str
    genre: str
    language: str
    year: int
    description: str
    url: str


class BookDetail(BookView):
    source: str
    license: str


class BookPage(BaseModel):
    items: list[BookView]
    total: int
    offset: int
    limit: int


class GenreCount(BaseModel):
    genre: str
    books: int


class CatalogOverview(BaseModel):
    mode: Literal["demo", "research"]
    books: int
    authors: int
    languages: int
    genres: list[GenreCount]


class Suggestion(BaseModel):
    book: BookView
    matched_genre: str


class RowIssue(BaseModel):
    line: int
    message: str


class QualityReport(BaseModel):
    status: Literal["published", "rejected"]
    rows: int
    imported: int = 0
    duplicates: int = 0
    invalid: int = 0
    issues: list[RowIssue] = Field(default_factory=list)


class ImportView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    sha256: str
    source: str
    license: str
    created_at: int
    quality: QualityReport
