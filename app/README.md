# English Buddy · Baseline（无 AI 版）

一个能跑的最小闭环：**按考试分好的词表 → 间隔重复背词 → 用你最近学的词去选文章 → 读完自动出题**。
全程不依赖任何大模型 API。需要 Python 3.11+，以及 FastAPI、uvicorn、SQLAlchemy 2.x（其余只用标准库）。

```bash
python3 -m pip install -r ../requirements.txt   # 在 app/ 目录下执行；在仓库根目录则去掉 ../
python3 english_buddy.py                        # 启动 → http://127.0.0.1:8777
```

第一次运行会自动建库（SQLite，同目录 `english_buddy.db`）并写入 61 个种子词 + 3 篇种子文章，所以**断网也能立刻看到完整流程**。

启动后浏览器打开的是 `prototype/` 下的原型页面，接口在 `/api/...`（见第 5 节）。

---

## 1. 已经跑通的四件事

| 模块 | 做了什么 | 关键设计 |
|---|---|---|
| 词表分库 | `cet4 / cet6 / kaoyan / ielts / toefl` 五套标签，一词可属多套 | 一条 SQL 就能筛任意考试；支持从开源词库整体导入（见第 4 节） |
| 背单词 | FSRS 间隔重复，4 档评分（忘了/模糊/记得/太简单），每日新词数可配 | 卡片状态落库（stability / difficulty / due），第二天自动排进队列 |
| 阅读推荐 | 按「近 7 天所学词的覆盖率 + 行业兴趣 + 生词率(i+1)」给每篇文章打分排序 | 文章里命中的目标词在前端高亮，用户能一眼看出"这篇是给我准备的" |
| 读后练习 | 完形填空 / 细节判断(True-False) / 词义匹配 / 口语题 | 全部由规则生成，题目答案可追溯（挖的就是你学过的词） |

## 2. 目录

```
app/
├── english_buddy.py     # 应用：算法、推荐、出题、词库导入和命令行入口（不含 HTTP）
├── api.py               # 接口层（FastAPI）：`/api/` 路由，同时提供 prototype/ 下的原型页面
├── db/                  # 数据库层：表结构、连接配置、全部查询和写入
│   ├── models.py        #   表结构定义
│   ├── session.py       #   连接配置（换数据库只改这里）
│   └── queries.py       #   全部查询和写入
├── tests/test_api.py    # 接口测试（pytest）
├── english_buddy.db     # 运行时生成（SQLite）
└── README.md
```

业务逻辑在 `english_buddy.py`，HTTP 接口在 `api.py`，两者分开。数据库操作统一放在 `db/`，业务代码不直接写 SQL，规则见《技术选型决策清单.md》第 7 节。默认使用 SQLite；设置环境变量 `ENGLISH_BUDDY_DB_URL` 可以切换到其他数据库。

运行接口测试（使用临时数据库，不会改动 `english_buddy.db`）：

```bash
cd app && python3 -m pytest
```

---

## 3. 四个核心算法

### 3.1 词形归一（决定"覆盖"算得准不准）

同一个词在文章里可能是 `maintain / maintains / maintained / maintaining`。匹配前必须归一到原形，否则覆盖率会漏算——这是这类产品最容易做错的一步。

实现：先用词库里的 `exchange` 字段建 `变形 → 原形` 表（ECDICT 自带这个字段），查不到再走后缀规则（`-s / -es / -ed / -ing / -ly / -er / -est`，且要求剩余长度 ≥3 防误伤）。

### 3.2 FSRS 调度

```
R = (1 + FACTOR · t / S) ^ DECAY        # 可提取概率
S' = S · (1 + e^{w8} · (11-D) · S^{-w9} · (e^{w10·(1-R)} - 1) · hard · easy)
I  = (S / FACTOR) · (R_target^{1/DECAY} - 1)
```
`FACTOR = 19/81`，`DECAY = -0.5`，`R_target = 0.9`。

**上线前换成 `py-fsrs`**（MIT，21 参数，接口几乎一样），我们这个简化版只是为了让你看清状态机怎么流转。

### 3.3 推荐文章打分

```
score = 3.2 × 覆盖率 + 1.6 × 兴趣匹配 + 1.2 × 难度适配 + 0.6 × 篇幅
```
- **覆盖率** = 命中的近期词 / 近期学过总词数。这是"为什么推荐给你"的唯一硬理由。
- **兴趣匹配** = 文章分类命中画像（+1.0），加上细分关键词在正文中出现（每个 +0.25，上限 1.0）。
- **难度适配** = 生词率落在 **4%~12%** 给满分，越偏离越低。这就是 Krashen 的 i+1 变成可计算参数。
- **篇幅** = 180~600 词满分。

一个重要假设：**目标考试以下的词视为已掌握**（考六级时四级词算认识）。没有这个假设，生词率会算成 90%+，i+1 直接失效。为了让这个假设成立，你得先把真实词库导进来（见下）。

### 3.4 练习生成（规则版，不用 AI）

| 题型 | 生成逻辑 | 为什么可靠 |
|---|---|---|
| 完形填空 | 在文中挖掉你近 7 天学过的词；干扰项 = 同词性 + 词频最接近的 3 个词 | 干扰项难度可控，不会靠猜 |
| 细节判断 | 取含目标词的句子，一半保持原样(T)、一半做事实篡改(F)：数字×2 / 反义词替换 / 比较级翻转 / 插入否定 | 答案由规则决定，可回溯 |
| 词义匹配 | 目标词 + 3 个同词性中文释义 | 直接检验"背过的意思记住没" |
| 口语题 | 用「文章主题 + 目标词 + 你的行业」套模板出 3 题 + 自评清单 | 先解决"开口"这件事，评分留给 AI 层 |

> 细节判断题的当前短板：篡改靠词表，遇到长难句会改得生硬。这正是最该交给 LLM 的第一个环节。

练习题在后端保存和判分：一套题整份存进 `saved_exercise_set`，发给浏览器的内容去掉答案、每道题带编号；判分时按编号从保存的题里取答案，每次作答写入 `answer_log`。口语题不在后端判分，也不写答题记录。收藏和略过存在 `article_status`，文章来源比例存在 `user_setting`。这三张表是后加的，服务启动时自动创建，已有的数据库文件不用处理。

---

## 4. 换真实词库（关键一步）

内置 61 个词只够看流程。真实使用请导入开源词库：

| 来源 | 内容 | License | 用法 |
|---|---|---|---|
| **ECDICT** `github.com/skywind3000/ECDICT` | 77 万词条，含音标、释义、柯林斯星级、牛津3000、BNC/FRQ 词频、`exchange` 词形变化、`tag` 考试标签 | MIT | 下载 `stardict.csv` 后直接 `ingest`，**一个文件搞定全部所需字段** |
| **kajweb/dict** | 四六级/考研/雅思/托福/SAT/GRE，含例句与考题 | 仓库自述 | 适合直接拿来做题库 |
| **KyleBing/english-vocabulary** | CET4/6、考研、SAT，txt + json | 仓库自述 | json 直接 `ingest` |
| **mahavivo/english-wordlists** | 四级六级专四专八、COCA 词频、TOEFL、GRE、柯林斯分级 | 仓库自述 | 适合做"分级" |

```bash
# ECDICT（推荐，一步到位）
python3 english_buddy.py ingest /path/to/stardict.csv cet6

# 任意 json：["word", ...] 或 {"CET4": ["word", ...]} 或 [{"headWord":..., "trans":...}]
python3 english_buddy.py ingest /path/to/cet4.json cet4
```

导入后 `GET /api/state` 返回的 `exams` 里能看到各考试词库规模变化，推荐打分的生词率也才有意义。

> ⚠️ 商业化前逐一确认 license：MIT/Apache 可商用；标注 "仅学习交流" 的仓库先联系作者或换源。

---

## 5. API

接口由 `api.py`（FastAPI）提供，出错时返回 `{"error": ...}`。

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/state` | 画像 + 学习统计 + 各考试词库规模 + 文章来源比例 `gen_ratio` |
| POST | `/api/profile` | 更新考试/行业/兴趣/每日新词，可选 `gen_ratio`（0 到 100 的整数，超出范围按 50） |
| GET | `/api/deck` | 今日队列（到期复习 + 新词） |
| POST | `/api/review` | `{word_id, rating:1-4}` → 返回下次到期日 |
| GET | `/api/articles` | 推荐文章（含 score / hits / reasons / favorite）；不返回已略过的，已收藏的排最前 |
| GET | `/api/article/{id}` | 正文 + 命中词 + favorite |
| GET | `/api/article/{id}/exercises` | 已保存的一套题（`set_id` + `exercises`，不含答案）；没有时生成并保存 |
| POST | `/api/article/{id}/exercises` | 生成并保存新的一套题（「再来一组」） |
| POST | `/api/exercise/answer` | `{set_id, eid, answer}` → 判分结果，并写入答题记录；重复提交按第一次的选择返回 |
| POST | `/api/word/{word_id}/due-today` | 把一个词放回今日队列（只改到期时间） |
| GET | `/api/word/{form}` | 按原形查词：释义 + 最多三句例句（取自已保存的文章） |
| POST | `/api/article/{id}/favorite` | `{favorite: true/false}` 收藏或取消收藏 |
| POST | `/api/articles/skip` | 清空推荐：把当前推荐里未收藏的文章标记为略过 |
| POST | `/api/articles/restore` | 再次推荐：取消全部略过，并抓取一次新文章 |
| POST | `/api/fetch` | 后台抓 RSS（异步，不阻塞） |
| GET | `/api/fetch/status` | 抓取进度 |

文章源在 `FEEDS` 里（BBC Business / Technology / Science、Guardian、Ars Technica、ScienceDaily），**只抓标题+正文，不存图片**。

---

## 6. 已知局限（别假装没有）

1. **词库只有 61 词** → 生词率不可信，推荐主要靠"覆盖率"起作用。导入 ECDICT 后正常。
2. **文章抓取受网络影响**：无外网时只跑种子文章；抓正文用的是正则+HTMLParser，对部分站点会带进导航文本。
3. **练习题量固定 3-4 道**，且没有难度分级（应该按 CEFR 或词频分层出题）。
4. **口语题只出题不打分**：录音、ASR、发音评测都没做，这是 AI 层的第一块。
5. **单用户**：`user_id` 写死为 1，表结构已经预留多用户。
6. 细节判断题的篡改质量不稳定（见 3.4）。

---

## 7. 往 AI 层升级：改哪几个函数

baseline 的价值就在于**每个 AI 接入点都已经有明确的函数位置**，替换时不动架构：

| 升级点 | 现在 | 改成 | 收益 |
|---|---|---|---|
| 文章生成 | 抓现成新闻 | LLM 按「你的行业 + 目标词表 + CEFR 等级」写一段定制短文（100% 词覆盖） | 覆盖率从 20-40% 拉到 80%+ |
| 题目生成 | 规则挖空/篡改 | LLM 出阅读理解选择题 + 解析，用 `build_exercises()` 的输出当参考答案做校验 | 题质与题量都上一个量级 |
| 难度判定 | 生词率阈值 | 用模型批注句法复杂度 + 学习者历史表现做动态 i+1 | 真正的人均适配 |
| 口语题 | 只出题 | ASR + 发音评测（音素级）+ 反馈绑定用户原句 | 从"看"变成"说" |
| 批改反馈 | 无 | 只报 1-2 个改进点（注意假说：一次只能注意一个点） | 反馈有效而非堆砌 |

改动集中在 `build_exercises()`、`score_article()`、`recommend()` 三个函数，接口不变。

---

## 8. 建议的下一步（按投入产出排序）

1. **导入 ECDICT + kajweb 词库**（半天）：数据一到位，推荐和练习立刻像个产品。
2. **文章源按行业分层**（1 天）：制造业/能源/政务各自配 3-5 个 RSS，兴趣匹配才有东西可匹配。
3. **加"每日复盘"页**（1 天）：当天学了几词、读了几篇、错了哪几道——留存靠这个。
4. **再上 LLM**：先只做「按词表生成定制短文」一件事，验证"覆盖率 80% 的文章是否真的更好读"。
