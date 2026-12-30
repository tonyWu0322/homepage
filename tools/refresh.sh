#!/usr/bin/env bash
# 一键刷新：汇总项目 → 导出「省下的钱」→ 构建静态站
#
#   bash tools/refresh.sh            # 全部刷新
#   bash tools/refresh.sh --no-scan  # 只用现成的 data/ 构建
set -euo pipefail
cd "$(dirname "$0")/.."

PY=".venv/bin/python"
[ -x "$PY" ] || { echo "缺少 .venv，先照 README 建好环境"; exit 1; }

if [ "${1:-}" != "--no-scan" ]; then
  echo "[1/3] 扫描本机与服务器上的项目…"
  "$PY" tools/collect_projects.py

  echo "[2/3] 导出 pi 用量与节省统计…"
  node "${PI_MONITOR_DIR:-$HOME/.pi/agent/extensions/api-monitor}/tools/export-savings.ts" \
       --out data/savings.json --months 12
else
  echo "[1/3] 跳过扫描"
  echo "[2/3] 跳过导出"
fi

echo "[3/3] 构建站点…"
"$PY" tools/build.py
