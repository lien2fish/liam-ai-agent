"""把已上傳影片說明欄的「🎬 畫面影片」出處段改成精簡格式（2026-12-01 Lien：A 精簡＋已上傳的一起改）。

只動那一段：抓回 YouTube 現有說明欄，解析段內每行「・作者〈標題〉／授權／連結」，交給 publish.compact_credits 合併，其他文字一字不動。
標題、標籤、分類照抓回來的原樣送回，送完再抓一次比對。

用法：
  python3 finance_shorts/compact_desc.py            # 只列出會改哪幾支、字數變化（不送出）
  python3 finance_shorts/compact_desc.py --apply    # 實際更新
"""

import json
import sys
import urllib.request

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import publish  # noqa: E402

TOK = publish.token()
API = "https://www.googleapis.com/youtube/v3"


def call(method, url, body=None):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body else None,
        method=method,
        headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req))


def rebuild(desc):
    lines = desc.split("\n")
    try:
        i = next(k for k, ln in enumerate(lines) if ln.startswith("🎬 畫面影片"))
    except StopIteration:
        return None
    j = i + 1
    while j < len(lines) and lines[j].startswith("・"):
        j += 1
    old = lines[i + 1 : j]
    if not old or all("〈" not in ln for ln in old):
        return None  # 已經是精簡格式
    new = publish.compact_credits(old)
    if all("https://youtu.be/" in ln for ln in old):
        new = [ln.replace("（CC BY 3.0）", "：") for ln in new]
    return "\n".join(lines[: i + 1] + new + lines[j:])


def main(apply):
    up = call("GET", f"{API}/channels?part=contentDetails&mine=true")["items"][0][
        "contentDetails"
    ]["relatedPlaylists"]["uploads"]
    ids, page = [], ""
    while True:
        r = call(
            "GET",
            f"{API}/playlistItems?part=contentDetails&maxResults=50&playlistId={up}"
            + (f"&pageToken={page}" if page else ""),
        )
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        page = r.get("nextPageToken")
        if not page:
            break
    changed = 0
    for k in range(0, len(ids), 50):
        for v in call(
            "GET", f"{API}/videos?part=snippet&id=" + ",".join(ids[k : k + 50])
        )["items"]:
            sn = v["snippet"]
            new = rebuild(sn.get("description", ""))
            if new is None or new == sn["description"]:
                continue
            changed += 1
            print(
                f"{v['id']}  {len(sn['description'])} → {len(new)} 字  {sn['title'][:30]}"
            )
            if not apply:
                continue
            body = {
                k2: sn[k2]
                for k2 in (
                    "title",
                    "categoryId",
                    "tags",
                    "defaultLanguage",
                    "defaultAudioLanguage",
                )
                if k2 in sn
            }
            body["description"] = new
            call("PUT", f"{API}/videos?part=snippet", {"id": v["id"], "snippet": body})
            back = call("GET", f"{API}/videos?part=snippet&id={v['id']}")["items"][0][
                "snippet"
            ]
            ok = (
                back["description"] == new
                and back["title"] == sn["title"]
                and sorted(back.get("tags", [])) == sorted(sn.get("tags", []))
            )
            print("   ", "✅ 抓回比對一致" if ok else "⚠️ 抓回不一致，請人工確認")
    print(f"共 {changed} 支{'已更新' if apply else '會更新（加 --apply 才送出）'}")


if __name__ == "__main__":
    main("--apply" in sys.argv)
