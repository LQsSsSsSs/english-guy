"""连接配置。从 SQLite 换到 Postgres 时只需要改这里。"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "english_buddy.db")


def _database_url() -> str:
    """默认使用本地 SQLite 文件；设置环境变量 ENGLISH_BUDDY_DB_URL 可切换到其他数据库。"""
    return os.environ.get("ENGLISH_BUDDY_DB_URL") or "sqlite:///" + DB_PATH


URL = _database_url()
# SQLite 默认不允许跨线程使用同一个连接；本服务每个请求一个线程，所以放开这个限制。
CONNECT_ARGS = {"check_same_thread": False} if URL.startswith("sqlite") else {}

engine = create_engine(URL, connect_args=CONNECT_ARGS)
Session = sessionmaker(bind=engine)


def init_db(seed_words, seed_articles):
    """创建缺失的表（已存在的表不会被改动），并在空库中写入种子数据。"""
    from . import models

    models.Base.metadata.create_all(engine)
    # 放在函数内部导入，避免和 queries、迁移互相导入
    from .migrate import upgrade_head
    from .queries import seed_if_empty

    upgrade_head()
    seed_if_empty(seed_words, seed_articles)
