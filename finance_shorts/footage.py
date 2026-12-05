"""YouTube 以外的背景影片來源（2026-12-01 Lien：素材來源要多一點，別一直用前面影片的素材）。

剪出來的片段跟 broll.py 一樣放 shared/broll/名稱.mp4、出處寫進 shared/broll/credits.json，
slides.py 與 publish.py 不用分辨來源。只收這兩種：

  commons  維基共享資源影片：授權名稱完整比對允許清單（公有領域、CC0、CC BY 2.0～4.0），不收 BY-SA、NC、ND
  nasa     NASA 影像庫：NASA 自製影像不受美國著作權保護；描述提到第三方版權（©、courtesy of…）就不收
  europeana  歐洲數位典藏（12-05 加）：只收 CC0、公有領域標示、CC BY（跟 commons 一樣不收 BY-SA、NC、ND），
             授權看每筆紀錄的 rights 網址；多是荷蘭影音研究院等機構的舊新聞片，適合歷史題
             金鑰：環境變數 EUROPEANA_KEY，沒設用官方示範金鑰 api2demo（測試用，量大要申請免費個人金鑰）

⛔ Mixkit 不收（12-01 Codex 審查後查證）：詳情頁的結構化資料每支都同時寫「Restricted License」與 Free License，
程式分不出單支授權，用錯會有商用風險。

用法：
  python3 finance_shorts/footage.py search commons "data center"
  python3 finance_shorts/footage.py search nasa "earth night lights"
  python3 finance_shorts/footage.py search europeana "harbour"
  python3 finance_shorts/footage.py peek 來源 代號            # 每 5 秒一格拼成總覽，挑時間點
  python3 finance_shorts/footage.py take 名稱 來源 代號 開始秒 [長度秒=8]

代號：commons＝檔名（File: 之後那段）；nasa＝nasa_id；europeana＝紀錄 id（/2051906/… 那串）。名稱只能英數、底線、點、連字號，且不能跟現有素材同名。
"""

import html
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

from build import ROOT

OUT = ROOT / "shared" / "broll"
# 維基 API 要求 UA 帶網址，否則回 429；只放通用網址，不放個人或頻道資訊
UA = {
    "User-Agent": "footage-tool/1.0 (https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia)"
}
COMMONS_OK = {
    "cc0",
    "public domain",
    "pdm",
    "cc by 2.0",
    "cc by 2.5",
    "cc by 3.0",
    "cc by 4.0",
}
NAME_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")  # 不可底線開頭，免得撞到 _tmp_／_raw_ 暫存檔
THIRD_PARTY = re.compile(
    r"©|copyright|courtesy of|credit: (?!nasa)|getty|reuters|associated press|\bap photo",
    re.I,
)


def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
    return body if raw else json.loads(body)


def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def commons_ok(lic):
    """完整授權名稱比對允許清單（前綴比對會放行「CC BY 4.0 NC」這類）。"""
    return re.sub(r"[\s_-]+", " ", (lic or "").strip().lower()) in COMMONS_OK


# ── 維基共享資源 ──────────────────────────────────────────────
def commons_api(params):
    d = get(
        "https://commons.wikimedia.org/w/api.php?"
        + urllib.parse.urlencode({"action": "query", "format": "json", **params})
    )
    if "error" in d:
        raise SystemExit(f"⛔ 維基 API 錯誤：{d['error']}")
    return d.get("query", {})


def commons_meta(fname):
    pages = commons_api(
        {
            "titles": f"File:{fname}",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|size",
        }
    )["pages"]
    page = next(iter(pages.values()))
    if "imageinfo" not in page:
        raise SystemExit(f"⛔ 維基找不到檔案：{fname}")
    ii = page["imageinfo"][0]
    em = ii.get("extmetadata", {})
    return {
        "url": ii["url"],
        "page": ii.get("descriptionurl"),
        "license": em.get("LicenseShortName", {}).get("value", ""),
        "license_url": em.get("LicenseUrl", {}).get("value", ""),
        "artist": strip(em.get("Artist", {}).get("value", "")),
        "title": fname.rsplit(".", 1)[0].replace("_", " "),
    }


def commons_search(query):
    pages = commons_api(
        {
            "generator": "search",
            "gsrnamespace": 6,
            "gsrlimit": 30,
            "gsrsearch": f"filetype:video {query}",
            "prop": "imageinfo",
            "iiprop": "extmetadata|size",
        }
    ).get("pages", {})
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "")
        if not commons_ok(lic) or (ii.get("height") or 0) < 720:
            continue
        artist = strip(em.get("Artist", {}).get("value", ""))[:40]
        name = p["title"].split(":", 1)[1]
        print(
            f"{name}|{ii.get('width')}x{ii.get('height')}|{(ii.get('duration') or 0):.0f}s|{lic}|{artist}"
        )


# ── NASA ─────────────────────────────────────────────────────
def nasa_search(query):
    q = urllib.parse.urlencode({"q": query, "media_type": "video"})
    for it in get(f"https://images-api.nasa.gov/search?{q}")["collection"]["items"][
        :30
    ]:
        d = it["data"][0]
        print(
            f"{d['nasa_id']}|{d.get('center', '')}|{d.get('date_created', '')[:10]}|{d.get('title', '')[:70]}"
        )


def nasa_meta(nid):
    q = urllib.parse.quote(nid)
    items = get(f"https://images-api.nasa.gov/search?nasa_id={q}")["collection"][
        "items"
    ]
    if not items:
        raise SystemExit(f"⛔ NASA 查無 {nid}")
    d = items[0]["data"][0]
    blob = " ".join(
        str(d.get(k, ""))
        for k in ("description", "secondary_creator", "photographer", "title")
    )
    # Codex 12-01 第二輪：作者欄只寫第三方機構、沒寫 courtesy 也要擋——有填就必須是 NASA
    for k in ("secondary_creator", "photographer"):
        if d.get(k) and "nasa" not in str(d[k]).lower():
            raise SystemExit(f"⛔ NASA {nid} 的 {k} 是「{d[k]}」，不是 NASA 自製，不收")
    hit = THIRD_PARTY.search(blob)
    if hit:
        raise SystemExit(f"⛔ NASA {nid} 描述提到第三方權利（{hit.group(0)}），不收")
    assets = [
        i["href"]
        for i in get(f"https://images-api.nasa.gov/asset/{q}")["collection"]["items"]
    ]
    mp4 = [a for a in assets if a.endswith(".mp4")]
    if not mp4:
        raise SystemExit(f"⛔ NASA {nid} 沒有 MP4 檔")
    pick = (
        next((a for a in mp4 if "~orig" in a), None)
        or next((a for a in mp4 if "~large" in a), None)
        or mp4[0]
    )
    return {
        "url": pick.replace("http://", "https://").replace(" ", "%20"),
        "page": f"https://images.nasa.gov/details/{q}",
        "license": "NASA 公有領域",
        "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
        "artist": "NASA" + (f"／{d['center']}" if d.get("center") else ""),
        "title": d.get("title", nid),
    }


# ── Europeana ───────────────────────────────────────────────
EUROPEANA_KEY = os.environ.get("EUROPEANA_KEY", "api2demo")
# 完整比對 rights 網址（不收 by-sa、nc、nd）
EUROPEANA_OK = re.compile(
    r"https?://creativecommons\.org/(publicdomain/(zero|mark)/1\.0|licenses/by/(2\.0|2\.5|3\.0|4\.0))/?"
)
EUROPEANA_ID = re.compile(r"/\d+/[A-Za-z0-9_.-]+")


def rights_ok(url):
    return bool(EUROPEANA_OK.fullmatch(url or ""))


def europeana_license(url):
    m = re.search(r"publicdomain/(zero|mark)|licenses/by/(\d\.\d)", url)
    if m.group(1):
        return "CC0 1.0" if m.group(1) == "zero" else "Public Domain Mark 1.0"
    return f"CC BY {m.group(2)}"


def europeana_api(query, rows):
    q = urllib.parse.urlencode(
        {
            "wskey": EUROPEANA_KEY,
            "query": query,
            "qf": "TYPE:VIDEO",
            "media": "true",
            "reusability": "open",
            "profile": "rich",
            "rows": rows,
        }
    )
    d = get(f"https://api.europeana.eu/record/v2/search.json?{q}")
    if not d.get("success", True):
        raise SystemExit(f"⛔ Europeana API 錯誤：{d.get('error')}")
    return d.get("items", [])


def europeana_search(query):
    for x in europeana_api(query, 50):
        rights = (x.get("rights") or [""])[0]
        media = (x.get("edmIsShownBy") or [""])[0]
        if not rights_ok(rights) or not media:
            continue
        print(
            f"{x['id']}|{europeana_license(rights)}|{(x.get('dataProvider') or [''])[0][:30]}|{media.rsplit('.', 1)[-1][:4]}|{(x.get('title') or [''])[0][:50]}"
        )


def europeana_meta(rid):
    if not EUROPEANA_ID.fullmatch(rid):
        raise SystemExit(f"⛔ Europeana 紀錄 id 格式不對：{rid}")
    items = europeana_api(f'europeana_id:"{rid}"', 1)
    if not items or items[0].get("id") != rid:
        raise SystemExit(f"⛔ Europeana 查無 {rid}")
    x = items[0]
    # 12-05 Codex 審查：整筆紀錄標 CC0、影片檔本身卻標 BY-NC-ND 的情況實際存在——以影片檔自己的聲明為準
    agg = get(
        f"https://api.europeana.eu/record/v2{rid}.json?"
        + urllib.parse.urlencode({"wskey": EUROPEANA_KEY})
    )["object"]["aggregations"][0]
    media = agg.get("edmIsShownBy") or ""
    if not media:
        raise SystemExit(f"⛔ {rid} 沒有可直接下載的影片檔")
    web = next((w for w in agg.get("webResources", []) if w.get("about") == media), {})
    rights_all = (web.get("webResourceEdmRights") or agg.get("edmRights") or {}).get("def", [])
    if len(set(rights_all)) != 1 or not rights_ok(rights_all[0]):
        raise SystemExit(f"⛔ {rid} 影片檔授權是 {rights_all}，只收 CC0／公有領域標示／CC BY")
    rights = rights_all[0]
    provider = (x.get("dataProvider") or [""])[0]
    if not provider:
        raise SystemExit(f"⛔ {rid} 查不到提供機關，不收")
    artist = provider
    creator = (x.get("dcCreator") or [""])[0]
    if "licenses/by/" in rights and creator:  # CC BY 要署名原作者，機關另列
        artist = f"{creator}／{provider}"
    return {
        "url": re.sub(r"^http://", "https://", media),
        "page": x.get("edmIsShownAt", [""])[0]
        or f"https://www.europeana.eu/item{urllib.parse.quote(rid)}",
        "license": europeana_license(rights),
        "license_url": rights,
        "artist": artist,
        "title": (x.get("title") or [rid])[0],
    }


META = {"commons": commons_meta, "nasa": nasa_meta, "europeana": europeana_meta}
SEARCH = {"commons": commons_search, "nasa": nasa_search, "europeana": europeana_search}


def search(src, *q):
    SEARCH[src](" ".join(q))


def peek(src, code):
    m = META[src](code)
    out = OUT / f"_peek_{src}_{re.sub(r'[^A-Za-z0-9]+', '_', code)[:40]}.png"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-user_agent",
            UA["User-Agent"],
            "-i",
            m["url"],
            "-vf",
            "fps=1/5,scale=320:-1,drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black,tile=4x3",
            "-frames:v",
            "1",
            str(out),
        ],
        check=True,
    )
    print(f"  {m['license']}｜{m['artist']} → {out}")


def take(name, src, code, start, dur=8):
    if not NAME_OK.match(name):
        raise SystemExit(f"⛔ 名稱只能用英數、底線、點、連字號：{name}")
    cpath = OUT / "credits.json"
    credits = json.loads(cpath.read_text()) if cpath.exists() else {}
    final = OUT / f"{name}.mp4"
    if name in credits or final.exists():
        raise SystemExit(
            f"⛔ {name} 已經存在，換一個名稱（不覆蓋舊素材，免得已渲染影片的出處對不上）"
        )
    start, dur = float(start), float(dur)
    if not (start >= 0 and dur >= 8):
        raise SystemExit("⛔ 開始秒要 ≥ 0、長度至少 8 秒（slides.py 單刀最長要 7.2 秒以上）")
    m = META[src](code)
    if src == "commons" and not commons_ok(m["license"]):
        raise SystemExit(
            f"⛔ {code} 授權是「{m['license']}」，只收公有領域／CC0／CC BY"
        )
    if src == "commons" and not m["artist"]:
        raise SystemExit(f"⛔ {code} 查不到作者，CC 授權要署名，不收")
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / f"_tmp_{name}.mp4"
    src_in, raw = m["url"], None
    if src in ("commons", "europeana"):  # ogv／webm 直接從網址跳秒常抓不到畫面，先整檔下載
        ext = urllib.parse.urlparse(m["url"]).path.rsplit(".", 1)[-1].lower()
        raw = OUT / f"_raw_{name}.{ext if re.fullmatch(r'[a-z0-9]{2,4}', ext) else 'bin'}"
        raw.write_bytes(get(m["url"], raw=True))
        src_in = str(raw)
    r = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-ss",
            str(start),
            "-i",
            src_in,
            "-t",
            str(dur),
            "-an",
            "-vf",
            "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=24",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            str(tmp),
        ],
        capture_output=True,
        text=True,
    )
    if raw:
        raw.unlink()
    pr = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(tmp),
        ],
        capture_output=True,
        text=True,
    )
    probe = pr.stdout.strip()
    got = float(probe) if re.fullmatch(r"[\d.]+", probe) else 0.0
    if r.returncode or pr.returncode or got + 0.05 < dur:
        if tmp.exists():
            tmp.unlink()
        raise SystemExit(
            f"⛔ 只剪到 {got:.1f} 秒（要 {dur:.0f} 秒）：{(r.stderr or pr.stderr).strip()[-200:] or '開始秒往前調'}"
        )
    tmp.rename(final)
    credits[name] = {
        "source": src,
        "id": code,
        "title": m["title"],
        "channel": m["artist"],
        "url": m["page"],
        "license": m["license"],
        "license_short": m["license"],
        "license_url": m["license_url"],
        "start": start,
        "dur": dur,
    }
    cpath.write_text(json.dumps(credits, ensure_ascii=False, indent=1))
    print(f"  ✅ {name}.mp4  {dur:.1f}s  {m['artist']}｜{m['license']}")


if __name__ == "__main__":
    cmd, *a = sys.argv[1:]
    {"search": search, "peek": peek, "take": take}[cmd](*a)
