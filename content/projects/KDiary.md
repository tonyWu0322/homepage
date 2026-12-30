---
name: KDiary
desc: 量价日记：把随时间变化的量记成 K 线，像看股票一样复盘自己的数据。分时 / 五日 / 日K / 周K / 月K 五档视图，自绘行情图表。
tags: [Kotlin, Android, SQLite, 自绘图表]
accent: "#22c55e"
glyph: "K"
order: 40
links:
  github: https://github.com/tonyWu0322/KDiary
---

## 为什么做

体重、支出、专注时长这些东西，只记数字很难看出趋势。
画成 K 线之后，一眼就知道「这段时间是不是在飘」。

## 值得一提的

- 五档周期：分时 / 五日 / 日 K / 周 K / 月 K。
- 图表全部自绘，不引第三方图表库。
- 数据留在本地 SQLite，同步靠自己的服务器。
