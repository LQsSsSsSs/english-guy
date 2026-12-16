"""把已有数据库升级到当前表结构。新库由 create_all 建表，迁移会跳过已存在的列。"""

import os

from alembic import command
from alembic.config import Config

from .session import ROOT, URL


def upgrade_head() -> None:
    config = Config(os.path.join(ROOT, "alembic.ini"))
    config.set_main_option("script_location", os.path.join(ROOT, "alembic"))
    # ConfigParser 会把 % 当成插值，路径里没有 %，这里仍转义一次以免版本字符串里出现。
    config.set_main_option("sqlalchemy.url", URL.replace("%", "%%"))
    command.upgrade(config, "head")
