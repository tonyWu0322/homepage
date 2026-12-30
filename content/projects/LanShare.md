---
name: LanShare
desc: 局域网文件与文本传输：安卓端启动内置 HTTP 服务，其他设备扫码输入密码即可上传下载、互传便签。无账号、无云端。
tags: [Kotlin, Android, HTTP, Web]
accent: "#06b6d4"
glyph: "⇄"
order: 20
links:
  github: https://github.com/tonyWu0322/LanShare
---

## 为什么做

手机和电脑之间传文件，办法太多，每个都要装东西、登账号。

LanShare 的做法是：手机起一个内置 HTTP 服务，浏览器扫一下二维码，输入密码就能传。
不经过任何服务器，文件不过第三方。

## 值得一提的

- 安卓端内置服务，PC / 手机浏览器都能连。
- 支持整目录、单文件、以及便签互传。
- 密码是本机算出来的，局域网里其他人蹭不到。
