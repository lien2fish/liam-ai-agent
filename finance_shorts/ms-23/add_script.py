"""把 ms-23（《錢的誤會》失業給付元旦新制：等待期 7 天，第 7 天就有錢？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "很多人以為，元旦起失業給付等待期縮短成 7 天，第 7 天就拿得到錢。",
        "很多人以為，元旦起，失業給付的等待期縮短成七天，到了第七天就拿得到錢。",
        ["UB01", "UB03"],
        B,
        "tw_mrt",
    ),
    (
        "不是。求職登記第 8 天才開始算，勞保局核定後，15 天內發放。",
        "不是。求職登記第八天才開始算，勞工保險局審核通過以後，十五天內發放。",
        ["UB02", "UB03"],
        stat("2027 年失業給付新制", "第 8 天起算", "核定後 15 日內給付"),
        "mm_laptop",
    ),
    (
        "還要非自願離職、退保前 3 年內就保年資滿 1 年、願意工作，並向公立就業服務機構求職登記。",
        "還要是非自願離職，退保前三年內，就業寶險年資滿一年，願意工作，並且向公立的就業服務站辦求職登記。",
        ["UB04"],
        stat("部分請領條件", "非自願離職", "退保前 3 年內就保滿 1 年｜有工作能力及意願"),
        "tw_tm",
    ),
    (
        "從登記當天算起，7 天內仍無法推介就業或安排職訓；舊制是 14 天。",
        "從登記當天算起，七天內，仍然無法推介就業或安排職業訓練；舊制是十四天。",
        ["UB01", "UB05"],
        stat("求職登記當天起算", "14 天 → 7 天", "仍無法推介就業或安排職訓｜可領月數不變"),
        "tw_city",
    ),
    (
        "基本給付是離職退保當月起前 6 個月平均月投保薪資的 6 成，一般最長 6 個月。",
        "基本給付，是離職退保當月起，往前六個月平均月投保薪資的六成。一般最長領六個月。",
        ["UB05"],
        stat(
            "失業給付｜平均月投保薪資", "6 成", "一般最長 6 個月｜退保時滿 45 歲最長 9 個月"
        ),
        "bk_atm",
    ),
    (
        "提早就業獎助也提高：符合資格、請領期內受僱並加保滿 3 個月，可申請剩餘給付的 6 成，舊制 5 成。",
        "提早就業獎助也提高了：符合資格，在請領期間內找到工作，加保滿三個月，可以申請剩餘給付的六成；舊制是五成。",
        ["UB06"],
        stat("提早就業獎助津貼", "5 成 → 6 成", "請領期內受僱｜就保滿 3 個月"),
        "tw_mrt",
    ),
    (
        "試算：離職時 55 歲最多領 9 個月，平均月投保薪資 4 萬 5,800 元，領 2 個月後受僱。",
        "試算一下：離職時五十五歲，最多領九個月，平均月投保薪資四萬五千八百元，領了兩個月就找到工作。",
        ["UBFX", "UB05"],
        stat(
            "假設 55 歲｜平均月投保薪資",
            "45,800 元",
            "最長 9 個月｜元旦後登記｜無眷屬加給",
        ),
        "mm_laptop",
    ),
    (
        "按這個例子，光是津貼比例提高，就相差 1 萬 9,236 元。",
        "按這個例子，光是津貼比例提高，就相差一萬九千兩百三十六元。",
        ["UBFX"],
        stat("剩 7 個月共 192,360 元", "相差 19,236 元", "96,180 元 → 115,416 元"),
        "bk_phone",
    ),
    (
        "2026 年已登記或再就業的跨年案件，修法沒寫過渡規定，以勞保局認定為準。",
        "二零二六年已經登記、或再就業的跨年案件，修法沒有寫過渡規定，以勞保局認定為準。",
        ["UB03"],
        stat("2026 年已登記或再就業", "跨年案件", "適用方式以勞保局認定為準"),
        "tw_alley",
    ),
    (
        "訂閱金錢怪物，每週帶你看懂，跟你有關的錢。",
        None,
        [],
        {
            "kind": "outro",
            "a": "訂閱金錢怪物",
            "b": "每週看懂跟你有關的錢",
            "btn": "訂閱",
        },
        None,
    ),
]

EPS = json.loads(P.read_text())["episodes"]
REJECT = set()
for e in [f"ms-{n:02d}" for n in range(1, 23)] + ["uk-01"]:
    REJECT |= set(EPS[e].get("reject", []))
REJECT |= {f"broll/tw_city_{n:02d}" for n in range(8)}
REJECT |= {f"broll/tw_res_{n:02d}" for n in range(9)}
REJECT |= {"broll/bk_phone_14", "broll/bk_atm_11"}

EP = {
    "format": "slides",
    "aspect": "16:9",
    "tts": "clone",
    "gap": 0.15,
    "speed": 1.2,
    "shot": 5.0,
    "clip_max": 6.0,
    "lang": "zh",
    "ui": "zh",
    "title": "失業給付元旦新制：等待期 7 天，第 7 天就有錢？",
    "caption": "資料：就業保險法、勞動部、勞工保險局",
    "note": "資訊整理，非法律建議｜資料來源見說明欄｜畫面為資料畫面",
    "bgm": {"src": "~/liam-workspace/assets/bgm/night_music.mp3", "volume": 0.12},
    "reject": sorted(REJECT),
    "lines": [
        {
            "speaker": "narr",
            "text": t,
            "say": s or t,
            "facts": f,
            "screen": sc,
            **({"dim": True} if sc["kind"] in ("stat", "bars", "calendar") else {}),
            **({"pool": p} if p else {}),
        }
        for t, s, f, sc, p in L
    ],
}

d = json.loads(P.read_text())
d["episodes"]["ms-23"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
