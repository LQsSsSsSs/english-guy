/* mock.js —— 原型唯一数据源。将来由后端 API 替换，字段与《项目框架文档》§8 的契约对齐。
   注意：书、词、图谱、AI 回复、分析结论全部是演示数据。 */
var DB = {
  user: {
    name: "周远",
    exam: "cet6",
    dailyNew: 10,
    streak: 12,
    level: "B1",
    interests: ["科技", "商业", "环境"],
  },

  /* ===== 考试与单词书 ===== */
  exams: [
    { id: "cet4", name: "四级", short: "CET-4" },
    { id: "cet6", name: "六级", short: "CET-6" },
    { id: "kaoyan", name: "考研", short: "考研" },
    { id: "ielts", name: "雅思", short: "IELTS" },
    { id: "toefl", name: "托福", short: "TOEFL" },   // 托福暂未配置词书，书架上显示「暂无词书」
  ],
  books: [
    { id: "cet4-hf", exam: "cet4", title: "四级高频词汇", total: 2345, learned: 1180 },
    { id: "cet6-core", exam: "cet6", title: "六级核心词汇", total: 1876, learned: 402 },
    { id: "kaoyan-hong", exam: "kaoyan", title: "考研英语词汇红宝书", total: 5508, learned: 638 },
    { id: "kaoyan-lian", exam: "kaoyan", title: "考研词汇恋练有词", total: 5500, learned: 214 },
    { id: "ielts-zhen", exam: "ielts", title: "雅思词汇真经", total: 3600, learned: 96 },
  ],

  /* ===== 单词总表（books 表示该词出现在哪些词书里） ===== */
  words: [
    // —— 今日新词 ——
    { id: 101, head: "sustainable", phonetic: "/səˈsteɪnəbl/", pos: "adj.", meaning: "可持续的；不破坏环境的", example: "Cities need sustainable transport systems.", books: ["cet6-core", "ielts-zhen"] },
    { id: 102, head: "momentum", phonetic: "/məˈmentəm/", pos: "n.", meaning: "势头；动力；冲力", example: "The campaign is gaining momentum across Europe.", books: ["cet6-core"] },
    { id: 103, head: "threshold", phonetic: "/ˈθreʃhəʊld/", pos: "n.", meaning: "门槛；临界值；起点", example: "The factory passed its safety threshold.", books: ["cet6-core"] },
    { id: 104, head: "aggregate", phonetic: "/ˈæɡrɪɡət/", pos: "n./adj.", meaning: "总数；合计的", example: "Aggregate demand fell for the third month.", books: ["cet6-core", "kaoyan-hong"] },
    { id: 105, head: "resilient", phonetic: "/rɪˈzɪliənt/", pos: "adj.", meaning: "有韧性的；能快速恢复的", example: "Coral reefs are less resilient than we thought.", books: ["cet6-core"] },
    { id: 106, head: "incentive", phonetic: "/ɪnˈsentɪv/", pos: "n.", meaning: "激励；动机", example: "Tax cuts gave companies an incentive to invest.", books: ["cet6-core", "ielts-zhen"] },
    { id: 107, head: "disrupt", phonetic: "/dɪsˈrʌpt/", pos: "v.", meaning: "扰乱；使中断", example: "Storms disrupted flights across the region.", books: ["cet6-core"] },
    { id: 108, head: "attribute", phonetic: "/əˈtrɪbjuːt/", pos: "v.", meaning: "把…归因于", example: "She attributes her success to daily reading.", books: ["cet6-core"] },
    { id: 109, head: "commodity", phonetic: "/kəˈmɒdəti/", pos: "n.", meaning: "商品；大宗商品", example: "Oil remains the world's most traded commodity.", books: ["cet6-core", "kaoyan-hong"] },
    { id: 110, head: "vulnerable", phonetic: "/ˈvʌlnərəbl/", pos: "adj.", meaning: "脆弱的；易受伤害的", example: "Coastal towns are vulnerable to rising seas.", books: ["cet6-core", "ielts-zhen"] },
    // —— 今日复习词 ——
    { id: 21, head: "emission", phonetic: "/ɪˈmɪʃn/", pos: "n.", meaning: "排放；排放物", example: "Carbon emissions fell by 4% this year.", books: ["cet6-core", "kaoyan-hong"] },
    { id: 22, head: "revenue", phonetic: "/ˈrevənjuː/", pos: "n.", meaning: "收入；税收", example: "Quarterly revenue beat expectations.", books: ["cet6-core", "kaoyan-hong"] },
    { id: 23, head: "infrastructure", phonetic: "/ˈɪnfrəstrʌktʃə(r)/", pos: "n.", meaning: "基础设施", example: "The city is upgrading its rail infrastructure.", books: ["cet6-core", "ielts-zhen"] },
    { id: 24, head: "comprehensive", phonetic: "/ˌkɒmprɪˈhensɪv/", pos: "adj.", meaning: "全面的；综合的", example: "We need a comprehensive review of the plan.", books: ["cet6-core"] },
    { id: 25, head: "ambiguous", phonetic: "/æmˈbɪɡjuəs/", pos: "adj.", meaning: "模棱两可的；含糊的", example: "His answer was deliberately ambiguous.", books: ["cet6-core", "kaoyan-hong", "kaoyan-lian"] },
    { id: 26, head: "catalyst", phonetic: "/ˈkætəlɪst/", pos: "n.", meaning: "催化剂；促使变化的人或物", example: "The report acted as a catalyst for reform.", books: ["cet6-core", "kaoyan-hong"] },
    // —— 词书里的其他词（含知识图谱用到的关系词） ——
    { id: 201, head: "durable", phonetic: "/ˈdjʊərəbl/", pos: "adj.", meaning: "耐用的；持久的", example: "The furniture is made of durable oak.", books: ["cet4-hf", "cet6-core"] },
    { id: 202, head: "unsustainable", phonetic: "/ˌʌnsəˈsteɪnəbl/", pos: "adj.", meaning: "不可持续的", example: "Borrowing every month is an unsustainable way to live.", books: ["kaoyan-hong", "kaoyan-lian"] },
    { id: 203, head: "sustain", phonetic: "/səˈsteɪn/", pos: "v.", meaning: "维持；支撑；遭受", example: "The soil cannot sustain crops year after year.", books: ["cet6-core"] },
    { id: 204, head: "fragile", phonetic: "/ˈfrædʒaɪl/", pos: "adj.", meaning: "脆弱的；易碎的", example: "The peace in the region remains fragile.", books: ["cet4-hf", "kaoyan-lian"] },
    { id: 205, head: "resilience", phonetic: "/rɪˈzɪliəns/", pos: "n.", meaning: "韧性；恢复力", example: "She showed great resilience after the accident.", books: ["cet6-core", "ielts-zhen"] },
    { id: 206, head: "emit", phonetic: "/ɪˈmɪt/", pos: "v.", meaning: "排放；发出", example: "Older engines emit more carbon dioxide.", books: ["cet4-hf"] },
    { id: 207, head: "carbon", phonetic: "/ˈkɑːbən/", pos: "n.", meaning: "碳", example: "Carbon pricing changes how firms invest.", books: ["cet6-core", "ielts-zhen"] },
    { id: 208, head: "income", phonetic: "/ˈɪnkʌm/", pos: "n.", meaning: "收入；收益", example: "Household income has grown slowly.", books: ["cet4-hf"] },
    { id: 209, head: "expenditure", phonetic: "/ɪkˈspendɪtʃə(r)/", pos: "n.", meaning: "支出；花费", example: "Government expenditure on schools rose.", books: ["cet4-hf", "kaoyan-hong"] },
    { id: 210, head: "impetus", phonetic: "/ˈɪmpɪtəs/", pos: "n.", meaning: "推动力；势头", example: "The new funding gave the project fresh impetus.", books: ["cet6-core", "kaoyan-lian"] },
    { id: 211, head: "limit", phonetic: "/ˈlɪmɪt/", pos: "n.", meaning: "界限；限额", example: "The city set a strict limit on emissions.", books: ["cet4-hf"] },
    { id: 212, head: "vague", phonetic: "/veɪɡ/", pos: "adj.", meaning: "模糊的；含糊的", example: "He gave a vague answer about the cost.", books: ["cet4-hf", "cet6-core"] },
    { id: 213, head: "explicit", phonetic: "/ɪkˈsplɪsɪt/", pos: "adj.", meaning: "明确的；清楚的", example: "The rules are explicit about late submissions.", books: ["kaoyan-hong", "kaoyan-lian"] },
    { id: 214, head: "interrupt", phonetic: "/ˌɪntəˈrʌpt/", pos: "v.", meaning: "打断；中断", example: "Bad weather interrupted the supply chain.", books: ["cet4-hf", "cet6-core"] },
    { id: 215, head: "stimulus", phonetic: "/ˈstɪmjələs/", pos: "n.", meaning: "刺激；激励", example: "The tax cut acted as a stimulus to spending.", books: ["cet6-core", "kaoyan-hong"] },
    { id: 216, head: "disincentive", phonetic: "/ˌdɪsɪnˈsentɪv/", pos: "n.", meaning: "抑制因素；反面激励", example: "High fees are a disincentive to small firms.", books: ["kaoyan-hong"] },
    { id: 218, head: "total", phonetic: "/ˈtəʊtl/", pos: "n./adj.", meaning: "总数；总的", example: "Imports reached a total of two million tons.", books: ["cet4-hf"] },
  ],

  /* ===== 单词归类初始值（演示数据；使用者的改动存在浏览器本地，见 api.js） =====
     取值：learning 学习中 / wrong 错题本 / fuzzy 半熟词本 / speak 口语库 / write 写作库 / read 阅读库 */
  statusInit: {
    21: "wrong", 22: "wrong", 25: "wrong", 105: "wrong",
    23: "fuzzy", 26: "fuzzy", 104: "fuzzy",
    101: "speak", 208: "speak",
    102: "write", 106: "write",
    103: "read", 212: "read",
  },
  /* 原型用手写同义组演示。ECDICT 没有同义词字段，正式开发前要另定数据源。 */
  synonymSets: [
    ["incentive", "stimulus"],
    ["momentum", "impetus"],
    ["vague", "ambiguous"],
    ["revenue", "income"],
  ],
  /* 推荐阅读原型：写死的播客段落，不是检索结果。 */
  passages: [
    {
      show: "BBC 6 Minute English",
      title: "Cities that last",
      words: ["sustainable", "emission"],
      text: "A sustainable city does not only plant more trees. It also cuts the emission from buses and heating, so the air stays breathable on a winter morning.",
    },
    {
      show: "NPR Short Wave",
      title: "Why reefs bounce back",
      words: ["resilient", "fragile"],
      text: "Scientists call a reef resilient when it can recover after a hot summer. A fragile reef, by contrast, loses its color and does not return the next year.",
    },
    {
      show: "英语口语每日播客",
      title: "What pushes a team",
      words: ["incentive", "momentum", "stimulus"],
      text: "The bonus was a clear incentive, but the real stimulus was a small early win. That win gave the project momentum, and people stopped waiting for permission.",
    },
    {
      show: "All Ears English",
      title: "When a sentence is unclear",
      words: ["ambiguous", "vague"],
      text: "If a manager's instruction is ambiguous, the team guesses. A vague promise is even harder: nobody can tell what 'soon' is supposed to mean.",
    },
  ],
  statusLabels: {
    learning: "学习中", wrong: "错题本", fuzzy: "半熟词本",
    speak: "口语库", write: "写作库", read: "阅读库",
  },

  /* ===== 复习记录（事实类数据，只追加） ===== */
  reviewLog: {
    105: [{ date: "12-13", rating: 1 }, { date: "12-14", rating: 2 }, { date: "12-15", rating: 1 }],
    25: [{ date: "12-12", rating: 1 }, { date: "12-14", rating: 2 }],
    101: [{ date: "12-10", rating: 4 }, { date: "12-14", rating: 4 }],
    103: [{ date: "12-11", rating: 3 }],
  },
  ratingLabels: { 1: "忘了", 2: "想不起", 3: "模糊", 4: "认识" },

  deck: {
    date: "2026-12-15",
    newIds: [101, 102, 103, 104, 105, 106, 107, 108, 109, 110],
    reviewIds: [21, 22, 23, 24, 25, 26],
  },

  articles: [
    {
      id: 1,
      title: "Why EV Batteries Are Getting Cheaper, Faster",
      source: "Tech Weekly",
      category: "科技",
      wordcount: 286,
      difficulty: "B1",
      published: "2026-12-13",
      hits: ["sustainable", "commodity", "incentive", "momentum"],
      reasons: ["命中今日新词 4 个", "难度 B1 与你的水平匹配", "属于你关注的「科技」话题"],
      paragraphs: [
        "The cost of an electric vehicle battery has fallen for a fourth straight year, and the momentum behind cheap batteries now looks sustainable. Analysts attribute the drop to factory scale and better raw-material supply.",
        "Lithium, once treated as a scarce commodity, is now more abundant than forecasts predicted. Governments also offer an incentive for local production, which disrupted older supply chains and attracted new manufacturers.",
        "That combination pushed prices below a key threshold, making electric cars affordable far beyond wealthy coastal cities. Still, the market remains vulnerable to sudden policy changes, and experts warn that aggregate demand may outpace supply after 2030.",
      ],
    },
    {
      id: 2,
      title: "Small Cities, Big Ambitions: The New Green Infrastructure",
      source: "Eco Monitor",
      category: "环境",
      wordcount: 312,
      difficulty: "B1",
      published: "2026-12-12",
      hits: ["sustainable", "resilient", "vulnerable", "infrastructure"],
      reasons: ["命中今日新词 3 个 + 复习词 1 个", "命中你的薄弱词 resilient", "属于你关注的「环境」话题"],
      paragraphs: [
        "Mid-sized cities are quietly building the most resilient green infrastructure in the country, from flood parks to bike highways that commuters genuinely use.",
        "Funding remains the biggest threshold: national budgets favor megaprojects, leaving smaller towns vulnerable when grants expire. A few cities have created a revolving fund as an incentive for private developers, and early results are encouraging.",
        "Planners attribute success to one aggregate principle: infrastructure must fit daily life, not spectacular blueprints. Disruptive weather events, once rare, now arrive every few years, so resilient design is no longer optional.",
      ],
    },
    {
      id: 3,
      title: "The Revenue Puzzle Behind Free News Apps",
      source: "Business Daily",
      category: "商业",
      wordcount: 268,
      difficulty: "B2",
      published: "2026-12-11",
      hits: ["revenue", "aggregate", "attribute"],
      reasons: ["命中复习词 2 个", "练习你的薄弱商业话题", "长度短，适合今天的时间"],
      paragraphs: [
        "News apps give away their product and then wonder why revenue is hard to find. The aggregate income of the industry keeps shrinking while a few platforms capture most of it.",
        "Executives attribute the gap to advertising, but the deeper issue is incentive design: readers pay for convenience, not for journalism. Any sustainable model has to disrupt the habit of endless free scrolling.",
        "The threshold for a workable subscription has proven surprisingly low — about the price of one coffee per month — yet conversion rates remain ambiguous territory for most publishers.",
      ],
    },
    {
      id: 4,
      title: "Reading Faster Is Overrated. Reading Deeper Is Not.",
      source: "Language Notes",
      category: "学习方法",
      wordcount: 224,
      difficulty: "A2",
      published: "2026-12-10",
      hits: ["comprehensive", "ambiguous"],
      reasons: ["轻量放松内容", "巩固 2 个复习词"],
      paragraphs: [
        "Language learners often chase reading speed when what they actually need is repeated, comprehensive contact with slightly hard texts. Speed without recall is just skimming.",
        "A comprehensive review of vocabulary studies found that ambiguous words stick best when met in three different contexts across a week. So reread, annotate, and let difficult words recur naturally.",
      ],
    },
  ],

  // 阅读器四类练习（对应 exercise.type: cloze / tf / meaning / speaking）
  exercises: [
    {
      articleId: 1, type: "cloze", title: "选词填空",
      stem: "Analysts ______ the drop in battery prices to factory scale.",
      options: ["attribute", "disrupt", "vulnerable", "incentive"], answer: 0,
      explain: "attribute A to B：把 A 归因于 B。主语是分析人士，句意为「分析人士把降价归因于规模化生产」。",
    },
    {
      articleId: 1, type: "tf", title: "判断正误",
      stem: "The article suggests battery prices are now below an important threshold.",
      options: ["正确", "错误"], answer: 0,
      explain: "第三段明确说 pushed prices below a key threshold。",
    },
    {
      articleId: 1, type: "meaning", title: "词义理解",
      stem: "文中 \"Lithium … is now more abundant than forecasts predicted\" 里 abundant 最接近：",
      options: ["稀缺的", "充足的", "昂贵的", "不稳定的"], answer: 1,
      explain: "abundant = 大量的、充足的，与 scarce（稀缺）相反。",
    },
    {
      articleId: 1, type: "speaking", title: "口语跟读",
      sentence: "Analysts attribute the drop to factory scale and better raw-material supply.",
      tips: "注意 attribute 的重音在第二个音节；读完整句后松开麦克风按钮。",
    },
  ],

  stats: {
    accuracy: 0.82,
    daily: [
      { date: "12-09", reviews: 14, new: 8, correct: 11 },
      { date: "12-10", reviews: 16, new: 10, correct: 13 },
      { date: "12-11", reviews: 12, new: 10, correct: 9 },
      { date: "12-12", reviews: 18, new: 10, correct: 15 },
      { date: "12-13", reviews: 15, new: 10, correct: 13 },
      { date: "12-14", reviews: 20, new: 10, correct: 16 },
      { date: "12-15", reviews: 6, new: 0, correct: 5 },
    ],
    weakWords: [
      { head: "resilient", accuracy: 0.4, lapses: 3 },
      { head: "ambiguous", accuracy: 0.5, lapses: 2 },
      { head: "revenue", accuracy: 0.55, lapses: 2 },
      { head: "catalyst", accuracy: 0.6, lapses: 1 },
    ],
  },

  /* ===== 知识图谱（演示数据：节点位置为手工布局，坐标对应 viewBox 0 0 1050 830） ===== */
  graph: {
    types: [
      { id: "synonym", label: "同义词" },
      { id: "antonym", label: "反义词" },
      { id: "root", label: "同根词" },
      { id: "collocation", label: "常见搭配" },
      { id: "topic", label: "所属话题" },
    ],
    // kind: word 单词节点；topic 话题节点
    nodes: [
      { id: "环境", kind: "topic", x: 90, y: 420 },
      { id: "科技", kind: "topic", x: 940, y: 300 },
      { id: "商业", kind: "topic", x: 940, y: 780 },
      { id: "durable", kind: "word", x: 90, y: 60 },
      { id: "sustain", kind: "word", x: 90, y: 180 },
      { id: "emission", kind: "word", x: 90, y: 540 },
      { id: "emit", kind: "word", x: 90, y: 660 },
      { id: "unsustainable", kind: "word", x: 260, y: 60 },
      { id: "sustainable", kind: "word", x: 260, y: 180 },
      { id: "vulnerable", kind: "word", x: 260, y: 300 },
      { id: "carbon", kind: "word", x: 260, y: 420 },
      { id: "expenditure", kind: "word", x: 260, y: 540 },
      { id: "vague", kind: "word", x: 260, y: 780 },
      { id: "resilient", kind: "word", x: 430, y: 60 },
      { id: "fragile", kind: "word", x: 430, y: 180 },
      { id: "total", kind: "word", x: 430, y: 300 },
      { id: "aggregate", kind: "word", x: 430, y: 420 },
      { id: "ambiguous", kind: "word", x: 430, y: 660 },
      { id: "explicit", kind: "word", x: 430, y: 780 },
      { id: "resilience", kind: "word", x: 600, y: 60 },
      { id: "interrupt", kind: "word", x: 600, y: 180 },
      { id: "impetus", kind: "word", x: 600, y: 420 },
      { id: "momentum", kind: "word", x: 600, y: 540 },
      { id: "revenue", kind: "word", x: 600, y: 660 },
      { id: "income", kind: "word", x: 600, y: 780 },
      { id: "disrupt", kind: "word", x: 770, y: 60 },
      { id: "limit", kind: "word", x: 770, y: 180 },
      { id: "infrastructure", kind: "word", x: 770, y: 300 },
      { id: "stimulus", kind: "word", x: 770, y: 540 },
      { id: "incentive", kind: "word", x: 770, y: 660 },
      { id: "commodity", kind: "word", x: 770, y: 780 },
      { id: "threshold", kind: "word", x: 940, y: 120 },
      { id: "catalyst", kind: "word", x: 940, y: 540 },
      { id: "disincentive", kind: "word", x: 940, y: 660 },
    ],
    edges: [
      { a: "sustainable", b: "durable", type: "synonym" },
      { a: "revenue", b: "income", type: "synonym" },
      { a: "momentum", b: "impetus", type: "synonym" },
      { a: "incentive", b: "stimulus", type: "synonym" },
      { a: "threshold", b: "limit", type: "synonym" },
      { a: "ambiguous", b: "vague", type: "synonym" },
      { a: "aggregate", b: "total", type: "synonym" },
      { a: "catalyst", b: "stimulus", type: "synonym" },
      { a: "vulnerable", b: "fragile", type: "synonym" },
      { a: "sustainable", b: "unsustainable", type: "antonym" },
      { a: "resilient", b: "fragile", type: "antonym" },
      { a: "vulnerable", b: "resilient", type: "antonym" },
      { a: "revenue", b: "expenditure", type: "antonym" },
      { a: "incentive", b: "disincentive", type: "antonym" },
      { a: "ambiguous", b: "explicit", type: "antonym" },
      { a: "sustainable", b: "sustain", type: "root" },
      { a: "resilient", b: "resilience", type: "root" },
      { a: "emission", b: "emit", type: "root" },
      { a: "disrupt", b: "interrupt", type: "synonym" },
      { a: "emission", b: "carbon", type: "collocation" },
      { a: "sustainable", b: "环境", type: "topic" },
      { a: "vulnerable", b: "环境", type: "topic" },
      { a: "emission", b: "环境", type: "topic" },
      { a: "threshold", b: "科技", type: "topic" },
      { a: "infrastructure", b: "科技", type: "topic" },
      { a: "disrupt", b: "科技", type: "topic" },
      { a: "revenue", b: "商业", type: "topic" },
      { a: "commodity", b: "商业", type: "topic" },
      { a: "incentive", b: "商业", type: "topic" },
    ],
  },

  /* ===== 兴趣话题的示例记录（首次打开个性页时写入浏览器本地存储） ===== */
  interestSeed: [
    { question: "我周末通常做什么？", answer: "喜欢骑车穿过城市，顺便找一家新开的咖啡店坐一下午。", createdAt: "2026-12-13T10:20:00" },
    { question: "我为什么想学英语？", answer: "想读懂英文原版的技术博客，也希望能和海外同事直接开会讨论。", createdAt: "2026-12-14T21:10:00" },
  ],

  /* ===== 以下全部是 AI 演示内容，不调用真实模型 ===== */
  ai: {
    note: "演示内容：原型未接入真实模型，以下回复均为预先写好。",
    // 与 AI 探讨文章：开场白按文章 id 取，回复按关键词匹配，匹配不到用 fallback
    discussion: {
      openers: {
        1: "读完了。你觉得电池降价更多靠工厂规模化，还是原材料供应？我倾向后者，想听听你的看法。",
        2: "这篇文章说小城市的绿色基建反而更实用。你生活的城市有这样的例子吗？",
        3: "「一杯咖啡的钱」就能订阅新闻，可为什么大多数人还是不愿付费？你是那大多数人吗？",
      },
      openerFallback: "读完这篇文章，哪一句话最让你有共鸣？我们可以从那里聊起。",
      rules: [
        { keys: ["why", "为什么", "原因", "降价", "cheaper", "fall"], reply: "文章把原因归到两点：factory scale 和 raw-material supply。注意作者用的是 attribute A to B 这个结构，表示「把 A 归因于 B」，这正是今天卡片里的第 8 个词。" },
        { keys: ["threshold", "门槛", "临界", "临界值"], reply: "threshold 是「临界值」。文中的 below a key threshold 指价格跌到一个关键线以下，之后需求会明显放大。它的近义词是 limit，但 threshold 更强调「跨过去就变性质」的那条线。" },
        { keys: ["sustainable", "可持续"], reply: "sustainable 在文中说的是「降价势头能否长期保持」。它来自动词 sustain（维持），反义词是 unsustainable。你可以试着用它造一句：Is this growth sustainable?" },
        { keys: ["vulnerable", "风险", "policy", "政策", "risk"], reply: "作者在结尾提醒市场 vulnerable to sudden policy changes，也就是「容易受政策突变冲击」。这是一个很好用的表达：be vulnerable to + 名词，描述某事物的软肋。" },
        { keys: ["summary", "总结", "大意", "summarize", "main idea"], reply: "一句话概括：电池成本连续四年下降，规模化和原材料供应是主因，价格已跌破关键门槛，但政策变化和 2030 年后的供需失衡仍是风险。" },
        { keys: ["incentive", "激励", "subsidy", "补贴"], reply: "incentive 是「激励」。文中指政府为本地生产提供的激励措施。它的反义词 disincentive 表示「抑制因素」，例如 High fees are a disincentive to small firms." },
      ],
      fallback: "这是个有意思的角度。能不能从文中找一句话来支持你的观点？试着用上今天学过的词，比如 attribute、threshold 或 vulnerable。",
      thinking: "正在结合本文思考……",
    },
    voiceSample: "Why does the author think cheap batteries are sustainable?",

    // 图片追问：按文件名关键词匹配预设，匹配不到用 generic
    image: {
      presets: [
        {
          match: ["coffee", "咖啡", "latte"],
          description: "一杯拉花拿铁放在木桌上，旁边有手冲壶和一本翻开的书，窗外是上午的街景。",
          topics: ["手冲咖啡", "咖啡店经营"],
        },
        {
          match: ["bike", "骑行", "自行车", "cycling"],
          description: "一辆公路自行车停在河边的步道上，背景是傍晚的城市天际线。",
          topics: ["城市骑行", "公路车装备"],
        },
      ],
      generic: {
        description: "一处傍晚的城市街景：路灯刚亮起，通勤的人群穿过路口，街角有一家亮着灯的小书店。",
        topics: ["城市生活", "独立书店"],
      },
      askTemplate: "你对「{a}」或「{b}」感兴趣吗？",
      askAgain: [
        "那换个角度：这张图里的「{a}」，有没有让你想多聊几句的地方？",
        "再看一眼：除了画面本身，它背后的生活方式或话题，有哪一点你愿意记录下来？",
      ],
    },

    // 薄弱点分析：{wrong}{fuzzy}{notes}{chats} 由 api.js 用真实的本地状态替换
    analysis: {
      steps: ["文章答题记录", "与 AI 的交流", "已学单词的掌握情况", "兴趣记录"],
      items: [
        {
          title: "熟词的精确含义还没吃透",
          problem: "阅读练习里，你在 attribute、threshold 这类「认识但不精确」的词上出错。错题本目前有 {wrong} 个词，半熟词本有 {fuzzy} 个。",
          sources: ["文章答题", "已学单词"],
          advice: "接下来三天，每天从错题本挑 3 个词，各写一句自己的例句，再到阅读页找它们在文章里的用法。",
        },
        {
          title: "口语表达偏短，缺少连接词",
          problem: "你与 AI 的交流共有 {chats} 条提问，多数是一句话直接回答，很少给出理由或例子。",
          sources: ["口语交流"],
          advice: "回答时试着用「观点 + because / for example」的结构说满三句。可以先就今天这篇文章和 AI 多聊两个回合。",
        },
        {
          title: "兴趣还停留在标签上",
          problem: "你记录了 {notes} 条兴趣，但推荐阅读只按「科技、商业、环境」这类大标签匹配，没有用到你写下的具体细节。",
          sources: ["兴趣记录", "文章答题"],
          advice: "在个性页的兴趣话题里多写几条具体场景（例如你骑行的路线、常去的咖啡店），推荐会从大标签转向这些细节。",
        },
      ],
      closing: "以上为演示结论。接入真实模型后，会基于全部答题与交流记录生成。",
    },
  },
};

/* 今日队列：由单词总表按 id 生成，避免同一批词写两遍 */
DB.deck.newWords = DB.deck.newIds.map(function (id) {
  return DB.words.find(function (w) { return w.id === id; });
});
DB.deck.reviewWords = DB.deck.reviewIds.map(function (id) {
  return DB.words.find(function (w) { return w.id === id; });
});

window.DB = DB;
