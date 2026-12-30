#!/usr/bin/env python3
"""金錢怪物 FB 粉專同步：YouTube 公開後，長片與 Shorts 都發到 FB 粉專，YouTube 連結放主文。

2026-12-20 Lien 同意試 4 週（原本每天最多 1 則、只發破 1,000 觀看的 Shorts）。
2026-12-28 Lien 改「全部同步發」：每天 19:17（YouTube 18:55 公開後）把已公開、還沒發過的全部發出，
一輪最多 MAX_PER_RUN 支（安全上限）。
2026-12-29 Lien：照 YouTube 當天公開的同步發就好，SYNC_FROM 之前公開的舊片不補發。≤90 秒直式走 Reels，其餘（長片）走粉專一般影片。
⚠️ FB 發出去 API 刪不掉：發之前先寫狀態檔，任何錯誤不重試、推 LINE。

設定（不進版控）：config/moneymonster_fb.json  {"page_id": "..."}；user token 共用 config/instagram_config.json
用法：
    python3 finance_shorts/fb_reels.py post [--dry-run]   # 發一則（排程每天呼叫）
    python3 finance_shorts/fb_reels.py install            # 裝本機排程（每天 19:17）
    python3 finance_shorts/fb_reels.py uninstall
"""
import datetime, json, os, plistlib, re, shutil, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
import publish

CFG = REPO / "config" / "moneymonster_fb.json"
QUEUE = ROOT / "fb_queue"  # publish.py 上傳後原檔複製來這裡，檔名＝YouTube 影片 ID；YouTube 擋下載，只能用自己的原檔
KEEP_DAYS = 30  # 放這麼久還沒發（例如 YouTube 撤掉沒公開）就丟掉
MAX_PER_RUN = 3  # 安全上限；YouTube 一天通常只公開 1～2 支
SYNC_FROM = datetime.date(2026, 12, 29)  # 12-29 Lien：照 YouTube 當天同步，之前公開的舊片不補發
REELS_MAX = 90  # FB Reels API 上限 90 秒
STATE = ROOT / "fb_posted.json"
GRAPH = "https://graph.facebook.com/v19.0"
TW = datetime.timezone(datetime.timedelta(hours=8))
TRIAL_END = datetime.date(2027, 1, 20)  # 4 週試跑，到期自動停並通知
CHANNEL = "https://www.youtube.com/@moneymonster-world"
LABEL = "com.lien.moneymonster.fb"
APP = Path.home() / "Applications/MoneyMonsterFB.app"
PLIST = Path.home() / f"Library/LaunchAgents/{LABEL}.plist"
LOG = Path.home() / "Library/Logs/moneymonster/fb_reels.log"
HOUR, MINUTE = 19, 17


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
    return fb_post_url(f"{GRAPH}/{path}", **p)


def fb_post_url(url, **p):
    req = urllib.request.Request(
        url, data=urllib.parse.urlencode(p).encode(), method="POST"
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {e.read().decode()[:300]}")


def seconds(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d)
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1)))


def tw_date(iso):
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(TW).date()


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
    out, stale = [], set()
    for i in range(0, len(ids), 50):
        r = yt(
            "https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,status,statistics&id="
            + ",".join(ids[i : i + 50])
        )
        for v in r["items"]:
            if (
                v["status"]["privacyStatus"] == "public"
                and v["id"] not in done
                and (QUEUE / f"{v['id']}.mp4").exists()
            ):
                if tw_date(v["snippet"]["publishedAt"]) >= SYNC_FROM:
                    out.append(v)
                else:
                    stale.add(v["id"])
    return sorted(out, key=lambda v: v["snippet"]["publishedAt"]), stale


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
    if seconds(v["contentDetails"]["duration"]) > 180:
        return f"▶ YouTube 完整版（含章節與資料來源）：https://youtu.be/{v['id']}"
    m = re.search(r"▶ 完整版：.*\n(https://youtu\.be/\S+)", v["snippet"]["description"])
    if m:
        return f"▶ 完整版長片：{m.group(1)}"
    return f"▶ 這支在 YouTube：https://youtu.be/{v['id']}\n更多錢的大小事：{CHANNEL}"


def page_token(cfg):
    """user token 跟連老闆共用 config/instagram_config.json 那把（ig_reauth.py 會更新），這裡不另存金鑰。"""
    user = json.loads((REPO / "config" / "instagram_config.json").read_text())["long_lived_user_token"]
    return fb_get(cfg["page_id"], fields="access_token", access_token=user)["access_token"]


def upload(cfg, pt, path, text, on_id):
    pid = cfg["page_id"]
    vid = fb_post(f"{pid}/video_reels", upload_phase="start", access_token=pt)[
        "video_id"
    ]
    on_id(vid)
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


def is_reel(path):
    w, h, dur = subprocess.run(
        [shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe", "-v", "error", "-select_streams", "v",
         "-show_entries", "stream=width,height:format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True,
    ).stdout.split()
    return int(h) > int(w) and float(dur) <= REELS_MAX


def multipart(fields, chunk):
    b = "----mm" + os.urandom(8).hex()
    out = b""
    for k, v in fields.items():
        out += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    out += (
        f'--{b}\r\nContent-Disposition: form-data; name="video_file_chunk"; filename="chunk"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode() + chunk + f"\r\n--{b}--\r\n".encode()
    return out, f"multipart/form-data; boundary={b}"


def upload_video(cfg, pt, path, title, text, on_id):
    """長片（或超過 90 秒的 Short）走粉專一般影片：分段上傳。"""
    base = f"https://graph-video.facebook.com/v19.0/{cfg['page_id']}/videos"
    size = path.stat().st_size
    s = fb_post_url(base, upload_phase="start", file_size=size, access_token=pt)
    sid, vid = s["upload_session_id"], s["video_id"]
    on_id(vid)
    start, end = int(s["start_offset"]), int(s["end_offset"])
    with open(path, "rb") as f:
        while start < end:
            f.seek(start)
            body, ctype = multipart(
                {"upload_phase": "transfer", "upload_session_id": sid,
                 "start_offset": start, "access_token": pt},
                f.read(end - start),
            )
            # 12-30 勞保長片傳到一半 FB 回 503：同一段重傳是安全的（finish 之前不會公開），5xx／斷線重試 3 次
            for attempt in range(4):
                req = urllib.request.Request(base, data=body, method="POST", headers={"Content-Type": ctype})
                try:
                    r = json.load(urllib.request.urlopen(req, timeout=300))
                    break
                except urllib.error.HTTPError as e:
                    if e.code < 500 or attempt == 3:
                        raise RuntimeError(f"HTTP {e.code} {e.read().decode()[:300]}")
                except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                    if attempt == 3:
                        raise RuntimeError(f"FB 分段上傳斷線：{e}")
                log(f"分段上傳 offset {start} 失敗，{30 * (attempt + 1)} 秒後重試")
                time.sleep(30 * (attempt + 1))
            nxt = int(r["start_offset"])
            if nxt <= start:
                raise RuntimeError(f"FB 分段上傳卡在 offset {start}")
            start, end = nxt, int(r["end_offset"])
    if start != size:
        raise RuntimeError(f"FB 分段上傳結束在 {start}，檔案是 {size}")
    fb_post_url(base, upload_phase="finish", upload_session_id=sid, title=title,
                description=text, published="true", access_token=pt)
    for _ in range(120):
        time.sleep(10)
        st = fb_get(vid, fields="status,permalink_url", access_token=pt)
        vs = st["status"].get("video_status")
        if vs == "error":
            raise RuntimeError(f"FB 處理失敗：{st['status']}")
        if vs == "ready":
            return vid, st
    raise RuntimeError("FB 處理逾時（20 分鐘）")


def notify(text):
    try:
        publish.line(text)
    except Exception as e:
        log(f"LINE 失敗：{e}")


def post(dry_run=False):
    import fcntl

    lock = open(QUEUE.parent / ".fb_reels.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("另一個 fb_reels 正在跑，這次跳過")
        return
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
    done = {p["yt"] for p in state["posted"]}
    cands, stale = candidates(done)
    ready = {v["id"] for v in cands}
    for f in QUEUE.glob("*.mp4"):
        if not dry_run and f.stem in stale:
            subprocess.run(["trash", str(f)])
            log(f"{f.name} 在 {SYNC_FROM} 前就公開了，不補發，丟掉")
            continue
        if (not dry_run and f.stem not in ready
                and time.time() - f.stat().st_mtime > KEEP_DAYS * 86400):
            subprocess.run(["trash", str(f)])
            log(f"{f.name} 放了 {KEEP_DAYS} 天都沒公開，丟掉")
    if not cands:
        log("沒有新公開的影片要發")
        return
    if len(cands) > MAX_PER_RUN:
        log(f"有 {len(cands)} 支待發，這輪先發最早公開的 {MAX_PER_RUN} 支")
    cfg = None if dry_run else json.loads(CFG.read_text())
    pt = None if dry_run else page_token(cfg)
    for v in cands[:MAX_PER_RUN]:
        out = QUEUE / f"{v['id']}.mp4"
        comment = link_for(v)
        text = caption(v, comment.split("：", 1)[1].split()[0])
        if dry_run:
            log(f"選中 {v['id']} {v['snippet']['title']}（{'Reels' if is_reel(out) else '一般影片'}）")
            print("\n--- 貼文 ---\n" + text)
            continue
        # 先記下「要發這支」，發到一半出錯也不會下一輪重發同一支
        state["posted"].append({"date": str(today), "yt": v["id"], "fb": None})
        STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1))

        def on_id(fid):
            state["posted"][-1]["fb"] = fid
            STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1))

        try:
            reel = is_reel(out)
            log(f"選中 {v['id']} {v['snippet']['title']}（{'Reels' if reel else '一般影片'}）")
            if reel:
                fb_vid, st = upload(cfg, pt, out, text, on_id)
            else:
                fb_vid, st = upload_video(cfg, pt, out, v["snippet"]["title"], text, on_id)
        except Exception as e:
            log(f"❌ {e}")
            notify(f"🔴 金錢怪物 FB 發文失敗（{v['snippet']['title'][:20]}）：{str(e)[:150]}。不會自動重試，這輪其餘的也先停。")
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
    print(f"✅ 已裝：每天 {HOUR:02d}:{MINUTE:02d} 同步已公開的影片，試跑到 {TRIAL_END}")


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
