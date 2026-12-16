"""接口层测试：用 FastAPI 自带的测试客户端请求各路由。

测试库是临时目录里的 SQLite 文件，不使用 app/english_buddy.db。
必须在导入 api 之前设置环境变量，所以这几行写在导入之前。
"""

import os
import re
import sys
import tempfile

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, APP_DIR)
TMP_DIR = tempfile.mkdtemp(prefix="english_buddy_test_")
os.environ["ENGLISH_BUDDY_DB_URL"] = "sqlite:///" + os.path.join(TMP_DIR, "test.db")

from fastapi.testclient import TestClient                                     # noqa: E402

import db                                                                     # noqa: E402
import english_buddy                                                          # noqa: E402
from api import app                                                           # noqa: E402

english_buddy.init_db()
client = TestClient(app)


def test_uses_temp_database():
    path = db.Session.kw["bind"].url.database
    assert path.startswith(TMP_DIR)
    assert not path.startswith(APP_DIR)


def test_deck_returns_cards():
    res = client.get("/api/deck")
    assert res.status_code == 200
    body = res.json()
    assert body["count"] == len(body["deck"]) > 0
    assert {"id", "head", "meaning", "state"} <= set(body["deck"][0])
    assert "new" in {card["state"] for card in body["deck"]}


def test_review_saves_state():
    word_id = client.get("/api/deck").json()["deck"][0]["id"]
    res = client.post("/api/review", json={"word_id": word_id, "rating": 3})
    assert res.status_code == 200
    body = res.json()
    assert {"next_due", "interval", "stability"} <= set(body)
    saved = db.user_word(1, word_id)
    assert saved is not None and saved["state"] != "new"
    assert saved["due"] == body["next_due"]


def test_review_rating_is_clamped():
    res = client.post("/api/review", json={"word_id": 2, "rating": 9})
    assert res.status_code == 200
    assert "next_due" in res.json()


def test_review_missing_field():
    res = client.post("/api/review", json={})
    assert res.status_code == 500
    assert res.json()["error"] == "'word_id'"


def test_profile_defaults_then_update():
    res = client.post("/api/profile", json={})
    assert res.status_code == 200 and res.json() == {"ok": True}
    user = client.get("/api/state").json()["user"]
    assert (user["exam"], user["industry"], user["daily_new"]) == ("cet6", "manufacturing", 10)

    res = client.post("/api/profile", json={"exam": "ielts", "interests": "ai,chips", "daily_new": 5})
    assert res.status_code == 200
    user = client.get("/api/state").json()["user"]
    assert (user["exam"], user["interests"], user["daily_new"]) == ("ielts", "ai,chips", 5)


def test_articles_list():
    res = client.get("/api/articles")
    assert res.status_code == 200
    body = res.json()
    assert body["articles"] and body["target_count"] >= 0
    first = body["articles"][0]
    assert {"id", "title", "content", "score", "hits", "reasons"} <= set(first)
    assert body["articles"] == sorted(body["articles"], key=lambda a: -a["score"])


def test_article_detail_and_exercises():
    article_id = client.get("/api/articles").json()["articles"][0]["id"]
    res = client.get(f"/api/article/{article_id}")
    assert res.status_code == 200
    body = res.json()
    assert body["id"] == article_id and body["content"] and isinstance(body["hits"], list)

    res = client.get(f"/api/article/{article_id}/exercises")
    assert res.status_code == 200
    body = res.json()
    assert {"set_id", "article", "target_words", "exercises"} <= set(body)
    assert {e["type"] for e in body["exercises"]} <= {"cloze", "tf", "meaning", "speaking"}
    for e in body["exercises"]:
        assert {"eid", "type", "title", "stem"} <= set(e)
        assert "answer" not in e
        if e["type"] != "speaking":
            assert e["options"] and e["explain"]
        else:
            assert "options" not in e and "explain" not in e


def test_article_not_found():
    res = client.get("/api/article/999999")
    assert res.status_code == 404 and res.json() == {"error": "not found"}
    res = client.get("/api/article/999999/exercises")
    assert res.status_code == 404 and res.json() == {"error": "not found"}


def test_unknown_route():
    assert client.get("/api/nope").status_code == 404
    assert client.get("/api/nope").json() == {"error": "no route"}


def test_static_pages():
    for path in ("/", "/index.html", "/styles.css", "/mock.js", "/api.js", "/vocab.html"):
        res = client.get(path)
        assert res.status_code == 200, path
    home = client.get("/").text
    assert "今日" in home
    assert client.get("/no-such-file.css").status_code == 404


def test_fetch_status():
    res = client.get("/api/fetch/status")
    assert res.status_code == 200
    assert {"running", "added", "error", "articles"} <= set(res.json())


# ---------- 练习题：保存、判分、放回队列 ----------
def _stored_set(set_id):
    """从测试数据库里读出保存的题（含答案）。"""
    return db.exercise_set_by_id(set_id)["payload"]["exercises"]


def test_exercise_set_is_saved_until_renewed():
    first = client.get("/api/article/1/exercises").json()
    second = client.get("/api/article/1/exercises").json()
    assert second["set_id"] == first["set_id"]
    assert second["exercises"] == first["exercises"]

    res = client.post("/api/article/1/exercises")
    assert res.status_code == 200
    renewed = res.json()
    assert renewed["set_id"] != first["set_id"]
    after = client.get("/api/article/1/exercises").json()
    assert after == renewed
    assert not any("answer" in e for e in renewed["exercises"])


def test_exercise_answer_right_wrong_repeated_missing():
    set_id = client.post("/api/article/1/exercises").json()["set_id"]
    stored = _stored_set(set_id)
    choice = next(e for e in stored if e["type"] == "cloze")

    body = {"set_id": set_id, "eid": choice["eid"], "answer": choice["answer"]}
    res = client.post("/api/exercise/answer", json=body)
    assert res.status_code == 200
    assert res.json()["correct"] is True
    assert res.json()["answer"] == choice["options"][choice["answer"]]

    # 重复提交：按第一次的选择返回结果，不再写入答题记录
    before = db.answered_choices(1, set_id)
    res = client.post("/api/exercise/answer", json={**body, "answer": (choice["answer"] + 1) % 4})
    assert res.status_code == 200
    assert res.json()["correct"] is True and res.json()["repeated"] is True
    assert db.answered_choices(1, set_id) == before

    wrong = next(e for e in stored if e["type"] != "speaking" and e["eid"] != choice["eid"])
    res = client.post("/api/exercise/answer", json={
        "set_id": set_id, "eid": wrong["eid"], "answer": (wrong["answer"] + 1) % len(wrong["options"])})
    assert res.status_code == 200
    assert res.json()["correct"] is False
    assert res.json()["explain"]
    assert db.answered_choices(1, set_id)[wrong["eid"]] == (wrong["answer"] + 1) % len(wrong["options"])

    res = client.post("/api/exercise/answer", json={"set_id": set_id, "eid": "zz", "answer": 0})
    assert res.status_code == 404 and res.json() == {"error": "not found"}


def test_due_today_puts_word_in_deck():
    deck = client.get("/api/deck").json()["deck"]
    new_word = next(c for c in deck if c["state"] == "new")
    client.post("/api/review", json={"word_id": 1, "rating": 3})
    learned_before = db.user_word(1, 1)

    for word_id in (new_word["id"], 1):
        res = client.post(f"/api/word/{word_id}/due-today")
        assert res.status_code == 200 and res.json() == {"ok": True, "word_id": word_id}
    cards = {c["id"]: c for c in client.get("/api/deck").json()["deck"]}
    assert cards[new_word["id"]]["state"] != "new"
    assert 1 in cards and cards[1]["state"] == learned_before["state"]
    learned_after = db.user_word(1, 1)
    for field in ("stability", "difficulty", "reps", "lapses"):
        assert learned_after[field] == learned_before[field]

    assert client.post("/api/word/999999/due-today").status_code == 404


# ---------- 查词 ----------
def test_word_lookup():
    res = client.get("/api/word/factories")
    assert res.status_code == 200
    body = res.json()
    assert body["found"] is True and body["head"] == "factory"
    assert body["meaning"] and body["examples"] and len(body["examples"]) <= 3
    assert all(re.search(r"factor\w*", s, re.I) for s in body["examples"])

    # 词库里有、但已保存的文章里没有：不显示例句
    body = client.get("/api/word/emissions").json()
    assert body["found"] is True and body["head"] == "emission" and body["examples"] == []

    # 词库里没有：不返回错误状态码
    res = client.get("/api/word/xyzzyq")
    assert res.status_code == 200 and res.json() == {"found": False, "form": "xyzzyq"}


# ---------- 收藏、略过、再次推荐、来源比例 ----------
def test_favorite():
    res = client.post("/api/article/1/favorite", json={"favorite": True})
    assert res.status_code == 200 and res.json() == {"ok": True}
    first = client.get("/api/articles").json()["articles"][0]
    assert first["id"] == 1 and first["favorite"] is True

    assert client.post("/api/article/1/favorite", json={"favorite": False}).json() == {"ok": True}
    assert all(a["favorite"] is False for a in client.get("/api/articles").json()["articles"])

    res = client.post("/api/article/999999/favorite", json={"favorite": True})
    assert res.status_code == 404 and res.json() == {"error": "not found"}


def test_skip_and_restore(monkeypatch):
    monkeypatch.setattr(english_buddy, "start_bg_fetch", lambda: True)
    ids = [a["id"] for a in client.get("/api/articles").json()["articles"]]
    client.post("/api/article/1/favorite", json={"favorite": True})

    res = client.post("/api/articles/skip")
    assert res.status_code == 200 and res.json() == {"ok": True, "skipped": len(ids) - 1}
    assert [a["id"] for a in client.get("/api/articles").json()["articles"]] == [1]
    skipped = [i for i in ids if i != 1]
    for article_id in skipped:
        assert all(a["id"] != article_id for a in client.get("/api/articles").json()["articles"])
        # 略过的文章照常可以打开和收藏
        assert client.get(f"/api/article/{article_id}").status_code == 200
        assert client.post(f"/api/article/{article_id}/favorite", json={"favorite": True}).status_code == 200

    assert client.post("/api/articles/restore").json() == {"ok": True}
    restored = client.get("/api/articles").json()["articles"]
    assert set(ids) <= {a["id"] for a in restored}
    # 已收藏的排在最前
    favorites = [a["favorite"] for a in restored]
    assert favorites == sorted(favorites, reverse=True)


def test_gen_ratio():
    assert client.get("/api/state").json()["gen_ratio"] == 50
    assert client.post("/api/profile", json={"gen_ratio": 25}).status_code == 200
    assert client.get("/api/state").json()["gen_ratio"] == 25
    client.post("/api/profile", json={"gen_ratio": 33})
    assert client.get("/api/state").json()["gen_ratio"] == 33
    client.post("/api/profile", json={"gen_ratio": 0})
    assert client.get("/api/state").json()["gen_ratio"] == 0
    client.post("/api/profile", json={"gen_ratio": 101})
    assert client.get("/api/state").json()["gen_ratio"] == 50
    client.post("/api/profile", json={"gen_ratio": 100})
    assert client.get("/api/state").json()["gen_ratio"] == 100
    # 不传时保持原值
    client.post("/api/profile", json={})
    assert client.get("/api/state").json()["gen_ratio"] == 100
