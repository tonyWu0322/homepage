// 项目清单：改这里就能增删主页上的卡片
// link 指向 GitHub 仓库；demo / download 可选

const PROFILE = {
  name: "Tony Wu",
  handle: "tonyWu0322",
  role: "独立开发者 · AI 工具爱好者",
  tagline: "把想到的小东西真的做出来。",
  bio: "喜欢用 AI 写工具：从命令行小脚本到安卓 App，从 PDF 图书馆到论文信息流。这里放着我开源的项目，以及一些还没开源的实验。",
  links: {
    github: "https://github.com/tonyWu0322",
    site: "https://gensh.red"
  },
  stats: [
    { label: "开源项目", value: "5" },
    { label: "自建服务器", value: "1C2G" },
    { label: "每月 LLM 预算", value: "€0" }
  ]
};

const PROJECTS = [
  {
    slug: "PurpleNote",
    name: "PurpleNote",
    desc: "面向日语学习者的开源安卓阅读器：EPUB 阅读、汉字振假名注音、N5–N1 语法与词汇高亮、AI 上下文精读。",
    tags: ["Kotlin", "Android", "Compose", "EPUB"],
    status: "开源",
    accent: "#8b5cf6",
    glyph: "あ",
    links: { github: "https://github.com/tonyWu0322/PurpleNote" }
  },
  {
    slug: "LanShare",
    name: "LanShare",
    desc: "局域网文件与文本传输：安卓端启动内置 HTTP 服务，其他设备扫码输入密码即可上传下载、互传便签。无账号、无云端。",
    tags: ["Kotlin", "Android", "HTTP", "Web"],
    status: "开源",
    accent: "#06b6d4",
    glyph: "⇄",
    links: { github: "https://github.com/tonyWu0322/LanShare" }
  },
  {
    slug: "LibShelf",
    name: "LibShelf",
    desc: "私人 PDF 图书馆：把散落多盘的图书类 PDF 自动分类入库，做成可检索、可阅读、可打标的图书馆。源文件只读，操作全在备份副本上进行。",
    tags: ["Python", "FastAPI", "SQLite", "pdf.js"],
    status: "开源",
    accent: "#f59e0b",
    glyph: "▤",
    links: { github: "https://github.com/tonyWu0322/LibShelf" }
  },
  {
    slug: "KDiary",
    name: "KDiary",
    desc: "量价日记：把随时间变化的量记成 K 线，像看股票一样复盘自己的数据。分时 / 五日 / 日K / 周K / 月K 五档视图，自绘行情图表。",
    tags: ["Kotlin", "Android", "SQLite", "自绘图表"],
    status: "开源",
    accent: "#22c55e",
    glyph: "K",
    links: { github: "https://github.com/tonyWu0322/KDiary" }
  },
  {
    slug: "quote_fixer",
    name: "quote_fixer",
    desc: "修复 AI 输出文本里错误的引号，转成规范的中英文弯引号。Obsidian 插件与 Python CLI 共用同一套算法和用例集。",
    tags: ["Python", "TypeScript", "Obsidian", "CLI"],
    status: "开源",
    accent: "#ef4444",
    glyph: "❝",
    links: { github: "https://github.com/tonyWu0322/quote_fixer" }
  },
  {
    slug: "acl-flow",
    name: "acl-flow",
    desc: "计算语言学论文信息流：把 ACL Anthology 的论文改写成中文导读 —— 顶部速览卡片、原文与解读交替的对话体、底部读者评论区。",
    tags: ["Python", "LLM 流水线", "PWA", "TWA"],
    status: "已上线",
    accent: "#3b82f6",
    glyph: "ACL",
    links: { site: "https://acl-flow.gensh.red" }
  },
  {
    slug: "parabasis",
    name: "Parabasis / Genshred",
    desc: "最早的两个项目：绘本工坊与原神文本解析。正在做性能优化与架构重构，准备复活。",
    tags: ["Flask", "React", "PostgreSQL", "Nginx"],
    status: "复活中",
    accent: "#64748b",
    glyph: "P",
    links: {}
  }
];

const LAB = [
  { name: "CycleSync", desc: "骑行与训练记录的可视化面板" },
  { name: "seat-cards", desc: "活动席卡与座位图生成工具" },
  { name: "qr-cleanup", desc: "批量去重 / 清理二维码图片" },
  { name: "PileOverflow", desc: "把散乱笔记沉淀成结构化知识栈" },
  { name: "NoteQuest", desc: "带关卡的学习笔记应用" },
  { name: "websense", desc: "浏览器端网页规则与自动化的扩展" },
  { name: "FudanFinder", desc: "课程与信息的自动检索工具" },
  { name: "ATTD", desc: "数据表驱动的任务追踪工具" }
];

// 经典脚本里的 const 不会挂到 window，这里显式导出给 main.js
window.PROFILE = PROFILE;
window.PROJECTS = PROJECTS;
window.LAB = LAB;
