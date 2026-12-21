#!/bin/bash
# 炘和商品主檔有變動 → 自動把參考進價同步到 LINE 助理 KV（報價算毛利用）。
# 由 Claude Code 的 SessionEnd hook 在背景呼叫（2026-12-09 Lien 選自動同步）；主檔沒變就什麼都不做。
# 失敗跳 macOS 通知並寫 log，不重試；手動補跑：/usr/bin/python3 tools/xinhe_cost_sync.py --apply
set -u
SRC="$HOME/Desktop/01_炘和管理顧問/00_共用與開業準備/商品與供應商主檔.xlsx"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
STATE="$HOME/Library/Application Support/xinhe/cost_sync.sha256"
LOG="$HOME/Library/Logs/xinhe_cost_sync.log"
LOCK="${TMPDIR:-/tmp}/xinhe_cost_sync.lock"

[ -f "$SRC" ] || exit 0
mkdir "$LOCK" 2>/dev/null || exit 0
trap 'rmdir "$LOCK"' EXIT

fail() {
  echo "$(date '+%F %T') ❌ $1" >>"$LOG"
  osascript -e "display notification \"$1\" with title \"炘和進價同步失敗\"" 2>/dev/null
  exit 1
}

LOG_CSV="$(dirname "$SRC")/進價紀錄.csv"
NOW="$(cat "$SRC" "$LOG_CSV" 2>/dev/null | shasum -a 256 | cut -d' ' -f1)" || fail "讀不到商品主檔"
[ -n "$NOW" ] || fail "讀不到商品主檔"
[ "$NOW" = "$(cat "$STATE" 2>/dev/null)" ] && exit 0

# 背景 hook 的 PATH 不一定有 nvm 的 node
command -v npx >/dev/null 2>&1 || { export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh" >/dev/null 2>&1; }
command -v npx >/dev/null 2>&1 || fail "找不到 npx（node）"

OUT="$(/usr/bin/python3 "$HERE/tools/xinhe_cost_sync.py" --apply 2>&1)" || fail "同步程式出錯：$(echo "$OUT" | tail -1)"
mkdir -p "$(dirname "$STATE")"
echo "$NOW" >"$STATE"
echo "$(date '+%F %T') $(echo "$OUT" | grep 已寫入 | tail -1)" >>"$LOG"
