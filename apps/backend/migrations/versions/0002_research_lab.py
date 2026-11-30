"""Études, lots, observations et historique d'annotation privés."""

import sqlalchemy as sa
from alembic import op

revision = "0002_research_lab"
down_revision = "0001_catalog"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "lab_studies",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("owner_id", sa.Integer(), sa.ForeignKey("accounts.id"), nullable=False),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("hypotheses", sa.Text(), nullable=False),
        sa.Column("population", sa.String(180), nullable=False),
        sa.Column("period_start", sa.String(10)),
        sa.Column("period_end", sa.String(10)),
        sa.Column("created_at", sa.BigInteger(), nullable=False),
        sa.Column("pseudonym_key", sa.String(64), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("questionnaires", sa.JSON(), nullable=False),
        sa.Column("last_analysis", sa.JSON(none_as_null=True)),
    )
    op.create_index("ix_lab_studies_owner_id", "lab_studies", ["owner_id"])
    op.create_table(
        "lab_batches",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column(
            "study_id",
            sa.String(32),
            sa.ForeignKey("lab_studies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.BigInteger(), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("import_key", sa.String(64), nullable=False),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("provenance", sa.String(250), nullable=False),
        sa.Column("rights_ref", sa.String(250), nullable=False),
        sa.Column("questionnaire_version", sa.Integer()),
        sa.Column("quality", sa.JSON(), nullable=False),
        sa.UniqueConstraint("study_id", "import_key", name="uq_lab_import_key"),
    )
    op.create_index("ix_lab_batches_study_id", "lab_batches", ["study_id"])
    op.create_table(
        "lab_observations",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column(
            "study_id",
            sa.String(32),
            sa.ForeignKey("lab_studies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "batch_id",
            sa.String(32),
            sa.ForeignKey("lab_batches.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("line", sa.Integer(), nullable=False),
        sa.Column("fingerprint", sa.String(64), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("declared", sa.JSON(), nullable=False),
        sa.Column("analysis", sa.JSON(none_as_null=True)),
        sa.Column("annotation", sa.JSON(none_as_null=True)),
        sa.Column("annotation_revision", sa.Integer(), nullable=False),
        sa.UniqueConstraint("study_id", "fingerprint", name="uq_lab_observation"),
    )
    op.create_index("ix_lab_observations_study_id", "lab_observations", ["study_id"])
    op.create_index("ix_lab_observations_batch_id", "lab_observations", ["batch_id"])
    op.create_table(
        "lab_reviews",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "observation_id",
            sa.String(32),
            sa.ForeignKey("lab_observations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.BigInteger(), nullable=False),
        sa.Column("annotation", sa.JSON(), nullable=False),
        sa.UniqueConstraint("observation_id", "revision", name="uq_lab_review"),
    )
    op.create_index("ix_lab_reviews_observation_id", "lab_reviews", ["observation_id"])


def downgrade() -> None:
    for table in ("lab_reviews", "lab_observations", "lab_batches", "lab_studies"):
        op.drop_table(table)
