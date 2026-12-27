#!/usr/bin/env python3
"""把影片加進金錢怪物的播放清單（2026-12-27 Lien 同意建 6 個主題清單，清單 ID 在 playlists.json）。

    /usr/bin/python3 finance_shorts/playlist_add.py <影片ID> <清單關鍵字>   # 關鍵字例：退休、薪水、里長、房貸、銀行、世界
    /usr/bin/python3 finance_shorts/playlist_add.py --list                  # 列出清單
已經在清單裡就跳過；加完抓回來確認。
"""
import json, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import weekly_stats as w

LISTS = json.loads((Path(__file__).resolve().parent / "playlists.json").read_text())


def items(pid):
    url = f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={pid}"
    return {i["contentDetails"]["videoId"] for i in w.get(url).get("items", [])}


def main(a):
    if a[0] == "--list":
        for t, pid in LISTS.items():
            print(f"{len(items(pid)):>3} 支  {t}")
        return 0
    vid, key = a
    hit = [t for t in LISTS if key in t]
    if len(hit) != 1:
        print(f"❌ 「{key}」對到 {len(hit)} 個清單：{hit or list(LISTS)}")
        return 1
    pid = LISTS[hit[0]]
    if vid not in items(pid):
        body = {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}
        req = urllib.request.Request(
            "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet",
            data=json.dumps(body).encode(),
            method="POST",
            headers={**w.H, "Content-Type": "application/json"},
        )
        urllib.request.urlopen(req)
    ok = vid in items(pid)
    print(("✅" if ok else "❌") + f" {vid} → {hit[0]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
