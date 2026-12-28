"""把 ms-21（《錢的誤會》輪狀病毒疫苗元旦起公費，每個寶寶都免費？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "輪狀病毒口服疫苗元旦起納入公費，每個寶寶都免費嗎？",
        "元旦起，輪狀病毒的口服疫苗，納入公費，是不是每個寶寶，都不用花錢？",
        ["RV01"],
        B,
        "tw_mrt",
    ),
    (
        "其實有限制：要 2026 年 6 月 1 日當天或之後出生，還要符合身分資格。",
        "其實有限制：要二零二六年六月一號當天，或是之後出生，還要符合身分資格。",
        ["RV01"],
        stat(
            "2027 元旦起納公費",
            "2026/6/1 起出生",
            "國人須具國民身分｜外籍：父、母或幼兒任一人有健保或居留證",
        ),
        "mm_laptop",
    ),
    (
        "之前自費的，不予退費；已經接種完的，不管是自費或地方補助，都不需要再接種。",
        "之前自己花錢的，不能退費。已經接種完的，不管是自費，還是地方補助，都不需要再接種。",
        ["RV02"],
        stat(
            "公費不回溯",
            "自費不退費",
            "已完成全程者，不需重新接種",
        ),
        "tw_city",
    ),
    (
        "還沒接種完的，符合公費資格、年齡和間隔規定，剩下的劑次可以用同廠牌公費疫苗接續。",
        "還沒接種完的，符合公費資格、年齡和間隔規定，剩下還沒接種的部分，可以用同一個廠牌的公費疫苗，接著完成。",
        ["RV03", "RV01", "RV04", "RV05"],
        stat(
            "符合公費及年齡資格",
            "同廠牌接續",
            "不可要求換廠牌｜自費未登記，疾管署建議回原院所補登",
        ),
        "tw_tm",
    ),
    (
        "接種年齡上限，是出生滿 8 個月的當天。",
        "接種年齡的上限，是出生滿八個月的當天。",
        ["RV04"],
        B,
        "tw_alley",
    ),
    (
        "2026 年 6 月 1 日出生的寶寶，最晚接種日是 2027 年 2 月 1 日。",
        "二零二六年六月一號出生的寶寶，最晚接種日，是二零二七年二月一號。",
        ["RV04"],
        stat(
            "2026/6/1 出生為例",
            "最晚 2027/2/1",
            "滿 8 個月當天仍可接種｜隔天起超齡",
        ),
        "mm_laptop",
    ),
    (
        "公費提供兩種口服疫苗，一款兩劑，另一款三劑。",
        "公費提供兩種口服疫苗，一款是兩劑，另一款是三劑。",
        ["RV05"],
        stat(
            "兩種口服疫苗",
            "2 劑｜3 劑",
            "最早滿 6 週｜每劑至少間隔 4 週",
        ),
        "tw_mrt",
    ),
    (
        "政府編列公費疫苗預算，疾管署估計，首年約 12 萬名寶寶受惠。",
        "政府編了公費疫苗的預算，疾管署估計，第一年大約十二萬名寶寶受惠。",
        ["RV01", "RV05"],
        stat(
            "疾管署估計",
            "首年約 12 萬名",
            "2025 年 12 月行政院同意納入公費",
        ),
        "tw_city",
    ),
    (
        "可到衛生所或合約院所接種，要帶家長和寶寶的身分證明，及兒童健康手冊。",
        "可以到各地的衛生所，或是合約醫院、診所接種，要帶家長和寶寶的身分證明，還有寶寶的兒童健康手策一起去。",
        ["RV06"],
        stat(
            "接種地點",
            "衛生所｜合約院所",
            "臺北市為健康服務中心｜合約院所洽衛生局",
        ),
        "tw_tm",
    ),
    (
        "想知道是否符合公費資格，可以看疾管署的輪狀病毒疫苗問答。",
        "想知道寶寶符不符合公費資格，可以看疾管署的輪狀病毒疫苗問答。",
        ["RV01", "RV04", "RV06"],
        stat(
            "公費資格查詢",
            "疾管署疫苗問答",
            "輪狀病毒疫苗 Q&A",
        ),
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
for e in [f"ms-{n:02d}" for n in range(1, 21)] + ["uk-01"]:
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
    "title": "輪狀病毒疫苗元旦起公費，每個寶寶都免費？",
    "caption": "資料：疾管署輪狀病毒疫苗 Q&A、疾管署新聞稿",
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
d["episodes"]["ms-21"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
