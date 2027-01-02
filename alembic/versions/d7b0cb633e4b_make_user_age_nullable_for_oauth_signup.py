"""make user age nullable for oauth signup

Revision ID: d7b0cb633e4b
Revises: 959bd3ff41d8
Create Date: 2027-01-01 21:25:27.964476

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd7b0cb633e4b'
down_revision: Union[str, Sequence[str], None] = '959bd3ff41d8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column('users', 'age',
               existing_type=sa.Integer(),
               nullable=True)


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column('users', 'age',
               existing_type=sa.Integer(),
               nullable=False)
