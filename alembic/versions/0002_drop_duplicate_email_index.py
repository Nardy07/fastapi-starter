"""Drop the duplicate unique index on users.email.

0001 created both a unique constraint and a unique index on users.email. The
constraint alone enforces uniqueness and gives lookups an index, and it is what
the User model declares (unique=True), so the extra index made `alembic check`
report drift.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-15

"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_index("ix_users_email", table_name="users", if_exists=True)


def downgrade() -> None:
    op.create_index("ix_users_email", "users", ["email"], unique=True)
