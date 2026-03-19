"""booking reminder columns

Revision ID: 003
Revises: 002
Create Date: 2026-03-16

"""
from alembic import op
import sqlalchemy as sa


revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "bookings",
        sa.Column("reminder_morning_sent_at", sa.DateTime(), nullable=True),
    )
    op.add_column(
        "bookings",
        sa.Column("reminder_2h_sent_at", sa.DateTime(), nullable=True),
    )
    op.add_column(
        "bookings",
        sa.Column("reminder_30m_sent_at", sa.DateTime(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("bookings", "reminder_30m_sent_at")
    op.drop_column("bookings", "reminder_2h_sent_at")
    op.drop_column("bookings", "reminder_morning_sent_at")
