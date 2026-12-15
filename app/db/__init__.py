"""数据库层：所有数据库操作都放在这个包里，业务代码只调用这里导出的函数。"""

from .models import AnswerLog, Article, User, UserWord, Word, to_dict
from .queries import (
    add_article,
    add_words,
    article_by_id,
    article_by_url,
    cloze_distractors,
    count_articles,
    count_by_exam,
    count_due,
    count_user_words,
    due_cards,
    existing_heads,
    get_user,
    heads_tagged,
    known_heads,
    meanings_like,
    meanings_other_than,
    new_words,
    recent_articles,
    recent_learned,
    save_review,
    seed_if_empty,
    update_profile,
    user_word,
    word_by_head,
    word_forms,
    words_by_heads,
)
from .session import Session, init_db

__all__ = [
    "AnswerLog", "Article", "Session", "User", "UserWord", "Word", "to_dict",
    "init_db",
    "add_article", "add_words", "article_by_id", "article_by_url", "cloze_distractors",
    "count_articles", "count_by_exam", "count_due", "count_user_words", "due_cards",
    "existing_heads", "get_user", "heads_tagged", "known_heads", "meanings_like",
    "meanings_other_than", "new_words", "recent_articles", "recent_learned",
    "save_review", "seed_if_empty", "update_profile", "user_word", "word_by_head",
    "word_forms", "words_by_heads",
]
