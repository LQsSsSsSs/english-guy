"""全部数据库查询和写入。

约定：
- 读取：函数自己打开并关闭会话，返回脱离会话的数据对象。
- 写入：一次写入对应一个事务；函数内部不调用任何外部服务。
"""

from datetime import date, datetime

import json

from sqlalchemy import and_, func, insert, or_, select, update

from .models import (
    AnswerLog, Article, ArticleStatus, ModelAnswer, SavedExerciseSet, User, UserSetting, UserWord, Word, to_dict,
)
from .session import Session

# 与 english_buddy.EXAMS 保持同一顺序
EXAM_IDS = ("cet4", "cet6", "kaoyan", "ielts", "toefl")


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


def join_exams(*groups) -> str:
    """把多组考试标签合成稳定顺序的空格分隔字符串。"""
    found = set()
    for group in groups:
        if not group:
            continue
        found.update(group.split() if isinstance(group, str) else group)
    return " ".join(exam for exam in EXAM_IDS if exam in found)


def import_exam_words(rows) -> dict:
    """插入新词，或合并已有词的字典字段和考试标签。不改动学习记录。"""
    inserted = updated = 0
    with Session() as s, s.begin():
        for start in range(0, len(rows), 400):
            chunk = rows[start:start + 400]
            found = {
                word.head: word
                for word in s.scalars(select(Word).where(Word.head.in_([row["head"] for row in chunk])))
            }
            new_rows = []
            for row in chunk:
                current = found.get(row["head"])
                if current is None:
                    new_rows.append({
                        "head": row["head"],
                        "phonetic": row["phonetic"],
                        "meaning": row["meaning"],
                        "pos": row["pos"],
                        "frq": None,
                        "exchange": row["exchange"],
                        "exams": join_exams(row["exams"]),
                        "source": row["source"],
                        "source_version": row["source_version"],
                    })
                    inserted += 1
                    continue
                for field in ("phonetic", "meaning", "pos", "exchange"):
                    if row[field]:
                        setattr(current, field, row[field])
                current.exams = join_exams(current.exams, row["exams"])
                current.source = row["source"]
                current.source_version = row["source_version"]
                updated += 1
            if new_rows:
                s.execute(insert(Word), new_rows)
    return {"inserted": inserted, "updated": updated}


def exam_book_stats(user_id, exams) -> list:
    """每个考试的词数，以及其中已有学习记录的词数。"""
    out = []
    with Session() as s:
        for exam in exams:
            cond = Word.exams.contains(exam)
            total = s.scalar(select(func.count()).select_from(Word).where(cond)) or 0
            learned = s.scalar(
                select(func.count())
                .select_from(Word)
                .join(UserWord, and_(UserWord.word_id == Word.id, UserWord.user_id == user_id))
                .where(cond)
            ) or 0
            out.append({"exam": exam, "total": total, "learned": learned})
    return out


def words_in_exam(exam, offset, limit) -> dict:
    """按词头升序分页返回一个考试里的词。"""
    offset = max(0, int(offset))
    limit = min(100, max(1, int(limit)))
    cond = Word.exams.contains(exam)
    with Session() as s:
        total = s.scalar(select(func.count()).select_from(Word).where(cond)) or 0
        rows = s.scalars(
            select(Word).where(cond).order_by(Word.head).offset(offset).limit(limit)
        ).all()
        words = [{
            "id": word.id,
            "head": word.head,
            "phonetic": word.phonetic or "",
            "pos": word.pos or "",
            "meaning": word.meaning or "",
        } for word in rows]
    return {"total": total, "offset": offset, "limit": limit, "words": words}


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
    """该用户还没学过、属于目标考试的新词，按词头字母序排列。"""
    stmt = (
        select(Word)
        .outerjoin(UserWord, and_(UserWord.word_id == Word.id, UserWord.user_id == user_id))
        .where(UserWord.word_id.is_(None), Word.exams.contains(exam))
        .order_by(Word.head)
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


# ---------- 保存的练习题 ----------
def save_exercise_set(user_id, article_id, payload, now) -> int:
    """保存一套练习题（payload 是字典，按 JSON 文本保存），返回这套题的编号。"""
    text = json.dumps(payload, ensure_ascii=False)
    with Session() as s, s.begin():
        row = SavedExerciseSet(user_id=user_id, article_id=article_id, payload=text, created_at=now)
        s.add(row)
        s.flush()
        return row.id


def latest_exercise_set(user_id, article_id):
    """用户在文章上保存的最后一套题；没有时返回 None。"""
    stmt = (
        select(SavedExerciseSet)
        .where(SavedExerciseSet.user_id == user_id, SavedExerciseSet.article_id == article_id)
        .order_by(SavedExerciseSet.id.desc())
        .limit(1)
    )
    with Session() as s:
        row = s.scalar(stmt)
    if row is None:
        return None
    return {"id": row.id, "payload": json.loads(row.payload)}


def exercise_set_by_id(set_id):
    """按编号取一套题，附带它属于哪个用户；没有时返回 None。"""
    with Session() as s:
        row = s.get(SavedExerciseSet, set_id)
    if row is None:
        return None
    return {"id": row.id, "user_id": row.user_id, "payload": json.loads(row.payload)}


def word_by_id(word_id):
    with Session() as s:
        row = s.get(Word, word_id)
        return to_dict(row) if row is not None else None


def add_answer_log(user_id, kind, ref_id, correct, payload, created_at) -> None:
    with Session() as s, s.begin():
        s.add(AnswerLog(user_id=user_id, kind=kind, ref_id=ref_id, correct=correct,
                        payload=json.dumps(payload, ensure_ascii=False), created_at=created_at))


def answered_choices(user_id, set_id) -> dict:
    """一套题里已经作答的题目，返回 {题目编号: 首次提交的选择}。"""
    stmt = select(AnswerLog.payload).where(
        AnswerLog.user_id == user_id, AnswerLog.kind == "exercise", AnswerLog.ref_id == set_id)
    with Session() as s:
        rows = list(s.scalars(stmt))
    out = {}
    for text in rows:
        try:
            p = json.loads(text)
            out.setdefault(p["eid"], p.get("choice"))
        except (ValueError, KeyError, TypeError):
            continue
    return out


# ---------- 学习记录 ----------
def set_due_today(user_id, word_id, today, now) -> None:
    """只把到期时间改成今天；没有学习记录时先建一条。其余字段不动。"""
    with Session() as s, s.begin():
        uw = s.get(UserWord, (user_id, word_id))
        if uw is None:
            uw = UserWord(user_id=user_id, word_id=word_id, state="review", first_learned=now)
            s.add(uw)
        uw.due = today


# ---------- 文章状态 ----------
def article_statuses(user_id) -> list:
    """用户的收藏和略过状态，返回字典列表。"""
    with Session() as s:
        rows = s.scalars(select(ArticleStatus).where(ArticleStatus.user_id == user_id))
        return [to_dict(r) for r in rows]


def set_article_favorite(user_id, article_id, favorite) -> None:
    with Session() as s, s.begin():
        row = s.get(ArticleStatus, (user_id, article_id))
        if row is None:
            row = ArticleStatus(user_id=user_id, article_id=article_id, skipped_at=None)
            s.add(row)
        row.favorite = 1 if favorite else 0


def skip_articles(user_id, article_ids, now) -> int:
    """把未收藏的文章标记为已略过，返回本次新标记的数量。"""
    count = 0
    with Session() as s, s.begin():
        for article_id in article_ids:
            row = s.get(ArticleStatus, (user_id, article_id))
            if row is None:
                row = ArticleStatus(user_id=user_id, article_id=article_id, favorite=0)
                s.add(row)
            if row.favorite:
                continue
            if row.skipped_at is None:
                count += 1
            row.skipped_at = now
    return count


def restore_articles(user_id) -> int:
    """取消全部略过标记，返回被取消的数量。"""
    stmt = update(ArticleStatus).where(
        ArticleStatus.user_id == user_id, ArticleStatus.skipped_at.is_not(None)
    ).values(skipped_at=None)
    with Session() as s, s.begin():
        return s.execute(stmt).rowcount


# ---------- 查词例句 ----------
def articles_with_text(text, limit=60) -> list:
    """正文里包含指定文字的最近若干篇文章。"""
    stmt = (
        select(Article)
        .where(Article.content.ilike("%" + text + "%"))
        .order_by(Article.id.desc())
        .limit(limit)
    )
    with Session() as s:
        return list(s.scalars(stmt))


# ---------- 用户附加设置 ----------
def get_setting(user_id, name, default=None):
    with Session() as s:
        row = s.get(UserSetting, (user_id, name))
        return row.value if row is not None else default


def set_setting(user_id, name, value) -> None:
    with Session() as s, s.begin():
        row = s.get(UserSetting, (user_id, name))
        if row is None:
            s.add(UserSetting(user_id=user_id, name=name, value=str(value)))
        else:
            row.value = str(value)


# ---------- 模型答案缓存 ----------
def get_model_answer(kind, input_hash):
    """按请求类型和输入指纹查询已缓存的答案，没有时返回 None。"""
    with Session() as s:
        row = s.get(ModelAnswer, (kind, input_hash))
        return to_dict(row) if row is not None else None


def add_model_answer(kind, input_hash, input_text, model, result, created_at) -> dict:
    """写入一条答案；同一个键已经有答案时直接返回已有的那条。"""
    with Session() as s, s.begin():
        row = s.get(ModelAnswer, (kind, input_hash))
        if row is None:
            row = ModelAnswer(kind=kind, input_hash=input_hash, input_text=input_text,
                               model=model, result=result, created_at=created_at)
            s.add(row)
            s.flush()
        return to_dict(row)
