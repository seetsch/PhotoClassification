"""initial submissions table

Revision ID: 001
Revises:
Create Date: 2026-05-22

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "submissions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("user_email", sa.String(255), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("place_of_living", sa.String(255), nullable=False),
        sa.Column("gender", sa.String(64), nullable=False),
        sa.Column("country_of_origin", sa.String(128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("photo_key", sa.String(512), nullable=False),
        sa.Column("photo_url", sa.String(1024), nullable=False),
        sa.Column("classification_label", sa.String(128), nullable=False),
        sa.Column("classification_confidence", sa.Float(), nullable=False),
        sa.Column("classification_details", sa.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_submissions_user_id", "submissions", ["user_id"])
    op.create_index("ix_submissions_age", "submissions", ["age"])
    op.create_index("ix_submissions_gender", "submissions", ["gender"])
    op.create_index("ix_submissions_place_of_living", "submissions", ["place_of_living"])
    op.create_index("ix_submissions_country_of_origin", "submissions", ["country_of_origin"])
    op.create_index("ix_submissions_created_at", "submissions", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_submissions_created_at", table_name="submissions")
    op.drop_index("ix_submissions_country_of_origin", table_name="submissions")
    op.drop_index("ix_submissions_place_of_living", table_name="submissions")
    op.drop_index("ix_submissions_gender", table_name="submissions")
    op.drop_index("ix_submissions_age", table_name="submissions")
    op.drop_index("ix_submissions_user_id", table_name="submissions")
    op.drop_table("submissions")
