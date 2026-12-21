"""作品地圖：掃描 Liam 做出來的成品放在哪，寫成 ~/Desktop/06_Liam作品/作品地圖.md。

    python3 scripts/work_map.py

桌面 06_Liam作品 是「做好、等 Lien 看或要交出去」的地方（iCloud，手機看得到）；
工作區裡還有各產線自己的 renders／成品資料夾，這裡一併列出來，方便找。
排程狀態只查得到 IG 預約清單（reel_schedule.py list），YouTube 的要看 Studio。
"""

import datetime
import os
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path.home()
WORKS = HOME / "Desktop/06_Liam作品"
OUT = WORKS / "作品地圖.md"
EXT = {
    ".mp4",
    ".mov",
    ".pdf",
    ".png",
    ".jpg",
    ".ai",
    ".key",
    ".pptx",
    ".docx",
    ".numbers",
    ".xlsx",
    ".md",
    ".html",
}
VIDEO = {".mp4", ".mov"}

# 工作區裡各產線放成品的地方：(標題, glob, 只收影片?)
REPO_PLACES = [
    ("海鮮冷知識／家庭日常知識（HyperFrames）", "hyperframes_trial/*/renders/*", True),
    ("金錢怪物", "finance_shorts/*/renders/*", True),
    ("金錢怪物・試做成品", "finance_shorts/試做成品/*", False),
    ("AI 導入包提案影片", "proposal_video/*/renders/*", True),
    ("兩位 AI 同事 YouTube", "collab_video/*/renders/*", True),
    ("成品資料夾（甜點、創業紀錄、DM…）", "成品/**/*", False),
    ("試做成品", "試做成品/*", False),
]


def size(p):
    n = p.stat().st_size
    return (
        f"{n / 1e9:.1f} GB"
        if n > 1e9
        else f"{n / 1e6:.0f} MB" if n > 1e6 else f"{n / 1e3:.0f} KB"
    )


def mtime(p):
    return datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%m-%d")


def ig_queue():
    """IG 預約清單裡還沒發的檔名 → 預定時間。"""
    try:
        r = subprocess.run(
            ["python3", str(REPO / "instagram/reel_schedule.py"), "list"],
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception:
        return {}
    q = {}
    for line in r.stdout.splitlines():
        m = re.match(
            r"\s*\w+\s+(\d\d-\d\d \(\w+\) \d\d:\d\d)\s+pending\s+\S+\s+(.+?\.mp4)", line
        )
        if m:
            q[m.group(2).strip()] = m.group(1)
    return q


def rows(files, base, queue):
    out = []
    for p in sorted(files, key=lambda p: p.stat().st_mtime, reverse=True):
        note = f"IG 預約 {queue[p.name]}" if p.name in queue else ""
        out.append(
            f"| {mtime(p)} | {p.name} | {size(p)} | `{p.parent.relative_to(base)}` | {note} |"
        )
    return out


def main():
    queue = ig_queue()
    head = "| 修改日 | 檔名 | 大小 | 資料夾 | 排程 |\n|---|---|---|---|---|"
    lines = [
        "# 作品地圖",
        "",
        f"更新時間：{datetime.datetime.now():%Y-%m-%d %H:%M}（重新產生：`python3 scripts/work_map.py`）",
        "",
        "- **桌面 06_Liam作品**：做好、等你看或要交出去的東西。手機開「檔案」App → iCloud 雲碟 → 桌面 就看得到",
        "- **工作區**：`~/Downloads/Liam AI agent`，各產線自己的成品資料夾，只在電腦上",
        "- 依規則，影片排程上傳後會清掉，只留發文案；所以出現在這裡的影片多半是「還沒排程」或長期保留的版本",
        "",
        "## 一、桌面 06_Liam作品",
        "",
    ]
    for sub in sorted(p for p in WORKS.iterdir() if p.is_dir()):
        files = [p for p in sub.rglob("*") if p.is_file() and p.suffix.lower() in EXT]
        lines += [f"### {sub.name}（{len(files)} 個）", ""]
        lines += (
            ([head] + rows(files, WORKS, queue) + [""]) if files else ["（空）", ""]
        )

    lines += ["## 二、工作區裡的成品", ""]
    for title, pattern, video_only in REPO_PLACES:
        files = [
            p
            for p in REPO.glob(pattern)
            if p.is_file()
            and p.suffix.lower() in (VIDEO if video_only else EXT)
            and "/." not in str(p)
        ]
        if files:
            lines += (
                [f"### {title}（{len(files)} 個）", "", head]
                + rows(files, REPO, queue)
                + [""]
            )

    OUT.write_text("\n".join(lines))
    print(f"✅ {OUT}（IG 預約中 {len(queue)} 支）")


if __name__ == "__main__":
    main()
