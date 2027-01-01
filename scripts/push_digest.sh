#!/usr/bin/env bash
# 私人庫專用。禁止把上層專案或本機其他改動一起推出去。
set -euo pipefail
cd "$1"
test -d .git
test "$(git symbolic-ref --short HEAD)" = main
for kind in '' '--push'; do
  case "$(git remote get-url $kind origin)" in
    https://github.com/lien2fish/liam-workspace|https://github.com/lien2fish/liam-workspace.git|git@github.com:lien2fish/liam-workspace.git) ;;
    *) echo "私人庫目的地不符" >&2; exit 1 ;;
  esac
done
git diff --cached --quiet
if [[ "${2:-}" == check ]]; then
  test "$("$HOME/bin/gh" api repos/lien2fish/liam-workspace --jq .visibility)" = private
  test -z "$(git -c core.quotepath=false status --porcelain)"
  test "$(git rev-list --count origin/main..HEAD)" = 0
  git pull --quiet --ff-only origin main
  exit 0
fi
[[ -d digest ]] || exit 0
if [[ "${2:-}" == local ]]; then
  # 本機只納入金錢怪物這次新增的純文字週報。
  set -- digest/pending/*/finance_shorts-*.json
  git add -- "$@"
else
  set -- digest/
  git add -f -A -- "$@"
fi
git diff --cached --quiet && exit 0
git -c user.name=github-actions -c user.email=github-actions@users.noreply.github.com \
  commit -q -m "同步每日彙整" -- "$@"
for attempt in 1 2 3 4 5; do
  if git pull --quiet --rebase origin main && git push --quiet origin HEAD:main; then
    exit 0
  fi
  if [[ -d .git/rebase-merge || -d .git/rebase-apply ]]; then exit 1; fi
  sleep $((RANDOM % 6 + 2))
done
echo "私人庫同步失敗" >&2
exit 1
