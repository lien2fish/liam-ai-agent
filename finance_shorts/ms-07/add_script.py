"""把 ms-07（《錢的誤會》發票中 1,000 元，為什麼只拿 996 元？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "發票中了 1,000 元，拿去臨櫃領，為什麼只拿到 996 元？被扣錢了嗎？",
        "發票對中一千元，拿去現場領獎，為什麼只拿到九百九十六元？被扣錢了嗎？",
        ["IVFX"],
        B,
        "mm_store",
    ),
    (
        "少掉的 4 元是印花稅：領現金要簽收據，收據按金額千分之 4 繳稅。",
        "少掉的那四元，就是印花稅：領現金要簽收據，收據按金額千分之四繳稅。",
        ["IV02", "IVFX"],
        stat("印花稅法第 7 條", "千分之 4", "1,000 元 × 4‰ ＝ 4 元｜六獎 200 元算出 0.8 元，未滿 1 元免貼"),
        "tw_tm",
    ),
    (
        "例外是：雲端發票在財政部平台或兌獎 App 設定好領獎帳戶，獎金匯進帳戶，就免繳印花稅。",
        "不過有個例外：雲端發票在財政部平台，或對獎程式，設定好領獎的銀行帳戶，獎金匯進銀行帳戶，印花稅就免繳了。",
        ["IV03"],
        stat("設定領獎帳戶兌領", "免繳印花稅", "財政部電子發票整合服務平台｜統一發票兌獎 App"),
        "bk_phone",
    ),
    (
        "當期要自動匯入，得在開獎前一天設定好；這期 11 月 25 日已開獎，來不及的，可以用兌獎 App 線上領。",
        "當期要自動匯入，要在開獎前一天設定好；這期十一月二十五日已經開獎，來不及的，可以用對獎程式線上領。",
        ["IV06"],
        stat("當期自動匯款", "開獎前一天設定", "雲端發票歸戶＋設定匯款帳戶｜來不及：領獎期間用 App「我要領獎」"),
        "bk_phone",
    ),
    (
        "所以同樣 1,000 元，匯進帳戶，就是完整的 1,000 元。",
        "所以同樣一千元，匯進帳戶，就是完整的一千元。",
        ["IVFX"],
        stat("本頻道試算：五獎臨櫃領", "實拿 996 元", "1,000 元 × 4‰ ＝ 4 元｜匯入帳戶：1,000 元"),
        "mm_store",
    ),
    (
        "那所得稅呢？依扣繳率標準，政府舉辦的獎券，每聯獎金超過 5,000 元，就按全額扣 20%。",
        "那所得稅呢？依扣繳率標準，政府主辦的獎券，每一張發票獎金超過五千元，就按全額扣百分之二十。",
        ["IV04", "IV01", "IV03"],
        stat("所得稅扣繳", "扣 20%", "每聯超過 5,000 元｜三獎 1 萬元起要扣、四獎 4,000 元不扣｜設定帳戶也照扣"),
        "tw_tm",
    ),
    (
        "以三獎 1 萬元為例：臨櫃領，扣 2,000 元所得稅、再繳 40 元印花稅，拿 7,960 元；匯入帳戶，拿 8,000 元。",
        "以三獎一萬元為例：現場領，扣兩千元所得稅，還要繳四十元印花稅，拿七千九百六十元；匯進銀行帳戶，拿八千元。",
        ["IVFX"],
        stat("本頻道試算：三獎 1 萬元臨櫃領", "實拿 7,960 元", "10,000 × 20% ＝ 2,000｜10,000 × 4‰ ＝ 40｜匯入帳戶：8,000 元"),
        "tw_tm",
    ),
    (
        "這期 9、10 月的發票，12 月 6 日開始領，領到 2027 年 3 月 5 日。",
        "這期九月、十月的發票，十二月六日開始領，領到二零二七年三月五日。",
        ["IV01"],
        stat("115 年 9～10 月期", "12/6 起領獎", "2026/12/6～2027/3/5｜逾期不得領獎"),
        "mm_store",
    ),
    (
        "有沒有設定好，可以到財政部電子發票平台的領獎設定，或兌獎 App 確認。",
        "有沒有設定好，可以到財政部電子發票平台的領獎設定，或在對獎程式裡查看。",
        ["IV03"],
        B,
        "bk_phone",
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
for e in ("ms-01", "ms-02", "ms-03", "ms-04", "ms-05", "ms-06"):
    REJECT |= set(EPS[e]["reject"])
REJECT |= {f"broll/tw_city_{n:02d}" for n in range(8)}
REJECT |= {f"broll/tw_res_{n:02d}" for n in range(9)}
REJECT |= {"broll/bk_phone_05", "broll/bk_phone_06", "broll/mm_store_00", "broll/mm_store_01"}  # 近臉、大品牌招牌（11-30 抽格）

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
    "title": "發票中 1,000 元，為什麼只拿 996 元？",
    "caption": "資料：財政部統一發票領獎說明、印花稅法、各類所得扣繳率標準",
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
d["episodes"]["ms-07"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
