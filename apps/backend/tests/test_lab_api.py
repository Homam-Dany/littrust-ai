import json
from pathlib import Path

from conftest import TEST_PASSWORD, WRITE_HEADER
from fastapi.testclient import TestClient

from littrust.config import Settings
from littrust.main import create_app

BASE = "/api/v1"
LAB = BASE + "/lab"
STUDY = {
    "title": "Étude test",
    "question": "Comment des lecteurs découvrent-ils un roman ?",
    "hypotheses": "L’expertise sera examinée indépendamment.",
    "population": "Jeunes adultes de 18 à 25 ans",
    "period_start": "2026-01-01",
    "period_end": "2026-12-31",
}
PILOT = Path(__file__).resolve().parents[3] / "data/samples/lab-pilot.csv"


def login(client, email="one@example.com"):
    return client.post(BASE + "/auth/login", json={"email": email, "password": TEST_PASSWORD})


def create(client):
    assert login(client).status_code == 200
    response = client.post(LAB + "/studies", json=STUDY)
    assert response.status_code == 201
    study = response.json()
    assert "pseudonym_key" not in study
    return LAB + "/studies/" + study["id"]


def upload(client, path, payload=None, **metadata):
    defaults = {"kind": "synthetic", "provenance": "Fixture d’audit", "approved": "true"}
    media = "application/json" if isinstance(payload, list) else "text/csv"
    body = json.dumps(payload).encode() if isinstance(payload, list) else payload
    return client.post(
        path + "/corpus",
        params={**defaults, **metadata},
        content=PILOT.read_bytes() if body is None else body,
        headers={"Content-Type": media},
    )


def test_public_example_uses_fixed_synthetic_rows_without_opening_studies(client):
    response = client.get(LAB + "/example")
    assert response.status_code == 200
    example = response.json()
    assert set(example) == {"text", "publication_platform", "analysis"}
    assert example["publication_platform"] == "Goodreads"
    assert example["analysis"]["sources"][0]["code"] == "library"
    assert (
        client.get(LAB + "/example?sample=distrust").json()["analysis"]["expressed_trust"]
        == "negative"
    )
    assert client.get(LAB + "/example?sample=other").status_code == 422
    assert client.get(LAB + "/studies").status_code == 401
    assert client.get(LAB + "/pilot.csv").status_code == 401


def test_study_corpus_analysis_annotation_export(client):
    path = create(client)
    assert client.put(path, json={**STUDY, "period_end": "2027-01-01"}).is_success
    assert client.get(path).json()["period_end"] == "2027-01-01"
    questionnaire = {"title": "Instrument", "questions": "Question ouverte"}
    assert client.post(path + "/questionnaires", json=questionnaire).json()["version"] == 1
    assert client.post(path + "/questionnaires", json=questionnaire).json()["version"] == 2
    assert client.get(LAB + "/template.csv").text.startswith("text,language")
    assert client.get(LAB + "/pilot.csv").content == PILOT.read_bytes()
    assert client.post(path + "/analysis").status_code == 409

    batch = upload(client, path).json()
    assert batch["quality"]["inserted"] == 12
    assert batch == upload(client, path).json()
    assert len(client.get(path + "/batches").json()) == 1
    assert client.get(path + "/observations?cohort=young").json()["total"] == 6
    assert client.get(path + "/summary").json()["labeled_n"] == 0
    first = client.post(path + "/analysis").json()
    assert first["supported"] == first["observations"] == 12
    repeat = client.post(path + "/analysis").json()
    assert first["input_sha256"] == repeat["input_sha256"]
    assert first["output_sha256"] == repeat["output_sha256"]

    items = client.get(path + "/observations").json()["items"]
    item = next(row for row in items if row["declared"]["publication_platform"] == "Goodreads")
    assert item["analysis"]["sources"][0]["code"] == "library"
    assert item["declared"]["declared_trust"] is None
    assert item["declared"]["participant"] and "participant_code" not in item["declared"]
    annotation = {
        "sources": [{"code": "library", "quote": "à la bibliothèque"}],
        "expected_revision": 0,
        "note": "Annotation de test",
    }
    annotation_path = path + f"/observations/{item['id']}/annotation"
    bad = {"sources": [{"code": "library", "quote": "preuve inventée"}], "expected_revision": 0}
    assert client.put(annotation_path, json=bad).status_code == 422
    assert client.put(annotation_path, json=annotation).json()["annotation_revision"] == 1
    assert client.put(annotation_path, json=annotation).status_code == 409
    assert client.put(annotation_path, json={**annotation, "expected_revision": 1}).is_success
    revisions = client.get(path + f"/observations/{item['id']}/revisions").json()
    assert [entry["revision"] for entry in revisions] == [2, 1]
    human = client.get(path + "/summary").json()
    assert human["labeled_n"] == 1
    assert human["sources"] == {"library": 1}
    assert human["declared_trust"]["n"] == 0
    assert human["batches"] == [
        {"number": batch["number"], "kind": "synthetic", "sha256": batch["sha256"]},
    ]
    assert human["agreement"]["paired_n"] == 1
    auto = client.get(path + "/summary?layer=lexical").json()
    assert auto["labeled_n"] == 12
    assert auto["sources"]["booktube"] == 1
    assert auto["factors"]["expertise"] == 3

    public_fields = client.post(path + "/export", json={}).json()
    assert not {"observations", "study", "provenance"} & public_fields.keys()
    assert client.post(path + "/export", json={"include_observations": True}).status_code == 422
    private = client.post(
        path + "/export", json={"include_observations": True, "confirm_private": True}
    )
    assert private.json()["mode"] == "demo"
    assert len(private.json()["observations"]) == 12
    csv = client.post(path + "/export?format=csv", json={})
    assert csv.status_code == 200 and "library" in csv.text
    assert "declared_trust/missing" in csv.text and "batch_numbers" in csv.text


def test_ownership_and_reader_permissions(client):
    path = create(client)
    assert upload(client, path).status_code == 200
    assert login(client, "two@example.com").is_success
    assert client.get(LAB + "/studies").json() == []
    assert client.get(path + "/batches").status_code == 404
    assert client.get(path + "/observations").status_code == 404
    assert client.post(path + "/export", json={}).status_code == 404
    assert upload(client, path).status_code == 404
    assert login(client, "admin@example.com").is_success
    assert client.get(path).status_code == 403
    assert client.post(
        BASE + "/auth/register", json={"email": "new@example.com", "password": TEST_PASSWORD}
    ).is_success
    assert client.get(LAB + "/studies").status_code == 403


def test_result_quality_and_demo_gate(client):
    path = create(client)
    assert upload(client, path, kind="authorized_comments").status_code == 409
    assert upload(client, path, approved="false").status_code == 422
    assert upload(client, path, b"x" * (512 * 1024 + 1)).status_code == 413
    assert client.post(path + "/corpus", headers={"X-LitTrust-Request": "0"}).status_code == 403
    failed = upload(
        client,
        path,
        [
            {"text": "Notice neutre."},
            {"text": "contact@example.com"},
        ],
    ).json()
    assert failed["quality"]["status"] == "rejected"
    assert "contact@example.com" not in json.dumps(failed)
    assert client.get(path + "/observations").json()["total"] == 0
    duplicate = upload(
        client, path, [{"text": "Notice neutre."}, {"text": "Notice neutre."}]
    ).json()
    assert duplicate["quality"]["inserted"] == duplicate["quality"]["duplicates"] == 1
    assert client.get(path + "/summary?layer=declared").json()["age_unknown_n"] == 1
    assert client.post(path + "/analysis").json()["supported"] == 0


def test_duplicates_do_not_merge_different_episodes(client):
    path = create(client)
    episode = {
        "text": "Un ami m’a recommandé ce roman.",
        "language": "fr",
        "participant_code": "r-0000a1b2",
        "book_title": "Titre de test",
        "declared_trust": 2,
        "observed_on": "2026-11-01",
    }
    another_date = {**episode, "observed_on": "2026-11-15"}
    another_rating = {**episode, "declared_trust": 4}
    batch = upload(client, path, [episode, another_date, another_rating, episode]).json()
    assert batch["quality"]["inserted"] == 3
    assert batch["quality"]["duplicates"] == 1
    assert client.get(path + "/observations").json()["total"] == 3


def test_research_gate_and_survey_measures(app, settings):
    configured = create_app(Settings(settings.database_url, "research"))
    with TestClient(configured, headers=WRITE_HEADER) as client:
        path = create(client)
        assert upload(client, path).status_code == 409
        assert client.get(LAB + "/pilot.csv").status_code == 404
        assert client.get(LAB + "/example").status_code == 404
        row = {"text": "Commentaire fictif réservé au test logiciel.", "language": "fr"}
        assert upload(client, path, [row], kind="authorized_comments").status_code == 422
        assert (
            upload(client, path, [row], kind="survey", rights_ref="Référence de test").status_code
            == 422
        )
        instrument = client.post(
            path + "/questionnaires", json={"title": "v1", "questions": "Questions de test"}
        )
        assert instrument.status_code == 201
        params = {"kind": "survey", "rights_ref": "Référence de test", "questionnaire_version": 1}
        assert upload(client, path, [row], **params).json()["quality"]["status"] == "rejected"
        declarations = {
            "consent": "yes",
            "reported_source": "friend",
            "declared_trust": 4,
            "age_band": "21-25",
            "expertise_rating": 3,
        }
        accepted = upload(client, path, [{**row, **declarations}], **params).json()
        assert accepted["quality"]["inserted"] == 1
        metrics = client.get(path + "/summary?layer=declared&cohort=young").json()
        assert metrics["sources"] == {"friend": 1}
        assert metrics["declared_trust"]["median"] == 4
        assert metrics["declared_factors"]["expertise"]["counts"] == [0, 0, 1, 0, 0]
