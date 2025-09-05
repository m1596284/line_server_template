"""test migration to see what happens

Revision ID: 230b8dd1a323
Revises: 83ced75da8ed
Create Date: 2025-09-05 12:26:34.307499

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '230b8dd1a323'
down_revision: Union[str, None] = '83ced75da8ed'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
