"""merge highway and source refresh migration heads

Revision ID: c4e8b2a19f70
Revises: a91d2c7e4f60, 8f1c2d4a6b90
Create Date: 2026-12-17
"""

from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "c4e8b2a19f70"
down_revision: Union[str, Sequence[str], None] = (
    "a91d2c7e4f60",
    "8f1c2d4a6b90",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Join the independent source-refresh and highway/toll migration branches."""


def downgrade() -> None:
    """Restore the two independent heads when downgrading past this merge."""
