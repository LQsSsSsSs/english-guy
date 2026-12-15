"""HTTP 接口层（FastAPI）。

这里只做三件事：解析请求、调用 english_buddy.py 里的业务函数、把结果转成 JSON 返回。
算法在 english_buddy.py，数据库操作在 db/，本文件不写 SQL。

接口路径和出错格式沿用迁移前的 http.server 版本：出错时返回 {"error": ...}，
找不到为 404，其余为 500。
"""

import os
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

import db
import english_buddy as buddy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # 仓库根目录
PROTOTYPE_DIR = os.path.join(ROOT, "prototype")


@asynccontextmanager
async def lifespan(app):
    """服务启动时建表、写入种子数据，并在文章不足时后台补抓（无网络也能用种子文章）。"""
    buddy.init_db()
    threading.Thread(target=buddy.ensure_articles, daemon=True).start()
    yield


app = FastAPI(lifespan=lifespan)


# ---------- 出错格式：统一为 {"error": ...} ----------
@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    if exc.status_code == 405 or exc.detail == "Not Found":
        return JSONResponse(status_code=404, content={"error": "no route"})
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    """请求不合法时沿用旧服务的行为：路径或请求体不合法按 404 / 500 返回。"""
    first = exc.errors()[0]
    if first.get("loc") and first["loc"][0] == "path":
        return JSONResponse(status_code=404, content={"error": "no route"})
    msg = f"'{first['loc'][-1]}'" if first.get("type") == "missing" else first.get("msg", "bad request")
    return JSONResponse(status_code=500, content={"error": msg})


@app.exception_handler(Exception)
async def unhandled_error(request, exc):
    return JSONResponse(status_code=500, content={"error": str(exc)})


# ---------- 请求体 ----------
class ReviewIn(BaseModel):
    word_id: int
    rating: int


class ProfileIn(BaseModel):
    exam: str = "cet6"
    industry: str = "manufacturing"
    interests: str = ""
    daily_new: int = 10


# ---------- 九个接口 ----------
@app.get("/api/state")
def get_state():
    return buddy.get_state()


@app.get("/api/deck")
def get_deck():
    return buddy.get_deck()


@app.post("/api/review")
def post_review(body: ReviewIn):
    return buddy.post_review(1, body.word_id, body.rating)


@app.post("/api/profile")
def post_profile(body: ProfileIn):
    db.update_profile(1, body.exam, body.industry, body.interests, body.daily_new)
    return {"ok": True}


@app.get("/api/articles")
def get_articles():
    articles, target = buddy.recommend(1)
    return {"articles": articles, "target_count": len(target)}


@app.get("/api/article/{article_id}")
def get_article(article_id: int):
    article = buddy.get_article(article_id)
    if article is None:
        raise HTTPException(status_code=404, detail="not found")
    return article


@app.get("/api/article/{article_id}/exercises")
def get_exercises(article_id: int):
    exercises = buddy.build_exercises(1, article_id)
    if exercises is None:
        raise HTTPException(status_code=404, detail="not found")
    return exercises


@app.post("/api/fetch")
def post_fetch():
    return {"started": buddy.start_bg_fetch(), **buddy.FETCH}


@app.get("/api/fetch/status")
def get_fetch_status():
    return {**buddy.FETCH, "articles": db.count_articles()}


# ---------- 原型静态页面：挂在根路径，放在接口之后，避免抢掉 /api/ 的请求 ----------
app.mount("/", StaticFiles(directory=PROTOTYPE_DIR, html=True), name="prototype")
