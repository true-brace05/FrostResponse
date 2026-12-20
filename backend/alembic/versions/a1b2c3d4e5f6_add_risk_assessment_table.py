"""Add risk_assessment table.

Revision ID: a1b2c3d4e5f6
Down Revision: 9f8e7d6c5b4a
Create Date: 2026-12-20 00:11:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = "9f8e7d6c5b4a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "risk_assessment",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("field_season_id", sa.UUID(), sa.ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False),
        sa.Column("assessed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cold_risk_level", sa.String(20), nullable=True),
        sa.Column("frost_risk_level", sa.String(20), nullable=True),
        sa.Column("vulnerability_level", sa.String(20), nullable=True),
        sa.Column("overall_risk_level", sa.String(20), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("rule_set_version", sa.String(50), nullable=True),
        sa.Column("input_snapshot", sa.JSON(), nullable=False),
        sa.Column("explanation", sa.String(), nullable=True),
        sa.Column("limitations", sa.JSON(), nullable=False),
        sa.Column("assessment_status", sa.String(30), nullable=False, default="pending"),
        sa.CheckConstraint(
            "confidence IS NULL OR (confidence >= 0.0 AND confidence <= 1.0)",
            name="ck_riskassessment_confidence_range",
        ),
    )


def downgrade() -> None:
    op.drop_table("risk_assessment")