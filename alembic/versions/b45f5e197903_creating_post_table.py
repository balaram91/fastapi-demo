"""creating post table

Revision ID: b45f5e197903
Revises: 
Create Date: 2025-09-05 06:03:39.933857

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b45f5e197903'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('posts',
             sa.Column('id', sa.Integer, primary_key=True, nullable=False),
             sa.Column('title', sa.String, nullable=False),

             )
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('posts')
    pass
