"""Add campaign budgets and cost ledger.

Revision ID: 0005_campaign_finance
Revises: 0004_deliverables
Create Date: 2026-12-28
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005_campaign_finance"
down_revision: str | None = "0004_deliverables"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "campaigns",
        sa.Column("budget_amount", sa.Numeric(precision=14, scale=2), nullable=True),
    )
    op.add_column(
        "campaigns",
        sa.Column("budget_currency", sa.String(length=3), nullable=True),
    )
    op.create_check_constraint(
        "ck_campaigns_budget_currency",
        "campaigns",
        "budget_amount IS NULL OR (budget_amount >= 0 AND budget_currency IS NOT NULL)",
    )
    op.create_check_constraint(
        "ck_campaigns_budget_currency_length",
        "campaigns",
        "budget_currency IS NULL OR length(budget_currency) = 3",
    )
    op.create_table(
        "campaign_costs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("campaign_id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("created_by_id", sa.Uuid(), nullable=False),
        sa.Column("entry_type", sa.String(length=12), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("source_reference", sa.String(length=180), nullable=True),
        sa.Column("incurred_on", sa.Date(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint("amount > 0", name="ck_campaign_costs_amount_positive"),
        sa.CheckConstraint("length(currency) = 3", name="ck_campaign_costs_currency_length"),
        sa.ForeignKeyConstraint(
            ["campaign_id", "project_id", "organization_id"],
            ["campaigns.id", "campaigns.project_id", "campaigns.organization_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["created_by_id", "organization_id"],
            ["users.id", "users.organization_id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_campaign_costs_campaign_date",
        "campaign_costs",
        ["campaign_id", "incurred_on"],
    )
    op.create_index(
        "ix_campaign_costs_org_created",
        "campaign_costs",
        ["organization_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_campaign_costs_org_created", table_name="campaign_costs")
    op.drop_index("ix_campaign_costs_campaign_date", table_name="campaign_costs")
    op.drop_table("campaign_costs")
    op.drop_constraint(
        "ck_campaigns_budget_currency_length",
        "campaigns",
        type_="check",
    )
    op.drop_constraint("ck_campaigns_budget_currency", "campaigns", type_="check")
    op.drop_column("campaigns", "budget_currency")
    op.drop_column("campaigns", "budget_amount")
