
"""baseline existing database

Revision ID: 50ec690ad1ad
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = '50ec690ad1ad'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'organizations',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('industry', sa.String(length=150), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=True
        ),
        sa.CheckConstraint(
            'LENGTH(TRIM(name)) >= 2',
            name='check_organization_name_length'
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        'uq_organizations_name_lower',
        'organizations',
        [sa.text('lower(name)')],
        unique=True
    )


def downgrade() -> None:
    op.drop_index(
        'uq_organizations_name_lower',
        table_name='organizations'
    )
    op.drop_table('organizations')
