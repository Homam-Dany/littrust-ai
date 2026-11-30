from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import URL

from littrust.auth import PASSWORDS
from littrust.config import Settings
from littrust.main import create_app
from littrust.models import Account

WRITE_HEADER = {"X-LitTrust-Request": "1"}
TEST_PASSWORD = "littrust-fixture-passphrase"


@pytest.fixture
def settings(tmp_path):
    cfg = Settings(URL.create("sqlite", database=str(tmp_path / "integration.sqlite3")))
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    config.attributes["database_url"] = cfg.database_url
    command.upgrade(config, "head")
    return cfg


@pytest.fixture
def app(settings):
    app = create_app(settings)
    with app.state.database.sessions() as db:
        password = PASSWORDS.hash(TEST_PASSWORD)
        db.add_all(
            [
                Account(email=email, password_hash=password, role=role)
                for email, role in [
                    ("one@example.com", "researcher"),
                    ("two@example.com", "researcher"),
                    ("admin@example.com", "admin"),
                ]
            ]
        )
        db.commit()
    yield app
    app.state.database.engine.dispose()


@pytest.fixture
def client(app):
    with TestClient(app, headers=WRITE_HEADER) as client:
        yield client
