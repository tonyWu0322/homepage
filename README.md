# homepage · 个人主页

自建个人主页的源码。**内容用 Markdown 写**，构建成零依赖的静态站，Nginx 直接托管。

线上地址：<https://gensh.red>

## 目录结构

```
homepage/
├── content/                  # ← 你要改的地方：正文都是 Markdown
│   ├── meta.md               #   站点标题、描述
│   ├── hero.md               #   首页顶部（名字、口号、简介）
│   ├── projects.md           #   项目板块
│   ├── savings.md            #   省钱小票板块
│   ├── about.md              #   关于
│   ├── services.md           #   自建服务
│   └── projects/             #   每个项目一个详情页（可选）
│       ├── PurpleNote.md
│       └── ...
├── src/                      # 站点骨架与样式（一般不用改）
│   ├── layout.html           #   首页模板
│   ├── project.html          #   详情页模板
│   └── assets/{style.css,main.js,favicon.svg}
├── tools/                    # 构建与数据脚本
│   ├── build.py              #   Markdown → 静态 HTML
│   └── refresh.sh            #   一键：导出统计 + 构建
├── data/                     # 自动生成的数据（不进 git）
│   └── savings.json
├── public/                   # 构建产物（不进 git），部署的就是它
└── deploy/deploy.sh          # 发布到服务器
```

## 改文字（最常用）

用任何编辑器打开 `content/` 下的 `.md` 文件，改完保存，然后：

```bash
bash tools/refresh.sh          # 采集数据 + 构建
bash deploy/deploy.sh          # 发布上线
```

支持的 Markdown 语法：标题、列表、表格、代码块、引用、链接、**加粗**、`行内代码`。
详见 [docs/CONTENT.md](docs/CONTENT.md)。

## 环境准备

依赖只有一个 Python 虚拟环境（Markdown 渲染 + YAML front-matter）：

```bash
uv venv .venv --python 3.11
UV_INDEX_URL=https://mirrors.cloud.tencent.com/pypi/simple/ uv pip install markdown pyyaml
```

## 本地预览

```bash
cd public && python3 -m http.server 8899
# 浏览器打开 http://127.0.0.1:8899/
```

## 部署

```bash
bash deploy/deploy.sh            # 只构建并上传
bash deploy/deploy.sh --refresh  # 顺带重新采集项目与统计
```

服务器侧：`/var/www/home` 通过 compose 里的 bind mount 挂进 nginx 容器，
容器内路径 `/usr/share/nginx/html`。

## 每天自动更新

```bash
bash tools/install_cron.sh          # 装定时任务：每天 04:23 刷新并发布
bash tools/install_cron.sh --remove # 取消
```

定时任务做的事：导出「省下的钱」→ 构建 → 上传到服务器。

## 项目清单怎么来的

**全手写。** `content/projects/` 下每个 `.md` 一个项目，写什么就显示什么，
卡片与详情页都从它来。不自动扫描、不自动抓取、不显示 star 与语言。

想加一个项目：新建 `content/projects/<名字>.md`，照抄现有的写即可
（见 `docs/CONTENT.md`）。服务器上跑着、但没开源的服务，可以同样写一个
`.md`（把 `status` 改成「自建」），或者写在「自建服务」板块里。

## 省钱小票的数据

`~/.pi/agent/extensions/api-monitor`（pi 插件）会把本地会话日志里的 token 用量
换算成「直接买 API 要花多少钱」，减去实际支出（订阅月费 / 免费额度）就是省下的钱。

导出命令（`tools/refresh.sh` 会自动调用）：

```bash
node ~/.pi/agent/extensions/api-monitor/tools/export-savings.ts --out data/savings.json --months 12
```

口径与插件里 `/api-savings` 完全一致，两处不会打架。

## 主题

默认跟随系统，右上角按钮可手动切换，选择保存在 `localStorage`。
主题由 `<html data-theme="dark|light">` 控制，CSS 变量定义在 `src/assets/style.css` 顶部。

## 隐私

- 不使用 Cookie、不做用户追踪、不引第三方 CDN 与字体。
- 站点上只列你亲手写进 `content/projects/` 的项目，私密仓库不会自动出现。
