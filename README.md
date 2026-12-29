# homepage · 个人主页

自建个人主页的源码。零构建、零依赖：纯 HTML + CSS + 原生 JS，Nginx 直接托管。

线上地址：<https://gensh.red>

## 结构

```
homepage/
├── site/                    # 站点根目录（部署到服务器 /var/www/home）
│   ├── index.html
│   ├── robots.txt
│   └── assets/
│       ├── style.css        # 主题变量 + 布局
│       ├── main.js          # 渲染逻辑（主题切换、卡片渲染）
│       ├── data.js          # 个人资料 / 项目清单（改这里即可增删卡片）
│       └── favicon.svg
└── deploy/
    └── deploy.sh            # 打包上传到服务器
```

## 本地预览

```bash
cd site && python3 -m http.server 8899
# 浏览器打开 http://127.0.0.1:8899/
```

## 部署

```bash
bash deploy/deploy.sh
```

服务器侧：`/var/www/home` 通过 compose 里的 bind mount 挂进 nginx 容器，
容器内路径 `/usr/share/nginx/html`。

## 添加 / 修改项目

编辑 `site/assets/data.js`：

```js
{
  slug: "KDiary",
  name: "KDiary",
  desc: "一句话简介",
  tags: ["Kotlin", "Android"],
  status: "开源",
  accent: "#22c55e",
  glyph: "K",
  links: { github: "https://github.com/tonyWu0322/KDiary" }
}
```

## 主题

默认跟随系统（浅色系统 → 浅色主题，深色 → 深色主题），右上角按钮可手动切换，
选择保存在 `localStorage`。主题由 `<html data-theme="dark|light">` 控制，
CSS 变量定义在 `site/assets/style.css` 顶部。

## 隐私

- 不使用 Cookie、不做用户追踪、不引第三方 CDN 与字体。
- 访问统计由自建服务承担，不写入任何用户标识。
