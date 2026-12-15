"""全部数据库查询和写入。

约定：
- 读取：函数自己打开并关闭会话，返回脱离会话的数据对象。
- 写入：一次写入对应一个事务；函数内部不调用任何外部服务。
"""

from datetime import date, datetime

from sqlalchemy import and_, func, insert, or_, select

from .models import Article, User, UserWord, Word, to_dict
from .session import Session


# ---------- 全局字典：词 ----------
def count_words() -> int:
    with Session() as s:
        return s.scalar(select(func.count()).select_from(Word))


def word_forms() -> list:
    """返回 (head, exchange) 列表，供词形还原建表。"""
    with Session() as s:
        return [tuple(r) for r in s.execute(select(Word.head, Word.exchange))]


def existing_heads() -> set:
    with Session() as s:
        return set(s.scalars(select(Word.head)))


def words_by_heads(heads) -> dict:
    """按小写词头批量查词，返回 {小写词头: Word}。"""
    if not heads:
        return {}
    with Session() as s:
        rows = s.scalars(select(Word).where(func.lower(Word.head).in_(list(heads))))
        return {w.head.lower(): w for w in rows}


def word_by_head(head):
    with Session() as s:
        return s.scalar(select(Word).where(func.lower(Word.head) == head))


def cloze_distractors(pos, word_id, head, frq, limit=12) -> list:
    """同词性、词频接近的其他词头，用作干扰项。"""
    with Session() as s:
        stmt = (
            select(Word.head)
            .where(Word.pos == pos, Word.id != word_id, Word.head != head)
            .order_by(func.abs(Word.frq - frq))
            .limit(limit)
        )
        return list(s.scalars(stmt))


def meanings_like(pos, word_id, limit=3) -> list:
    """同词性的其他释义，用作词义匹配的干扰项。"""
    with Session() as s:
        stmt = (
            select(Word.meaning)
            .where(Word.pos == pos, Word.id != word_id, Word.meaning != "")
            .order_by(func.random())
            .limit(limit)
        )
        return list(s.scalars(stmt))


def meanings_other_than(word_id, limit=3) -> list:
    """任意其他释义，词性相同的干扰项不够时使用。"""
    with Session() as s:
        stmt = (
            select(Word.meaning)
            .where(Word.id != word_id, Word.meaning != "")
            .order_by(func.random())
            .limit(limit)
        )
        return list(s.scalars(stmt))


def count_by_exam(exams) -> dict:
    """各考试的词数，返回 {考试: 数量}。"""
    out = {}
    with Session() as s:
        for exam in exams:
            stmt = select(func.count()).select_from(Word).where(Word.exams.contains(exam))
            out[exam] = s.scalar(stmt)
    return out


def heads_tagged(levels) -> set:
    """带有指定考试标签之一的全部词头（小写）。"""
    if not levels:
        return set()
    cond = or_(*[Word.exams.contains(level) for level in levels])
    with Session() as s:
        return set(s.scalars(select(func.lower(Word.head)).where(cond)))


def add_words(rows) -> int:
    """批量写入词。rows 是字段字典的列表；调用方负责先排除已存在的词头。"""
    if not rows:
        return 0
    with Session() as s, s.begin():
        s.execute(insert(Word), list(rows))
    return len(rows)


# ---------- 全局字典：文章 ----------
def count_articles() -> int:
    with Session() as s:
        return s.scalar(select(func.count()).select_from(Article))


def recent_articles(limit=60) -> list:
    with Session() as s:
        return list(s.scalars(select(Article).order_by(Article.id.desc()).limit(limit)))


def article_by_id(article_id):
    with Session() as s:
        return s.get(Article, article_id)


def article_by_url(url):
    with Session() as s:
        return s.scalar(select(Article).where(Article.url == url))


def add_article(**fields) -> bool:
    """写入一篇不重复的文章；url 已存在时不写入并返回 False。"""
    with Session() as s, s.begin():
        if s.scalar(select(Article.id).where(Article.url == fields["url"])) is not None:
            return False
        s.add(Article(**fields))
        return True


# ---------- 用户 ----------
def get_user(user_id):
    with Session() as s:
        return s.get(User, user_id)


def update_profile(user_id, exam, industry, interests, daily_new) -> None:
    with Session() as s, s.begin():
        u = s.get(User, user_id)
        u.exam = exam
        u.industry = industry
        u.interests = interests
        u.daily_new = daily_new


def count_user_words(user_id) -> int:
    with Session() as s:
        stmt = select(func.count()).select_from(UserWord).where(UserWord.user_id == user_id)
        return s.scalar(stmt)


def count_due(user_id, today) -> int:
    with Session() as s:
        stmt = select(func.count()).select_from(UserWord).where(
            UserWord.user_id == user_id, UserWord.due <= today)
        return s.scalar(stmt)


def recent_learned(user_id, since) -> list:
    """近期学过的词，返回字典列表。"""
    stmt = (
        select(Word.head, Word.id, UserWord.first_learned, UserWord.last_review, UserWord.state)
        .join(UserWord, UserWord.word_id == Word.id)
        .where(
            UserWord.user_id == user_id,
            or_(UserWord.last_review >= since, UserWord.first_learned >= since),
        )
    )
    with Session() as s:
        return [dict(r) for r in s.execute(stmt).mappings()]


def known_heads(user_id) -> set:
    stmt = (
        select(Word.head)
        .join(UserWord, UserWord.word_id == Word.id)
        .where(UserWord.user_id == user_id)
    )
    with Session() as s:
        return {h.lower() for h in s.scalars(stmt)}


def due_cards(user_id, today, limit) -> list:
    """到期需要复习的词，附带学习状态。"""
    stmt = (
        select(UserWord, Word)
        .join(Word, Word.id == UserWord.word_id)
        .where(UserWord.user_id == user_id, UserWord.due <= today)
        .order_by(UserWord.due)
        .limit(limit)
    )
    with Session() as s:
        rows = s.execute(stmt).all()
    return [{**to_dict(w), **_card_state(uw)} for uw, w in rows]


def new_words(user_id, exam, need) -> list:
    """该用户还没学过、属于目标考试的新词，按词频从常用到少见排列。"""
    stmt = (
        select(Word)
        .outerjoin(UserWord, and_(UserWord.word_id == Word.id, UserWord.user_id == user_id))
        .where(UserWord.word_id.is_(None), Word.exams.contains(exam))
        .order_by(Word.frq.is_(None), Word.frq)
        .limit(need)
    )
    with Session() as s:
        rows = s.scalars(stmt).all()
    return [{**to_dict(w), "state": "new"} for w in rows]


def _card_state(uw) -> dict:
    return {"state": uw.state, "due": uw.due, "stability": uw.stability,
            "difficulty": uw.difficulty, "reps": uw.reps, "lapses": uw.lapses}


def user_word(user_id, word_id):
    with Session() as s:
        uw = s.get(UserWord, (user_id, word_id))
        return to_dict(uw) if uw is not None else None


def save_review(user_id, word_id, result, due, now) -> None:
    """保存一次复习结果；第一次复习某个词时新建学习状态。"""
    with Session() as s, s.begin():
        uw = s.get(UserWord, (user_id, word_id))
        if uw is None:
            uw = UserWord(user_id=user_id, word_id=word_id, first_learned=now)
            s.add(uw)
        uw.state = result["state"]
        uw.due = due
        uw.stability = result["stability"]
        uw.difficulty = result["difficulty"]
        uw.reps = result["reps"]
        uw.lapses = result["lapses"]
        uw.last_review = now


# ---------- 种子数据 ----------
def seed_if_empty(seed_words, seed_articles) -> None:
    """词、用户、文章三类数据各自为空时才写入种子数据。"""
    with Session() as s, s.begin():
        if s.scalar(select(func.count()).select_from(Word)) == 0:
            cols = ("head", "phonetic", "meaning", "pos", "frq", "exchange", "exams")
            s.execute(insert(Word), [dict(zip(cols, row)) for row in seed_words])
        if s.scalar(select(func.count()).select_from(User)) == 0:
            s.add(User(id=1, name="learner", exam="cet6", industry="manufacturing",
                       interests="energy,automobile", daily_new=10))
        if s.scalar(select(func.count()).select_from(Article)) == 0:
            for a in seed_articles:
                text = a["text"].strip()
                s.add(Article(
                    url=a["url"], title=a["title"], source=a["source"], category=a["category"],
                    published=date.today().isoformat(), content=text,
                    wordcount=len(text.split()),
                    fetched_at=datetime.now().isoformat(timespec="seconds"),
                ))
