"""Add versioned campaign metric definitions and source observations.

Revision ID: 0007_campaign_metrics
Revises: 0006_client_contacts
Create Date: 2026-12-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007_campaign_metrics"
down_revision: str | None = "0006_client_contacts"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "campaign_metric_definitions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("created_by_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("platform", sa.String(length=60), nullable=False),
        sa.Column("unit", sa.String(length=40), nullable=False),
        sa.Column("definition_notes", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("version >= 1", name="ck_campaign_metric_definitions_version"),
        sa.ForeignKeyConstraint(
            ["created_by_id", "organization_id"],
            ["users.id", "users.organization_id"],
            name="fk_campaign_metric_definitions_created_by_org",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "id",
            "organization_id",
            name="uq_campaign_metric_definitions_id_org",
        ),
        sa.UniqueConstraint(
            "organization_id",
            "code",
            "version",
            name="uq_campaign_metric_definitions_org_code_version",
        ),
    )
    op.create_index(
        "ix_campaign_metric_definitions_org_code",
        "campaign_metric_definitions",
        ["organization_id", "code", "version"],
    )
    op.create_table(
        "campaign_metric_observations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("campaign_id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("metric_definition_id", sa.Uuid(), nullable=False),
        sa.Column("created_by_id", sa.Uuid(), nullable=False),
        sa.Column("value", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("period_start", sa.Date(), nullable=False),
        sa.Column("period_end", sa.Date(), nullable=False),
        sa.Column("source_name", sa.String(length=120), nullable=False),
        sa.Column("source_reference", sa.String(length=255), nullable=False),
        sa.Column("source_snapshot_on", sa.Date(), nullable=True),
        sa.Column("attribution_notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "period_end >= period_start",
            name="ck_campaign_metric_observations_period",
        ),
        sa.ForeignKeyConstraint(
            ["campaign_id", "project_id", "organization_id"],
            ["campaigns.id", "campaigns.project_id", "campaigns.organization_id"],
            name="fk_campaign_metric_observations_campaign_project_org",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["metric_definition_id", "organization_id"],
            [
                "campaign_metric_definitions.id",
                "campaign_metric_definitions.organization_id",
            ],
            name="fk_campaign_metric_observations_definition_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["created_by_id", "organization_id"],
            ["users.id", "users.organization_id"],
            name="fk_campaign_metric_observations_created_by_org",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_campaign_metric_observations_campaign_period",
        "campaign_metric_observations",
        ["campaign_id", "period_end"],
    )
    op.create_index(
        "ix_campaign_metric_observations_definition_period",
        "campaign_metric_observations",
        ["metric_definition_id", "period_end"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_campaign_metric_observations_definition_period",
        table_name="campaign_metric_observations",
    )
    op.drop_index(
        "ix_campaign_metric_observations_campaign_period",
        table_name="campaign_metric_observations",
    )
    op.drop_table("campaign_metric_observations")
    op.drop_index(
        "ix_campaign_metric_definitions_org_code",
        table_name="campaign_metric_definitions",
    )
    op.drop_table("campaign_metric_definitions")
