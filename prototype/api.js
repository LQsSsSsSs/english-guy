/* api.js —— API 桩层。签名与延迟模拟真实接口，将来把实现换成 fetch 即可接后端。
   注释里的路径对应《项目框架文档》§8 的 API 契约（/v1/...）。 */

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// GET /v1/deck?date= → { date, newWords[], reviewWords[] }
async function fetchDeck(date) {
  await delay(400);
  // TODO: replace with fetch(`/v1/deck?date=${date}`)
  const d = window.DB.deck;
  if (date === d.date) return { code: 0, data: d };
  return { code: 0, data: d };
}

// POST /v1/reviews { word_id, rating } → { next_due, remaining }
// rating: 1 忘了 / 2 想不起 / 3 模糊 / 4 认识（FSRS 四档）
async function submitReview(wordId, rating) {
  await delay(500);
  // TODO: replace with fetch('/v1/reviews', { method:'POST', body: { word_id: wordId, rating, request_id } })
  const gapDays = { 1: 0, 2: 1, 3: 3, 4: 7 }[rating];
  return { code: 0, data: { word_id: wordId, next_due_days: gapDays } };
}

// GET /v1/articles?limit=6 → 每条带 hits[] 与 reasons[]
async function fetchArticles() {
  await delay(400);
  // TODO: replace with fetch('/v1/articles?limit=6')
  return { code: 0, data: window.DB.articles };
}

// GET /v1/articles/{id} → 正文（前端按 hits[] 高亮命中词）
async function fetchArticle(id) {
  await delay(300);
  // TODO: replace with fetch(`/v1/articles/${id}`)
  const article = window.DB.articles.find((a) => a.id === Number(id));
  return article ? { code: 0, data: article } : { code: 404, message: "文章不存在" };
}

// GET /v1/articles/{id}/exercises → 四类练习
async function fetchExercises(articleId) {
  await delay(600);
  // TODO: replace with fetch(`/v1/articles/${articleId}/exercises`)
  const list = window.DB.exercises.filter((e) => e.articleId === Number(articleId));
  return { code: 0, data: list };
}

// POST /v1/exercises/{id}/attempts { item_index, answer } → { correct }
async function submitAttempt(exerciseIndex, answer) {
  await delay(500);
  // TODO: replace with fetch(`/v1/exercises/${id}/attempts`, { method:'POST' })
  const exercise = window.DB.exercises[exerciseIndex];
  const correct = exercise ? answer === exercise.answer : false;
  return { code: 0, data: { correct } };
}

// GET /v1/stats/daily?from=&to= → 学习曲线与薄弱词
async function fetchStats() {
  await delay(400);
  // TODO: replace with fetch('/v1/stats/daily?from=&to=')
  return { code: 0, data: window.DB.stats };
}

// PATCH /v1/me/profile { exam, industry, interests, daily_new }
async function updateProfile(patch) {
  await delay(600);
  // TODO: replace with fetch('/v1/me/profile', { method:'PATCH', body: patch })
  Object.assign(window.DB.user, patch);
  return { code: 0, data: window.DB.user };
}

window.API = {
  delay,
  fetchDeck,
  submitReview,
  fetchArticles,
  fetchArticle,
  fetchExercises,
  submitAttempt,
  fetchStats,
  updateProfile,
};

/* ================= 以下为词库 / 图谱 / 兴趣 / AI 演示相关接口桩 =================
   使用者产生的状态（单词归类、兴趣记录、文章对话）存浏览器本地存储，键统一用 eg. 前缀。
   图片只保留在内存，不写入本地存储。 */

var LS = {
  wordStatus: "eg.wordStatus",
  interestNotes: "eg.interestNotes",
  discussion: "eg.discussion.",   // 后面拼文章 id
};

function readJSON(key, fallback) {
  try {
    var raw = localStorage.getItem(key);
    return raw === null ? fallback : JSON.parse(raw);
  } catch (e) {
    return fallback;
  }
}

function writeJSON(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}

function findWord(wordId) {
  return window.DB.words.find(function (w) { return w.id === Number(wordId); }) || null;
}

// 归类 = 演示初始值 + 使用者在本地改过的部分
function statusMap() {
  return Object.assign({}, window.DB.statusInit, readJSON(LS.wordStatus, {}));
}

function decorate(word, map) {
  var status = map[word.id] || "learning";
  return Object.assign({}, word, {
    status: status,
    statusLabel: window.DB.statusLabels[status],
    reviews: window.DB.reviewLog[word.id] || [],
  });
}

// GET /v1/books → 按考试分组，每本带 learned / total / progress
async function fetchBooks() {
  await delay(300);
  var exams = window.DB.exams.map(function (exam) {
    var books = window.DB.books.filter(function (b) { return b.exam === exam.id; }).map(function (b) {
      return Object.assign({}, b, { progress: Math.round(b.learned / b.total * 100) });
    });
    return { id: exam.id, name: exam.name, short: exam.short, books: books };
  });
  return { code: 0, data: exams };
}

// GET /v1/books/{id}/words → 该词书的单词列表，每词带 status
async function fetchWords(bookId) {
  await delay(350);
  var map = statusMap();
  var list = window.DB.words.filter(function (w) { return w.books.indexOf(bookId) !== -1; })
    .map(function (w) { return decorate(w, map); });
  return { code: 0, data: list };
}

// GET /v1/words?status=wrong,fuzzy,speak,write,read → 按归类取词（statuses 为数组）
async function fetchWordsByStatus(statuses) {
  await delay(250);
  var map = statusMap();
  var list = window.DB.words.filter(function (w) { return statuses.indexOf(map[w.id] || "learning") !== -1; })
    .map(function (w) { return decorate(w, map); });
  return { code: 0, data: list };
}

// PATCH /v1/words/{id} { status } → { word_id, status }
// status: learning | wrong | fuzzy | speak | write | read
async function updateWordStatus(wordId, status) {
  await delay(300);
  if (!window.DB.statusLabels[status]) return { code: 400, message: "未知的归类" };
  var map = readJSON(LS.wordStatus, {});
  map[wordId] = status;
  writeJSON(LS.wordStatus, map);
  return { code: 0, data: { word_id: Number(wordId), status: status } };
}

// GET /v1/words/graph → 节点与连线；单词节点带 word（含 status / statusLabel）
async function fetchGraph() {
  await delay(400);
  var map = statusMap();
  var graph = window.DB.graph;
  var nodes = graph.nodes.map(function (n) {
    if (n.kind !== "word") return n;
    var w = window.DB.words.find(function (x) { return x.head === n.id; });
    return Object.assign({}, n, { word: w ? decorate(w, map) : null });
  });
  return { code: 0, data: { types: graph.types, nodes: nodes, edges: graph.edges } };
}

// ===== 兴趣记录（自问自答，供 AI 读取） =====
// GET /v1/interest-notes
async function fetchInterestNotes() {
  await delay(250);
  var list = readJSON(LS.interestNotes, null);
  // 首次读取：用演示数据初始化
  if (!Array.isArray(list)) {
    list = window.DB.interestSeed.map(function (n, i) { return Object.assign({ id: "n" + (i + 1) }, n); });
    writeJSON(LS.interestNotes, list);
  }
  return { code: 0, data: list };
}

// POST /v1/interest-notes { question, answer } → 新记录（带记录时间）
async function createInterestNote(payload) {
  await delay(400);
  var list = readJSON(LS.interestNotes, []);
  var note = {
    id: "n" + Date.now().toString(36),
    question: String(payload.question || "").trim(),
    answer: String(payload.answer || "").trim(),
    createdAt: new Date().toISOString(),
  };
  list.unshift(note);
  writeJSON(LS.interestNotes, list);
  return { code: 0, data: note };
}

// PATCH /v1/interest-notes/{id} { question, answer }
async function updateInterestNote(id, payload) {
  await delay(400);
  var list = readJSON(LS.interestNotes, []);
  var note = list.find(function (n) { return n.id === id; });
  if (!note) return { code: 404, message: "记录不存在" };
  note.question = String(payload.question || "").trim();
  note.answer = String(payload.answer || "").trim();
  note.editedAt = new Date().toISOString();
  writeJSON(LS.interestNotes, list);
  return { code: 0, data: note };
}

// DELETE /v1/interest-notes/{id}
async function deleteInterestNote(id) {
  await delay(300);
  var list = readJSON(LS.interestNotes, []).filter(function (n) { return n.id !== id; });
  writeJSON(LS.interestNotes, list);
  return { code: 0, data: { id: id } };
}

// ===== 图片追问（演示）=====
// POST /v1/images/describe { file_name } → { description, topics[], question }
// 只按文件名关键词匹配预写内容；图片本身不读取、不保存。
async function describeImage(fileName) {
  await delay(900);
  var cfg = window.DB.ai.image;
  var name = String(fileName || "").toLowerCase();
  var preset = cfg.presets.find(function (p) {
    return p.match.some(function (k) { return name.indexOf(k) !== -1; });
  }) || cfg.generic;
  return { code: 0, data: {
    description: preset.description,
    topics: preset.topics,
    question: cfg.askTemplate.replace("{a}", preset.topics[0]).replace("{b}", preset.topics[1]),
    demo: true,
  } };
}

// 使用者否认后继续追问（演示）。round 从 1 开始。
function reaskImage(topics, round) {
  var list = window.DB.ai.image.askAgain;
  var tpl = list[Math.min(round, list.length) - 1];
  return { code: 0, data: { question: tpl.replace("{a}", topics[0]), demo: true } };
}

// ===== 与 AI 探讨文章（演示）=====
function discussionKey(articleId) { return LS.discussion + articleId; }

// GET /v1/articles/{id}/discussion → 对话记录 [{ role, text }]
function loadDiscussion(articleId) {
  return readJSON(discussionKey(articleId), []);
}

// POST /v1/articles/{id}/discussion/messages { role, text } → 追加后的对话记录
async function appendDiscussion(articleId, message) {
  await delay(150);
  var list = readJSON(discussionKey(articleId), []);
  list.push({ role: message.role, text: message.text, at: Date.now() });
  writeJSON(discussionKey(articleId), list);
  return { code: 0, data: list };
}

// POST /v1/articles/{id}/discussion/reply { text } → { reply }（按关键词匹配预写回复）
async function replyDiscussion(articleId, text) {
  await delay(900);
  var cfg = window.DB.ai.discussion;
  var lower = String(text || "").toLowerCase();
  var hit = cfg.rules.find(function (r) {
    return r.keys.some(function (k) { return lower.indexOf(k.toLowerCase()) !== -1; });
  });
  return { code: 0, data: { reply: hit ? hit.reply : cfg.fallback, demo: true } };
}

function discussionOpener(articleId) {
  var openers = window.DB.ai.discussion.openers;
  return openers[articleId] || window.DB.ai.discussion.openerFallback;
}

// 语音转写（演示）：不调用语音识别，直接返回一条预设的转写文字
async function recognizeSpeech() {
  await delay(700);
  return { code: 0, data: { transcript: window.DB.ai.voiceSample, demo: true } };
}

// ===== 薄弱点分析（演示）=====
// POST /v1/analysis/weakness → { steps[{ name, detail, count }], items[{ title, problem, sources, advice }], closing }
// 四个步骤的读取数量取自真实的本地状态。
async function fetchWeaknessAnalysis() {
  await delay(300);
  var map = statusMap();
  var count = function (s) {
    return window.DB.words.filter(function (w) { return (map[w.id] || "learning") === s; }).length;
  };
  var wrong = count("wrong");
  var fuzzy = count("fuzzy");
  var notes = readJSON(LS.interestNotes, []).length;
  var chats = 0;
  Object.keys(localStorage).forEach(function (k) {
    if (k.indexOf(LS.discussion) !== 0) return;
    readJSON(k, []).forEach(function (m) { if (m.role === "user") chats++; });
  });
  var answered = (window.DB.exercises.length) ? 3 : 0;   // 演示：假定今天已完成 3 道题
  var cfg = window.DB.ai.analysis;
  var fill = function (s) {
    return s.replace("{wrong}", wrong).replace("{fuzzy}", fuzzy).replace("{notes}", notes).replace("{chats}", chats);
  };
  var steps = cfg.steps.map(function (name, i) {
    return { name: "读取" + name, count: [answered, chats, wrong + fuzzy, notes][i] };
  });
  var items = cfg.items.map(function (it) {
    return { title: it.title, problem: fill(it.problem), sources: it.sources, advice: it.advice };
  });
  return { code: 0, data: { steps: steps, items: items, closing: cfg.closing, demo: true } };
}

Object.assign(window.API, {
  fetchBooks,
  fetchWords,
  fetchWordsByStatus,
  updateWordStatus,
  fetchGraph,
  fetchInterestNotes,
  createInterestNote,
  updateInterestNote,
  deleteInterestNote,
  describeImage,
  reaskImage,
  loadDiscussion,
  appendDiscussion,
  replyDiscussion,
  discussionOpener,
  recognizeSpeech,
  fetchWeaknessAnalysis,
});
