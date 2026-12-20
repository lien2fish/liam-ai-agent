#!/usr/bin/env python3
"""金錢怪物 FB 粉專試跑：每天把一支 YouTube 上已破 1,000 觀看的 Shorts 發成 FB Reels，YouTube 連結放第一則留言。

2026-12-20 Lien 同意試 4 週（每天最多 1 則，只發已破 1,000 觀看的 Shorts）。
⚠️ FB 發出去 API 刪不掉：發之前先寫狀態檔，任何錯誤不重試、推 LINE。

設定（不進版控）：config/moneymonster_fb.json  {"page_id": "..."}；user token 共用 config/instagram_config.json
用法：
    python3 finance_shorts/fb_reels.py post [--dry-run]   # 發一則（排程每天呼叫）
    python3 finance_shorts/fb_reels.py install            # 裝本機排程（每天 20:07）
    python3 finance_shorts/fb_reels.py uninstall
"""
import datetime, json, os, plistlib, re, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
import publish

CFG = REPO / "config" / "moneymonster_fb.json"
QUEUE = ROOT / "fb_queue"  # Shorts 上傳後原檔搬來這裡，檔名＝YouTube 影片 ID；YouTube 擋下載，只能用自己的原檔
KEEP_DAYS = 30  # 超過這麼久還沒破 1,000 觀看就丟掉
STATE = ROOT / "fb_posted.json"
GRAPH = "https://graph.facebook.com/v19.0"
TW = datetime.timezone(datetime.timedelta(hours=8))
MIN_VIEWS = 1000
TRIAL_END = datetime.date(2027, 1, 20)  # 4 週試跑，到期自動停並通知
CHANNEL = "https://www.youtube.com/@moneymonster-world"
LABEL = "com.lien.moneymonster.fb"
APP = Path.home() / "Applications/MoneyMonsterFB.app"
PLIST = Path.home() / f"Library/LaunchAgents/{LABEL}.plist"
LOG = Path.home() / "Library/Logs/moneymonster/fb_reels.log"
HOUR, MINUTE = 20, 7


def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.now(TW):%Y-%m-%d %H:%M:%S} {msg}\n")
    print(msg, flush=True)


def yt(url):
    h = {"Authorization": "Bearer " + publish.token()}
    return json.load(
        urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60)
    )


def fb_get(path, **p):
    return json.load(
        urllib.request.urlopen(
            f"{GRAPH}/{path}?" + urllib.parse.urlencode(p), timeout=60
        )
    )


def fb_post(path, **p):
    req = urllib.request.Request(
        f"{GRAPH}/{path}", data=urllib.parse.urlencode(p).encode(), method="POST"
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {e.read().decode()[:300]}")


def seconds(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d)
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1)))


def candidates(done):
    up = yt(
        "https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true"
    )["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], ""
    while True:
        r = yt(
            f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={up}"
            + (f"&pageToken={tok}" if tok else "")
        )
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    out = []
    cutoff = (
        datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=2)
    ).isoformat()
    for i in range(0, len(ids), 50):
        r = yt(
            "https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,status,statistics&id="
            + ",".join(ids[i : i + 50])
        )
        for v in r["items"]:
            if (
                v["status"]["privacyStatus"] == "public"
                and seconds(v["contentDetails"]["duration"]) <= 180
                and int(v["statistics"].get("viewCount", 0)) >= MIN_VIEWS
                and v["id"] not in done
                and v["snippet"]["publishedAt"] < cutoff
                and (QUEUE / f"{v['id']}.mp4").exists()
            ):
                out.append(v)
    return sorted(out, key=lambda v: -int(v["statistics"]["viewCount"]))


def caption(v, link):
    desc = v["snippet"]["description"]
    summary = desc.split("\n\n")[0].strip()
    if len(summary) > 220:
        summary = summary[:220].rsplit("。", 1)[0] + "。"
    tags = [t for t in re.findall(r"#(\w+)", desc) if t.lower() != "shorts"][:4]
    return (
        f"{v['snippet']['title']}\n\n{summary}\n\n完整說明和資料來源在 YouTube「金錢怪物」：\n{link}\n"
        "資訊整理，非投資建議。旁白為 AI 合成語音。\n\n"
        + " ".join(f"#{t}" for t in tags)
    )


def link_for(v):
    m = re.search(r"▶ 完整版：.*\n(https://youtu\.be/\S+)", v["snippet"]["description"])
    if m:
        return f"▶ 完整版長片：{m.group(1)}"
    return f"▶ 這支在 YouTube：https://youtu.be/{v['id']}\n更多錢的大小事：{CHANNEL}"


def page_token(cfg):
    """user token 跟連老闆共用 config/instagram_config.json 那把（ig_reauth.py 會更新），這裡不另存金鑰。"""
    user = json.loads((REPO / "config" / "instagram_config.json").read_text())["long_lived_user_token"]
    return fb_get(cfg["page_id"], fields="access_token", access_token=user)["access_token"]


def upload(cfg, pt, path, text):
    pid = cfg["page_id"]
    vid = fb_post(f"{pid}/video_reels", upload_phase="start", access_token=pt)[
        "video_id"
    ]
    size = path.stat().st_size
    req = urllib.request.Request(
        f"https://rupload.facebook.com/video-upload/v19.0/{vid}",
        data=path.read_bytes(),
        method="POST",
        headers={"Authorization": f"OAuth {pt}", "offset": "0", "file_size": str(size)},
    )
    if not json.load(urllib.request.urlopen(req, timeout=300)).get("success"):
        raise RuntimeError("FB 上傳影片失敗")
    fb_post(
        f"{pid}/video_reels",
        upload_phase="finish",
        video_id=vid,
        video_state="PUBLISHED",
        description=text,
        access_token=pt,
    )
    for _ in range(60):
        time.sleep(5)
        st = fb_get(vid, fields="status,permalink_url,post_id", access_token=pt)
        vs = st["status"].get("video_status")
        if vs == "error":
            raise RuntimeError(f"FB 處理失敗：{st['status']}")
        if vs == "ready":
            return vid, st
    raise RuntimeError("FB 處理逾時（5 分鐘）")


def notify(text):
    try:
        publish.line(text)
    except Exception as e:
        log(f"LINE 失敗：{e}")


def post(dry_run=False):
    state = json.loads(STATE.read_text()) if STATE.exists() else {"posted": []}
    today = datetime.datetime.now(TW).date()
    if today > TRIAL_END:
        if not state.get("trial_end_notified"):
            state["trial_end_notified"] = True
            STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1))
            notify(
                "📋 金錢怪物 FB 粉專 4 週試跑到期，已自動停止發文。要不要繼續，等你開對話看數據決定。"
            )
        log("試跑已到期，不發")
        return
    for f in QUEUE.glob("*.mp4"):
        if time.time() - f.stat().st_mtime > KEEP_DAYS * 86400:
            subprocess.run(["trash", str(f)])
            log(f"{f.name} 放了 {KEEP_DAYS} 天沒破 {MIN_VIEWS:,} 觀看，丟掉")
    if any(p["date"] == str(today) for p in state["posted"]):
        log("今天已發過")
        return
    done = {p["yt"] for p in state["posted"]}
    cands = candidates(done)
    if not cands:
        log("沒有新的已破 1,000 觀看 Shorts 可發")
        return
    v = cands[0]
    comment = link_for(v)
    text = caption(v, comment.split('：', 1)[1].split()[0])
    log(
        f"選中 {v['id']} {v['snippet']['title']}（{v['statistics']['viewCount']} 觀看）"
    )
    if dry_run:
        print("\n--- 貼文 ---\n" + text + "\n--- 第一則留言 ---\n" + comment)
        return
    cfg = json.loads(CFG.read_text())
    pt = page_token(cfg)
    out = QUEUE / f"{v['id']}.mp4"
    # 先記下「要發這支」，發到一半出錯也不會隔天重發同一支
    state["posted"].append({"date": str(today), "yt": v["id"], "fb": None})
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1))
    try:
        fb_vid, st = upload(cfg, pt, out, text)
        # 留言要 pages_manage_engagement（需 Meta App Review，12-21 實測被拒），連結先放主文
    except Exception as e:
        log(f"❌ {e}")
        notify(f"🔴 金錢怪物 FB 發文失敗（{v['snippet']['title'][:20]}）：{str(e)[:150]}。不會自動重試。")
        raise
    subprocess.run(["trash", str(out)])
    link = st.get("permalink_url") or ""
    link = link if link.startswith("http") else "https://www.facebook.com" + link
    state["posted"][-1].update({"fb": fb_vid, "url": link})
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1))
    log(f"✅ 已發 FB：{link}")


def install():
    APP.parent.mkdir(parents=True, exist_ok=True)
    script = (
        'try\n do shell script "/usr/bin/python3 " & quoted form of "%s" & " post >> " & quoted form of "%s"'
        ' & " 2>&1"\nend try' % (Path(__file__).resolve(), LOG)
    )
    subprocess.run(["osacompile", "-o", str(APP), "-e", script], check=True)
    PLIST.write_bytes(
        plistlib.dumps(
            {
                "Label": LABEL,
                "ProgramArguments": [str(APP / "Contents/MacOS/applet")],
                "WorkingDirectory": str(REPO),
                "StartCalendarInterval": {"Hour": HOUR, "Minute": MINUTE},
                "StandardOutPath": str(LOG),
                "StandardErrorPath": str(LOG),
            }
        )
    )
    dom = f"gui/{os.getuid()}"
    subprocess.run(["launchctl", "bootout", f"{dom}/{LABEL}"], capture_output=True)
    subprocess.run(["launchctl", "bootstrap", dom, str(PLIST)], check=True)
    print(f"✅ 已裝：每天 {HOUR:02d}:{MINUTE:02d} 發一則，試跑到 {TRIAL_END}")


def uninstall():
    subprocess.run(
        ["launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}"], capture_output=True
    )
    PLIST.unlink(missing_ok=True)
    print("已停掉 FB 排程")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "post"
    {
        "post": lambda: post("--dry-run" in sys.argv),
        "install": install,
        "uninstall": uninstall,
    }[cmd]()
