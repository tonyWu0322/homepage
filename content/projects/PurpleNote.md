---
name: PurpleNote
desc: 面向日语学习者的开源安卓阅读器：EPUB 阅读、汉字振假名注音、N5–N1 语法与词汇高亮、AI 上下文精读。
tags: [Kotlin, Android, Compose, EPUB]
accent: "#8b5cf6"
glyph: "あ"
order: 10
links:
  github: https://github.com/tonyWu0322/PurpleNote
---

## 为什么做

学日语最缺的是「随手就能查的那一课」：查一个词，想知道它在上下文里怎么用、语法点在哪、是不是 N2 考纲里的东西。

PurpleNote 把这些塞进 EPUB 阅读器里：点词出注音，划句出语法分析，长按出词汇卡片。

## 值得一提的

- 词典和语法库从 KANJIDIC2 / JMdict / OpenJLPT 拉下来自动生成，不手写。
- 阅读时调用大模型做「上下文精读」，按段落给解释，不是整章丢给模型。
- 全离线可用，AI 部分可关。
