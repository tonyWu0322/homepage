#!/usr/bin/env bash
# 一键刷新：导出「省下的钱」→ 构建静态站
#
#   bash tools/refresh.sh            # 完整刷新
#   bash tools/refresh.sh --no-scan  # 只用现成的 data/ 构建
set -euo pipefail
cd "$(dirname "$0")/.."

PY=".venv/bin/python"
[ -x "$PY" ] || { echo "缺少 .venv，先照 README 建好环境"; exit 1; }

if [ "${1:-}" != "--no-scan" ]; then
  echo "[1/2] 导出 pi 用量与节省统计…"
  node "${PI_MONITOR_DIR:-$HOME/.pi/agent/extensions/api-monitor}/tools/export-savings.ts" \
       --out data/savings.json --months 12
else
  echo "[1/2] 跳过导出"
fi

echo "[2/2] 构建站点…"
"$PY" tools/build.py
