#!/usr/bin/env python3
"""金錢怪物每週數據：留存、10% 處留存、流量來源、搜尋詞、合作夥伴計畫進度，經 GitHub 寄 Email 給 Lien。

用法：python3 finance_shorts/weekly_stats.py [--dry-run]
排程：auto_shorts.py 週一那輪開工前呼叫（同一週只寄一次）。2026-12-20 Lien 同意。
"""
import datetime, json, re, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish

GH = str(Path.home() / "bin/gh")
TW = datetime.timezone(datetime.timedelta(hours=8))
H = {"Authorization": "Bearer " + publish.token()}


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))


def report(start, end, **p):
    q = {"ids": "channel==MINE", "startDate": str(start), "endDate": str(end), **p}
    try:
        return get("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q)).get("rows") or []
    except urllib.error.HTTPError:
        return []


def seconds(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d)
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1)))


def videos():
    ch = get("https://www.googleapis.com/youtube/v3/channels?part=statistics,contentDetails&mine=true")["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], ""
    while True:
        r = get(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={up}"
                + (f"&pageToken={tok}" if tok else ""))
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    out = {}
    for i in range(0, len(ids), 50):
        r = get("https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,status&id=" + ",".join(ids[i:i + 50]))
        for v in r["items"]:
            if v["status"]["privacyStatus"] == "public":
                out[v["id"]] = {"title": v["snippet"]["title"], "pub": v["snippet"]["publishedAt"][:10],
                                "short": seconds(v["contentDetails"]["duration"]) <= 180}
    return ch["statistics"], out


def main(dry_run=False):
    end = datetime.datetime.now(TW).date() - datetime.timedelta(days=3)  # 後台數據約晚 2～3 天
    w0, p0 = end - datetime.timedelta(days=6), end - datetime.timedelta(days=13)
    stats, vids = videos()
    lines = [f"金錢怪物週報（{w0}～{end}，後台數據約晚 3 天）", ""]

    def totals(a, b):
        rows = report(a, b, metrics="views,estimatedMinutesWatched,subscribersGained,subscribersLost", dimensions="creatorContentType")
        t = {r[0]: r[1:] for r in rows}
        sh, lo = t.get("shorts", [0, 0, 0, 0]), t.get("videoOnDemand", [0, 0, 0, 0])
        subs = sum(r[3] - r[4] for r in rows)
        return sh[0], lo[0], lo[1] / 60, subs

    now, prev = totals(w0, end), totals(p0, w0 - datetime.timedelta(days=1))
    lines += ["■ 本週 vs 上週",
              f"・Shorts 觀看 {now[0]:,}（上週 {prev[0]:,}）",
              f"・長片觀看 {now[1]:,}（上週 {prev[1]:,}），長片觀看時數 {now[2]:.1f} 小時（上週 {prev[2]:.1f}）",
              f"・淨增訂閱 {now[3]:+}（上週 {prev[3]:+}）", ""]

    long_h = sum(r[1] for r in report(end - datetime.timedelta(days=364), end, metrics="views,estimatedMinutesWatched",
                                      dimensions="creatorContentType") if r[0] == "videoOnDemand") / 60
    short_v = sum(r[1] for r in report(end - datetime.timedelta(days=89), end, metrics="views",
                                       dimensions="creatorContentType") if r[0] == "shorts")
    lines += ["■ 合作夥伴計畫進度（擇一）",
              f"・訂閱 {int(stats['subscriberCount']):,} / 1,000",
              f"・近 12 個月長片觀看時數 {long_h:,.0f} / 4,000 小時（含已轉私人的，實際以 Studio 為準）",
              f"・近 90 天 Shorts 觀看 {short_v:,} / 10,000,000", ""]

    per = {r[0]: r[1:] for r in report(w0, end, metrics="views,averageViewPercentage,subscribersGained",
                                         dimensions="video", sort="-views", maxResults=200)}
    since = str(end - datetime.timedelta(days=27))
    longs = [v for v, x in vids.items() if not x["short"] and (x["pub"] >= since or per.get(v, [0])[0] >= 20)]
    lines.append("■ 長片（近 4 週發布，或本週觀看 ≥20）")
    flags = []
    for v in sorted(longs, key=lambda v: -per.get(v, [0])[0]):
        vw, pct, sub = per.get(v, [0, 0, 0])
        ret = dict((round(a, 2), b) for a, b in report(vids[v]["pub"], end, metrics="audienceWatchRatio",
                                                         dimensions="elapsedVideoTimeRatio", filters=f"video=={v}"))
        r10 = ret.get(0.1)
        src = dict(report(vids[v]["pub"], end, metrics="views", dimensions="insightTrafficSourceType", filters=f"video=={v}"))
        tot = sum(src.values()) or 1
        search = src.get("YT_SEARCH", 0) / tot
        lines.append(f"・{vids[v]['title'][:28]}｜本週 {vw} 觀看｜看完 {pct:.0f}%｜10% 處留 "
                     + (f"{r10:.0%}" if r10 is not None else "—") + f"｜搜尋占 {search:.0%}")
        if r10 is not None and r10 < 0.55:
            flags.append(f"開場留不住（10% 處 {r10:.0%}）：{vids[v]['title'][:24]}")
        if tot >= 50 and search < 0.05:
            flags.append(f"幾乎沒有搜尋流量（{search:.0%}）：{vids[v]['title'][:24]}")
    lines.append("")

    shorts = [v for v in per if v in vids and vids[v]["short"]]
    lines.append("■ Shorts 本週前 5")
    for v in shorts[:5]:
        vw, pct, sub = per[v]
        lines.append(f"・{vids[v]['title'][:28]}｜{vw:,} 觀看｜看完 {pct:.0f}%｜+{sub} 訂閱")
    lines.append("")

    terms = report(end - datetime.timedelta(days=27), end, metrics="views", dimensions="insightTrafficSourceDetail",
                   filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults=15)
    lines += ["■ 近 4 週觀眾搜尋什麼找到我們", "・" + "、".join(f"{t}（{n}）" for t, n in terms) if terms else "・（沒有）", ""]
    lines += ["■ 要注意"] + ([f"・{f}" for f in flags] or ["・沒有"])
    body = "\n".join(lines)
    subject = f"📊 金錢怪物週報 {w0:%m/%d}～{end:%m/%d}"
    print(subject + "\n\n" + body)
    if not dry_run:
        workspace = Path.home() / "liam-workspace"
        if workspace.is_dir():
            import os
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
            from scripts.digest_mail import deliver
            os.environ.update(DIGEST_MODE="1", DIGEST_DIR=str(workspace / "digest"))
            subprocess.run(["bash", str(Path(__file__).resolve().parents[1] / "scripts/push_digest.sh"),
                            str(workspace), "check"], check=True)
            deliver("finance_shorts", subject, None, text=body, section="頻道")
            subprocess.run(["bash", str(Path(__file__).resolve().parents[1] / "scripts/push_digest.sh"),
                            str(workspace), "local"], check=True)
            print("✉️ 已加入每日彙整")
            return
        subprocess.run([GH, "workflow", "run", "mail_notify.yml", "-f", f"subject={subject}", "-f", f"body={body}"],
                       check=True, capture_output=True)
        print("✉️ 已交給 GitHub 寄出")


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
