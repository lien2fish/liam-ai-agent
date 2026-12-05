"""實拍影片片段（B-roll）：只抓 YouTube「創用 CC 姓名標示」的影片，剪成無聲 1080p 片段。

隨便抓新聞台或別人影片會吃 Content ID／版權警告（三次刪頻道），所以：
1. 下載前先讀 YouTube 回報的授權欄位，不是 Creative Commons 一律拒絕
2. 出處（頻道、標題、網址、授權）寫進 shared/broll/credits.json，上片時列進說明欄
⚠️ 有人會把別人的影片重傳再標 CC——優先挑原創者自己拍的（街拍、空拍頻道）
例外（12-05 加）：GOV 白名單裡的政府官方頻道，YouTube 標的是標準授權，但官方版權政策另有開放規定，
  以 channel_id 比對（頻道名可以冒用，ID 不行）。片中夾帶的第三方畫面（新聞台片段、別人的影片）不在開放範圍，抽格要看
  首相官邸：直播開頭的待機畫面有桐紋標誌（標誌不在 PDL 範圍），從正式開始後剪
  白宮：畫面下方常疊「TEXT POTUS」字條，挑沒有字條的段落

用法：
  python3 finance_shorts/broll.py search "tokyo residential walk"     # 列出 CC 搜尋結果
  python3 finance_shorts/broll.py peek VIDEO_ID                       # 每 1/12 長度抽一格拼成總覽，挑時間點
  python3 finance_shorts/broll.py take 名稱 VIDEO_ID 開始秒 長度秒      # 剪出 shared/broll/名稱.mp4
  python3 finance_shorts/broll.py gov kantei "記者会見"               # 在白名單政府頻道裡搜尋（kantei／whitehouse）
"""

import json
import pathlib
import re
import subprocess
import sys
import urllib.parse

from build import ROOT

YTDLP = str(pathlib.Path.home() / ".local/share/ytdlp-venv/bin/yt-dlp")
OUT = ROOT / "shared" / "broll"
CC = "EgIwAQ%253D%253D"  # YouTube 搜尋的「創用 CC」篩選
# channel_id 都從官網連到的頻道頁核對過（12-05）
GOV = {
    "UCogK43-0HpBQXPahOswXJ0g": {
        "key": "kantei",
        "name": "首相官邸",
        # https://www.kantei.go.jp/jp/terms.html：未另標權利者適用 PDL1.0（可商用），官邸 YouTube 在範圍內；
        # 要寫出典，加工過要寫加工者
        "license": "PDL1.0（出典：首相官邸YouTube；金錢怪物剪輯加工）",
        "license_url": "https://www.digital.go.jp/resources/open_data/public_data_license_v1.0",
    },
    "UCYxRlFDqcWM4y7FfpiAN3KQ": {
        "key": "whitehouse",
        "name": "The White House",
        # https://www.whitehouse.gov/copyright/：政府自製內容不受著作權保護
        "license": "美國聯邦政府作品，公有領域",
        "license_url": "https://www.whitehouse.gov/copyright/",
    },
}


def ytdlp(*args):
    return subprocess.run(
        [YTDLP, "--no-warnings", *args], capture_output=True, text=True
    )


def info(vid):
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
        raise SystemExit(f"⛔ 影片 ID 格式不對：{vid}")
    r = ytdlp("-J", "--skip-download", f"https://www.youtube.com/watch?v={vid}")
    if r.returncode:
        raise SystemExit(f"⛔ 讀不到 {vid} 的資料：{r.stderr.strip()[-200:]}")
    return json.loads(r.stdout)


def search(q):
    url = f"https://www.youtube.com/results?search_query={q.replace(' ', '+')}&sp={CC}"
    print(
        ytdlp(
            "--flat-playlist",
            "--playlist-end",
            "10",
            "--print",
            "%(id)s|%(duration)s|%(channel)s|%(title)s",
            url,
        ).stdout
    )


def peek(vid):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / f"_peek_{vid}.mp4"
    ytdlp(
        "-f",
        "bv*[height<=360]",
        "-o",
        str(tmp),
        f"https://www.youtube.com/watch?v={vid}",
    )
    d = float(
        subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(tmp),
            ],
            capture_output=True,
            text=True,
        ).stdout
    )
    step = d / 13
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(tmp),
            "-vf",
            f"fps=1/{step:.2f},scale=320:-1,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black,tile=4x3",
            "-frames:v",
            "1",
            str(OUT / f"_peek_{vid}.png"),
        ],
        check=True,
    )
    print(f"  {d:.0f} 秒，每 {step:.0f} 秒一格 → {OUT / f'_peek_{vid}.png'}")


def take(name, vid, start, dur):
    # 12-05：同名會覆蓋舊素材，已渲染影片的出處就對不上——比照 footage.py 一律拒絕
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
        raise SystemExit(f"⛔ 名稱只能用英數、底線、點、連字號：{name}")
    cpath = OUT / "credits.json"
    credits = json.loads(cpath.read_text()) if cpath.exists() else {}
    final = OUT / f"{name}.mp4"
    if name in credits or final.exists():
        raise SystemExit(f"⛔ {name} 已經存在，換一個名稱")
    meta = info(vid)
    lic = meta.get("license") or ""
    gov = GOV.get(meta.get("channel_id"))
    if gov:
        print(f"  ⚠️ {gov['name']} 官方頻道：片中若夾帶新聞台或別人的畫面，那段不能用，剪完要抽格看")
    elif "creative commons" not in lic.lower():
        raise SystemExit(
            f"⛔ {vid} 授權是「{lic or '標準 YouTube 授權'}」，不是創用 CC，不能用"
        )
    OUT.mkdir(parents=True, exist_ok=True)
    raw = OUT / f"_raw_{name}.mp4"
    tmp = OUT / f"_tmp_{name}.mp4"
    for f in (raw, tmp):
        if f.exists():
            f.unlink()
    start, dur = float(start), float(dur)
    dl = ytdlp(
        "-f",
        "bv*[height<=1080][ext=mp4]/bv*[height<=1080]",
        "--download-sections",
        f"*{start}-{start + dur + 1}",
        "--force-keyframes-at-cuts",
        "-o",
        str(raw),
        f"https://www.youtube.com/watch?v={vid}",
    )
    if dl.returncode or not raw.exists():
        raise SystemExit(f"⛔ 下載失敗：{dl.stderr.strip()[-200:]}")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(raw),
            "-t",
            str(dur),
            "-an",
            "-vf",
            "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24",
            "-c:v",
            "libx264", "-threads", "2",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            str(tmp),
        ],
        check=True,
    )
    raw.unlink()
    tmp.rename(final)
    credits[name] = {
        "id": vid,
        "title": meta.get("title"),
        "channel": meta.get("channel"),
        "url": f"https://www.youtube.com/watch?v={vid}",
        "license": lic,
        "start": start,
        "dur": dur,
    }
    if gov:
        credits[name].update(
            source=gov["key"],
            channel=gov["name"],
            license=gov["license"],
            license_short=gov["license"],
            license_url=gov["license_url"],
        )
        lic = gov["license"]
    cpath.write_text(json.dumps(credits, ensure_ascii=False, indent=1))
    print(f"  ✅ {name}.mp4  {dur:.1f}s  {meta.get('channel')}｜{lic}")


def gov(key, *q):
    cid = next((c for c, g in GOV.items() if g["key"] == key), None)
    if not cid:
        raise SystemExit(f"⛔ 白名單只有：{[g['key'] for g in GOV.values()]}")
    query = urllib.parse.quote(" ".join(q))
    r = ytdlp(
            "--flat-playlist",
            "-I",
            "1:30",
            "--print",
            "%(id)s|%(duration_string)s|%(title)s",
            f"https://www.youtube.com/channel/{cid}/search?query={query}",
        )
    if r.returncode:
        raise SystemExit(f"⛔ 搜尋失敗：{r.stderr.strip()[-200:]}")
    print(r.stdout or "（沒有結果）")


if __name__ == "__main__":
    cmd, *a = sys.argv[1:]
    {"search": search, "peek": peek, "take": take, "gov": gov}[cmd](*a)
