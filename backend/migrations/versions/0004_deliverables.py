"""Add campaign deliverables and approval history.

Revision ID: 0004_deliverables
Revises: 0003_client_campaigns
Create Date: 2026-12-28
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_deliverables"
down_revision: str | None = "0003_client_campaigns"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_unique_constraint("uq_users_id_org", "users", ["id", "organization_id"])
    op.create_unique_constraint(
        "uq_campaigns_id_project_org",
        "campaigns",
        ["id", "project_id", "organization_id"],
    )
    op.create_table(
        "deliverables",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("campaign_id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("created_by_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("deliverable_type", sa.String(length=80), nullable=False),
        sa.Column("quantity", sa.Integer(), server_default="1", nullable=False),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("status", sa.String(length=24), server_default="planned", nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("quantity >= 1", name="ck_deliverables_quantity_positive"),
        sa.ForeignKeyConstraint(
            ["campaign_id", "project_id", "organization_id"],
            ["campaigns.id", "campaigns.project_id", "campaigns.organization_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["owner_id", "organization_id"],
            ["users.id", "users.organization_id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["created_by_id", "organization_id"],
            ["users.id", "users.organization_id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "organization_id", name="uq_deliverables_id_org"),
    )
    op.create_index(
        "ix_deliverables_campaign_status",
        "deliverables",
        ["campaign_id", "status"],
    )
    op.create_index(
        "ix_deliverables_owner_due",
        "deliverables",
        ["owner_id", "due_date"],
    )
    op.create_table(
        "deliverable_reviews",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("deliverable_id", sa.Uuid(), nullable=False),
        sa.Column("reviewer_id", sa.Uuid(), nullable=False),
        sa.Column("decision", sa.String(length=24), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["deliverable_id", "organization_id"],
            ["deliverables.id", "deliverables.organization_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["reviewer_id", "organization_id"],
            ["users.id", "users.organization_id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_deliverable_reviews_deliverable_created",
        "deliverable_reviews",
        ["deliverable_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_deliverable_reviews_deliverable_created",
        table_name="deliverable_reviews",
    )
    op.drop_table("deliverable_reviews")
    op.drop_index("ix_deliverables_owner_due", table_name="deliverables")
    op.drop_index("ix_deliverables_campaign_status", table_name="deliverables")
    op.drop_table("deliverables")
    op.drop_constraint(
        "uq_campaigns_id_project_org",
        "campaigns",
        type_="unique",
    )
    op.drop_constraint("uq_users_id_org", "users", type_="unique")
