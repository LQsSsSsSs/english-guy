"""表结构定义。列的类型和默认值与现有 english_buddy.db 的表保持一致。"""

from sqlalchemy import Column, Float, Integer, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Word(Base):
    """词库：全局字典数据。"""

    __tablename__ = "words"

    id = Column(Integer, primary_key=True)
    head = Column(String, unique=True)
    phonetic = Column(String)
    meaning = Column(String)
    pos = Column(String)
    frq = Column(Integer)
    exchange = Column(String)
    exams = Column(String)
    source = Column(String)
    source_version = Column(String)


class User(Base):
    """学习者画像。"""

    __tablename__ = "user"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    exam = Column(String)
    industry = Column(String)
    interests = Column(String)
    daily_new = Column(Integer, server_default="10")


class UserWord(Base):
    """某个学习者对某个词的学习状态（FSRS）。"""

    __tablename__ = "user_word"

    user_id = Column(Integer, primary_key=True)
    word_id = Column(Integer, primary_key=True)
    state = Column(String, server_default="new")
    due = Column(String)
    stability = Column(Float, server_default="0")
    difficulty = Column(Float, server_default="0")
    reps = Column(Integer, server_default="0")
    lapses = Column(Integer, server_default="0")
    last_review = Column(String)
    first_learned = Column(String)


class Article(Base):
    """文章：全局字典数据。"""

    __tablename__ = "article"

    id = Column(Integer, primary_key=True)
    url = Column(String, unique=True)
    title = Column(String)
    source = Column(String)
    category = Column(String)
    published = Column(String)
    content = Column(String)
    wordcount = Column(Integer)
    fetched_at = Column(String)


class AnswerLog(Base):
    """答题记录：只能追加的事实记录。"""

    __tablename__ = "answer_log"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    kind = Column(String)
    ref_id = Column(Integer)
    correct = Column(Integer)
    payload = Column(String)
    created_at = Column(String)


class SavedExerciseSet(Base):
    """某个用户在某篇文章上保存的一套练习题；题目内容（含答案）以 JSON 文本保存。"""

    __tablename__ = "saved_exercise_set"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    article_id = Column(Integer)
    payload = Column(Text)
    created_at = Column(String)


class ArticleStatus(Base):
    """某个用户对某篇文章的收藏和略过状态。"""

    __tablename__ = "article_status"

    user_id = Column(Integer, primary_key=True)
    article_id = Column(Integer, primary_key=True)
    favorite = Column(Integer, server_default="0")
    skipped_at = Column(String)


class UserSetting(Base):
    """用户的附加设置：一个设置名对应一行。"""

    __tablename__ = "user_setting"

    user_id = Column(Integer, primary_key=True)
    name = Column(String, primary_key=True)
    value = Column(String)


class ModelAnswer(Base):
    """模型的答案缓存：全局字典数据，按请求类型和输入内容的指纹各存一行。"""

    __tablename__ = "model_answer"

    kind = Column(String, primary_key=True)        # word、explain、translate、summarize
    input_hash = Column(String, primary_key=True)  # 输入内容的 SHA-256 指纹，避免给长文本建索引
    input_text = Column(Text)
    model = Column(String)
    result = Column(Text)                          # JSON
    created_at = Column(String)                    # ISO 格式的时间


def to_dict(obj):
    """把一行数据转换成普通字典，用于接口返回。"""
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
