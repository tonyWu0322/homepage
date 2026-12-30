---
name: Parabasis
desc: 浏览器插件 Genshred 的后端服务：分句、与 AI API 交互、结果回传，跑在自己的服务器上。
tags: [Python, Flask, Docker, Nginx]
accent: "#3b82f6"
glyph: "G"
order: 60
status: 自建
links:
  github: https://github.com/tonyWu0322/Genshred
link_labels:
  github: 插件仓库 ↗
---

## 这是什么

Genshred 是我写的浏览器插件，做的是「把选中的句子拆开、翻译、追问」。
插件本身开源在 GitHub，但它调用的后端没有开源——那台服务跑在我自己的服务器上。

## 跑在哪

- 后端：Flask + SQLite，Docker 部署在 `gensh.red` 那台机器上。
- 反代：同一个 nginx 里按域名分流，证书一起签。
- 数据：只存必要的会话记录，不做用户追踪。

代码没公开，所以这个卡片没有源码链接，只有插件的仓库。
