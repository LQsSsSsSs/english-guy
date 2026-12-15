#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
English Buddy —— 英语学习产品 Baseline（无 AI 依赖，纯标准库可跑）

包含四条主链：
  1) 词表：按考试（CET4/CET6/考研/雅思/托福）分库，可从开源词库导入
  2) 背单词：FSRS 间隔重复调度（简化实现，线上建议换 py-fsrs）
  3) 阅读推荐：按「近 N 天所学词的覆盖率 + 行业兴趣 + 生词率」给文章打分
  4) 读后练习：完形填空 / 细节判断 / 词义匹配 / 口语题（规则生成）

运行：
  python3 english_buddy.py                 # 启动，浏览器打开 http://127.0.0.1:8777
  python3 english_buddy.py ingest x.json   # 导入开源词库
  python3 english_buddy.py fetch           # 只抓一次文章（RSS）

依赖：Python 3.11+，SQLAlchemy 2.x。数据库操作统一放在 db/ 目录。
"""

import csv
import io
import json
import os
import random
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import db

PORT = 8777

EXAMS = ["cet4", "cet6", "kaoyan", "ielts", "toefl"]

# --------------------------------------------------------------------------
# 1. 词表种子数据（head, 音标, 中文释义, 词性, 词频名次(越小越常用), exchange, 适用考试)
#    真实使用时用 `ingest` 导入 ECDICT / KyleBing 词库即可整体替换。
# --------------------------------------------------------------------------
SEED_WORDS = [
    ("maintain", "/meɪnˈteɪn/", "维护；维持", "v", 1800, "3:maintains/d:maintained/i:maintaining", "cet4 cet6 kaoyan"),
    ("maintenance", "/ˈmeɪntənəns/", "维护；保养", "n", 2600, "", "cet4 cet6 kaoyan ielts"),
    ("equipment", "/ɪˈkwɪpmənt/", "设备，装备", "n", 1500, "", "cet4 cet6 kaoyan ielts toefl"),
    ("sensor", "/ˈsensə/", "传感器", "n", 5200, "s:sensors", "cet6 kaoyan ielts toefl"),
    ("failure", "/ˈfeɪljə/", "故障；失败", "n", 1700, "s:failures", "cet4 cet6 kaoyan"),
    ("predict", "/prɪˈdɪkt/", "预测", "v", 2100, "d:predicted/i:predicting/3:predicts", "cet4 cet6 kaoyan ielts toefl"),
    ("reduce", "/rɪˈdjuːs/", "减少，降低", "v", 1100, "d:reduced/i:reducing/3:reduces", "cet4 cet6 kaoyan"),
    ("efficiency", "/ɪˈfɪʃənsi/", "效率", "n", 2400, "", "cet4 cet6 kaoyan ielts"),
    ("factory", "/ˈfæktəri/", "工厂", "n", 1900, "s:factories", "cet4 cet6"),
    ("engineer", "/ˌendʒɪˈnɪə/", "工程师", "n", 1600, "s:engineers", "cet4 cet6 kaoyan"),
    ("accurate", "/ˈækjərət/", "准确的", "adj", 2200, "", "cet4 cet6 kaoyan ielts"),
    ("detect", "/dɪˈtekt/", "检测，发现", "v", 2800, "d:detected/i:detecting/3:detects", "cet6 kaoyan ielts toefl"),
    ("signal", "/ˈsɪɡnəl/", "信号", "n", 1400, "s:signals", "cet4 cet6 kaoyan ielts"),
    ("improve", "/ɪmˈpruːv/", "改善，提高", "v", 900, "d:improved/i:improving/3:improves", "cet4 cet6 kaoyan"),
    ("budget", "/ˈbʌdʒɪt/", "预算", "n", 2300, "s:budgets", "cet4 cet6 kaoyan ielts"),
    ("process", "/ˈprəʊses/", "过程；处理", "n", 700, "s:processes/d:processed/i:processing", "cet4 cet6 kaoyan"),
    ("critical", "/ˈkrɪtɪkl/", "关键的；批判的", "adj", 1300, "", "cet4 cet6 kaoyan ielts toefl"),
    ("automate", "/ˈɔːtəmeɪt/", "使自动化", "v", 6800, "d:automated/i:automating/3:automates", "cet6 kaoyan ielts toefl"),
    ("inspection", "/ɪnˈspekʃn/", "检查，巡检", "n", 3400, "s:inspections", "cet6 kaoyan ielts"),
    ("malfunction", "/ˌmælˈfʌŋkʃn/", "故障，失灵", "n", 7200, "s:malfunctions", "kaoyan ielts toefl"),
    ("manufacture", "/ˌmænjuˈfæktʃə/", "制造", "v", 3100, "d:manufactured/i:manufacturing/3:manufactures", "cet6 kaoyan ielts"),
    ("reliable", "/rɪˈlaɪəbl/", "可靠的", "adj", 2500, "", "cet4 cet6 kaoyan ielts"),
    ("invest", "/ɪnˈvest/", "投资", "v", 1200, "d:invested/i:investing/3:invests", "cet4 cet6 kaoyan"),
    ("return", "/rɪˈtɜːn/", "回报；返回", "n", 500, "s:returns/d:returned/i:returning", "cet4 cet6"),
    ("recover", "/rɪˈkʌvə/", "恢复，回收", "v", 2000, "d:recovered/i:recovering/3:recovers", "cet4 cet6 kaoyan"),
    ("evidence", "/ˈevɪdəns/", "证据", "n", 1000, "", "cet4 cet6 kaoyan ielts toefl"),
    ("significant", "/sɪɡˈnɪfɪkənt/", "显著的；重要的", "adj", 800, "", "cet4 cet6 kaoyan ielts toefl"),
    ("memory", "/ˈmeməri/", "记忆；内存", "n", 600, "s:memories", "cet4 cet6 kaoyan"),
    ("consolidate", "/kənˈsɒlɪdeɪt/", "巩固；整合", "v", 5600, "d:consolidated/i:consolidating/3:consolidates", "kaoyan ielts toefl"),
    ("retain", "/rɪˈteɪn/", "保留，记住", "v", 2700, "d:retained/i:retaining/3:retains", "cet6 kaoyan ielts toefl"),
    ("participant", "/pɑːˈtɪsɪpənt/", "参与者", "n", 3300, "s:participants", "cet6 kaoyan ielts"),
    ("experiment", "/ɪkˈsperɪmənt/", "实验", "n", 1000, "s:experiments", "cet4 cet6 kaoyan ielts"),
    ("expose", "/ɪkˈspəʊz/", "暴露，接触", "v", 2900, "d:exposed/i:exposing/3:exposes", "cet6 kaoyan ielts toefl"),
    ("decline", "/dɪˈklaɪn/", "下降；衰退", "v", 1600, "d:declined/i:declining/3:declines", "cet4 cet6 kaoyan ielts"),
    ("benefit", "/ˈbenɪfɪt/", "益处；受益", "n", 950, "s:benefits/d:benefited/i:benefiting", "cet4 cet6 kaoyan"),
    ("routine", "/ruːˈtiːn/", "常规，惯例", "n", 2100, "s:routines", "cet4 cet6 kaoyan ielts"),
    ("adjust", "/əˈdʒʌst/", "调整", "v", 2400, "d:adjusted/i:adjusting/3:adjusts", "cet4 cet6 kaoyan ielts"),
    ("environment", "/ɪnˈvaɪrənmənt/", "环境", "n", 750, "s:environments", "cet4 cet6 kaoyan ielts toefl"),
    ("sustainable", "/səˈsteɪnəbl/", "可持续的", "adj", 3000, "", "cet6 kaoyan ielts toefl"),
    ("emission", "/ɪˈmɪʃn/", "排放", "n", 3800, "s:emissions", "kaoyan ielts toefl"),
    ("transition", "/trænˈzɪʃn/", "转型，过渡", "n", 2600, "s:transitions", "cet6 kaoyan ielts"),
    ("policy", "/ˈpɒləsi/", "政策", "n", 650, "s:policies", "cet4 cet6 kaoyan ielts"),
    ("incentive", "/ɪnˈsentɪv/", "激励，动机", "n", 3500, "s:incentives", "kaoyan ielts toefl"),
    ("consumer", "/kənˈsjuːmə/", "消费者", "n", 1250, "s:consumers", "cet4 cet6 kaoyan"),
    ("adopt", "/əˈdɒpt/", "采用，采纳", "v", 1700, "d:adopted/i:adopting/3:adopts", "cet6 kaoyan ielts"),
    ("resource", "/rɪˈsɔːs/", "资源", "n", 1050, "s:resources", "cet4 cet6 kaoyan"),
    ("artificial", "/ˌɑːtɪˈfɪʃl/", "人工的", "adj", 2900, "", "cet4 cet6 kaoyan ielts toefl"),
    ("evaluate", "/ɪˈvæljueɪt/", "评估", "v", 3200, "d:evaluated/i:evaluating/3:evaluates", "cet6 kaoyan ielts toefl"),
    ("transparent", "/trænsˈpærənt/", "透明的", "adj", 3600, "", "cet6 kaoyan ielts"),
    ("collaboration", "/kəˌlæbəˈreɪʃn/", "协作", "n", 4000, "s:collaborations", "kaoyan ielts toefl"),
    ("strategy", "/ˈstrætədʒi/", "策略", "n", 1100, "s:strategies", "cet4 cet6 kaoyan ielts"),
    ("investigation", "/ɪnˌvestɪˈɡeɪʃn/", "调查", "n", 2800, "s:investigations", "cet6 kaoyan ielts"),
    ("exhibit", "/ɪɡˈzɪbɪt/", "表现出；展品", "v", 3400, "d:exhibited/i:exhibiting/3:exhibits", "kaoyan ielts"),
    ("constraint", "/kənˈstreɪnt/", "限制，约束", "n", 4800, "s:constraints", "kaoyan ielts toefl"),
    ("innovation", "/ˌɪnəˈveɪʃn/", "创新", "n", 2000, "s:innovations", "cet6 kaoyan ielts"),
    ("workforce", "/ˈwɜːkfɔːs/", "劳动力", "n", 3900, "", "cet6 kaoyan ielts toefl"),
    ("remotely", "/rɪˈməʊtli/", "远程地", "adv", 4400, "", "kaoyan ielts"),
    ("productivity", "/ˌprɒdʌkˈtɪvəti/", "生产率", "n", 3100, "", "cet6 kaoyan ielts"),
    ("isolate", "/ˈaɪsəleɪt/", "隔离，孤立", "v", 2900, "d:isolated/i:isolating/3:isolates", "kaoyan ielts toefl"),
    ("colleague", "/ˈkɒliːɡ/", "同事", "n", 2300, "s:colleagues", "cet4 cet6 kaoyan"),
    ("hybrid", "/ˈhaɪbrɪd/", "混合的", "adj", 4600, "", "kaoyan ielts toefl"),
]

SEED_ARTICLES = [
    {
        "title": "How Predictive Maintenance Cuts Factory Costs",
        "source": "seed",
        "category": "manufacturing",
        "url": "seed://predictive-maintenance",
        "text": """Factories have long relied on scheduled maintenance: engineers open equipment after a fixed number of hours, whether or not anything is wrong. This routine keeps machines reliable, but it also wastes money, because healthy parts are replaced and production stops for no reason.

A growing number of plants now use a different strategy. Sensors attached to critical equipment detect small changes in temperature and vibration. A model then evaluates those signals and predicts when a failure is likely to happen. Teams only open the machine when the evidence of trouble is strong.

The benefit is significant. In several pilot projects, unplanned downtime declined by around thirty percent, and maintenance budgets fell as well. The transition is not always easy: a factory needs clean data, a stable network, and engineers willing to adjust old habits.

The most successful teams start small. They pick one production line, expose it to the system for a few months, and improve the model with every malfunction it catches.""",
    },
    {
        "title": "Why Sleep Is Part of the Learning Process",
        "source": "seed",
        "category": "health",
        "url": "seed://sleep-and-memory",
        "text": """Students often treat sleep as time taken away from study. Research on memory suggests the opposite. During deep sleep the brain consolidates what you learned during the day, moving fragile traces into longer-term storage.

In one experiment, participants learned a list of words and were then either allowed to sleep or kept awake. Those who slept retained far more of the list a week later. The effect was significant even when total study time was identical.

The finding has a practical implication. Cramming the night before an exam may feel productive, but it reduces the chance that the material stays in memory. Short, repeated sessions with adequate sleep produce better results.

Teachers and designers of learning products can use this evidence. Spacing review across days, and reminding learners to sleep, is not a soft suggestion; it is part of how memory works. A routine that ignores sleep will always exhibit a decline in retention.""",
    },
    {
        "title": "The Quiet Shift to Hybrid Work",
        "source": "seed",
        "category": "business",
        "url": "seed://hybrid-work",
        "text": """When offices reopened, many companies adopted a hybrid model: two or three days at home, the rest in the office. The policy looked simple, but it changed how teams collaborate.

Supporters point to productivity. Employees who work remotely avoid long commutes and report fewer interruptions. Managers who were sceptical found that output on clear, individual tasks did not decline.

The constraint appears in coordination. New colleagues isolate quickly when they never meet anyone in person, and informal learning disappears. Several firms now invest in structured onboarding days and in tools that make knowledge transparent across teams.

The lesson for leaders is that hybrid work is not a benefit you grant; it is a design problem. Companies that evaluate their own data, rather than copying a competitor, tend to find a balance that keeps both productivity and collaboration.""",
    },
]

FEEDS = [
    ("https://feeds.bbci.co.uk/news/business/rss.xml", "business"),
    ("https://feeds.bbci.co.uk/news/technology/rss.xml", "technology"),
    ("https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", "science"),
    ("https://www.theguardian.com/world/rss", "world"),
    ("https://feeds.arstechnica.com/arstechnica/index", "technology"),
    ("https://www.sciencedaily.com/rss/top/science.xml", "science"),
]

INDUSTRIES = {
    "manufacturing": ["automobile", "machinery", "energy", "logistics"],
    "technology": ["software", "ai", "internet", "chips"],
    "finance": ["banking", "investment", "insurance"],
    "healthcare": ["medicine", "nursing", "pharma"],
    "education": ["teaching", "training", "edtech"],
    "energy": ["oil", "power", "renewable"],
    "media": ["journalism", "content", "video"],
    "public": ["government", "policy", "state-owned"],
}


# --------------------------------------------------------------------------
# 2. 数据库（表结构和查询都在 db/ 目录，这里只负责初始化）
# --------------------------------------------------------------------------
def init_db():
    db.init_db(SEED_WORDS, SEED_ARTICLES)


# --------------------------------------------------------------------------
# 3. 词形归一（lemma）
# --------------------------------------------------------------------------
_TOKEN = re.compile(r"[A-Za-z][A-Za-z'\-]*")
_STOP = set("""a an the and or but if while of to in on at for with from by as is are was were be been being
this that these those it its he she they them his her their you your i we us our not no do does did have has had
will would can could may might must should there here what which who whom when where why how than then so such
about into over under between during before after above below up down out off again more most very much many
also just only even still however therefore thus because both either neither each other some any all""".split())


def tokenize(text):
    return [t.lower() for t in _TOKEN.findall(text or "")]


def normalise_form(tok):
    tok = tok.strip("'-").lower()
    return tok


class Lemmatizer:
    """用词库里的 head + exchange 建表，查不到再走后缀规则。"""

    def __init__(self, forms):
        """forms 是 (head, exchange) 的列表，由 db.word_forms() 提供。"""
        self.heads = set()
        self.form2head = {}
        for head, exchange in forms:
            h = head.strip().lower()
            self.heads.add(h)
            self.form2head[h] = h
            ex = exchange or ""
            for part in ex.split("/"):
                if ":" in part:
                    _, form = part.split(":", 1)
                    for f in form.split(","):
                        f = f.strip().lower()
                        if f:
                            self.form2head.setdefault(f, h)

    def lemma(self, tok):
        tok = normalise_form(tok)
        if not tok:
            return tok
        if tok in self.form2head:
            return self.form2head[tok]
        for suf, rep in (
            ("ies", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"),
            ("ing", ""), ("ing", "e"), ("ly", ""), ("er", ""), ("est", ""),
        ):
            if tok.endswith(suf) and len(tok) - len(suf) >= 3:
                cand = tok[: -len(suf)] + rep
                if cand in self.heads:
                    return cand
        return tok


# --------------------------------------------------------------------------
# 4. FSRS 简化实现（生产建议直接换 py-fsrs，接口一致）
# --------------------------------------------------------------------------
W = [0.212, 1.2931, 2.3065, 8.2956, 6.4133, 0.8334, 3.0194, 0.001,
     1.8722, 0.1666, 0.796, 1.4835, 0.0614, 0.2629, 1.6483]
DECAY = -0.5
FACTOR = 19.0 / 81.0
RETENTION = 0.9


def _interval(stability):
    ivl = (stability / FACTOR) * (RETENTION ** (1 / DECAY) - 1)
    return max(1, round(ivl))


def review_card(card, rating):
    """card: dict(state, stability, difficulty, reps, lapses); rating: 1..4"""
    s = card["stability"] or 0.0
    d = card["difficulty"] or 0.0
    reps = card["reps"] or 0
    lapses = card["lapses"] or 0
    state = card.get("state") or "new"

    if state == "new" or s <= 0:
        s = W[min(rating, 4) - 1]
        d = W[4] - (rating - 3) * W[5]
        d = min(10.0, max(1.0, d))
        state = "review"
        reps += 1
        return {"state": state, "stability": s, "difficulty": d,
                "reps": reps, "lapses": lapses, "interval": _interval(s)}

    elapsed = 1.0
    if card.get("last_review"):
        try:
            last = datetime.fromisoformat(card["last_review"])
            elapsed = max(0.5, (datetime.now() - last).total_seconds() / 86400)
        except Exception:
            elapsed = 1.0
    r = (1 + FACTOR * elapsed / s) ** DECAY

    if rating == 1:  # Again
        s = W[11] * (d ** -W[12]) * (((s + 1) ** W[13]) - 1) * pow(2.718281828, W[14] * (1 - r))
        s = max(0.1, s)
        lapses += 1
        state = "relearning"
    else:
        hard = 1.0 if rating != 2 else 0.6
        easy = 1.0 if rating != 4 else 1.3
        inc = (pow(2.718281828, W[8]) * (11 - d) * (s ** -W[9])
               * (pow(2.718281828, W[10] * (1 - r)) - 1) * hard * easy)
        s = s * (1 + inc)
        state = "review"
    d = min(10.0, max(1.0, d - W[6] * (rating - 3)))
    reps += 1
    return {"state": state, "stability": s, "difficulty": d,
            "reps": reps, "lapses": lapses, "interval": _interval(s)}


# --------------------------------------------------------------------------
# 5. 文章抓取（RSS + 正文提取）
# --------------------------------------------------------------------------
class _TextExtractor(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "header", "aside", "form", "noscript"}

    def __init__(self):
        super().__init__()
        self.skip = 0
        self.chunks = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            t = data.strip()
            if t:
                self.chunks.append(t)


def html_to_text(html):
    p = _TextExtractor()
    try:
        p.feed(html)
    except Exception:
        pass
    chunks = [c for c in p.chunks if len(c) > 30]
    text = "\n".join(chunks)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def http_get(url, timeout=6):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; EnglishBuddy/0.1)",
        "Accept": "application/rss+xml,text/html,*/*",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", "ignore")


def parse_rss(xml):
    items = []
    for block in re.findall(r"<item[\s>].*?</item>", xml, re.S)[:12]:
        def pick(tag):
            m = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", block, re.S)
            return re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""
        link = pick("link")
        if link:
            items.append({"title": pick("title"), "link": link,
                          "pub": pick("pubDate"), "desc": pick("description")})
    return items


def fetch_articles(limit_per_feed=3):
    added = 0
    for url, cat in FEEDS:
        try:
            xml = http_get(url)
        except Exception as e:
            print(f"[feed] {url} 失败: {e}")
            continue
        for item in parse_rss(xml)[:limit_per_feed]:
            if db.article_by_url(item["link"]) is not None:
                continue
            try:
                page = http_get(item["link"])
                text = html_to_text(page)
            except Exception:
                text = item["desc"]
            if len(text.split()) < 120:
                continue
            ok = db.add_article(
                url=item["link"], title=item["title"][:200],
                source=urllib.parse.urlparse(url).netloc, category=cat,
                published=item["pub"][:40] or date.today().isoformat(), content=text,
                wordcount=len(text.split()), fetched_at=datetime.now().isoformat(timespec="seconds"),
            )
            added += 1 if ok else 0
        time.sleep(0.4)
    return added


FETCH = {"running": False, "added": 0, "error": ""}


def _bg_fetch():
    FETCH["running"] = True
    FETCH["error"] = ""
    try:
        FETCH["added"] = fetch_articles()
    except Exception as e:
        FETCH["error"] = str(e)
    finally:
        FETCH["running"] = False


def start_bg_fetch():
    if FETCH["running"]:
        return False
    threading.Thread(target=_bg_fetch, daemon=True).start()
    return True


def ensure_articles(minimum=6):
    """文章不足时后台补抓，绝不阻塞服务启动（无网络也能用种子文章）。"""
    if db.count_articles() < minimum:
        start_bg_fetch()


# --------------------------------------------------------------------------
# 6. 推荐：覆盖率 + 兴趣 + 生词率
# --------------------------------------------------------------------------
def recent_learned(user_id, days=7):
    since = (datetime.now() - timedelta(days=days)).isoformat()
    return {r["head"].lower(): r for r in db.recent_learned(user_id, since)}


def known_words(user_id):
    return db.known_heads(user_id)


EXAM_ORDER = ["cet4", "cet6", "kaoyan", "ielts", "toefl"]
BELOW = {"cet4": [], "cet6": ["cet4"], "kaoyan": ["cet4", "cet6"],
         "ielts": ["cet4", "cet6"], "toefl": ["cet4", "cet6"]}


def assumed_known(exam):
    """把目标考试以下级别的词视为已掌握——没有这个假设，生词率会算成 90%+，失去 i+1 的意义。"""
    return db.heads_tagged(BELOW.get(exam, []))


def score_article(article, target_words, known, interests, lem, today=date.today()):
    text = article.content or ""
    toks = [t for t in tokenize(text) if t not in _STOP]
    lemmas = [lem.lemma(t) for t in toks]
    total = max(1, len(lemmas))

    hit = {}
    for raw, l in zip(toks, lemmas):
        if l in target_words:
            hit.setdefault(l, raw)
    coverage = len(hit) / max(1, len(target_words))
    hit_count = len(hit)

    unknown = sum(1 for l in lemmas if l not in known)
    unknown_ratio = unknown / total
    reliable = len(known) >= 200

    # i+1：生词率落在 4%~12% 最合适（太低无聊，太高挫败）
    if not reliable:
        diff = 0.65
    elif 0.04 <= unknown_ratio <= 0.12:
        diff = 1.0
    else:
        diff = max(0.0, 1.0 - abs(unknown_ratio - 0.08) / 0.16)

    wc = article.wordcount or total
    length = 1.0 if 180 <= wc <= 600 else max(0.2, 1.0 - abs(wc - 380) / 1200)

    cat = (article.category or "").lower()
    interest_set = {i.strip().lower() for i in (interests or "").split(",") if i.strip()}
    interest = 1.0 if cat in interest_set else 0.0
    kw_hits = sum(1 for i in interest_set if len(i) > 3 and i in text.lower())
    interest = min(1.0, interest + 0.25 * kw_hits)

    score = 3.2 * coverage + 1.6 * interest + 1.2 * diff + 0.6 * length
    reasons = []
    if hit_count:
        reasons.append(f"覆盖近期 {hit_count} 个词：{', '.join(list(hit.values())[:6])}")
    if interest >= 0.9:
        reasons.append(f"匹配兴趣：{article.category}")
    reasons.append(f"生词率 {unknown_ratio * 100:.0f}%" + ("" if reliable else "（词库偏小，仅供参考）"))
    return {"score": round(score, 2), "coverage": round(coverage, 3), "hit_count": hit_count,
            "unknown_ratio": round(unknown_ratio, 3), "hits": list(hit.values())[:8],
            "reasons": reasons}


def recommend(user_id, limit=6):
    user = db.get_user(user_id)
    lem = Lemmatizer(db.word_forms())
    target = recent_learned(user_id)
    known = known_words(user_id) | set(target) | assumed_known(user.exam)
    out = []
    for a in db.recent_articles():
        s = score_article(a, target, known, user.interests, lem)
        out.append({**db.to_dict(a), **s})
    out.sort(key=lambda x: -x["score"])
    return out[:limit], target


# --------------------------------------------------------------------------
# 7. 读后练习生成（规则版）
# --------------------------------------------------------------------------
def _sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
    return [p.strip() for p in parts if len(p.split()) >= 6]


def build_exercises(user_id, article_id, seed=None):
    rnd = random.Random(seed)
    art = db.article_by_id(article_id)
    if not art:
        return None
    lem = Lemmatizer(db.word_forms())
    target = recent_learned(user_id)
    text = art.content
    sents = _sentences(text)

    # 文中出现的近期词（按原形去重）
    appeared, seen = [], set()
    for s in sents:
        for t in tokenize(s):
            l = lem.lemma(t)
            if l in target and l not in seen:
                seen.add(l)
                appeared.append(l)
    picked = appeared[:6]

    words = {h: db.to_dict(w) for h, w in db.words_by_heads(picked).items()}

    # --- 1) 完形填空：挖掉近期词，干扰项同词性且词频接近
    def cloze_item(w, sent):
        opts = db.cloze_distractors(w["pos"], w["id"], w["head"], w["frq"] or 5000)[:3]
        if len(opts) < 3:
            return None
        options = opts + [w["head"]]
        rnd.shuffle(options)
        blanked = re.sub(rf"\b{w['head']}\w*\b", "______", sent, count=1, flags=re.I)
        if blanked == sent:
            return None
        return {"type": "cloze", "word": w["head"], "meaning": w["meaning"],
                "sentence": blanked, "options": options, "answer": w["head"]}

    cloze, used = [], set()
    for l in picked:
        w = words.get(l)
        if not w:
            continue
        sent = next((s for s in sents if re.search(rf"\b{l}\w*\b", s, re.I)), None)
        if not sent:
            continue
        item = cloze_item(w, sent)
        if item:
            cloze.append(item)
            used.add(l)
        if len(cloze) >= 4:
            break

    # 近期词不够时，用文中出现的高频词兜底（保证每次至少 3 题）
    if len(cloze) < 3:
        for t in tokenize(text):
            if len(cloze) >= 3:
                break
            l = lem.lemma(t)
            if l in used or l in target:
                continue
            row = db.word_by_head(l)
            if not row:
                continue
            sent = next((s for s in sents if re.search(rf"\b{l}\w*\b", s, re.I)), None)
            if not sent:
                continue
            item = cloze_item(db.to_dict(row), sent)
            if item:
                cloze.append(item)
                used.add(l)

    # --- 2) 细节判断：原文句 vs 篡改句
    tf = []
    cands = [s for s in sents if any(re.search(rf"\b{l}\w*\b", s, re.I) for l in picked)]
    rest = [s for s in sents if s not in cands]
    want_false = False
    for s in (cands + rest):
        if len(tf) >= 4:
            break
        if not want_false:
            tf.append({"type": "tf", "statement": s, "answer": True,
                       "hint": "该句与原文一致（TRUE）"})
            want_false = True
        else:
            fake = _mutate(s)
            if fake == s:
                continue
            tf.append({"type": "tf", "statement": fake, "answer": False,
                       "hint": "该句被改动过：数字 / 否定 / 比较关系与原文不符（FALSE）"})
            want_false = False

    # --- 3) 词义匹配：目标词的英文释义 → 选中文
    practice = list(dict.fromkeys(picked + list(used)))
    meaning = []
    for l in practice[:4]:
        w = words.get(l)
        if not w:
            continue
        wrong = db.meanings_like(w["pos"], w["id"])
        if len(wrong) < 3:
            wrong = db.meanings_other_than(w["id"])
        opts = wrong + [w["meaning"]]
        if len(opts) < 4:
            continue
        rnd.shuffle(opts)
        meaning.append({"type": "meaning", "word": w["head"], "options": opts,
                        "answer": w["meaning"]})

    # --- 4) 口语题：目标词 + 文章话题
    user = db.get_user(user_id)
    topic = art.title
    speaking = [{
        "type": "speaking",
        "prompts": [
            f"用 3 句话总结《{topic}》的核心观点，尽量用上：{', '.join(picked[:3]) or '本文关键词'}。",
            f"你所在的 {user.industry or '行业'} 会受这个话题影响吗？用 4 句话说明，至少用 2 个新词。",
            f"如果让你反驳作者，你会怎么说？先讲立场，再给一个例子（30 秒）。",
        ],
        "target_words": picked,
        "rubric": ["是否用上了目标词", "是否有明确立场", "是否给了具体例子", "停顿是否超过 5 秒"],
    }]

    return {"article": {"id": art.id, "title": art.title, "source": art.source,
                        "category": art.category, "wordcount": art.wordcount},
            "target_words": [{"word": l, "meaning": (words.get(l) or {}).get("meaning", ""),
                              "phonetic": (words.get(l) or {}).get("phonetic", "")} for l in practice],
            "cloze": cloze, "tf": tf, "meaning": meaning, "speaking": speaking}


def _mutate(sentence):
    """把一个事实轻微篡改：数字± / 反义词 / 比较关系 / 否定插入（原文已有否定则不用否定法）。"""
    m = re.search(r"\b(\d+)(\s?percent|\s?%|\s?days?|\s?years?)?\b", sentence)
    if m:
        n = int(m.group(1))
        new = str(max(1, n * 2 if n < 10 else int(n * 1.4)))
        return sentence[:m.start(1)] + new + sentence[m.end(1):]
    for a, b in ((" declined", " increased"), (" increased", " declined"),
                 (" fell", " rose"), (" rose", " fell"),
                 (" reduce", " raise"), (" raises", " reduces"),
                 (" lower", " higher"), (" higher", " lower"),
                 (" better", " worse"), (" worse", " better"),
                 (" more ", " fewer "), (" fewer ", " more "),
                 (" decline", " rise"), (" improved", " worsened")):
        if a in sentence:
            return sentence.replace(a, b, 1)
    if re.search(r"\b(not|n't|either)\b", sentence):
        return sentence
    for aux in (r"\b(does|do|did|can|will|has|have|had)\b", r"\b(is|are|was|were)\b"):
        m = re.search(aux, sentence)
        if m:
            return sentence[:m.end()] + " not" + sentence[m.end():]
    return sentence


# --------------------------------------------------------------------------
# 8. 词库导入
# --------------------------------------------------------------------------
def ingest_file(path, exam="cet4"):
    if not os.path.exists(path):
        print("文件不存在:", path)
        return 0
    rows = []
    ext = os.path.splitext(path)[1].lower()

    if ext == ".csv":  # ECDICT stardict.csv
        with open(path, "r", encoding="utf-8", errors="ignore", newline="") as f:
            rd = csv.DictReader(f)
            for r in rd:
                tag = (r.get("tag") or "").lower()
                if "cet4" not in tag and "cet6" not in tag and exam not in tag:
                    continue
                rows.append((r.get("word", ""), r.get("phonetic", ""), r.get("translation", ""),
                             r.get("pos", ""), int(r.get("frq") or 0) or None,
                             r.get("exchange", ""), tag))
    elif ext == ".json":
        data = json.load(open(path, encoding="utf-8"))
        if isinstance(data, dict):
            for key, val in data.items():
                if isinstance(val, list):
                    for it in val:
                        if isinstance(it, str):
                            rows.append((it, "", "", "", None, "", key.lower()))
                        elif isinstance(it, dict):
                            head = it.get("head") or it.get("word") or it.get("headWord") or ""
                            rows.append((head, it.get("phonetic", ""),
                                         it.get("trans") or it.get("translation") or "",
                                         it.get("pos", ""), None, it.get("exchange", ""),
                                         key.lower()))
        elif isinstance(data, list):
            for it in data:
                if isinstance(it, str):
                    rows.append((it, "", "", "", None, "", exam))
                elif isinstance(it, dict):
                    head = it.get("head") or it.get("word") or it.get("headWord") or ""
                    rows.append((head, it.get("phonetic", ""),
                                 it.get("trans") or it.get("translation") or "",
                                 it.get("pos", ""), None, it.get("exchange", ""), exam))
    else:  # txt：一行一个词，或 "word\tmeaning"
        for line in open(path, encoding="utf-8", errors="ignore"):
            line = line.strip()
            if not line:
                continue
            parts = re.split(r"[\t,]", line, maxsplit=1)
            rows.append((parts[0].strip(), "", parts[1].strip() if len(parts) > 1 else "",
                         "", None, "", exam))

    # 先查后写：已存在的词头跳过，文件内重复的词头只保留第一条
    known = db.existing_heads()
    batch = []
    for head, ph, mean, pos, frq, ex, tags in rows:
        head = (head or "").strip()
        if not head or not re.match(r"^[A-Za-z][A-Za-z'\- ]*$", head):
            continue
        head = head.lower()
        if head in known:
            continue
        known.add(head)
        batch.append({"head": head, "phonetic": ph, "meaning": mean, "pos": pos,
                      "frq": frq, "exchange": ex, "exams": tags or exam})
    n = db.add_words(batch)
    print(f"导入 {n} 条（文件 {os.path.basename(path)}）")
    return n


# --------------------------------------------------------------------------
# 9. 业务接口
# --------------------------------------------------------------------------
def get_state(user_id=1):
    u = db.to_dict(db.get_user(user_id))
    learned = db.count_user_words(user_id)
    due = db.count_due(user_id, date.today().isoformat())
    by_exam = db.count_by_exam(EXAMS)
    arts = db.count_articles()
    return {"user": u, "learned": learned, "due": due, "articles": arts,
            "exams": by_exam, "industries": INDUSTRIES, "today": date.today().isoformat()}


def get_deck(user_id=1, limit=None):
    u = db.get_user(user_id)
    limit = limit or u.daily_new * 3
    deck = db.due_cards(user_id, date.today().isoformat(), limit)
    if len(deck) < limit:
        need = min(limit - len(deck), u.daily_new)
        deck += db.new_words(user_id, u.exam, need)
    return {"deck": deck, "count": len(deck)}


def post_review(user_id, word_id, rating):
    card = db.user_word(user_id, word_id) or {"state": "new", "stability": 0, "difficulty": 0,
                                              "reps": 0, "lapses": 0, "last_review": None}
    res = review_card(card, max(1, min(4, int(rating))))
    due = (datetime.now() + timedelta(days=res["interval"])).date().isoformat()
    db.save_review(user_id, word_id, res, due, datetime.now().isoformat(timespec="seconds"))
    return {"next_due": due, "interval": res["interval"], "stability": round(res["stability"], 2)}


def get_article(article_id, user_id=1):
    a = db.article_by_id(article_id)
    if not a:
        return None
    lem = Lemmatizer(db.word_forms())
    target = recent_learned(user_id)
    hits = []
    for t in tokenize(a.content):
        l = lem.lemma(t)
        if l in target and l not in hits:
            hits.append(l)
    out = db.to_dict(a)
    out["hits"] = hits
    return out


# --------------------------------------------------------------------------
# 10. HTTP 服务 + 前端
# --------------------------------------------------------------------------
PAGE = r"""<!doctype html>
<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>English Buddy · Baseline</title>
<style>
:root{--bg:#0f1115;--card:#171a21;--line:#252a34;--txt:#e6e8ee;--dim:#8f96a6;--acc:#4f8cff;--ok:#2ecc71;--warn:#f5a623}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC",system-ui,sans-serif;background:var(--bg);color:var(--txt)}
header{padding:14px 18px;border-bottom:1px solid var(--line);display:flex;gap:14px;align-items:center;flex-wrap:wrap}
header h1{font-size:15px;margin:0;font-weight:600;letter-spacing:.3px}
.tabs{display:flex;gap:8px;margin-left:auto}
.tab{padding:6px 12px;border-radius:8px;border:1px solid var(--line);cursor:pointer;font-size:13px;color:var(--dim)}
.tab.on{background:var(--acc);color:#fff;border-color:var(--acc)}
main{padding:18px;max-width:900px;margin:0 auto}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin-bottom:12px}
.muted{color:var(--dim);font-size:12px}
button{font:inherit;cursor:pointer;border-radius:8px;border:1px solid var(--line);background:#222732;color:var(--txt);padding:8px 12px}
button.primary{background:var(--acc);border-color:var(--acc);color:#fff}
button.opt{display:block;width:100%;text-align:left;margin:6px 0}
button.opt.right{border-color:var(--ok);background:#12321f}
button.opt.wrong{border-color:#e74c3c;background:#331a1a}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.word{font-size:26px;font-weight:600;letter-spacing:.4px}
.chip{display:inline-block;padding:2px 8px;border-radius:999px;background:#1f2735;color:var(--dim);font-size:11px;margin-right:6px}
.chip.hit{background:#1b2f4a;color:#8ab4ff}
input,select,textarea{background:#11141a;border:1px solid var(--line);color:var(--txt);border-radius:8px;padding:8px}
.reader{line-height:1.85;font-size:15.5px;white-space:pre-wrap}
.hl{background:#20304a;color:#a9c6ff;border-radius:4px;padding:0 2px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.bar{height:6px;background:#232833;border-radius:6px;overflow:hidden}.bar>i{display:block;height:100%;background:var(--acc)}
</style></head><body>
<header>
  <h1>English Buddy <span class="muted">baseline</span></h1>
  <div class="tabs">
    <div class="tab on" data-t="today">今日</div>
    <div class="tab" data-t="read">阅读</div>
    <div class="tab" data-t="me">我的</div>
  </div>
</header>
<main>
  <section id="today"></section>
  <section id="read" style="display:none"></section>
  <section id="me" style="display:none"></section>
</main>
<script>
const $ = s => document.querySelector(s);
const api = async (p, opt) => (await fetch(p, opt)).json();
let S = null;

function tabs(){
  document.querySelectorAll('.tab').forEach(t => t.onclick = () => {
    document.querySelectorAll('.tab').forEach(x=>x.classList.toggle('on', x===t));
    ['today','read','me'].forEach(k=>$('#'+k).style.display = (k===t.dataset.t)?'block':'none');
    if(t.dataset.t==='read') loadArticles();
    if(t.dataset.t==='me') renderMe();
  });
}

async function loadState(){
  S = await api('/api/state');
  const u = S.user;
  $('#me').innerHTML = `<div class="card">
    <div class="row"><b>学习者画像</b><span class="muted">画像决定推荐什么文章</span></div>
    <div class="row" style="margin-top:10px">
      <label class="muted">目标考试</label>
      <select id="exam">${Object.keys(S.exams).map(e=>`<option ${e===u.exam?'selected':''}>${e}</option>`).join('')}</select>
      <label class="muted">行业</label>
      <select id="industry">${Object.keys(S.industries).map(k=>`<option value="${k}" ${k===u.industry?'selected':''}>${k}</option>`).join('')}</select>
      <label class="muted">每日新词</label>
      <input id="dn" type="number" min="3" max="50" value="${u.daily_new}" style="width:70px">
    </div>
    <div class="row" style="margin-top:10px">
      <label class="muted">兴趣标签（逗号分隔，可填具体细分领域）</label>
      <input id="interests" style="flex:1;min-width:240px" value="${u.interests||''}">
    </div>
    <div class="row" style="margin-top:12px"><button class="primary" onclick="saveProfile()">保存</button>
      <span class="muted">词库规模：${Object.entries(S.exams).map(([k,v])=>k+' '+v).join(' · ')} ｜ 文章 ${S.articles} 篇</span></div>
  </div>
  <div class="card"><div class="row"><b>学习数据</b></div>
    <div class="muted" style="margin-top:8px">已学 ${S.learned} 词 ｜ 今日待复习 ${S.due} ｜ 词库文章 ${S.articles}</div></div>`;
}

async function saveProfile(){
  await api('/api/profile', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({exam:$('#exam').value, industry:$('#industry').value,
      interests:$('#interests').value, daily_new:+$('#dn').value})});
  await loadState(); loadDeck();
}

let DECK = [], idx = 0, revealed = false;
async function loadDeck(){
  DECK = (await api('/api/deck')).deck; idx = 0; revealed = false; renderCard();
}
function renderCard(){
  const box = $('#today');
  if(!DECK.length || idx>=DECK.length){
    box.innerHTML = `<div class="card"><b>今天的词背完了</b>
      <p class="muted">下一步：去「阅读」看一篇覆盖你今天所学词的文章，读完做练习。</p>
      <button class="primary" onclick="document.querySelector('[data-t=read]').click()">去看推荐文章</button></div>`;
    return;
  }
  const w = DECK[idx];
  box.innerHTML = `<div class="card">
    <div class="row" style="justify-content:space-between">
      <span class="muted">${idx+1} / ${DECK.length}　${w.state||'new'}</span>
      <span class="muted">词频 ${w.frq||'-'}</span></div>
    <div class="word" style="margin:14px 0 6px">${w.head}</div>
    <div class="muted">${w.phonetic||''}</div>
    ${revealed?`<div style="margin-top:12px;font-size:16px">${w.meaning||'—'}</div>
      <div class="muted" style="margin-top:6px">${w.pos||''} ${w.exams||''}</div>
      <div class="row" style="margin-top:14px">
        <button onclick="rate(1)">忘了</button><button onclick="rate(2)">模糊</button>
        <button onclick="rate(3)">记得</button><button onclick="rate(4)">太简单</button></div>`
    :`<div class="row" style="margin-top:16px"><button class="primary" onclick="revealed=true;renderCard()">显示释义</button></div>`}
  </div>`;
}
async function rate(r){
  await api('/api/review', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({word_id: DECK[idx].id, rating: r})});
  idx++; revealed = false; renderCard();
}

let ARTS = [];
async function loadArticles(){
  const box = $('#read');
  box.innerHTML = '<div class="card muted">加载中…</div>';
  ARTS = (await api('/api/articles')).articles;
  box.innerHTML = `<div class="row" style="margin-bottom:10px">
      <button onclick="refresh()">抓取新文章</button>
      <span class="muted">排序 = 近期词覆盖率 × 兴趣匹配 × 生词率(i+1)</span></div>
    <div class="grid">${ARTS.map(a=>`<div class="card">
      <div style="font-weight:600;line-height:1.4">${a.title}</div>
      <div class="muted" style="margin:6px 0">${a.source} · ${a.category} · ${a.wordcount} 词 · 得分 ${a.score}</div>
      <div>${(a.hits||[]).map(h=>`<span class="chip hit">${h}</span>`).join('')}</div>
      <div class="muted" style="margin-top:8px">${a.reasons.join(' ｜ ')}</div>
      <div style="margin-top:10px"><button class="primary" onclick="openArticle(${a.id})">阅读 + 练习</button></div>
    </div>`).join('')}</div>`;
}
async function refresh(){
  $('#read').innerHTML = '<div class="card muted">已开始后台抓取，正在拉取 RSS…（无网络时会保留现有文章）</div>';
  await api('/api/fetch', {method:'POST'});
  for(let i=0;i<6;i++){
    await new Promise(r=>setTimeout(r,2500));
    const st = await api('/api/fetch/status');
    if(!st.running){ break; }
  }
  await loadArticles();
}
async function openArticle(id){
  const a = await api('/api/article/'+id);
  const ex = await api('/api/article/'+id+'/exercises');
  let html = a.content;
  (a.hits||[]).forEach(h=>{ html = html.replace(new RegExp('\\b'+h+'\\w*\\b','gi'), m=>`<span class="hl">${m}</span>`); });
  $('#read').innerHTML = `<div class="card"><button onclick="loadArticles()">← 返回</button>
      <h2 style="font-size:18px;margin:10px 0 4px">${a.title}</h2>
      <div class="muted" style="margin-bottom:12px">${a.source} · ${a.category} · 覆盖 ${(a.hits||[]).length} 个近期词</div>
      <div class="reader">${html}</div></div>
    <div id="ex"></div>`;
  renderExercises(ex);
}
function renderExercises(ex){
  let h = `<div class="card"><b>读后练习</b><div class="muted" style="margin-top:4px">目标词：${ex.target_words.map(w=>w.word).join(', ')}</div></div>`;
  if(ex.cloze.length){
    h += `<div class="card"><b>一、完形填空</b>` + ex.cloze.map((q,i)=>`
      <div style="margin-top:12px"><div class="muted">${q.meaning}</div>
      <div style="margin:6px 0">${i+1}. ${q.sentence}</div>
      ${q.options.map(o=>`<button class="opt" onclick="pick(this,'${o}','${q.answer}')">${o}</button>`).join('')}</div>`).join('') + `</div>`;
  }
  if(ex.tf.length){
    h += `<div class="card"><b>二、细节判断（True / False）</b>` + ex.tf.map((q,i)=>`
      <div style="margin-top:12px"><div style="margin:6px 0">${i+1}. ${q.statement}</div>
      <button class="opt" onclick="pick(this,true,${q.answer})">True</button>
      <button class="opt" onclick="pick(this,false,${q.answer})">False</button>
      <div class="muted">${q.hint}</div></div>`).join('') + `</div>`;
  }
  if(ex.meaning.length){
    h += `<div class="card"><b>三、词义匹配</b>` + ex.meaning.map((q,i)=>`
      <div style="margin-top:12px"><div style="margin:6px 0">${i+1}. ${q.word}</div>
      ${q.options.map(o=>`<button class="opt" onclick="pick(this,'${o}','${q.answer}')">${o}</button>`).join('')}</div>`).join('') + `</div>`;
  }
  if(ex.speaking.length){
    h += `<div class="card"><b>四、口语题（录音自评）</b>` + ex.speaking[0].prompts.map((p,i)=>`
      <div style="margin-top:12px"><div>${i+1}. ${p}</div></div>`).join('') +
      `<div class="muted" style="margin-top:10px">自评清单：${ex.speaking[0].rubric.join(' / ')}</div></div>`;
  }
  $('#ex').innerHTML = h;
}
function pick(btn, val, ans){
  const ok = String(val) === String(ans);
  btn.classList.add(ok?'right':'wrong');
  btn.parentElement.querySelectorAll('button.opt').forEach(b=>b.disabled=true);
  if(!ok) btn.parentElement.querySelectorAll('button.opt').forEach(b=>{
    if(String(b.textContent.trim())===String(ans)) b.classList.add('right');});
}
function renderMe(){ loadState(); }
tabs(); loadState(); loadDeck();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False))

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not n:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            return {}

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        try:
            if path == "/":
                return self._send(200, PAGE, "text/html; charset=utf-8")
            if path == "/api/state":
                return self._json(get_state())
            if path == "/api/deck":
                return self._json(get_deck())
            if path == "/api/fetch/status":
                return self._json({**FETCH, "articles": db.count_articles()})
            if path == "/api/articles":
                arts, target = recommend(1)
                return self._json({"articles": arts, "target_count": len(target)})
            m = re.match(r"^/api/article/(\d+)$", path)
            if m:
                a = get_article(int(m.group(1)))
                return self._json(a) if a else self._json({"error": "not found"}, 404)
            m = re.match(r"^/api/article/(\d+)/exercises$", path)
            if m:
                ex = build_exercises(1, int(m.group(1)))
                return self._json(ex) if ex else self._json({"error": "not found"}, 404)
            return self._json({"error": "no route"}, 404)
        except Exception as e:
            return self._json({"error": str(e)}, 500)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        try:
            body = self._body()
            if path == "/api/review":
                return self._json(post_review(1, body["word_id"], body["rating"]))
            if path == "/api/profile":
                db.update_profile(1, body.get("exam", "cet6"), body.get("industry", "manufacturing"),
                                  body.get("interests", ""), int(body.get("daily_new", 10)))
                return self._json({"ok": True})
            if path == "/api/fetch":
                return self._json({"started": start_bg_fetch(), **FETCH})
            return self._json({"error": "no route"}, 404)
        except Exception as e:
            return self._json({"error": str(e)}, 500)


def main():
    init_db()
    if len(sys.argv) > 1 and sys.argv[1] == "ingest":
        ingest_file(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "cet4")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        print("新增文章:", fetch_articles())
        return
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=ensure_articles, daemon=True).start()
    print(f"English Buddy 已启动： http://127.0.0.1:{PORT}   (Ctrl+C 退出)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()
