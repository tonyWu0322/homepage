#!/usr/bin/env bash
# 部署主页到服务器 gensh.red
#   - site/ → /var/www/home（nginx 直接托管）
#   - 可选：--with-nginx 一并更新服务器上的 nginx 配置
set -euo pipefail
cd "$(dirname "$0")/.."

HOST="${HOME_HOST:-Genshin_Paid}"
ROOT="${HOME_ROOT:-/var/www/home}"

echo "[1/3] 本地检查…"
test -f site/index.html || { echo "site/index.html 不存在"; exit 1; }
if command -v node >/dev/null 2>&1; then
  node --check site/assets/main.js && node --check site/assets/data.js
fi

echo "[2/3] 上传站点文件到 $HOST:$ROOT …"
ssh "$HOST" "mkdir -p $ROOT"
tar czf - site | ssh "$HOST" "cd $ROOT && tar xzf - && rm -rf assets/.tmp"

echo "[3/3] 校验…"
curl -sk -m 20 -o /dev/null -w "  https://gensh.red/          -> %{http_code}\n" https://gensh.red/
curl -sk -m 20 -o /dev/null -w "  https://gensh.red/assets/style.css -> %{http_code}\n" https://gensh.red/assets/style.css
echo "部署完成 ✓"
