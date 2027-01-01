#!/usr/bin/env python3
"""炘和每日營運報告（2027-01-01 Lien 要求）：每天早上整理「昨天」Claude 與 Codex 做了什麼、待辦、建議調整。

本機 launchd 07:30 跑（Mac 睡著就在醒來後補跑），用 Claude Code 訂閱額度整理，不走 API。
  /usr/bin/python3 xinhe_crm/daily_ops_report.py              # 整理昨天
  /usr/bin/python3 xinhe_crm/daily_ops_report.py 2027-01-01   # 指定日期
  /usr/bin/python3 xinhe_crm/daily_ops_report.py --dry-run    # 不寫 Notion、不 push

產出（全部在私人 repo，不進這個公開 repo）：
  ~/liam-workspace/reports/daily_ops/<日期>.pdf        完整報告
  ~/liam-workspace/digest/pending/<今天>/ops-*.json     交給 09:15 彙整信附上 PDF
  Notion「炘和每日營運報告」一列                        08:07 業務晨報讀它放 LINE 摘要
範圍：只整理炘和與 3523 體委會（屬炘和專案）的工作。
"""
import glob
import html
import json
import os
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from xinhe_crm.notion import CFG, call, getter, query_all  # noqa: E402

HOME = Path.home()
WS = HOME / "liam-workspace"
DEPT = HOME / "Desktop/01_炘和管理顧問/00_共用與開業準備/部門章程"
CODEX_LOG = HOME / ".codex/delegation_log.tsv"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TZ = timezone(timedelta(hours=8))
DRY = "--dry-run" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
TODAY = datetime.now(TZ).date()
DAY = date.fromisoformat(args[0]) if args else TODAY - timedelta(days=1)
e = html.escape


def claude_bin():
    found = sorted(glob.glob(str(HOME / ".local/bin/claude"))) + sorted(
        glob.glob(str(HOME / ".nvm/versions/node/*/bin/claude"))
    )
    return found[-1] if found else "claude"


def gather():
    log = WS / f"daily/{DAY}.md"
    worklog = log.read_text()[:60000] if log.exists() else "（當天沒有工作日誌）"
    codex = [
        l
        for l in (CODEX_LOG.read_text().splitlines() if CODEX_LOG.exists() else [])
        if l.startswith(str(DAY))
    ]
    dept = (
        (DEPT / "部門進度日誌.md").read_text()
        if (DEPT / "部門進度日誌.md").exists()
        else ""
    )
    todos = sorted(
        (t for t in map(getter, query_all("todo_db")) if t("狀態") != "完成"),
        key=lambda t: (not t("到期日"), t("到期日")),
    )
    commits = subprocess.run(
        ["git", "-C", str(Path(__file__).resolve().parent.parent), "log", f"--since={DAY} 00:00", f"--until={DAY + timedelta(days=1)} 00:00", "--format=%s"],
        capture_output=True,
        text=True,
    ).stdout
    worklog += "\n\n【當天公開 repo 的 commit】\n" + (commits or "（無）")
    return worklog, codex, dept, todos


PROMPT = """你是炘和管理顧問的總經理 Claude，要寫給董事長 Lien 的每日營運報告（繁體中文、精簡、直接給結論）。
報告內容是 {day} 這一天，Lien 會在隔天 {next} 早上閱讀（文中的「今天」指 {next}）。只整理「炘和」與「3523 體委會」（屬於炘和的專案）相關的工作；金錢怪物、影片頻道、惜食、保險等其他領域一律略過。

【當天工作日誌】（每段是一次 Claude 對話，含 Lien 的需求與改動的檔案）
{worklog}

【當天 Codex 派工紀錄】（欄位：日期、任務、方式、輪數、tokens、結果、Codex 獨家發現、備註）
{codex}

【Codex 部門進度日誌】（只當背景參考；codex_work 只能寫上面「當天派工紀錄」裡日期是 {day} 的工作，進度日誌裡別天的事不要算進來）
{dept}

【目前未完成的炘和待辦】
{todos}

只輸出一個 JSON 物件，不要其他文字：
{{"summary": "一句話總結昨天",
  "claude_work": ["昨天 Claude 做的炘和／3523 工作，每條一句，最多 8 條"],
  "codex_work": ["昨天 Codex 做的工作與結果，每條一句；沒有就空陣列"],
  "suggestions": ["建議 Lien 調整或決定的事，最多 3 條，要具體、附理由"],
  "line": "給 LINE 的摘要，最多 4 行，每行一件事"}}
沒有相關工作時 claude_work 給空陣列、summary 寫「昨天沒有炘和相關工作」。不要編造日誌裡沒有的事。注意：長時間的對話要等對話結束才會寫進工作日誌，所以日誌可能不完整，commit 紀錄可以補足。"""


def ask_claude(worklog, codex, dept, todos):
    todo_txt = "\n".join(
        f"- {t('事項')}（{t('狀態')}，{t('到期日') or '無期限'}）" for t in todos
    )
    prompt = PROMPT.format(
        day=DAY,
        next=DAY + timedelta(days=1),
        worklog=worklog,
        codex="\n".join(codex) or "（無）",
        dept=dept or "（無）",
        todos=todo_txt or "（無）",
    )
    out = subprocess.run(
        [claude_bin(), "--model", "sonnet", "-p", prompt, "--output-format", "text"],
        capture_output=True,
        text=True,
        timeout=900,
    ).stdout
    s, t = out.find("{"), out.rfind("}")
    if s < 0 or t < 0:
        sys.exit(f"❌ Claude 沒有回 JSON：{out[:300]}")
    return json.loads(out[s : t + 1])


def build_html(r, codex, todos):
    li = (
        lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs) or "<li class='none'>無</li>"
    )
    rows = "".join(
        f"<tr><td>{e(t('事項'))}</td><td>{e(t('狀態'))}</td><td>{e(t('到期日') or '—')}</td><td>{e(t('備註'))}</td></tr>"
        for t in todos
    )
    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>炘和每日營運報告 {DAY}</title>
<style>@page{{size:A4;margin:16mm 15mm}}body{{font-family:"PingFang TC","Heiti TC",sans-serif;color:#1d2a33;font-size:10.5pt;line-height:1.6}}
h1{{font-size:18pt;color:#1d3a4f;margin:0}}.sub{{color:#6b7780;font-size:9.5pt;border-bottom:2px solid #b5562b;padding-bottom:8px;margin-bottom:12px}}
h2{{font-size:12.5pt;color:#1d3a4f;border-left:4px solid #b5562b;padding-left:8px;margin:16px 0 6px}}
.box{{background:#fbf3ee;border:1px solid #e8c9b6;border-radius:6px;padding:8px 12px}}ul{{margin:4px 0 8px 18px;padding:0}}li.none{{color:#8a959c}}
table{{width:100%;border-collapse:collapse;font-size:9.5pt}}th{{background:#1d3a4f;color:#fff;text-align:left;padding:5px 7px}}td{{border-bottom:1px solid #dde3e7;padding:5px 7px;vertical-align:top}}</style></head><body>
<h1>炘和每日營運報告</h1><div class="sub">{DAY}（前一天）｜總經理 Claude 提交董事長 Lien｜內部文件</div>
<div class="box">{e(r.get('summary', ''))}</div>
<h2>一、Claude 昨天做了什麼</h2><ul>{li(r.get('claude_work', []))}</ul>
<h2>二、Codex 昨天做了什麼</h2><ul>{li(r.get('codex_work', []))}</ul><p style="color:#6b7780;font-size:9pt">當天派工 {len(codex)} 件（資訊技術部主責、品管稽核部兼任，試跑至 2027-01-28）</p>
<h2>三、待辦事項（{len(todos)} 項）</h2><table><tr><th>事項</th><th style="width:12%">狀態</th><th style="width:14%">到期</th><th>備註</th></tr>{rows or '<tr><td colspan=4>無</td></tr>'}</table>
<h2>四、建議調整</h2><ul>{li(r.get('suggestions', []))}</ul></body></html>"""


def to_pdf(html_text, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    src = out.with_suffix(".html")
    src.write_text(html_text)
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={out}",
            src.as_uri(),
        ],
        capture_output=True,
        timeout=120,
    )
    src.unlink()
    if not out.exists():
        sys.exit("❌ PDF 沒有產生")


def save_notion(r):
    title = str(DAY)
    hit = call(
        "POST",
        f"/databases/{CFG['daily_report_db']}/query",
        {"filter": {"property": "日期", "title": {"equals": title}}},
    )["results"]
    props = {
        "日期": {"title": [{"text": {"content": title}}]},
        "LINE摘要": {"rich_text": [{"text": {"content": r.get("line", "")[:1900]}}]},
        "總結": {"rich_text": [{"text": {"content": r.get("summary", "")[:1900]}}]},
    }
    if hit:
        call("PATCH", f"/pages/{hit[0]['id']}", {"properties": props})
    else:
        call(
            "POST",
            "/pages",
            {"parent": {"database_id": CFG["daily_report_db"]}, "properties": props},
        )


def queue_digest(r, pdf, html_text):
    d = WS / f"digest/pending/{TODAY}"
    d.mkdir(parents=True, exist_ok=True)
    att = d / f"炘和每日營運報告_{DAY}.pdf"
    att.write_bytes(pdf.read_bytes())
    item = {
        "source": "xinhe_daily_ops",
        "section": "炘和",
        "subject": f"📝 炘和每日營運報告 {DAY}",
        "html": f"<p>{e(r.get('summary', ''))}</p><p>完整報告見附件 PDF。</p>",
        "text": r.get("summary", ""),
        "attachments": [att.name],
    }
    (d / f"xinhe_daily_ops-{DAY}.json").write_text(
        json.dumps(item, ensure_ascii=False, indent=2)
    )


def push():
    git = ["git", "-C", str(WS)]
    subprocess.run([*git, "add", "digest/pending", "reports/daily_ops"], check=True)
    if subprocess.run([*git, "diff", "--cached", "--quiet"]).returncode == 0:
        return
    subprocess.run([*git, "commit", "-qm", f"炘和每日營運報告 {DAY}"], check=True)
    for _ in range(3):
        if subprocess.run([*git, "push", "-q"]).returncode == 0:
            return
        subprocess.run([*git, "pull", "-q", "--rebase"])
    sys.exit("❌ push 私人 repo 失敗")


def main():
    worklog, codex, dept, todos = gather()
    r = ask_claude(worklog, codex, dept, todos)
    html_text = build_html(r, codex, todos)
    pdf = WS / f"reports/daily_ops/{DAY}.pdf"
    if DRY:
        pdf = Path(os.environ.get("TMPDIR", "/tmp")) / f"炘和每日營運報告_{DAY}.pdf"
    to_pdf(html_text, pdf)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    print(f"PDF：{pdf}")
    if DRY:
        return
    save_notion(r)
    queue_digest(r, pdf, html_text)
    push()
    print("✅ Notion 摘要、彙整信待寄區、私人 repo 都已更新")


if __name__ == "__main__":
    main()
