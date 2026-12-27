#!/usr/bin/env python3
"""海鮮冷知識自動產片的固定步驟。RUNBOOK_SEAFOOD.md 照順序呼叫。

python3 hyperframes_trial/seafood_tools.py new <集>                      # 從最新的新風格集複製骨架
python3 hyperframes_trial/seafood_tools.py commons <集> "搜尋字"|"Category:X"  # 列候選（只收 PD／CC0／CC BY）
python3 hyperframes_trial/seafood_tools.py get <集> "File:..." [...]      # 下載到 <集>/raw/，授權記進 raw/credits.json
python3 hyperframes_trial/seafood_tools.py durations <集>                # 用 audio/*.wav 產 durations.json
python3 hyperframes_trial/seafood_tools.py frames <集> [秒數 ...]         # 從 draft 抽格拼成 _review/frames_*.jpg
python3 hyperframes_trial/seafood_tools.py finish <集>                   # 1.2 倍速 → renders/final.mp4，驗 bt709
python3 hyperframes_trial/seafood_tools.py relisten <集>                 # final 逐句回聽，有錯 exit 1
python3 hyperframes_trial/seafood_tools.py slot                          # 下一個可發的日期
python3 hyperframes_trial/seafood_tools.py publish <集> "YYYY-MM-DD"     # YT＋IG＋FB 排 18:00、驗收、傳 LINE
python3 hyperframes_trial/seafood_tools.py cancel <集>                   # 撤掉 YT 與 IG 排程
python3 hyperframes_trial/seafood_tools.py cleanup <集>                  # 排程後丟掉影片與下載素材（進垃圾桶）
"""
import datetime, glob, json, os, re, shutil, subprocess, sys, time, urllib.parse, urllib.request, wave
from pathlib import Path

HF = Path(__file__).resolve().parent
REPO = HF.parent
TEMPLATE = "species-12"  # 新風格（2026-12-16 定案）的最新一集，new 從這裡複製
UA = {
    "User-Agent": "footage-tool/1.0 (https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia)"
}
OK_LICENSE = re.compile(
    r"^(public domain|pd|cc0|cc by [\d.]+|cc by$|no restrictions)", re.I
)
CHANNEL_UPLOADS = "UUKScBZqHjasWfizXWna1Huw"
SAY = ["python3", str(Path.home() / "聲音素材/tts/check_say.py")]


def ep(name):
    d = HF / name
    if not re.fullmatch(r"(species|home)-\d\d", name):
        sys.exit(f"❌ 集名要像 species-13 或 home-06：{name}")
    return d


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def cmd_new(name):
    d = ep(name)
    if d.exists():
        sys.exit(f"❌ {d} 已存在")
    t = HF / TEMPLATE
    for sub in ("assets", "audio", "raw", "renders", "_review"):
        (d / sub).mkdir(parents=True)
    for f in ("build.py", "gen_vo.sh", "hyperframes.json"):
        shutil.copy2(t / f, d / f)
    shutil.copytree(t / "vendor", d / "vendor")
    (d / "package.json").write_text(
        (t / "package.json").read_text().replace(TEMPLATE, name)
    )
    (d / "meta.json").write_text(
        json.dumps({"id": name, "name": "", "auto": True}, ensure_ascii=False, indent=1)
    )
    print(f"✅ 建好 {d}（build.py 複製自 {TEMPLATE}，場景要照這集改）")


def api(params):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"format": "json", **params}
    )
    for k in range(4):
        try:
            return json.load(
                urllib.request.urlopen(
                    urllib.request.Request(u, headers=UA), timeout=30
                )
            )
        except Exception as e:
            print("…重試", e)
            time.sleep(12 * (k + 1))
    sys.exit("❌ Commons 連不上")


def strip(h):
    return re.sub(r"<[^>]+>", "", h or "").strip()


def cmd_commons(name, q):
    ep(name)
    gen = (
        {
            "generator": "categorymembers",
            "gcmtitle": q,
            "gcmtype": "file",
            "gcmlimit": 80,
        }
        if q.startswith("Category:")
        else {"generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 40}
    )
    d = api(
        {
            "action": "query",
            "prop": "imageinfo",
            "iiprop": "size|mediatype|extmetadata",
            **gen,
        }
    )
    if "error" in d:
        sys.exit(f"❌ {d['error'].get('code')}（search 太忙就改用 Category:）")
    rows = []
    for p in d.get("query", {}).get("pages", {}).values():
        ii = p["imageinfo"][0]
        m = ii.get("extmetadata", {})
        lic = strip(m.get("LicenseShortName", {}).get("value"))
        if not OK_LICENSE.match(lic) or ii.get("width", 0) < 800:
            continue
        rows.append(
            (
                ii.get("mediatype"),
                p["title"],
                ii.get("width"),
                ii.get("height"),
                round(float(ii.get("duration") or 0)),
                lic,
                strip(m.get("ImageDescription", {}).get("value"))[:80].replace(
                    "\n", " "
                ),
            )
        )
    for r in sorted(rows, key=lambda r: r[0] != "VIDEO"):
        print(" | ".join(map(str, r)))
    print(f"共 {len(rows)} 筆（BY-SA／NC／ND 已排除）")


def cmd_get(name, titles):
    raw = ep(name) / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    cf = raw / "credits.json"
    cred = json.loads(cf.read_text()) if cf.exists() else {}
    for t in titles:
        d = api(
            {
                "action": "query",
                "titles": t,
                "prop": "imageinfo",
                "iiprop": "url|extmetadata|size",
            }
        )
        ii = list(d["query"]["pages"].values())[0]["imageinfo"][0]
        m = ii["extmetadata"]
        lic = strip(m.get("LicenseShortName", {}).get("value"))
        if not OK_LICENSE.match(lic):
            print(f"⛔ 跳過 {t}：授權 {lic} 不收")
            continue
        url = ii["url"].split("?")[0]
        fn = raw / urllib.parse.unquote(url.rsplit("/", 1)[1])[-80:]
        for k in range(4):
            try:
                fn.write_bytes(
                    urllib.request.urlopen(
                        urllib.request.Request(url, headers=UA), timeout=180
                    ).read()
                )
                break
            except Exception as e:
                print("…重試下載", e)
                time.sleep(15)
        artist = strip(m.get("Artist", {}).get("value")) or strip(
            m.get("Credit", {}).get("value")
        )
        cred[fn.name] = {
            "title": t,
            "page": ii["descriptionurl"],
            "artist": artist,
            "license": lic,
        }
        print(f"✅ {fn.name}｜{artist}｜{lic}")
        time.sleep(5)
    cf.write_text(json.dumps(cred, ensure_ascii=False, indent=1))


def cmd_durations(name):
    d = ep(name)
    out = {}
    for f in sorted(glob.glob(str(d / "audio/c??.wav"))):
        w = wave.open(f)
        out[Path(f).stem] = round(w.getnframes() / w.getframerate(), 3)
    (d / "durations.json").write_text(json.dumps(out, indent=1))
    print(out)


def cmd_frames(name, ts):
    d = ep(name)
    v = d / "renders/draft.mp4"
    dur = float(
        subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(v),
            ],
            capture_output=True,
            text=True,
        ).stdout
    )
    ts = [float(t) for t in ts] or [0] + [round(dur * i / 15, 2) for i in range(1, 16)]
    (d / "_review").mkdir(exist_ok=True)
    tmp = d / "_review/f"
    tmp.mkdir(exist_ok=True)
    for i, t in enumerate(ts):
        run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-ss",
                str(min(t, dur - 0.05)),
                "-i",
                str(v),
                "-frames:v",
                "1",
                "-vf",
                "scale=360:640",
                str(tmp / f"{i:02d}.jpg"),
            ]
        )
    for n in range(0, len(ts), 8):
        part = sorted(tmp.glob("*.jpg"))[n : n + 8]
        args = sum((["-i", str(p)] for p in part), [])
        run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                *args,
                "-filter_complex",
                f"hstack=inputs={len(part)}" if len(part) > 1 else "null",
                str(d / f"_review/frames_{n // 8 + 1}.jpg"),
            ]
        )
        print(
            f"_review/frames_{n // 8 + 1}.jpg：",
            ", ".join(f"{t:g}s" for t in ts[n : n + 8]),
        )
    shutil.rmtree(tmp)


def cmd_finish(name):
    d = ep(name)
    out = d / "renders/final.mp4"
    run(
        [
            "taskpolicy",
            "-b",
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(d / "renders/draft.mp4"),
            "-filter_complex",
            "[0:v]setpts=PTS/1.2[v];[0:a]atempo=1.2[a]",
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-r",
            "24",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-color_range",
            "tv",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            str(out),
        ]
    )
    p = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=color_transfer",
            "-of",
            "json",
            str(out),
        ],
        capture_output=True,
        text=True,
    ).stdout
    info = json.loads(p)
    tr = {s.get("color_transfer") for s in info["streams"]} - {None}
    sec = float(info["format"]["duration"])
    print(f"final.mp4 {sec:.1f} 秒，color_transfer={tr}")
    if tr != {"bt709"} or not 20 <= sec <= 75:
        sys.exit("❌ 色彩不是 bt709 或長度不在 20～75 秒")


def cmd_relisten(name):
    d = ep(name)
    f = d / "renders/final.mp4"
    html = (d / "index.html").read_text()
    say = {k: s for k, s, _ in json.load(open(d / "lines.json"))}
    tmp = d / "_review/rl.wav"
    bad = []
    for k, st, du in re.findall(
        r'<audio id="a-(c\d\d)" data-start="([\d.]+)" data-duration="([\d.]+)"', html
    ):
        st, du = float(st), float(du)
        last = ""
        for a, b in [(0.3, 0.6), (0.5, 1.0), (0.15, 0.4), (0, 0.2)]:
            run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-ss",
                    f"{max(0, st / 1.2 - a):.2f}",
                    "-i",
                    str(f),
                    "-t",
                    f"{du / 1.2 + b:.2f}",
                    "-vn",
                    "-ac",
                    "1",
                    "-ar",
                    "16000",
                    str(tmp),
                ]
            )
            r = subprocess.run(
                ["taskpolicy", "-b", *SAY, str(tmp), say[k], "--model", "large-v3"],
                capture_output=True,
                text=True,
                stdin=subprocess.DEVNULL,
            )
            last = ([l for l in r.stdout.splitlines() if l.strip()] or ["(無輸出)"])[-1]
            if "沒有確定" in last:
                break
        ok = "沒有確定" in last
        print(k, "✅" if ok else "🔴", last[:140])
        if not ok:
            bad.append(k)
    tmp.unlink(missing_ok=True)
    if bad:
        sys.exit(f"❌ 沒過：{' '.join(bad)}（先判斷是不是 TTS 替代字造成的誤報）")


def cmd_suggest(words):
    for w in words:
        u = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(dict(client="firefox", ds="yt", hl="zh-TW", q=w))
        print(w, "→", "、".join(json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))[1]))


def yt_token():
    c = json.load(open(REPO / "config/youtube_oauth_lien.json"))
    d = urllib.parse.urlencode(
        dict(
            client_id=c["client_id"],
            client_secret=c["client_secret"],
            refresh_token=c["refresh_token"],
            grant_type="refresh_token",
        )
    ).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d))[
        "access_token"
    ]


def yt(path, tok, method="GET", body=None):
    req = urllib.request.Request(
        "https://www.googleapis.com/youtube/v3/" + path,
        method=method,
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"},
        data=json.dumps(body).encode() if body else None,
    )
    return json.load(urllib.request.urlopen(req))


def taken_dates():
    """台灣日期 → 那天已經有的發布（YT 已公開／已排程＋IG 連老闆排程）。"""
    tz = datetime.timezone(datetime.timedelta(hours=8))
    tok = yt_token()
    ids = [
        i["contentDetails"]["videoId"]
        for i in yt(
            f"playlistItems?part=contentDetails&maxResults=50&playlistId={CHANNEL_UPLOADS}",
            tok,
        )["items"]
    ]
    days = {}
    for v in yt("videos?part=status,snippet&id=" + ",".join(ids), tok)["items"]:
        s = v["status"]
        at = s.get("publishAt") or (
            v["snippet"]["publishedAt"] if s["privacyStatus"] == "public" else None
        )
        if at:
            day = (
                datetime.datetime.fromisoformat(at.replace("Z", "+00:00"))
                .astimezone(tz)
                .date()
            )
            days.setdefault(day, []).append("YT " + v["snippet"]["title"][:20])
    q = json.loads((Path.home() / "liam-workspace/ig_schedule/queue.json").read_text())
    for it in q if isinstance(q, list) else q.get("items", []):
        if it.get("status") in ("pending", "published") and not it.get("acct"):
            day = datetime.datetime.fromisoformat(it["at"]).astimezone(tz).date()
            days.setdefault(day, []).append("IG " + Path(it.get("video", "")).stem[:20])
    return days


def cmd_slot(quiet=False):
    """至少 48 小時後、當天與前一天都沒有連老闆的發布。"""
    tz = datetime.timezone(datetime.timedelta(hours=8))
    days = taken_dates()
    now = datetime.datetime.now(tz)
    d = (now + datetime.timedelta(hours=48)).date()
    if datetime.datetime.combine(d, datetime.time(18), tz) < now + datetime.timedelta(
        hours=48
    ):
        d += datetime.timedelta(days=1)
    while d in days or d - datetime.timedelta(days=1) in days:
        d += datetime.timedelta(days=1)
    if not quiet:
        for k in sorted(x for x in days if x >= now.date()):
            print(k, "；".join(days[k]))
        print("下一個可發：", d)
    return d


def line(text):
    r = subprocess.run(
        [
            str(Path.home() / "bin/gh"),
            "workflow",
            "run",
            "line_notify.yml",
            "-f",
            f"text={text}",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    print("LINE", "已送出" if r.returncode == 0 else "失敗：" + r.stderr.strip())


SUBJECT_GAP, ASSET_GAP = 14, 30


def overlap_problems(name, day):
    """同主角 14 天內、同一份 Commons 素材 30 天內，不可跟別集重複（12-27 Lien 定）。"""
    me = json.loads((ep(name) / "meta.json").read_text())
    subj = set(me.get("subject") or [])
    if not subj:
        return ["meta.json 沒寫 subject（這集的主角，例：[\"透抽\", \"小卷\"]）"]
    mine = {
        v["page"]
        for v in json.loads((ep(name) / "credits.json").read_text()).values()
        if v.get("page")
    }
    out = []
    for m in sorted(HF.glob("*/meta.json")):
        o = json.loads(m.read_text())
        if m.parent.name == name or not o.get("publish_at") or o.get("cancelled"):
            continue
        gap = abs((datetime.date.fromisoformat(o["publish_at"][:10]) - day).days)
        both = subj & set(o.get("subject") or [])
        if both and gap < SUBJECT_GAP:
            out.append(f"{m.parent.name}（{o['publish_at'][:10]}）主角也是 {'、'.join(both)}，要隔 {SUBJECT_GAP} 天以上")
        cf = m.parent / "credits.json"
        if gap < ASSET_GAP and cf.exists():
            same = mine & {v.get("page") for v in json.loads(cf.read_text()).values()}
            for p in same:
                out.append(f"{m.parent.name}（{o['publish_at'][:10]}）用過同一份素材：{urllib.parse.unquote(p.rsplit('/', 1)[-1])}")
    return out


def cmd_check(name, day):
    probs = overlap_problems(name, datetime.date.fromisoformat(day))
    print("\n".join("❌ " + p for p in probs) or f"✅ {name} 排 {day}：主角與素材都沒跟別集撞")
    if probs:
        sys.exit(1)


def cmd_publish(name, day):
    d = ep(name)
    meta = json.loads((d / "meta.json").read_text())
    if meta.get("video_id"):
        sys.exit(f"❌ {name} 已上傳過（{meta['video_id']}），不要再傳")
    day = datetime.date.fromisoformat(day)
    if day in taken_dates():
        sys.exit(f"❌ {day} 已經有別的發布")
    probs = overlap_problems(name, day)
    if probs:
        sys.exit("❌ 跟別集撞了：\n" + "\n".join(probs))
    final, cap = d / "renders/final.mp4", d / "發文案.md"
    title = re.search(r"\*\*標題\*\*\s*\n+\s*(.+)", cap.read_text()).group(1).strip()
    if len(title) > 30:
        sys.exit(f"❌ 標題 {len(title)} 字，超過 30")
    tags = re.findall(r"#\w+", cap.read_text())
    if len(set(tags)) > 15:
        sys.exit(f"❌ hashtag {len(set(tags))} 個，超過 15")
    at = f"{day} 18:00"
    r = subprocess.run(
        [
            "python3",
            "tools/yt_upload.py",
            str(final),
            "--desc",
            str(cap),
            "--at",
            at,
            "--profile",
            "lien",
            "--no-thumb",
        ],
        cwd=REPO,
        input="y\n",
        capture_output=True,
        text=True,
    )
    print(r.stdout[-600:])
    m = re.search(r"youtu\.be/([\w-]{11})", r.stdout)
    if not m:
        sys.exit("❌ YT 上傳沒有成功：" + r.stderr[-400:])
    meta.update(video_id=m.group(1), publish_at=at)
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    tok = yt_token()
    for _ in range(40):
        v = yt(
            f"videos?part=status,processingDetails,contentDetails&id={m.group(1)}", tok
        )["items"][0]
        if v["processingDetails"]["processingStatus"] != "processing":
            break
        time.sleep(15)
    st = (
        v["processingDetails"]["processingStatus"],
        v["status"]["privacyStatus"],
        v["status"].get("publishAt"),
    )
    print("YT 驗收：", st, v["contentDetails"]["duration"])
    if st[0] != "succeeded" or st[1] != "private" or not st[2]:
        line(f"🔴 海鮮冷知識 {name} 上傳 YT 後驗收沒過：{st}，IG 沒排。")
        sys.exit("❌ YT 驗收沒過")
    r = subprocess.run(
        [
            "python3",
            "instagram/reel_schedule.py",
            "add",
            str(final),
            str(cap),
            at,
            "--yes",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    print(r.stdout[-400:])
    ig = re.search(r"已排程 (\w{8})", r.stdout)
    if not ig:
        line(f"🟡 海鮮冷知識 {name} YT 已排 {at}，但 IG 沒排成功，等你開對話處理。")
        sys.exit("❌ IG 排程失敗：" + r.stderr[-400:])
    meta["ig_id"] = ig.group(1)
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    p = subprocess.run(
        ["python3", "instagram/reel_schedule.py", "probe", ig.group(1)],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    print(p.stdout[-300:])
    ok_ig = "轉檔完成" in p.stdout
    line(
        f"🐟 海鮮冷知識已排程：{title}\n{at} 公開（YT＋IG＋FB）\nhttps://youtu.be/{m.group(1)}"
        + ("" if ok_ig else "\n⚠️ IG 試轉檔沒過，可能發不出去")
        + f"\n要撤就跟我說「撤掉 {name}」"
    )
    print(f"✅ {name} 排好 {at}：YT {m.group(1)}、IG {ig.group(1)}")


def cmd_cancel(name):
    d = ep(name)
    meta = json.loads((d / "meta.json").read_text())
    if meta.get("video_id"):
        tok = yt_token()
        v = yt(f"videos?part=status&id={meta['video_id']}", tok)["items"][0]
        if v["status"]["privacyStatus"] == "public":
            print("⚠️ YT 已經公開了，改成私人")
        yt(
            "videos?part=status",
            tok,
            "PUT",
            {
                "id": meta["video_id"],
                "status": {
                    "privacyStatus": "private",
                    "publishAt": None,
                    "selfDeclaredMadeForKids": False,
                },
            },
        )
        print(
            "YT",
            meta["video_id"],
            "→",
            yt(f"videos?part=status&id={meta['video_id']}", tok)["items"][0]["status"],
        )
    if meta.get("ig_id"):
        subprocess.run(
            ["python3", "instagram/reel_schedule.py", "cancel", meta["ig_id"]], cwd=REPO
        )
    meta["cancelled"] = datetime.datetime.now().isoformat(timespec="minutes")
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))


def cmd_cleanup(name):
    d = ep(name)
    if not json.loads((d / "meta.json").read_text()).get("ig_id"):
        sys.exit("❌ 還沒排程完成，不清")
    for p in [d / "renders", d / "raw", d / "_review"]:
        if p.exists():
            run(["trash", str(p)])
    print(
        "✅ 已把 renders／raw／_review 移到垃圾桶（assets、發文案、事實表、程式留著）"
    )


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    c = a[0]
    if c == "new" and len(a) == 2:
        cmd_new(a[1])
    elif c == "commons" and len(a) == 3:
        cmd_commons(a[1], a[2])
    elif c == "get" and len(a) >= 3:
        cmd_get(a[1], a[2:])
    elif c == "durations" and len(a) == 2:
        cmd_durations(a[1])
    elif c == "frames" and len(a) >= 2:
        cmd_frames(a[1], a[2:])
    elif c == "finish" and len(a) == 2:
        cmd_finish(a[1])
    elif c == "relisten" and len(a) == 2:
        cmd_relisten(a[1])
    elif c == "suggest" and len(a) >= 2:
        cmd_suggest(a[1:])
    elif c == "slot":
        cmd_slot()
    elif c == "check" and len(a) == 3:
        cmd_check(a[1], a[2])
    elif c == "publish" and len(a) == 3:
        cmd_publish(a[1], a[2])
    elif c == "cancel" and len(a) == 2:
        cmd_cancel(a[1])
    elif c == "cleanup" and len(a) == 2:
        cmd_cleanup(a[1])
    else:
        sys.exit(__doc__)
