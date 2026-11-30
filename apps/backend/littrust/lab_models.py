from sqlalchemy import JSON, BigInteger, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .models import Base


class Study(Base):
    __tablename__ = "lab_studies"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    title: Mapped[str] = mapped_column(String(180))
    question: Mapped[str] = mapped_column(Text)
    hypotheses: Mapped[str] = mapped_column(Text)
    analysis_plan: Mapped[str] = mapped_column(Text, default="")
    protocol: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    collection_opened_at: Mapped[int | None] = mapped_column(BigInteger)
    collection_closed_at: Mapped[int | None] = mapped_column(BigInteger)
    population: Mapped[str] = mapped_column(String(180))
    period_start: Mapped[str | None] = mapped_column(String(10))
    period_end: Mapped[str | None] = mapped_column(String(10))
    created_at: Mapped[int] = mapped_column(BigInteger)
    pseudonym_key: Mapped[str] = mapped_column(String(64))
    revision: Mapped[int] = mapped_column(default=0)
    questionnaires: Mapped[list[dict]] = mapped_column(JSON, default=list)
    last_analysis: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))


class CorpusBatch(Base):
    __tablename__ = "lab_batches"
    __table_args__ = (UniqueConstraint("study_id", "import_key", name="uq_lab_import_key"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    study_id: Mapped[str] = mapped_column(
        ForeignKey("lab_studies.id", ondelete="CASCADE"), index=True
    )
    number: Mapped[int]
    created_at: Mapped[int] = mapped_column(BigInteger)
    sha256: Mapped[str] = mapped_column(String(64))
    import_key: Mapped[str] = mapped_column(String(64))
    kind: Mapped[str] = mapped_column(String(20))
    provenance: Mapped[str] = mapped_column(String(250))
    rights_ref: Mapped[str] = mapped_column(String(250))
    questionnaire_version: Mapped[int | None]
    quality: Mapped[dict] = mapped_column(JSON)


class Observation(Base):
    __tablename__ = "lab_observations"
    __table_args__ = (UniqueConstraint("study_id", "fingerprint", name="uq_lab_observation"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    study_id: Mapped[str] = mapped_column(
        ForeignKey("lab_studies.id", ondelete="CASCADE"), index=True
    )
    batch_id: Mapped[str] = mapped_column(
        ForeignKey("lab_batches.id", ondelete="CASCADE"), index=True
    )
    line: Mapped[int]
    fingerprint: Mapped[str] = mapped_column(String(64))
    text: Mapped[str] = mapped_column(Text)
    declared: Mapped[dict] = mapped_column(JSON)
    analysis: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    annotation: Mapped[dict | None] = mapped_column(JSON(none_as_null=True))
    annotation_revision: Mapped[int] = mapped_column(default=0)


class Review(Base):
    __tablename__ = "lab_reviews"
    __table_args__ = (UniqueConstraint("observation_id", "revision", name="uq_lab_review"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    observation_id: Mapped[str] = mapped_column(
        ForeignKey("lab_observations.id", ondelete="CASCADE"), index=True
    )
    revision: Mapped[int]
    created_at: Mapped[int] = mapped_column(BigInteger)
    annotation: Mapped[dict] = mapped_column(JSON)


class SurveyInvitation(Base):
    __tablename__ = "lab_survey_invitations"

    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    study_id: Mapped[str] = mapped_column(
        ForeignKey("lab_studies.id", ondelete="CASCADE"), index=True
    )
    expires_at: Mapped[int] = mapped_column(BigInteger)
    submitted_at: Mapped[int | None] = mapped_column(BigInteger)


class StudyReviewer(Base):
    __tablename__ = "lab_study_reviewers"

    study_id: Mapped[str] = mapped_column(
        ForeignKey("lab_studies.id", ondelete="CASCADE"), primary_key=True
    )
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    active: Mapped[bool]


class SecondAnnotation(Base):
    __tablename__ = "lab_second_annotations"

    observation_id: Mapped[str] = mapped_column(
        ForeignKey("lab_observations.id", ondelete="CASCADE"), primary_key=True
    )
    created_at: Mapped[int] = mapped_column(BigInteger)
    annotation: Mapped[dict] = mapped_column(JSON)
