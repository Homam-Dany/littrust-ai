from typing import Annotated, get_args

from fastapi import APIRouter, HTTPException, Query
from pydantic import EmailStr
from sqlalchemy import func, select

from .dependencies import DB, Researcher
from .lab_api import (
    OwnedStudy,
    checked_annotation,
    item_for,
    lock_study,
    now,
    observation_view,
    rows_for,
)
from .lab_models import CorpusBatch, Observation, Review, SecondAnnotation, Study, StudyReviewer
from .lab_schemas import AnnotationInput, Factor, Strict
from .models import Account

router = APIRouter(prefix="/lab", tags=["Double annotation"])
FACTORS = get_args(Factor)
PageOffset = Annotated[int, Query(ge=0, le=1000)]
PAGE_SIZE = 25


class ReviewerInput(Strict):
    email: EmailStr


def assigned(study_id: str, researcher: Researcher, db: DB) -> tuple[Study, StudyReviewer]:
    assignment = db.get(StudyReviewer, study_id)
    if assignment is None or assignment.account_id != researcher.id or not assignment.active:
        raise HTTPException(404, "Étude partagée introuvable.")
    return db.get(Study, study_id), assignment


def reviewer_view(row: Observation, annotation: SecondAnnotation | None) -> dict:
    view = observation_view(row)
    view["declared"] = {
        field: row.declared.get(field)
        for field in (
            "language",
            "publication_platform",
            "book_title",
            "reported_source",
            "consulted_sources",
        )
    }
    view["analysis"] = None
    view["annotation"] = annotation.annotation if annotation else None
    view["annotation_revision"] = int(annotation is not None)
    return view


@router.get("/shared")
def shared_studies(researcher: Researcher, db: DB) -> list[dict]:
    query = (
        select(Study)
        .join(StudyReviewer)
        .where(
            StudyReviewer.account_id == researcher.id,
            StudyReviewer.active.is_(True),
        )
        .order_by(Study.title)
    )
    return [{"id": study.id, "title": study.title} for study in db.scalars(query)]


@router.get("/shared/{study_id}/observations")
def assigned_observations(
    study_id: str, researcher: Researcher, db: DB, offset: PageOffset = 0
) -> dict:
    study, _ = assigned(study_id, researcher, db)
    rows = rows_for(study, db)
    page = rows[offset : offset + PAGE_SIZE]
    completed = {
        row.observation_id: row
        for row in db.scalars(
            select(SecondAnnotation).where(
                SecondAnnotation.observation_id.in_([item.id for item in page])
            )
        )
    }
    return {
        "total": len(rows),
        "items": [reviewer_view(row, completed.get(row.id)) for row in page],
    }


@router.put("/shared/{study_id}/observations/{observation_id}")
def second_annotation(
    study_id: str,
    observation_id: str,
    data: AnnotationInput,
    researcher: Researcher,
    db: DB,
) -> dict:
    study, assignment = assigned(study_id, researcher, db)
    lock_study(study, db)
    db.refresh(assignment)
    if assignment.account_id != researcher.id or not assignment.active:
        raise HTTPException(404, "Étude partagée introuvable.")
    row = item_for(study, observation_id, db)
    if data.expected_revision != 0 or db.get(SecondAnnotation, row.id) is not None:
        raise HTTPException(409, "Cette annotation indépendante a déjà été remise.")
    submission = SecondAnnotation(
        observation_id=row.id, created_at=now(), annotation=checked_annotation(row, data)
    )
    db.add(submission)
    db.commit()
    return reviewer_view(row, submission)


def assignment_view(study: Study, db: DB) -> dict | None:
    role = db.get(StudyReviewer, study.id)
    if role is None:
        return None
    account = db.get(Account, role.account_id)
    return {"email": account.email, "active": role.active and account.role == "researcher"}


@router.put("/studies/{study_id}/reviewer")
def invite_reviewer(data: ReviewerInput, study: OwnedStudy, db: DB) -> dict:
    lock_study(study, db)
    recipient = db.scalar(select(Account).where(Account.email == str(data.email).casefold()))
    if recipient is None or recipient.role != "researcher" or recipient.id == study.owner_id:
        raise HTTPException(422, "Choisissez un autre compte chercheur existant.")
    reviewer = db.get(StudyReviewer, study.id)
    if reviewer is None:
        db.add(StudyReviewer(study_id=study.id, account_id=recipient.id, active=True))
    else:
        if reviewer.account_id != recipient.id:
            count = db.scalar(
                select(func.count())
                .select_from(SecondAnnotation)
                .join(
                    Observation,
                    Observation.id == SecondAnnotation.observation_id,
                )
                .where(Observation.study_id == study.id)
            )
            if count:
                raise HTTPException(
                    409, "Les annotations déjà remises sont rattachées à ce collègue."
                )
        reviewer.account_id = recipient.id
        reviewer.active = True
    db.commit()
    return assignment_view(study, db)


@router.delete("/studies/{study_id}/reviewer", status_code=204)
def revoke_reviewer(study: OwnedStudy, db: DB) -> None:
    lock_study(study, db)
    reviewer = db.get(StudyReviewer, study.id)
    if reviewer is not None:
        reviewer.active = False
    db.commit()


def factor_codes(annotation: dict) -> dict[str, str]:
    return {item["code"]: item["polarity"] for item in annotation["factors"]}


def agreement_pair(owner: dict, colleague: dict) -> list[str]:
    left, right = factor_codes(owner), factor_codes(colleague)
    differences = [code for code in FACTORS if left.get(code) != right.get(code)]
    if {item["code"] for item in owner["sources"]} != {
        item["code"] for item in colleague["sources"]
    }:
        differences.append("sources")
    if owner["expressed_trust"] != colleague["expressed_trust"]:
        differences.append("trust")
    return differences


@router.get("/studies/{study_id}/comparison")
def comparison(study: OwnedStudy, db: DB, offset: PageOffset = 0) -> dict:
    query = (
        select(Observation.id, Observation.text, Review.annotation, SecondAnnotation.annotation)
        .join(SecondAnnotation, SecondAnnotation.observation_id == Observation.id)
        .join(Review, (Review.observation_id == Observation.id) & (Review.revision == 1))
        .join(CorpusBatch, CorpusBatch.id == Observation.batch_id)
        .where(Observation.study_id == study.id)
        .order_by(CorpusBatch.number, Observation.line)
    )
    pairs = db.execute(query).all()
    counts = {code: {"comparable": 0, "agreed": 0} for code in FACTORS}
    for _, _, owner, colleague in pairs:
        left, right = factor_codes(owner), factor_codes(colleague)
        for code in left.keys() | right.keys():
            counts[code]["comparable"] += 1
            counts[code]["agreed"] += left.get(code) == right.get(code)
    completed = db.scalar(
        select(func.count())
        .select_from(SecondAnnotation)
        .join(
            Observation,
            Observation.id == SecondAnnotation.observation_id,
        )
        .where(Observation.study_id == study.id)
    )
    return {
        "reviewer": assignment_view(study, db),
        "submitted_n": completed,
        "paired_n": len(pairs),
        "factor_counts": counts,
        "items": [
            {
                "id": identity,
                "text": source,
                "owner": owner,
                "colleague": colleague,
                "differences": agreement_pair(owner, colleague),
            }
            for identity, source, owner, colleague in pairs[offset : offset + PAGE_SIZE]
        ],
    }
