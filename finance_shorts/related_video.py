#!/usr/bin/env python3
"""Shorts「相關影片」設定：用 Safari 背景跑 Studio 頁面的 JavaScript（不動滑鼠鍵盤）。

    python3 finance_shorts/related_video.py <Short ID> <長片 ID> [<Short ID> <長片 ID> ...]
    python3 finance_shorts/related_video.py --check <Short ID> ...
    python3 finance_shorts/related_video.py --queue      # 處理 related_queue.json：長片已公開的才設，設好就移出清單

官方 Data API 沒有這個欄位，只能走 Studio 網頁。前提：
  1. Safari 最前面的視窗目前分頁可以被換掉，且 Studio 已切到「金錢怪物」本人帳號
     （用「白開水」編輯者身分時選片視窗會是空的）
  2. Safari 設定 → 開發者 →「允許 Apple 事件中的 JavaScript」已開
長片要已經公開才選得到；超過 60 秒被當一般影片的 Short 沒有這個欄位。
每支設完會重新載入頁面讀回來核對。
"""

import subprocess, sys, time

FIELD = '(()=>{const t=document.body.innerText;const i=t.indexOf("相关视频");return i<0?"":t.slice(i+5,i+90).split("\\n")[0]})()'


def js(code):
    return subprocess.run(
        ["osascript", "-", code],
        input='on run argv\ntell application "Safari" to do JavaScript (item 1 of argv) in current tab of front window\nend run',
        capture_output=True,
        text=True,
    ).stdout.strip()


def wait(cond, sec=20):
    for _ in range(sec * 2):
        v = js(cond)
        if v and v not in ("false", "missing value"):
            return v
        time.sleep(0.5)
    return ""


def field(vid):
    """讀目前設定。頁面剛載入時會先顯示「无」，等 8 秒再認定真的沒設。"""
    subprocess.run(
        [
            "osascript",
            "-e",
            f'tell application "Safari" to set URL of current tab of front window to "https://studio.youtube.com/video/{vid}/edit"',
        ]
    )
    time.sleep(2)
    cur = wait(FIELD)
    for _ in range(16):
        if cur != "无":
            break
        time.sleep(0.5)
        cur = js(FIELD)
    return cur


def title_of(vid):
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
    import weekly_stats

    return weekly_stats.get(
        f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={vid}"
    )["items"][0]["snippet"]["title"]


def link(short, long):
    want = title_of(long)
    cur = field(short)
    if not cur:
        return f"❌ {short} 找不到相關影片欄位（頁面沒載入或不是 Short）"
    if cur == want:
        return f"⏭ {short} 已連到 {want}"
    js(
        'document.querySelector("#linked-video-editor-link ytcp-dropdown-trigger").click()'
    )
    wait('!!document.querySelector("ytcp-video-pick-dialog #search-yours")')
    time.sleep(1.5)
    js(
        f'(()=>{{const i=document.querySelector("ytcp-video-pick-dialog #search-yours");i.value="{long}";i.dispatchEvent(new Event("input",{{bubbles:true}}));return 1}})()'
    )
    card = wait(
        '(()=>{const c=document.querySelectorAll("ytcp-video-pick-dialog ytcp-entity-card");return c.length==1?c[0].innerText.split("\\n")[0]:""})()'
    )
    if card != want:
        return f"❌ {short} 選單搜不到 {long}（長片還沒公開？）"
    js('document.querySelector("ytcp-video-pick-dialog ytcp-entity-card").click()')
    time.sleep(1.5)
    js('document.querySelector("#save").click()')
    wait('document.querySelector("#save").hasAttribute("disabled")')
    got = field(short)
    return f"{'✅' if got == want else '❌'} {short} → {got}"


def safari(cmd):
    subprocess.run(["osascript", "-e", f'tell application "Safari" to {cmd}'])


def queue():
    import json, pathlib

    q = pathlib.Path(__file__).with_name("related_queue.json")
    todo = json.loads(q.read_text())
    sys.path.insert(0, str(q.parent))
    import weekly_stats

    ids = ",".join({t["long"] for t in todo})
    public = {
        i["id"]
        for i in weekly_stats.get(
            f"https://www.googleapis.com/youtube/v3/videos?part=status&id={ids}"
        )["items"]
        if i["status"]["privacyStatus"] == "public"
    }
    left, bad = [], 0
    for t in todo:
        if t["long"] not in public:
            print(f"⏳ {t['short']} 等 {t['long']} 公開")
            left.append(t)
            continue
        r = link(t["short"], t["long"])
        print(r, flush=True)
        if r.startswith("❌"):
            bad += 1
            left.append(t)
    q.write_text(json.dumps(left, ensure_ascii=False, indent=1) + "\n")
    return bad


def main(a):
    if a and a[0] == "--check":
        for v in a[1:]:
            print(v, field(v) or "（無欄位）")
    else:
        bad = 0
        for s, l in zip(a[::2], a[1::2]):
            r = link(s, l)
            bad += r.startswith("❌")
            print(r, flush=True)
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    a = sys.argv[1:]
    safari("tell front window to set current tab to (make new tab)")
    try:
        if a and a[0] == "--queue":
            sys.exit(1 if queue() else 0)
        main(a)
    finally:
        safari("close current tab of front window")
