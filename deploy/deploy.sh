#!/usr/bin/env bash
# 构建并把主页发布到服务器（nginx 直接托管 /var/www/home）
#
#   bash deploy/deploy.sh              # 构建 + 上传
#   bash deploy/deploy.sh --refresh    # 先刷新数据（扫描项目 / 导出统计）再构建上传
set -euo pipefail
cd "$(dirname "$0")/.."

HOST="${HOME_HOST:-Genshin_Paid}"
ROOT="${HOME_ROOT:-/var/www/home}"

if [ "${1:-}" = "--refresh" ]; then
  bash tools/refresh.sh
else
  echo "[1/3] 构建…"
  .venv/bin/python tools/build.py
fi

echo "[2/3] 上传到 $HOST:$ROOT …"
# 先解到临时目录，确认成功后再替换站点内容（避免中途失败留下空站）
tar czf - -C public . | ssh "$HOST" "
  set -e
  rm -rf '$ROOT.tmp' && mkdir -p '$ROOT.tmp'
  tar xzf - -C '$ROOT.tmp'
  rm -rf '$ROOT'/*
  cp -a '$ROOT.tmp/.' '$ROOT'/
  rm -rf '$ROOT.tmp'
"

echo "[3/3] 校验…"
curl -sk -m 20 -o /dev/null -w "  https://gensh.red/                    -> %{http_code}\n" https://gensh.red/
curl -sk -m 20 -o /dev/null -w "  https://gensh.red/assets/style.css   -> %{http_code}\n" https://gensh.red/assets/style.css
curl -sk -m 20 -o /dev/null -w "  https://gensh.red/projects/PurpleNote/ -> %{http_code}\n" https://gensh.red/projects/PurpleNote/
echo "部署完成 ✓"
