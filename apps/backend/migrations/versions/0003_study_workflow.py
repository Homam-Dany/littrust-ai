"""Protocole figé, collecte par invitation et double annotation."""

import sqlalchemy as sa
from alembic import op

revision = "0003_study_workflow"
down_revision = "0002_research_lab"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "lab_studies", sa.Column("analysis_plan", sa.Text(), server_default="", nullable=False)
    )
    op.add_column("lab_studies", sa.Column("protocol", sa.JSON(none_as_null=True)))
    op.add_column("lab_studies", sa.Column("collection_opened_at", sa.BigInteger()))
    op.add_column("lab_studies", sa.Column("collection_closed_at", sa.BigInteger()))
    op.create_table(
        "lab_survey_invitations",
        sa.Column("digest", sa.String(64), primary_key=True),
        sa.Column(
            "study_id",
            sa.String(32),
            sa.ForeignKey("lab_studies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.BigInteger(), nullable=False),
        sa.Column("submitted_at", sa.BigInteger()),
    )
    op.create_index("ix_lab_survey_invitations_study_id", "lab_survey_invitations", ["study_id"])
    op.create_table(
        "lab_study_reviewers",
        sa.Column(
            "study_id",
            sa.String(32),
            sa.ForeignKey("lab_studies.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("accounts.id"), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
    )
    op.create_index("ix_lab_study_reviewers_account_id", "lab_study_reviewers", ["account_id"])
    op.create_table(
        "lab_second_annotations",
        sa.Column(
            "observation_id",
            sa.String(32),
            sa.ForeignKey("lab_observations.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("created_at", sa.BigInteger(), nullable=False),
        sa.Column("annotation", sa.JSON(), nullable=False),
    )


def downgrade() -> None:
    for table in ("lab_second_annotations", "lab_study_reviewers", "lab_survey_invitations"):
        op.drop_table(table)
    for column in ("collection_closed_at", "collection_opened_at", "protocol", "analysis_plan"):
        op.drop_column("lab_studies", column)
