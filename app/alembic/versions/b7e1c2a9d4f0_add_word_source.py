"""为 words 增加来源和版本。列已经存在时跳过。"""

import sqlalchemy as sa
from alembic import op

revision = "b7e1c2a9d4f0"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "words" not in inspector.get_table_names():
        return
    columns = {column["name"] for column in inspector.get_columns("words")}
    if "source" not in columns:
        op.add_column("words", sa.Column("source", sa.String(), nullable=True))
    if "source_version" not in columns:
        op.add_column("words", sa.Column("source_version", sa.String(), nullable=True))


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("words")}
    if "source_version" in columns:
        op.drop_column("words", "source_version")
    if "source" in columns:
        op.drop_column("words", "source")
