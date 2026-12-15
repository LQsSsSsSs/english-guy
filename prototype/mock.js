/* mock.js —— 原型唯一数据源。将来由后端 API 替换，字段与《项目框架文档》§8 的契约对齐。 */
const DB = {
  user: {
    name: "周远",
    exam: "cet6",
    dailyNew: 10,
    streak: 12,
    level: "B1",
    interests: ["科技", "商业", "环境"],
  },

  deck: {
    date: "2026-12-15",
    newWords: [
      { id: 101, head: "sustainable", phonetic: "/səˈsteɪnəbl/", pos: "adj.", meaning: "可持续的；不破坏环境的", example: "Cities need sustainable transport systems." },
      { id: 102, head: "momentum", phonetic: "/məˈmentəm/", pos: "n.", meaning: "势头；动力；冲力", example: "The campaign is gaining momentum across Europe." },
      { id: 103, head: "threshold", phonetic: "/ˈθreʃhəʊld/", pos: "n.", meaning: "门槛；临界值；起点", example: "The factory passed its safety threshold." },
      { id: 104, head: "aggregate", phonetic: "/ˈæɡrɪɡət/", pos: "n./adj.", meaning: "总数；合计的", example: "Aggregate demand fell for the third month." },
      { id: 105, head: "resilient", phonetic: "/rɪˈzɪliənt/", pos: "adj.", meaning: "有韧性的；能快速恢复的", example: "Coral reefs are less resilient than we thought." },
      { id: 106, head: "incentive", phonetic: "/ɪnˈsentɪv/", pos: "n.", meaning: "激励；动机", example: "Tax cuts gave companies an incentive to invest." },
      { id: 107, head: "disrupt", phonetic: "/dɪsˈrʌpt/", pos: "v.", meaning: "扰乱；使中断", example: "Storms disrupted flights across the region." },
      { id: 108, head: "attribute", phonetic: "/əˈtrɪbjuːt/", pos: "v.", meaning: "把…归因于", example: "She attributes her success to daily reading." },
      { id: 109, head: "commodity", phonetic: "/kəˈmɒdəti/", pos: "n.", meaning: "商品；大宗商品", example: "Oil remains the world's most traded commodity." },
      { id: 110, head: "vulnerable", phonetic: "/ˈvʌlnərəbl/", pos: "adj.", meaning: "脆弱的；易受伤害的", example: "Coastal towns are vulnerable to rising seas." },
    ],
    reviewWords: [
      { id: 21, head: "emission", phonetic: "/ɪˈmɪʃn/", pos: "n.", meaning: "排放；排放物", example: "Carbon emissions fell by 4% this year." },
      { id: 22, head: "revenue", phonetic: "/ˈrevənjuː/", pos: "n.", meaning: "收入；税收", example: "Quarterly revenue beat expectations." },
      { id: 23, head: "infrastructure", phonetic: "/ˈɪnfrəstrʌktʃə/", pos: "n.", meaning: "基础设施", example: "The city is upgrading its rail infrastructure." },
      { id: 24, head: "comprehensive", phonetic: "/ˌkɒmprɪˈhensɪv/", pos: "adj.", meaning: "全面的；综合的", example: "We need a comprehensive review of the plan." },
      { id: 25, head: "ambiguous", phonetic: "/æmˈbɪɡjuəs/", pos: "adj.", meaning: "模棱两可的；含糊的", example: "His answer was deliberately ambiguous." },
      { id: 26, head: "catalyst", phonetic: "/ˈkætəlɪst/", pos: "n.", meaning: "催化剂；促使变化的人或物", example: "The report acted as a catalyst for reform." },
    ],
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
};

window.DB = DB;
