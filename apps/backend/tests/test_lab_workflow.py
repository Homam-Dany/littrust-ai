import io
import json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from zipfile import ZipFile

from conftest import WRITE_HEADER
from fastapi.testclient import TestClient
from sqlalchemy import select
from test_lab_api import LAB, STUDY, create, login, upload

from littrust import lab_collection
from littrust.config import Settings
from littrust.lab_models import SurveyInvitation
from littrust.main import create_app

SURVEY = LAB + "/questionnaire"
INSTRUMENT = {
    "title": "Découverte et confiance",
    "questions": "Pensez à une recommandation précise.",
    "format": "discovery-v1",
}
ANSWER = {
    "consent": True,
    "text": "Une amie m’a conseillé le roman. J’ai regardé des avis sur BookTok.",
    "age_band": "18-20",
    "reported_source": "friend",
    "consulted_sources": ["booktok", "library"],
    "declared_trust": 4,
    "affinity_rating": 5,
}


def freeze(client, path):
    assert client.put(
        path, json={**STUDY, "analysis_plan": "Décrire les trajets déclarés."}
    ).is_success
    assert client.post(path + "/questionnaires", json=INSTRUMENT).status_code == 201
    status = client.post(path + "/protocol/freeze", json={"questionnaire_version": 1})
    assert status.status_code == 200
    return status.json()["protocol"]


def issued(client, path):
    response = client.post(path + "/collection/invitations")
    assert response.status_code == 201
    return {"X-LitTrust-Invitation": response.json()["token"]}


def test_protocol_collection_and_shareable_export(client, app):
    path = create(client)
    assert client.put(path + "/collection", json={"action": "open"}).status_code == 409
    assert (
        client.post(path + "/protocol/freeze", json={"questionnaire_version": 1}).status_code == 422
    )
    protocol = freeze(client, path)
    assert protocol["questionnaire"]["version"] == 1 and len(protocol["sha256"]) == 64
    assert client.put(path, json=STUDY).status_code == 409
    assert client.post(
        path + "/questionnaires", json={**INSTRUMENT, "title": "Nouvelle version"}
    ).is_success
    assert client.get(path).json()["protocol"] == protocol
    assert (
        client.post(path + "/protocol/freeze", json={"questionnaire_version": 2}).status_code == 409
    )
    assert client.put(path + "/collection", json={"action": "open"}).json()["status"] == "open"

    headers = issued(client, path)
    still_open = issued(client, path)
    with app.state.database.sessions() as db:
        digests = set(db.scalars(select(SurveyInvitation.digest)))
        assert sha256(headers["X-LitTrust-Invitation"].encode()).hexdigest() in digests
        assert headers["X-LitTrust-Invitation"] not in digests
    with TestClient(app, headers=WRITE_HEADER) as participant:
        assert participant.get(path + "/collection").status_code == 401
        public = participant.get(SURVEY, headers=headers)
        assert public.status_code == 200
        assert public.json() == {
            "title": INSTRUMENT["title"],
            "instructions": INSTRUMENT["questions"],
            "version": 1,
            "format": "discovery-v1",
            "mode": "demo",
        }
        assert (
            participant.get(SURVEY, headers={"X-LitTrust-Invitation": "a" * 64}).status_code == 404
        )
        for bad_answer in (
            {**ANSWER, "consent": False},
            {**ANSWER, "affinity_rating": True},
            {**ANSWER, "text": "Contactez une personne à exemple@example.com."},
        ):
            assert participant.post(SURVEY, headers=headers, json=bad_answer).status_code == 422

        def submit(_):
            return participant.post(SURVEY, headers=headers, json=ANSWER).status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            assert sorted(executor.map(submit, range(2))) == [201, 410]
        assert participant.get(SURVEY, headers=headers).status_code == 410
        assert client.get(path + "/collection").json()["responses"] == 1
        status = client.put(path + "/collection", json={"action": "close"})
        assert status.json()["status"] == "closed"
        assert participant.get(SURVEY, headers=still_open).status_code == 410
        assert client.post(path + "/collection/invitations").status_code == 409
        assert client.put(path + "/collection", json={"action": "open"}).status_code == 409

    summary = client.get(path + "/summary?layer=declared&cohort=young").json()
    assert summary["trajectories"] == [{"steps": ["friend", "booktok", "library"], "count": 1}]
    assert summary["declared_trust"]["median"] == 4
    batch = client.get(path + "/batches").json()[0]
    assert batch["questionnaire_version"] == 1
    assert batch["kind"] == "synthetic" and batch["quality"]["inserted"] == 1

    pdf = client.post(path + "/export?format=pdf&layer=declared", json={})
    assert pdf.status_code == 200, pdf.text
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF-") and len(pdf.content) > 1000
    bundle = client.post(path + "/export?format=zip&layer=declared&cohort=young", json={})
    with ZipFile(io.BytesIO(bundle.content)) as archive:
        assert set(archive.namelist()) == {
            "rapport.pdf",
            "agregats.csv",
            "dictionnaire.csv",
            "manifeste.json",
        }
        manifest = json.loads(archive.read("manifeste.json"))
        assert manifest["protocol"]["sha256"] == protocol["sha256"]
        assert manifest["questionnaires"] == [protocol["questionnaire"]]
        assert manifest["batches"][0]["sha256"] == batch["sha256"]
        assert b"friend/booktok/library" in archive.read("agregats.csv")
        assert ANSWER["text"].encode() not in b"".join(
            archive.read(name) for name in archive.namelist()
        )
    assert (
        client.post(path + "/export?format=zip", json={"include_observations": True}).status_code
        == 422
    )
    private = client.post(
        path + "/export?format=zip",
        json={
            "include_observations": True,
            "confirm_private": True,
        },
    )
    with ZipFile(io.BytesIO(private.content)) as archive:
        records = json.loads(archive.read("observations-privees.json"))
        assert records[0]["text"] == ANSWER["text"]
        assert records[0]["declared"]["consulted_sources"] == ["booktok", "library"]


def test_research_collection_requires_approval_and_expires(app, settings, monkeypatch):
    research = create_app(Settings(settings.database_url, mode="research"))
    with TestClient(research, headers=WRITE_HEADER) as owner:
        path = create(owner)
        freeze(owner, path)
        assert owner.put(path + "/collection", json={"action": "open"}).status_code == 422
        payload = {"action": "open", "approved": True, "approval_reference": "PROTOCOLE-TEST"}
        assert owner.put(path + "/collection", json=payload).is_success
        batch = owner.get(path + "/batches").json()[0]
        assert batch["kind"] == "survey" and batch["rights_ref"] == "PROTOCOLE-TEST"
        headers = issued(owner, path)
        assert owner.get(SURVEY, headers=headers).json()["mode"] == "research"
        now = lab_collection.now()
        monkeypatch.setattr(
            lab_collection, "now", lambda: now + lab_collection.INVITATION_SECONDS + 1
        )
        assert owner.post(SURVEY, headers=headers, json=ANSWER).status_code == 410
        assert owner.get(path + "/collection").json()["responses"] == 0


def test_double_annotation_is_independent_and_revocable(client, app):
    path = create(client)
    assert upload(client, path, [{"text": ANSWER["text"], "language": "fr"}]).status_code == 200
    assert client.post(path + "/analysis").is_success
    item = client.get(path + "/observations").json()["items"][0]
    observation = item["id"]
    shared = LAB + "/shared/" + path.rsplit("/", 1)[1] + "/observations"
    reviewer_annotation = {
        "expected_revision": 0,
        "sources": [{"code": "booktok", "quote": "BookTok"}],
        "factors": [{"code": "affinity", "polarity": "positive"}],
    }
    own_annotation = {
        "expected_revision": 0,
        "sources": [{"code": "friend", "quote": "Une amie"}],
        "factors": [{"code": "affinity", "polarity": "negative"}],
    }
    with TestClient(app, headers=WRITE_HEADER) as colleague:
        assert login(colleague, "two@example.com").is_success
        assert colleague.get(shared).status_code == 404
        invalid = client.put(path + "/reviewer", json={"email": "admin@example.com"})
        assert invalid.status_code == 422
        assert client.put(path + "/reviewer", json={"email": "two@example.com"}).json()["active"]
        assert len(colleague.get(LAB + "/shared").json()) == 1
        assert colleague.get(path).status_code == 404
        assert colleague.post(path + "/export", json={}).status_code == 404
        view = colleague.get(shared).json()["items"][0]
        assert view["analysis"] is None and view["annotation"] is None
        assert "participant" not in view["declared"] and "declared_trust" not in view["declared"]
        assert colleague.put(shared + "/" + observation, json=reviewer_annotation).is_success
        assert (
            colleague.put(shared + "/" + observation, json=reviewer_annotation).status_code == 409
        )
        assert client.get(path + "/comparison").json()["paired_n"] == 0
        own_path = path + f"/observations/{observation}/annotation"
        assert client.put(own_path, json=own_annotation).is_success
        comparison = client.get(path + "/comparison").json()
        assert comparison["paired_n"] == comparison["submitted_n"] == 1
        assert comparison["factor_counts"]["affinity"] == {"agreed": 0, "comparable": 1}
        assert set(comparison["items"][0]["differences"]) == {"affinity", "sources"}
        assert client.put(own_path, json={**reviewer_annotation, "expected_revision": 1}).is_success
        assert client.get(path + "/comparison").json()["items"] == comparison["items"]
        assert client.delete(path + "/reviewer").status_code == 204
        assert colleague.get(LAB + "/shared").json() == []
        assert colleague.get(shared).status_code == 404
        assert client.get(path + "/comparison").json()["paired_n"] == 1
