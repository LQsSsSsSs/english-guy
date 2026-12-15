"""接口层测试：用 FastAPI 自带的测试客户端请求各路由。

测试库是临时目录里的 SQLite 文件，不使用 app/english_buddy.db。
必须在导入 api 之前设置环境变量，所以这几行写在导入之前。
"""

import os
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
    assert {"cloze", "tf", "meaning", "speaking"} <= set(res.json())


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
