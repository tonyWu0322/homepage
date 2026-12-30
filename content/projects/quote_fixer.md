---
name: quote_fixer
desc: 修复 AI 输出文本里错误的引号，转成规范的中英文弯引号。Obsidian 插件与 Python CLI 共用同一套算法和用例集。
tags: [Python, TypeScript, Obsidian, CLI]
accent: "#ef4444"
glyph: "❝"
order: 50
links:
  github: https://github.com/tonyWu0322/quote_fixer
---

## 为什么做

模型输出的中文引号经常是半角 `"`，直接贴进文档很难看。
quote_fixer 把它们按上下文改成 `“ ”` 或 `「 」`，同时保证代码块里的引号不动。

## 值得一提的

- 一套算法两个前端：Obsidian 插件和 Python CLI。
- 判定规则有配套用例集，改规则不会漏。
- 只处理引号，不碰别的标点。
