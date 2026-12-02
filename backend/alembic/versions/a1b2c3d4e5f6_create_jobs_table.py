"""Create jobs table

Revision ID: a1b2c3d4e5f6
Revises: 2c7b6cc17287
"""

from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = "fb021e71eb44"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("airtable_id", sa.String(100), nullable=False),
        sa.Column("job_id", sa.Integer(), nullable=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("company", sa.String(255), nullable=False),
        sa.Column("location", sa.JSON(), nullable=True),
        sa.Column("remote", sa.Boolean(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("url", sa.Text(), nullable=True),
        sa.Column("field", sa.String(255), nullable=True),
        sa.Column("company_industry", sa.JSON(), nullable=True),
        sa.Column("min_experience", sa.Integer(), nullable=True),
        sa.Column("requirements", sa.Text(), nullable=True),
        sa.Column("language_requirement", sa.JSON(), nullable=True),
        sa.Column("education_requirements", sa.Text(), nullable=True),
        sa.Column("posted", sa.String(100), nullable=True),
        sa.Column(
            "required_skills",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json"),
        ),
    )

    op.create_index(
        "jobs_airtable_id_key",
        "jobs",
        ["airtable_id"],
        unique=True,
    )


def downgrade():
    op.drop_index("jobs_airtable_id_key", table_name="jobs")
    op.drop_table("jobs")
