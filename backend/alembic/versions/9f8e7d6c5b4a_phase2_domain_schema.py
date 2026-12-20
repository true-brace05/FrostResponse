"""Phase 2 domain schema migration - creates all tables.

Revision ID: 9f8e7d6c5b4a
Down Revision: 428da2032948
Create Date: 2026-12-20 00:11:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = "9f8e7d6c5b4a"
down_revision = "428da2032948"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "farmer",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("full_name", sa.String(200), nullable=False),
        sa.Column("email", sa.String(200), nullable=False),
        sa.Column("phone", sa.String(50), nullable=True),
        sa.Column("farm_name", sa.String(200), nullable=True),
        sa.Column("farm_type", sa.String(100), nullable=True),
        sa.Column("location", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("email", name="uq_farmer_email"),
    )
    op.create_table(
        "field",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("farmer_id", sa.UUID(), sa.ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("area_hectares", sa.Float(), nullable=False),
        sa.Column("center_latitude", sa.Float(), nullable=False),
        sa.Column("center_longitude", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("area_hectares > 0", name="ck_field_area_positive"),
        sa.CheckConstraint(
            "center_latitude >= -90 AND center_latitude <= 90",
            name="ck_field_latitude_range",
        ),
        sa.CheckConstraint(
            "center_longitude >= -180 AND center_longitude <= 180",
            name="ck_field_longitude_range",
        ),
        sa.UniqueConstraint("farmer_id", "name", name="uq_field_farmer_name"),
    )
    op.create_table(
        "field_season",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("field_id", sa.UUID(), sa.ForeignKey("field.id", ondelete="CASCADE"), nullable=False),
        sa.Column("farmer_id", sa.UUID(), sa.ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False),
        sa.Column("crop", sa.String(100), nullable=False),
        sa.Column("variety", sa.String(100), nullable=True),
        sa.Column("sowing_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("estimated_growth_stage", sa.String(50), nullable=True),
        sa.Column("farmer_confirmed_growth_stage", sa.String(50), nullable=True),
        sa.Column("stage_confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("season", sa.String(50), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="active"),
        sa.CheckConstraint(
            "status IN ('active', 'completed', 'cancelled')",
            name="ck_fieldseason_status",
        ),
    )
    op.create_table(
        "weather_record",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("field_season_id", sa.UUID(), sa.ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("temperature_celsius", sa.Float(), nullable=False),
        sa.Column("relative_humidity_percent", sa.Integer(), nullable=False),
        sa.Column("rainfall_mm", sa.Float(), nullable=True),
        sa.Column("dew_point_celsius", sa.Float(), nullable=True),
        sa.Column("wind_speed_m_s", sa.Float(), nullable=True),
        sa.Column("wind_direction_deg", sa.Integer(), nullable=True),
        sa.Column("atmospheric_hpa", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "relative_humidity_percent BETWEEN 0 AND 100",
            name="ck_weather_humidity_range",
        ),
        sa.CheckConstraint("temperature_celsius >= -50", name="ck_weather_temp_range"),
    )
    op.create_table(
        "risk_rule",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("condition_type", sa.String(50), nullable=False),
        sa.Column("condition_value", sa.Float(), nullable=True),
        sa.Column("risk_level", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=True, server_default="true"),
        sa.Column("version", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("name", "version", name="uq_riskrule_name_version"),
        sa.CheckConstraint(
            "risk_level IN ('low', 'medium', 'high', 'critical')",
            name="ck_riskrule_risk_level",
        ),
    )
    op.create_table(
        "knowledge_document",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("source", sa.String(200), nullable=True),
        sa.Column("storage_key", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("title", name="uq_knowledgedocument_title"),
    )
    op.create_table(
        "knowledge_chunk",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("document_id", sa.UUID(), sa.ForeignKey("knowledge_document.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content_summary", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("token_count", sa.Integer(), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "assessment_evidence",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("field_season_id", sa.UUID(), sa.ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False),
        sa.Column("risk_rule_id", sa.UUID(), sa.ForeignKey("risk_rule.id", ondelete="SET NULL"), nullable=True),
        sa.Column("evidence_type", sa.String(50), nullable=False),
        sa.Column("source", sa.String(200), nullable=True),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("data_summary", sa.Text(), nullable=True),
        sa.Column("storage_key", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "action_plan",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("field_season_id", sa.UUID(), sa.ForeignKey("field_season.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("overall_status", sa.String(50), nullable=False, server_default="planned"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "overall_status IN ('planned', 'in_progress', 'completed', 'cancelled')",
            name="ck_actionplan_status",
        ),
    )
    op.create_table(
        "action_item",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("action_plan_id", sa.UUID(), sa.ForeignKey("action_plan.id", ondelete="CASCADE"), nullable=False),
        sa.Column("field_season_id", sa.UUID(), sa.ForeignKey("field_season.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("action_type", sa.String(100), nullable=True),
        sa.Column("target_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.CheckConstraint(
            "status IN ('pending', 'in_progress', 'completed')",
            name="ck_actionitem_status",
        ),
    )
    op.create_table(
        "farmer_feedback",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("action_plan_id", sa.UUID(), sa.ForeignKey("action_plan.id", ondelete="CASCADE"), nullable=False),
        sa.Column("action_item_id", sa.UUID(), sa.ForeignKey("action_item.id", ondelete="SET NULL"), nullable=True),
        sa.Column("farmer_id", sa.UUID(), sa.ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False),
        sa.Column("implementation_status", sa.String(50), nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("photo_storage_key", sa.String(500), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "implementation_status IN ('implemented', 'partial', 'not_implemented')",
            name="ck_farmerfeedback_implementation_status",
        ),
    )
    op.create_table(
        "notification",
        sa.Column("id", sa.UUID(), primary_key=True, default=sa.text("gen_random_uuid()")),
        sa.Column("farmer_id", sa.UUID(), sa.ForeignKey("farmer.id", ondelete="CASCADE"), nullable=False),
        sa.Column("field_id", sa.UUID(), sa.ForeignKey("field.id", ondelete="SET NULL"), nullable=True),
        sa.Column("action_plan_id", sa.UUID(), sa.ForeignKey("action_plan.id", ondelete="SET NULL"), nullable=True),
        sa.Column("channel", sa.String(30), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("delivery_status", sa.String(30), nullable=False, server_default="pending"),
        sa.Column("provider_message_id", sa.String(200), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.CheckConstraint(
            "channel IN ('sms', 'email', 'push', 'web')",
            name="ck_notification_channel",
        ),
        sa.CheckConstraint(
            "delivery_status IN ('pending', 'sent', 'failed', 'bounced')",
            name="ck_notification_delivery_status",
        ),
    )


def downgrade() -> None:
    op.drop_table("notification")
    op.drop_table("farmer_feedback")
    op.drop_table("action_item")
    op.drop_table("action_plan")
    op.drop_table("assessment_evidence")
    op.drop_table("knowledge_chunk")
    op.drop_table("knowledge_document")
    op.drop_table("risk_rule")
    op.drop_table("weather_record")
    op.drop_table("field_season")
    op.drop_table("field")
    op.drop_table("farmer")