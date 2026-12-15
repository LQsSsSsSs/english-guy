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
