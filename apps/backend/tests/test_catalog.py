from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from conftest import TEST_PASSWORD

from littrust.config import MAX_BODY_BYTES, Settings
from littrust.db import Database
from littrust.ingestion import read_catalog

PREFIX = "/api/v1"
HEADER = "title,author,genre,language,year,description,url\n"
BOOK_ROW = "Étoile blanche,Élodie Exemple,Aventure,fr,2020,Notice de test,\n"
IMPORT_META = {"source": "Données de test", "license": "Fixture", "confirm_publication": "true"}


def login(client, email="one@example.com"):
    return client.post(f"{PREFIX}/auth/login", json={"email": email, "password": TEST_PASSWORD})


def upload(client, csv: str | bytes, **metadata):
    return client.post(
        f"{PREFIX}/datasets/import",
        content=csv.encode() if isinstance(csv, str) else csv,
        headers={"Content-Type": "text/csv"},
        params={**IMPORT_META, **metadata},
    )


def test_catalog_roundtrip_and_provenance(client):
    assert client.get(f"{PREFIX}/health/ready").json() == {"status": "ready"}
    assert login(client).status_code == 200
    response = upload(client, HEADER + BOOK_ROW + BOOK_ROW)
    assert response.status_code == 200
    report = response.json()
    assert report["quality"] == {
        "status": "published",
        "rows": 2,
        "imported": 1,
        "duplicates": 1,
        "invalid": 0,
        "issues": [],
    }
    assert upload(client, HEADER + BOOK_ROW + BOOK_ROW).json() == report
    assert upload(client, HEADER + BOOK_ROW).json()["quality"]["duplicates"] == 1
    assert client.get(f"{PREFIX}/books?q=%25").json()["total"] == 0
    page = client.get(f"{PREFIX}/books", params={"q": "etoile", "genre": "Aventure"}).json()
    assert page["total"] == 1
    assert len(page["items"]) == 1
    item = client.get(f"{PREFIX}/books/{page['items'][0]['id']}").json()
    assert item["title"] == "Étoile blanche"
    assert item["source"] == IMPORT_META["source"]
    assert len(report["sha256"]) == 64
    assert client.get(f"{PREFIX}/catalog/overview").json()["genres"] == [
        {"genre": "Aventure", "books": 1},
    ]


def test_rejection_is_atomic_and_safe(client):
    assert login(client).is_success
    bad_year = "Invalidité,Anonyme,Histoire,fr,9999,,\n"
    formula = "=1+1,Anonyme,Histoire,fr,2020,,\n"
    report = upload(client, HEADER + BOOK_ROW + bad_year + formula).json()
    assert report["quality"]["status"] == "rejected"
    assert report["quality"]["imported"] == 0
    assert [issue["line"] for issue in report["quality"]["issues"]] == [3, 4]
    assert client.get(f"{PREFIX}/books").json()["total"] == 0
    assert client.get(f"{PREFIX}/datasets/{report['id']}/quality").json() == report
    assert upload(client, b"x" * (MAX_BODY_BYTES + 1)).status_code == 413
    assert upload(client, HEADER + BOOK_ROW, confirm_publication="false").status_code == 422


def test_isolation_and_role_checks(client):
    assert upload(client, HEADER + BOOK_ROW).status_code == 401
    assert login(client).is_success
    report_id = upload(client, HEADER + BOOK_ROW).json()["id"]
    assert login(client, "two@example.com").is_success
    assert client.get(f"{PREFIX}/datasets").json() == []
    assert client.get(f"{PREFIX}/datasets/{report_id}/quality").status_code == 404
    assert login(client, "admin@example.com").is_success
    assert client.get(f"{PREFIX}/datasets").status_code == 403
    assert upload(client, HEADER + BOOK_ROW).status_code == 403


def test_accounts_preferences_and_session_revocation(client):
    assert login(client).is_success
    assert upload(client, HEADER + BOOK_ROW).is_success
    client.post(f"{PREFIX}/auth/logout")
    data = {"email": "reader@example.com", "password": TEST_PASSWORD}
    assert (
        client.post(f"{PREFIX}/auth/register", json={**data, "role": "researcher"}).status_code
        == 422
    )
    result = client.post(f"{PREFIX}/auth/register", json=data)
    assert result.status_code == 201 and result.json()["role"] == "reader"
    assert "HttpOnly" in result.headers["set-cookie"]
    assert "SameSite=strict" in result.headers["set-cookie"]
    assert len(result.headers["x-request-id"]) == 32
    session = client.cookies.get("littrust_session")
    assert upload(client, HEADER + BOOK_ROW).status_code == 403
    assert client.get(f"{PREFIX}/recommendations/personalized").json() == []
    assert (
        client.put(f"{PREFIX}/profile/preferences", json={"genres": ["Inconnu"]}).status_code == 422
    )
    assert client.put(f"{PREFIX}/profile/preferences", json={"genres": ["Aventure"]}).is_success
    (suggestion,) = client.get(f"{PREFIX}/recommendations/personalized").json()
    assert suggestion["matched_genre"] == "Aventure"
    assert suggestion["book"]["title"] == "Étoile blanche"
    assert (
        client.post(f"{PREFIX}/auth/logout", headers={"X-LitTrust-Request": "0"}).status_code == 403
    )
    assert client.post(f"{PREFIX}/auth/logout").status_code == 204
    assert (
        client.get(
            f"{PREFIX}/auth/me", headers={"Cookie": f"littrust_session={session}"}
        ).status_code
        == 401
    )


def test_throttles_login(client):
    for _ in range(12):
        result = client.post(
            f"{PREFIX}/auth/login",
            json={
                "email": "absent@example.com",
                "password": TEST_PASSWORD,
            },
        )
        assert result.status_code == 401
    assert login(client).status_code == 429


def test_parallel_imports_have_one_publication(client):
    assert login(client).is_success
    with ThreadPoolExecutor(max_workers=2) as workers:
        reports = list(
            workers.map(
                lambda name: upload(client, HEADER + BOOK_ROW, source=name).json(),
                ("Fichier A", "Fichier B"),
            )
        )
    assert sorted(report["quality"]["imported"] for report in reports) == [0, 1]
    assert client.get(f"{PREFIX}/books").json()["total"] == 1


def test_demo_catalog_is_valid():
    data = Path(__file__).resolve().parents[3] / "data/samples/demo-catalog.csv"
    books, report = read_catalog(data.read_bytes())
    assert report.status == "published"
    assert len(books) == report.rows == 7


@pytest.mark.parametrize(
    "content",
    [
        b"\xff",
        b"title,title,genre,language,year,description,url\n",
        (HEADER + '"guillemet non ferme\n').encode(),
        HEADER.encode(),
    ],
)
def test_invalid_format(content):
    _, report = read_catalog(content)
    assert report.status == "rejected"
    assert len(report.issues) == 1


def test_cross_mode_database_binding(settings):
    database = Database(settings.database_url)
    database.bind_mode("demo")
    other = Settings(settings.database_url, "research")
    with pytest.raises(RuntimeError, match="autre mode"):
        database.bind_mode(other.mode)
    database.engine.dispose()
