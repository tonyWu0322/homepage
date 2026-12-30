#!/usr/bin/env bash
# 安装定时任务：每天自动刷新数据并发布主页
#
#   bash tools/install_cron.sh          # 安装
#   bash tools/install_cron.sh --remove # 卸载
set -euo pipefail
cd "$(dirname "$0")/.."
PROJECT="$(pwd)"
MARK="# homepage-daily-refresh"

if [ "${1:-}" = "--remove" ]; then
  crontab -l 2>/dev/null | grep -v "$MARK" | crontab - || true
  echo "已移除定时任务"
  exit 0
fi

ENTRY="23 4 * * * cd $PROJECT && bash tools/refresh.sh >> $PROJECT/data/refresh.log 2>&1 && bash deploy/deploy.sh >> $PROJECT/data/refresh.log 2>&1 $MARK"

( crontab -l 2>/dev/null | grep -v "$MARK" || true; echo "$ENTRY" ) | crontab -
echo "已安装定时任务：每天 04:23 刷新并发布（移除：bash tools/install_cron.sh --remove）"
crontab -l | grep "$MARK"
