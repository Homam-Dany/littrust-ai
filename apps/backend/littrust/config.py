import os
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import URL
from sqlalchemy.engine import make_url

MAX_BODY_BYTES = 512 * 1024
SESSION_SECONDS = 8 * 3600


@dataclass(frozen=True)
class Settings:
    database_url: URL = field(repr=False)
    mode: str = "demo"
    secure_cookies: bool = False

    def __post_init__(self) -> None:
        if self.mode not in {"demo", "research"}:
            raise ValueError("LITTRUST_MODE doit valoir demo ou research.")

    @classmethod
    def from_env(cls) -> "Settings":
        mode = os.getenv("LITTRUST_MODE", "demo")
        if value := os.getenv("LITTRUST_DATABASE_URL"):
            url = make_url(value)
        elif host := os.getenv("POSTGRES_HOST"):
            url = URL.create(
                "postgresql+psycopg",
                username="littrust",
                password=os.environ["POSTGRES_PASSWORD"],
                host=host,
                database="littrust",
            )
        else:
            url = URL.create("sqlite", database=str(Path(f"littrust-{mode}.sqlite3").resolve()))
        return cls(url, mode, os.getenv("LITTRUST_SECURE_COOKIES") == "1")
