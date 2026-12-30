---
name: LibShelf
desc: 私人 PDF 图书馆：把散落多盘的图书类 PDF 自动分类入库，做成可检索、可阅读、可打标的图书馆。源文件只读，操作全在备份副本上进行。
tags: [Python, FastAPI, SQLite, pdf.js]
accent: "#f59e0b"
glyph: "▤"
order: 30
links:
  github: https://github.com/tonyWu0322/LibShelf
---

## 为什么做

书 PDF 散在三四块硬盘里，文件名还乱七八糟。想找一本书，得靠翻文件夹。

LibShelf 把它们收进一个库：自动识别书目信息、分类、打标签，然后就能像逛图书馆一样逛。

## 值得一提的

- 源文件只读。所有整理动作都发生在备份副本上。
- 元数据入库用 SQLite，全文检索走 FTS5。
- 阅读端用 pdf.js，浏览器里直接翻页、标注。
