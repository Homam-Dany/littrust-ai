from hashlib import sha256
from secrets import token_hex
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import Field, StrictBool, StringConstraints
from sqlalchemy import func, select

from .dependencies import DB
from .lab_api import OwnedStudy, lock_study, now, study_view
from .lab_ingestion import OBS_LIMIT, check_row, json_hash, prepare_observation
from .lab_models import CorpusBatch, Observation, Study, SurveyInvitation
from .lab_schemas import AgeBand, ImportMetadata, Language, Source, Strict

router = APIRouter(prefix="/lab", tags=["Protocole et collecte"])
INSTRUMENT = "discovery-v1"
INVITATION_LIMIT = 2000
INVITATION_SECONDS = 7 * 24 * 3600
InvitationHeader = Annotated[str, Header(alias="X-LitTrust-Invitation", pattern=r"^[0-9a-f]{64}$")]
SurveyRating = Annotated[int, Field(strict=True, ge=1, le=5)]


class FreezeInput(Strict):
    questionnaire_version: int = Field(ge=1)


class CollectionInput(Strict):
    action: Literal["open", "close"]
    approval_reference: Annotated[str, StringConstraints(strip_whitespace=True, max_length=250)] = (
        ""
    )
    approved: bool = False


class SurveyResponse(Strict):
    consent: StrictBool
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)]
    language: Language = "fr"
    age_band: AgeBand = "unknown"
    book_title: Annotated[str, StringConstraints(strip_whitespace=True, max_length=180)] = ""
    reported_source: Source | None = None
    consulted_sources: list[Source] = Field(default_factory=list, max_length=3)
    declared_trust: SurveyRating | None = None
    expertise_rating: SurveyRating | None = None
    affinity_rating: SurveyRating | None = None
    popularity_rating: SurveyRating | None = None
    authenticity_rating: SurveyRating | None = None


def collection_view(study: Study, db: DB) -> dict:
    counts = db.execute(
        select(
            func.count(),
            func.count(SurveyInvitation.submitted_at),
        ).where(SurveyInvitation.study_id == study.id)
    ).one()
    if study.collection_closed_at is not None:
        status = "closed"
    elif study.collection_opened_at is not None:
        status = "open"
    else:
        status = "draft"
    return {
        "status": status,
        "opened_at": study.collection_opened_at,
        "closed_at": study.collection_closed_at,
        "invitations": counts[0],
        "responses": counts[1],
    }


@router.post("/studies/{study_id}/protocol/freeze")
def freeze(data: FreezeInput, study: OwnedStudy, db: DB) -> dict:
    lock_study(study, db)
    if study.protocol is not None:
        raise HTTPException(409, "Le protocole est déjà figé.")
    instrument = next(
        (item for item in study.questionnaires if item["version"] == data.questionnaire_version),
        None,
    )
    if instrument is None or instrument.get("format") != INSTRUMENT:
        raise HTTPException(422, "Enregistrez et sélectionnez une version du formulaire en ligne.")
    if not study.hypotheses or not study.analysis_plan:
        raise HTTPException(422, "Renseignez les hypothèses et le plan d’analyse.")
    document = {
        "title": study.title,
        "question": study.question,
        "hypotheses": study.hypotheses,
        "population": study.population,
        "period_start": study.period_start,
        "period_end": study.period_end,
        "analysis_plan": study.analysis_plan,
        "questionnaire": instrument,
        "frozen_at": now(),
    }
    study.protocol = {**document, "sha256": json_hash(document)}
    db.commit()
    return study_view(study)


@router.get("/studies/{study_id}/collection")
def collection(study: OwnedStudy, db: DB) -> dict:
    return collection_view(study, db)


def collection_batch(study: Study, db: DB) -> CorpusBatch:
    return db.scalar(
        select(CorpusBatch).where(
            CorpusBatch.study_id == study.id,
            CorpusBatch.import_key == json_hash(["online-survey", study.id]),
        )
    )


@router.put("/studies/{study_id}/collection")
def change_collection(data: CollectionInput, study: OwnedStudy, db: DB, request: Request) -> dict:
    lock_study(study, db)
    if study.protocol is None:
        raise HTTPException(409, "Figez d’abord le protocole et le questionnaire.")
    state = collection_view(study, db)["status"]
    if data.action == "open":
        if state != "draft":
            raise HTTPException(409, "La collecte a déjà été ouverte.")
        demo = request.app.state.settings.mode == "demo"
        if not demo and (not data.approved or not data.approval_reference):
            raise HTTPException(
                422, "Confirmez la notice et renseignez la référence du protocole autorisé."
            )
        study.collection_opened_at = now()
        key = json_hash(["online-survey", study.id])
        db.add(
            CorpusBatch(
                id=uuid4().hex,
                study_id=study.id,
                number=study.revision,
                created_at=now(),
                sha256=json_hash([]),
                import_key=key,
                kind="synthetic" if demo else "survey",
                provenance="Questionnaire en ligne · réponses fictives"
                if demo
                else "Questionnaire en ligne",
                rights_ref="" if demo else data.approval_reference,
                questionnaire_version=study.protocol["questionnaire"]["version"],
                quality={
                    "status": "accepted",
                    "rows": 0,
                    "inserted": 0,
                    "duplicates": 0,
                    "invalid": 0,
                    "issues": [],
                },
            )
        )
    else:
        if state != "open":
            raise HTTPException(409, "Seule une collecte ouverte peut être clôturée.")
        study.collection_closed_at = now()
    db.commit()
    return collection_view(study, db)


def is_open(study: Study) -> bool:
    return study.collection_opened_at is not None and study.collection_closed_at is None


@router.post("/studies/{study_id}/collection/invitations", status_code=201)
def invite(study: OwnedStudy, db: DB) -> dict:
    lock_study(study, db)
    if not is_open(study):
        raise HTTPException(409, "Ouvrez la collecte avant de créer un lien.")
    if collection_view(study, db)["invitations"] >= INVITATION_LIMIT:
        raise HTTPException(409, "La limite de liens de cette étude est atteinte.")
    token = token_hex(32)
    expires_at = now() + INVITATION_SECONDS
    db.add(
        SurveyInvitation(
            digest=sha256(token.encode()).hexdigest(), study_id=study.id, expires_at=expires_at
        )
    )
    db.commit()
    return {"token": token, "expires_at": expires_at}


def invitation_study(token: str, db: DB, *, write: bool = False) -> tuple[SurveyInvitation, Study]:
    digest = sha256(token.encode()).hexdigest()
    invitation = db.get(SurveyInvitation, digest)
    if invitation is None:
        raise HTTPException(404, "Lien de questionnaire introuvable.")
    study = db.get(Study, invitation.study_id)
    if study is None:
        raise HTTPException(404, "Lien de questionnaire introuvable.")
    if write:
        lock_study(study, db)
        db.refresh(invitation)
    if invitation.submitted_at is not None:
        raise HTTPException(410, "Une réponse a déjà été enregistrée avec ce lien.")
    if not is_open(study) or invitation.expires_at <= now():
        raise HTTPException(410, "Ce questionnaire est clôturé ou le lien a expiré.")
    return invitation, study


@router.get("/questionnaire")
def public_instrument(token: InvitationHeader, db: DB, request: Request) -> dict:
    _, study = invitation_study(token, db)
    instrument = study.protocol["questionnaire"]
    return {
        "title": instrument["title"],
        "instructions": instrument["questions"],
        "version": instrument["version"],
        "format": instrument["format"],
        "mode": request.app.state.settings.mode,
    }


@router.post("/questionnaire", status_code=201)
def submit_response(token: InvitationHeader, data: SurveyResponse, db: DB) -> dict:
    if not data.consent:
        raise HTTPException(422, "Votre accord est nécessaire pour enregistrer une réponse.")
    invitation, study = invitation_study(token, db, write=True)
    batch = collection_batch(study, db)
    count = db.scalar(
        select(func.count()).select_from(Observation).where(Observation.study_id == study.id)
    )
    if count >= OBS_LIMIT:
        raise HTTPException(409, "La capacité de collecte de cette étude est atteinte.")
    metadata = ImportMetadata(
        kind=batch.kind,
        provenance=batch.provenance,
        rights_ref=batch.rights_ref,
        questionnaire_version=batch.questionnaire_version,
        approved=True,
    )
    values = data.model_dump(exclude={"consent"})
    try:
        row = check_row(
            {**values, "consent": "yes", "participant_code": "r-" + token_hex(16)},
            batch.kind,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    fingerprint, declared = prepare_observation(row, study.pseudonym_key, metadata)
    line = batch.quality["inserted"] + 1
    db.add(
        Observation(
            id=uuid4().hex,
            study_id=study.id,
            batch_id=batch.id,
            line=line,
            fingerprint=fingerprint,
            text=row.text,
            declared=declared,
        )
    )
    db.flush()
    fingerprints = list(
        db.scalars(
            select(Observation.fingerprint)
            .where(
                Observation.batch_id == batch.id,
            )
            .order_by(Observation.line)
        )
    )
    batch.sha256 = json_hash(fingerprints)
    batch.quality = {**batch.quality, "rows": line, "inserted": line}
    study.last_analysis = None
    invitation.submitted_at = now()
    db.commit()
    return {"received": True}
