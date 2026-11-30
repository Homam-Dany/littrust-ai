import csv
import io
from pathlib import Path
from secrets import token_hex
from time import time
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from sqlalchemy import func, select, update

from .dependencies import DB, Researcher
from .lab_ingestion import FIELDS, ingest, json_hash
from .lab_metrics import agreement, cohort_match, summarize
from .lab_models import CorpusBatch, Observation, Review, Study
from .lab_nlp import VERSION, analyze
from .lab_report import report_archive, report_pdf
from .lab_schemas import (
    AnnotationInput,
    ExportRequest,
    ImportMetadata,
    QuestionnaireInput,
    StudyInput,
)

router = APIRouter(prefix="/lab", tags=["Laboratoire de recherche"])
COHORT = Literal["all", "young", "other", "unknown"]
LAYER = Literal["human", "lexical", "declared"]


def now() -> int:
    return int(time())


def study_view(study: Study) -> dict:
    return {
        "id": study.id,
        "title": study.title,
        "question": study.question,
        "hypotheses": study.hypotheses,
        "analysis_plan": study.analysis_plan,
        "protocol": study.protocol,
        "population": study.population,
        "period_start": study.period_start,
        "period_end": study.period_end,
        "created_at": study.created_at,
        "questionnaires": study.questionnaires,
        "last_analysis": study.last_analysis,
    }


def batch_view(batch: CorpusBatch) -> dict:
    return {
        "id": batch.id,
        "number": batch.number,
        "created_at": batch.created_at,
        "sha256": batch.sha256,
        "kind": batch.kind,
        "provenance": batch.provenance,
        "rights_ref": batch.rights_ref,
        "questionnaire_version": batch.questionnaire_version,
        "quality": batch.quality,
    }


def observation_view(row: Observation) -> dict:
    return {
        "id": row.id,
        "text": row.text,
        "line": row.line,
        "batch_id": row.batch_id,
        "declared": row.declared,
        "analysis": row.analysis,
        "annotation": row.annotation,
        "annotation_revision": row.annotation_revision,
    }


def owned(study_id: str, researcher: Researcher, db: DB) -> Study:
    study = db.scalar(select(Study).where(Study.id == study_id, Study.owner_id == researcher.id))
    if study is None:
        raise HTTPException(404, "Étude introuvable.")
    return study


OwnedStudy = Annotated[Study, Depends(owned)]


def lock_study(study: Study, db: DB) -> None:
    # This atomic update takes a write lock even on the SQLite development database.
    db.execute(update(Study).where(Study.id == study.id).values(revision=Study.revision + 1))
    db.refresh(study)


def rows_for(study: Study, db: DB) -> list[Observation]:
    return list(
        db.scalars(
            select(Observation)
            .join(CorpusBatch, CorpusBatch.id == Observation.batch_id)
            .where(Observation.study_id == study.id)
            .order_by(CorpusBatch.number, Observation.line, Observation.id)
        )
    )


def batches_for(study: Study, db: DB) -> list[dict]:
    return [
        batch_view(batch)
        for batch in db.scalars(
            select(CorpusBatch)
            .where(CorpusBatch.study_id == study.id)
            .order_by(CorpusBatch.number.desc())
        )
    ]


@router.get("/studies")
def studies(researcher: Researcher, db: DB) -> list[dict]:
    query = (
        select(Study)
        .where(Study.owner_id == researcher.id)
        .order_by(Study.created_at.desc(), Study.id)
    )
    return [study_view(study) for study in db.scalars(query)]


@router.post("/studies", status_code=201)
def create_study(data: StudyInput, researcher: Researcher, db: DB) -> dict:
    study = Study(
        id=uuid4().hex,
        owner_id=researcher.id,
        created_at=now(),
        pseudonym_key=token_hex(32),
        **data.model_dump(mode="json"),
    )
    db.add(study)
    db.commit()
    return study_view(study)


@router.get("/studies/{study_id}")
def get_study(study: OwnedStudy) -> dict:
    return study_view(study)


@router.put("/studies/{study_id}")
def update_study(data: StudyInput, study: OwnedStudy, db: DB) -> dict:
    lock_study(study, db)
    if study.protocol is not None:
        raise HTTPException(409, "Ce protocole est figé.")
    for field, value in data.model_dump(mode="json").items():
        setattr(study, field, value)
    db.commit()
    return study_view(study)


@router.post("/studies/{study_id}/questionnaires", status_code=201)
def questionnaire(data: QuestionnaireInput, study: OwnedStudy, db: DB) -> dict:
    lock_study(study, db)
    if len(study.questionnaires) >= 30:
        raise HTTPException(409, "Limite de 30 versions du questionnaire.")
    version = {**data.model_dump(), "version": len(study.questionnaires) + 1, "created_at": now()}
    study.questionnaires = [*study.questionnaires, version]
    db.commit()
    return version


@router.get("/template.csv")
def template(_researcher: Researcher) -> Response:
    buffer = io.StringIO(newline="")
    csv.writer(buffer).writerow(FIELDS)
    return Response(
        buffer.getvalue(),
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="littrust-corpus.csv"',
        },
    )


def pilot_file(request: Request) -> Path:
    if request.app.state.settings.mode != "demo":
        raise HTTPException(404, "Corpus pilote indisponible dans ce mode.")
    parents = Path(__file__).resolve().parents
    for directory in (parents[1], *parents[3:4]):
        file = directory / "data/samples/lab-pilot.csv"
        if file.is_file():
            return file
    raise HTTPException(503, "Fichier pilote indisponible.")


@router.get("/pilot.csv")
def pilot(request: Request, _researcher: Researcher) -> FileResponse:
    return FileResponse(
        pilot_file(request), media_type="text/csv", filename="lab-pilot-synthetique.csv"
    )


@router.get("/example")
def public_example(
    request: Request,
    sample: Literal["library", "affinity", "distrust"] = "library",
) -> dict:
    case = {"library": "r-0000000a", "affinity": "r-00000002", "distrust": "r-00000007"}[sample]
    with pilot_file(request).open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["participant_code"] == case:
                return {
                    "text": row["text"],
                    "publication_platform": row["publication_platform"],
                    "analysis": analyze(row["text"], row["language"]),
                }
    raise HTTPException(503, "Exemple pilote indisponible.")


@router.get("/studies/{study_id}/batches")
def batches(study: OwnedStudy, db: DB) -> list[dict]:
    return batches_for(study, db)


async def corpus_body(request: Request) -> tuple[bytes, str]:
    mime = request.headers.get("content-type", "").split(";", 1)[0].lower().strip()
    if mime not in {"text/csv", "application/json"}:
        raise HTTPException(415, "Formats disponibles · CSV et JSON UTF-8.")
    return await request.body(), mime


@router.post("/studies/{study_id}/corpus")
def import_corpus(
    study: OwnedStudy,
    db: DB,
    request: Request,
    content: Annotated[tuple[bytes, str], Depends(corpus_body)],
    metadata: Annotated[ImportMetadata, Query()],
) -> dict:
    mode = request.app.state.settings.mode
    if (mode == "demo") != (metadata.kind == "synthetic"):
        raise HTTPException(409, "Le type du lot doit correspondre au mode de l’instance.")
    if not metadata.approved or (mode == "research" and not metadata.rights_ref):
        raise HTTPException(
            422, "Confirmez la provenance, les droits et la minimisation avant l’import."
        )
    lock_study(study, db)
    version = metadata.questionnaire_version
    if (metadata.kind == "survey" and version is None) or (
        version and version > len(study.questionnaires)
    ):
        raise HTTPException(422, "Choisissez une version enregistrée du questionnaire.")
    if (
        db.scalar(
            select(func.count()).select_from(CorpusBatch).where(CorpusBatch.study_id == study.id)
        )
        >= 100
    ):
        raise HTTPException(409, "Limite de 100 rapports d’import pour cette étude.")
    batch = ingest(db, study, *content, metadata=metadata)
    return batch_view(batch)


@router.get("/studies/{study_id}/observations")
def observations(
    study: OwnedStudy,
    db: DB,
    cohort: COHORT = "all",
    offset: Annotated[int, Query(ge=0, le=1000)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> dict:
    rows = [row for row in rows_for(study, db) if cohort_match(row.declared["age_band"], cohort)]
    return {
        "total": len(rows),
        "items": [observation_view(row) for row in rows[offset : offset + limit]],
    }


@router.post("/studies/{study_id}/analysis")
def run_analysis(study: OwnedStudy, db: DB) -> dict:
    lock_study(study, db)
    rows = rows_for(study, db)
    if not rows:
        raise HTTPException(409, "Importez des observations avant de lancer l’analyse.")
    inputs = [[row.id, row.text, row.declared["language"]] for row in rows]
    results = [analyze(row.text, row.declared["language"]) for row in rows]
    for row, result in zip(rows, results, strict=True):
        row.analysis = result
    study.last_analysis = {
        "model": VERSION,
        "kind": "heuristic_unvalidated",
        "run_at": now(),
        "observations": len(rows),
        "supported": sum(item["status"] == "heuristic_unvalidated" for item in results),
        "input_sha256": json_hash(inputs),
        "output_sha256": json_hash(results),
    }
    db.commit()
    return study.last_analysis


def item_for(study: Study, observation_id: str, db: DB) -> Observation:
    row = db.scalar(
        select(Observation).where(
            Observation.id == observation_id,
            Observation.study_id == study.id,
        )
    )
    if row is None:
        raise HTTPException(404, "Observation introuvable.")
    return row


@router.get("/studies/{study_id}/observations/{observation_id}")
def observation(study: OwnedStudy, observation_id: str, db: DB) -> dict:
    return observation_view(item_for(study, observation_id, db))


@router.get("/studies/{study_id}/observations/{observation_id}/revisions")
def revisions(study: OwnedStudy, observation_id: str, db: DB) -> list[dict]:
    row = item_for(study, observation_id, db)
    return [
        {
            "revision": review.revision,
            "created_at": review.created_at,
            "annotation": review.annotation,
        }
        for review in db.scalars(
            select(Review).where(Review.observation_id == row.id).order_by(Review.revision.desc())
        )
    ]


def checked_annotation(row: Observation, data: AnnotationInput) -> dict:
    quotes = [label.quote for label in [*data.sources, *data.factors]] + [data.trust_quote]
    if any(quote and (not quote.strip() or quote not in row.text) for quote in quotes):
        raise HTTPException(
            422, "Chaque extrait renseigné doit figurer mot pour mot dans le texte."
        )
    return data.model_dump(exclude={"expected_revision"})


@router.put("/studies/{study_id}/observations/{observation_id}/annotation")
def annotate(study: OwnedStudy, observation_id: str, data: AnnotationInput, db: DB) -> dict:
    lock_study(study, db)
    row = item_for(study, observation_id, db)
    if row.annotation_revision != data.expected_revision:
        raise HTTPException(409, "Annotation modifiée. Rechargez l’observation.")
    row.annotation = checked_annotation(row, data)
    row.annotation_revision += 1
    db.add(
        Review(
            observation_id=row.id,
            revision=row.annotation_revision,
            created_at=now(),
            annotation=row.annotation,
        )
    )
    db.commit()
    return observation_view(row)


@router.get("/studies/{study_id}/summary")
def summary(study: OwnedStudy, db: DB, layer: LAYER = "human", cohort: COHORT = "all") -> dict:
    rows = rows_for(study, db)
    selected = [row for row in rows if cohort_match(row.declared["age_band"], cohort)]
    return {
        **summarize(rows, layer, cohort),
        "agreement": agreement(selected),
        "batches": batch_versions(selected, db),
    }


def batch_versions(rows: list[Observation], db: DB) -> list[dict]:
    query = select(CorpusBatch).where(CorpusBatch.id.in_({row.batch_id for row in rows}))
    return [
        {"number": batch.number, "kind": batch.kind, "sha256": batch.sha256}
        for batch in db.scalars(query.order_by(CorpusBatch.number))
    ]


def export_counts(result: dict):
    for family in ("sources", "factors", "expressed_trust"):
        for code, count in result[family].items():
            yield family, code, count
    for source, factors in result["source_factors"].items():
        for factor, count in factors.items():
            yield "source_factor", f"{source}/{factor}", count
    for route in result["trajectories"]:
        yield "declared_path", "/".join(route["steps"]), route["count"]
    distributions = {"declared_trust": result["declared_trust"], **result["declared_factors"]}
    for code, distribution in distributions.items():
        for level, count in enumerate(distribution["counts"], 1):
            yield "declared", f"{code}/{level}", count
        yield "declared", f"{code}/missing", distribution["missing"]


def aggregate_csv(result: dict, versions: list[dict], mode: str) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "mode",
            "layer",
            "cohort",
            "batch_numbers",
            "included_n",
            "labeled_n",
            "family",
            "code",
            "count",
        ]
    )
    version_label = ",".join(str(batch["number"]) for batch in versions)
    for family, code, count in export_counts(result):
        writer.writerow(
            [
                mode,
                result["layer"],
                result["cohort"],
                version_label,
                result["included_n"],
                result["labeled_n"],
                family,
                code,
                count,
            ]
        )
    return buffer.getvalue()


@router.post("/studies/{study_id}/export")
def export(
    study: OwnedStudy,
    db: DB,
    request: Request,
    options: ExportRequest,
    layer: LAYER = "human",
    cohort: COHORT = "all",
    format: Literal["json", "csv", "pdf", "zip"] = "json",
) -> Response:
    if options.include_observations and (
        not options.confirm_private or format not in {"json", "zip"}
    ):
        raise HTTPException(
            422, "L’export des observations exige une confirmation et un format JSON ou ZIP."
        )
    # Use the same lock as corpus writes so the counts and batch fingerprints agree.
    db.refresh(study, with_for_update=True)
    mode = request.app.state.settings.mode
    rows = rows_for(study, db)
    result = summarize(rows, layer, cohort)
    selected = [row for row in rows if cohort_match(row.declared["age_band"], cohort)]
    versions = batch_versions(selected, db)
    if format == "csv":
        return Response(
            aggregate_csv(result, versions, mode),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="littrust-aggregats.csv"'},
        )
    document = {
        "format": "littrust-study-1",
        "mode": mode,
        "created_at": now(),
        "study_id": study.id,
        "analysis": study.last_analysis,
        "batches": versions,
        "summary": result,
        "agreement": agreement(selected),
    }
    if format in {"pdf", "zip"}:
        selected_batch_ids = {row.batch_id for row in selected}
        questionnaire_numbers = sorted(
            set(
                db.scalars(
                    select(CorpusBatch.questionnaire_version).where(
                        CorpusBatch.id.in_(selected_batch_ids),
                        CorpusBatch.questionnaire_version.is_not(None),
                    )
                )
            )
        )
        document["protocol"] = study.protocol
        document["questionnaires"] = [
            instrument
            for instrument in study.questionnaires
            if instrument["version"] in questionnaire_numbers
        ]
        pdf = report_pdf(study.title, study.question, document, questionnaire_numbers)
        if format == "pdf":
            return Response(
                pdf,
                media_type="application/pdf",
                headers={"Content-Disposition": 'attachment; filename="littrust-rapport.pdf"'},
            )
        payload = report_archive(
            pdf,
            aggregate_csv(result, versions, mode),
            document,
            [observation_view(row) for row in selected] if options.include_observations else None,
        )
        return Response(
            payload,
            media_type="application/zip",
            headers={"Content-Disposition": 'attachment; filename="littrust-dossier.zip"'},
        )
    if options.include_observations:
        document["study"] = study_view(study)
        document["provenance"] = batches_for(study, db)
        document["observations"] = [observation_view(row) for row in selected]
    return JSONResponse(
        document, headers={"Content-Disposition": 'attachment; filename="littrust-etude.json"'}
    )
