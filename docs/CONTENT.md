# 怎么改主页上的文字

主页上每一段字都来自 `content/` 目录里的 Markdown 文件。
改完保存，跑一次 `bash tools/refresh.sh`，再 `bash deploy/deploy.sh` 就上线了。

## 一个板块长什么样

每个板块是一个 `.md` 文件，开头有一段「front-matter」，用 `---` 括起来，
告诉构建脚本这个板块叫什么、排在第几；`---` 之后就是正文（普通 Markdown）。

```markdown
---
id: about
title: 关于
subtitle: 一些基本情况。
order: 40
nav: true
nav_title: 关于
---

## 在做什么

用 AI 写工具，从命令行小脚本到安卓 App。

- 列表也可以
- [链接也可以](https://example.com)
```

| 字段 | 作用 |
| --- | --- |
| `id` | 锚点，页面里跳转到这个板块用它（`#about`） |
| `title` | 板块标题（大字） |
| `subtitle` | 标题下面那行小字，可省 |
| `order` | 板块排列顺序，数字小的在上 |
| `nav` | `true` 时顶部导航栏出现这一项 |
| `nav_title` | 导航栏上显示的字，可以比 `title` 短 |

文件名不重要，`content/` 下任意一个 `.md`（除了 `meta.md` 和 `hero.md`）就是一个板块。

## 首页顶部

`content/hero.md`：

```markdown
---
eyebrow: 独立开发者
name: Tony Wu
tagline: 把想到的小东西，真的做出来。
links:
  - label: 看看项目
    url: "#projects"
    style: solid
  - label: GitHub
    url: "https://github.com/tonyWu0322"
    style: ghost
---

这里写自我介绍，支持 **加粗**、`代码` 和列表。

- 想强调什么就列出来
```

`style` 取 `solid`（实心按钮）或 `ghost`（描边按钮）。

## 项目板块

`content/projects.md` 里写一段介绍，然后放一行占位符：

```markdown
{{project_cards}}
```

卡片**完全由手写文件决定**：`content/projects/` 下每个 `.md` 就是一张卡片，
写一个项目就新建一个同名 `.md`：

```markdown
---
name: PurpleNote
desc: 一句话简介。
tags: [Kotlin, Android]
accent: "#8b5cf6"
glyph: "あ"
order: 10
status: 开源
links:
  github: https://github.com/tonyWu0322/PurpleNote
---

## 为什么做

随便写。这里支持完整的 Markdown。
```

有内容页的项目会多一个「详情 →」按钮，指向 `/projects/PurpleNote/`。

`status` 可以写「开源」「自建」等；`order` 决定卡片顺序。
链接文字默认是「GitHub ↗」，想改就加 `link_labels`：

```markdown
link_labels:
  github: 插件仓库 ↗
```

服务器上跑着、但没开源的服务，同样可以写一个 `.md`（`status: 自建`），
或者写在「自建服务」板块里。

## 省钱小票

`content/savings.md` 里放：

```markdown
{{savings_widget}}
```

数字来自本机 pi 插件的用量统计，不用手写；正文里可以解释它是怎么算的。

## 自建服务

服务列表写在板块的 front-matter 里，正文里放一行占位符：

```markdown
---
id: services
title: 自建服务
services:
  - name: 主页
    url: https://gensh.red
    desc: 就是你正在看的这个
    glyph: T
    accent: "#7c9cff"
---

{{service_cards}}
```

每个服务会变成一张小卡片，和项目卡片同一套样式。`accent` 省略时用主题默认色。

## 能用的 Markdown 语法

标题（`#`～`######`）、段落、列表（`-` / `1.`）、表格、代码块（``` 包裹）、
引用（`>`）、分隔线（`---`）、**加粗**、*斜体*、`行内代码`、链接。

表格长这样：

```markdown
| 服务 | 地址 | 干什么 |
| --- | --- | --- |
| 主页 | [gensh.red](https://gensh.red) | 就是你正在看的这个 |
```

## 小提醒

- front-matter 里的字符串含冒号、括号或 `#` 时，用引号包起来更保险。
- 文件名用小写英文短横线，例如 `reading-notes.md`。
- 写完先本地看一眼：`cd public && python3 -m http.server 8899`。
- 样式表带版本号（`style.css?v=xxxx`），改了 CSS 重新构建就会自动破缓存，不用手动清浏览器缓存。
