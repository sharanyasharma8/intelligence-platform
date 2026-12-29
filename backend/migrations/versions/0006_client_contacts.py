"""Add tenant-scoped client contact records and communication preferences.

Revision ID: 0006_client_contacts
Revises: 0005_campaign_finance
Create Date: 2026-12-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006_client_contacts"
down_revision: str | None = "0005_campaign_finance"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "client_contacts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column("created_by_id", sa.Uuid(), nullable=False),
        sa.Column("updated_by_id", sa.Uuid(), nullable=True),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("job_title", sa.String(length=120), nullable=True),
        sa.Column("email", sa.String(length=254), nullable=True),
        sa.Column("phone", sa.String(length=40), nullable=True),
        sa.Column(
            "preferred_channel",
            sa.String(length=20),
            server_default="no_preference",
            nullable=False,
        ),
        sa.Column("preferred_language", sa.String(length=80), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("is_primary", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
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
        sa.CheckConstraint(
            "email IS NOT NULL OR phone IS NOT NULL",
            name="ck_client_contacts_contact_method",
        ),
        sa.CheckConstraint(
            "preferred_channel IN ('email', 'phone', 'whatsapp', 'no_preference')",
            name="ck_client_contacts_preferred_channel",
        ),
        sa.CheckConstraint(
            "preferred_channel != 'email' OR email IS NOT NULL",
            name="ck_client_contacts_email_preference",
        ),
        sa.CheckConstraint(
            "preferred_channel NOT IN ('phone', 'whatsapp') OR phone IS NOT NULL",
            name="ck_client_contacts_phone_preference",
        ),
        sa.CheckConstraint(
            "is_primary = false OR is_active = true",
            name="ck_client_contacts_primary_active",
        ),
        sa.ForeignKeyConstraint(
            ["client_id", "organization_id"],
            ["clients.id", "clients.organization_id"],
            name="fk_client_contacts_client_org",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["created_by_id", "organization_id"],
            ["users.id", "users.organization_id"],
            name="fk_client_contacts_created_by_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["updated_by_id", "organization_id"],
            ["users.id", "users.organization_id"],
            name="fk_client_contacts_updated_by_org",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_client_contacts_client_active",
        "client_contacts",
        ["client_id", "is_active"],
    )
    op.create_index(
        "ix_client_contacts_org_created",
        "client_contacts",
        ["organization_id", "created_at"],
    )
    op.create_index(
        "uq_client_contacts_active_primary",
        "client_contacts",
        ["client_id"],
        unique=True,
        postgresql_where=sa.text("is_primary IS TRUE AND is_active IS TRUE"),
        sqlite_where=sa.text("is_primary = 1 AND is_active = 1"),
    )


def downgrade() -> None:
    op.drop_index("uq_client_contacts_active_primary", table_name="client_contacts")
    op.drop_index("ix_client_contacts_org_created", table_name="client_contacts")
    op.drop_index("ix_client_contacts_client_active", table_name="client_contacts")
    op.drop_table("client_contacts")
