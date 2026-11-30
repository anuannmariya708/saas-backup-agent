"""Add users and backup user ID.

Revision ID: 91914c0f2271
Revises:
"""
from alembic import op
import sqlalchemy as sa


revision = "91914c0f2271"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("github_id", sa.Integer(), nullable=False),
        sa.Column("github_username", sa.String(length=100), nullable=False),
        sa.Column("access_token", sa.String(length=500), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("github_username")
    )

    op.create_index(
        "ix_users_id", "users", ["id"], unique=False
    )
    op.create_index(
        "ix_users_github_id", "users", ["github_id"], unique=True
    )

    op.add_column(
        "backups",
        sa.Column("user_id", sa.Integer(), nullable=True)
    )

    op.create_foreign_key(
        "fk_backups_user_id_users",
        "backups",
        "users",
        ["user_id"],
        ["id"]
    )


def downgrade():
    op.drop_constraint(
        "fk_backups_user_id_users",
        "backups",
        type_="foreignkey"
    )
    op.drop_column("backups", "user_id")
    op.drop_index("ix_users_github_id", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")
