"""把 ms-10（《錢的誤會》沒工作就不用繳國民年金？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "沒有工作，就不用繳國民年金？",
        "沒有工作，就不用繳國民年金？",
        ["NP01"],
        B,
        "tw_tm",
    ),
    (
        "不一定。年滿 25 歲、未滿 65 歲，國內有戶籍，沒有勞保、公保、軍保或農保，符合資格就會收到繳款單。",
        "不一定。年滿二十五歲，未滿六十五歲，國內有戶籍，沒有勞保、公保、軍保，或農保，符合資格，就會收到繳款單。",
        ["NP01"],
        stat(
            "國民年金法第 7 條",
            "25～未滿 65 歲",
            "依法應參加其他社會保險者除外｜已領老年給付者另有規定",
        ),
        "tw_mrt",
    ),
    (
        "符合資格，換工作的空檔也可能算。勞保局的例子：中斷 2 天，要繳 89 元。",
        "符合資格，換工作的空檔，也可能算。勞保局的例子：中斷兩天，要繳八十九元。",
        ["NP02"],
        stat(
            "勞保局案例：1 月 9、10 日納保",
            "2 天共 89 元",
            "2026 年一般被保險人｜21,103 × 10.5% × 60% × 2/30",
        ),
        "tw_city",
    ),
    (
        "整個月都加保，2026 年一般身分自付 1,329 元；低收入戶等身分，另有補助。",
        "整個月都加保，二零二六年，一般身分自付一千三百二十九元；低收入戶等身分，另有補助。",
        ["NP03"],
        stat(
            "2026 年一般身分（整月）",
            "自付 1,329 元",
            "全額 2,216 元，政府出 887 元｜低收、身障等另有補助",
        ),
        "tw_tm",
    ),
    (
        "如果沒繳，會怎樣？欠費的期間先不算年資，超過期限的利息按日算。",
        "如果沒繳，會怎樣？欠費的期間，先不算年資；超過期限的利息，按日算。",
        ["NP04"],
        stat(
            "國民年金法第 14、17 條",
            "先不算年資",
            "可補繳的，繳清後計入｜利息在一定金額以下免徵",
        ),
        "mm_laptop",
    ),
    (
        "已經符合給付資格，但還有能補的欠費，給付可能暫緩。",
        "已經符合給付資格，但還有能補的欠費，給付可能暫緩。",
        ["NP05"],
        stat(
            "還有可補繳的欠費",
            "給付可能暫緩",
            "一般要繳清，或分期繳到規定的金額、期數",
        ),
        "tw_city",
    ),
    (
        "欠費超過 10 年，原則上不能再補繳，那段期間也不算年資。",
        "欠費超過十年，原則上不能再補繳，那段期間，也不算年資。",
        ["NP06"],
        stat(
            "國民年金法第 17 條",
            "超過 10 年不能補",
            "例外：未繳的原因不可歸責於本人，仍可補繳並計入年資",
        ),
        "tw_tm",
    ),
    (
        "老年年金通常有兩種算法，取高的。有超過 10 年、不能補的欠費，就只能用第二種。",
        "老年年金，通常有兩種算法，取高的。有超過十年、不能補的欠費，就只能用第二種。",
        ["NP07", "NP06"],
        stat(
            "欠費逾 10 年、不計年資（第 30 條）",
            "只能用第二種",
            "月投保金額 × 年資 × 1.3%｜其他限制見說明欄",
        ),
        "tw_mrt",
    ),
    (
        "有沒有欠費，可以向勞保局查詢；還能補繳的可以補單，分期有申請條件。",
        "有沒有欠費，可以向勞保局查詢；還能補繳的，可以補單，分期有申請條件。",
        ["NP08"],
        stat(
            "去哪裡查",
            "勞保局",
            "國民年金諮詢 02-23961266 轉 6066",
        ),
        "mm_laptop",
    ),
    (
        "關注我，給你更多錢的大小事。",
        None,
        [],
        {"kind": "outro", "a": "關注我", "b": "給你更多錢的大小事", "btn": "訂閱"},
        None,
    ),
]

EPS = json.loads(P.read_text())["episodes"]
REJECT = set()
for e in (
    "ms-01",
    "ms-02",
    "ms-03",
    "ms-04",
    "ms-05",
    "ms-06",
    "ms-07",
    "ms-08",
    "ms-09",
):
    REJECT |= set(EPS[e]["reject"])
REJECT |= {f"broll/tw_city_{n:02d}" for n in range(8)}
REJECT |= {f"broll/tw_res_{n:02d}" for n in range(9)}
REJECT |= {"broll/bk_phone_14", "broll/bk_atm_11"}  # videvo 浮水印、美元鈔票（12-03 抽格）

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
    "title": "沒工作就不用繳國民年金？",
    "caption": "資料：國民年金法、勞動部勞工保險局、衛生福利部",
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
d["episodes"]["ms-10"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
