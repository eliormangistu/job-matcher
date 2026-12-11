"""add avatar url to users

Revision ID: 8f34c4ff929a
Revises: d570b8a9f292
Create Date: 2026-12-11 09:03:31.403042

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "8f34c4ff929a"
down_revision: Union[str, Sequence[str], None] = "d570b8a9f292"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    unique_constraints = inspector.get_unique_constraints("jobs")
    unique_constraint_names = {constraint["name"] for constraint in unique_constraints}

    indexes = inspector.get_indexes("jobs")
    index_names = {index["name"] for index in indexes}

    if "jobs_airtable_id_key" not in unique_constraint_names:
        if "jobs_airtable_id_key" in index_names:
            op.drop_index(
                "jobs_airtable_id_key",
                table_name="jobs",
            )

        op.create_unique_constraint(
            "jobs_airtable_id_key",
            "jobs",
            ["airtable_id"],
        )

    op.alter_column(
        "cvs",
        "created_at",
        existing_type=postgresql.TIMESTAMP(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=False,
    )

    op.alter_column(
        "cvs",
        "updated_at",
        existing_type=postgresql.TIMESTAMP(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=False,
    )

    op.add_column(
        "users",
        sa.Column("avatar_url", sa.String(length=1000), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "avatar_url")

    op.alter_column(
        "cvs",
        "updated_at",
        existing_type=sa.DateTime(timezone=True),
        type_=sa.DateTime(),
        existing_nullable=False,
    )

    op.alter_column(
        "cvs",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        type_=sa.DateTime(),
        existing_nullable=False,
    )

    op.drop_constraint(
        "jobs_airtable_id_key",
        "jobs",
        type_="unique",
    )

    op.create_index(
        "jobs_airtable_id_key",
        "jobs",
        ["airtable_id"],
        unique=True,
    )
