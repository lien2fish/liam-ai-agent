"""每週清影片產線的過程檔、暫存檔（2026-12-05 Lien 定）。

規則（Lien 選的）：
  A 隨時可清（下次渲染會自動重建）：各集 shared／vendor 副本、挑素材預覽圖、剪到一半的殘檔、
    系統暫存區的剪片殘檔、超過 7 天沒動的 Claude 工作暫存
  C 公開後清：成品（renders/final*、short_*）與 finance_shorts/試做成品/ 裡該集的副本
  B 公開滿 7 天後清：其餘過程檔（渲染原檔、配音 mp3、_old_audio、render_temp.log）
「公開」以 YouTube 實際狀態為準：長片與所有 Short 都上傳了、每支都查得到是 public，時間用 YouTube 回報的公開時間。
查不到、被撤成私人、還有 Short 沒上傳的集數，B／C 一律不動。

直接刪除（不進垃圾桶），所以只刪上面列的路徑，研究筆記、腳本、事實檔、youtube.json 都不碰。
正在渲染（hyperframes／Chrome headless）時跳過 A 的 shared／vendor，免得刪到渲染中的素材。

用法：
  python3 scripts/video_cleanup.py            # 只列出會刪什麼（預設）
  python3 scripts/video_cleanup.py --apply    # 真的刪，結束推一則 LINE 摘要
"""

import datetime
import json
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FS = REPO / "finance_shorts"
FINALS = FS / "試做成品"
SCRATCH_ROOT = Path("/private/tmp/claude-501")
DAY = 86400
NOW = time.time()
APPLY = "--apply" in sys.argv

sys.path.insert(0, str(FS))
import publish  # noqa: E402  token()、line()


def size(p):
    if p.is_symlink() or p.is_file():
        return p.lstat().st_size
    return sum(
        f.lstat().st_size for f in p.rglob("*") if f.is_file() and not f.is_symlink()
    )


def newest(p):
    if not p.is_dir():
        return p.lstat().st_mtime
    return max([p.lstat().st_mtime] + [f.lstat().st_mtime for f in p.rglob("*")])


def rendering():
    r = subprocess.run(
        ["pgrep", "-fl", "hyperframes|chrome-headless-shell"],
        capture_output=True,
        text=True,
    )
    return bool(r.stdout.strip())


def episodes():
    return sorted(d for d in FS.iterdir() if d.is_dir() and (d / "index.html").exists())


def video_ids(ep):
    """該集上傳過的所有影片（長片＋各支 Short）。有任何一支還沒上傳就回 None。
    各集記錄格式不一（只有 Short 的集數沒有 youtube.json、舊集數用 upload.json），排程時間也可能被改過沒回寫，
    所以這裡只收 ID，公開與否、公開時間一律問 YouTube。"""
    ids = []
    for name in ("youtube.json", "upload.json"):
        f = ep / name
        if f.exists():
            vid = json.loads(f.read_text()).get("video_id")
            if not vid:
                return None
            ids.append(vid)
    sj = ep / "shorts.json"
    if sj.exists():
        for s in json.loads(sj.read_text()).get("shorts", []):
            if not s.get("video_id"):
                return None
            ids.append(s["video_id"])
    return ids or None


def public_times(ids):
    """{video_id: 實際公開時間}，只收目前是 public 的。"""
    tok = publish.token()
    out = {}
    ids = list(ids)
    for i in range(0, len(ids), 50):
        url = "https://www.googleapis.com/youtube/v3/videos?part=status,snippet&id=" + ",".join(ids[i : i + 50])
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok})
        for it in json.load(urllib.request.urlopen(req, timeout=60))["items"]:
            if it["status"]["privacyStatus"] == "public":
                out[it["id"]] = ts(it["snippet"]["publishedAt"])
    return out


def ts(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def plan():
    hits = []  # (類別, 路徑)
    busy = rendering()
    eps = episodes()

    # A
    for ep in eps:
        for d in ("shared", "vendor"):
            if (ep / d).exists() and not busy:
                hits.append(("A 素材庫副本", ep / d))
    for f in (FS / "shared/broll").glob("_*"):
        if f.name.startswith(("_peek_", "_raw_", "_tmp_")) and NOW - newest(f) > DAY:
            hits.append(("A 預覽／殘檔", f))
    tmp = Path(
        subprocess.run(
            ["getconf", "DARWIN_USER_TEMP_DIR"], capture_output=True, text=True
        ).stdout.strip()
    )
    for d in tmp.glob("tmp*"):
        if (
            d.is_dir()
            and NOW - newest(d) > 2 * DAY
            and (any(d.glob("seg*.mp4")) or (d / "joined.mp4").exists())
        ):
            hits.append(("A 系統暫存剪片殘檔", d))
    for d in SCRATCH_ROOT.glob("*/*"):
        if d.is_dir() and NOW - newest(d) > 7 * DAY:
            hits.append(("A Claude 工作暫存", d))

    # B／C
    vids = {ep: video_ids(ep) for ep in eps}
    pub = public_times({v for x in vids.values() if x for v in x})
    for ep, x in vids.items():
        if not x or any(v not in pub for v in x):
            continue
        age = NOW - max(pub[v] for v in x)
        for f in (ep / "renders").glob("*"):
            if f.name.startswith(("final", "short_")) and f.suffix == ".mp4":
                hits.append(("C 成品", f))
        for f in FINALS.glob(f"{ep.name}_*"):
            hits.append(("C 成品", f))
        if age >= 7 * DAY:
            for f in (ep / "renders").glob("*"):
                if not (f.name.startswith(("final", "short_")) and f.suffix == ".mp4"):
                    hits.append(("B 過程檔", f))
            for d in ("audio", "_old_audio", "render_temp.log"):
                if (ep / d).exists():
                    hits.append(("B 過程檔", ep / d))
    return hits, busy


def main():
    hits, busy = plan()
    total, by = 0, {}
    for cat, p in hits:
        s = size(p)
        total += s
        by[cat] = by.get(cat, 0) + s
        print(f"{'刪' if APPLY else '會刪'}  {cat:<12} {s / 1e9:6.2f}GB  {p}")
        if APPLY:
            if p.is_dir() and not p.is_symlink():
                shutil.rmtree(p)
            else:
                p.unlink()
    lines = [f"{k}：{v / 1e9:.1f}GB" for k, v in sorted(by.items())]
    summary = (
        f"🧹 影片暫存清理{'' if APPLY else '（試跑）'}：共 {total / 1e9:.1f}GB"
        + ("\n" + "\n".join(lines) if lines else "，沒有可清的")
    )
    if busy:
        summary += "\n（渲染中，素材庫副本這次跳過）"
    print(summary)
    if APPLY:
        publish.line(summary)


if __name__ == "__main__":
    main()
