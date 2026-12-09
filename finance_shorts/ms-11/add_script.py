"""把 ms-11（《錢的誤會》學校停辦了，學貸就不用還？英格蘭 15 所高教機構有退出風險）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "學校停辦了，學貸就不用還了吧？",
        "學校停辦了，學代就不用還了吧？",
        ["HE03"],
        B,
        "uk_london",
    ),
    (
        "英國審計署指出：在英格蘭，學校停辦、念不完，政府學貸也不會免掉，照原本條款還。",
        "英國審計署指出：在英格蘭，學校停辦、念不完，政府學代也不會免掉，照原本條款還。",
        ["HE03"],
        stat(
            "英國審計署 NAO｜2026 年 12 月",
            "停辦不免學貸",
            "學費貸款＋生活費貸款｜依原本貸款條款",
        ),
        "uk_gov",
    ),
    (
        "為什麼現在講？監管單位評估，英格蘭有 15 所高教機構，財務沒改善的話，有 12 個月內退出市場的風險。",
        "為什麼現在講？監管單位評估，英格蘭有十五所提供高等教育的學校，財務沒改善的話，有十二個月內退出市場的風險。",
        ["HE01"],
        stat(
            "OfS 評估｜2026 年 11 月",
            "15 所",
            "英格蘭高教機構｜12 個月內有退出市場風險｜財務未改善的話",
        ),
        "uk_london",
    ),
    (
        "這 15 所的學生，換算成全天上課的學生，約 4.4 萬名。報告沒有列出校名，高風險也不代表一定停辦。",
        "這十五所的學生，換算成全天上課的學生，大約四萬四千名。這份調查結果，沒有列出校名；就算風險高，也不代表一定停辦。",
        ["HE01", "HE06"],
        stat(
            "15 所的在籍學生",
            "約 4.4 萬名",
            "全時當量 FTE｜本報告未列校名｜高風險≠一定停辦",
        ),
        "uk_london",
    ),
    (
        "壓力之一是留學生比預期少，監管單位估計，英格蘭高教界這學年因此少收 14 億英鎊。",
        "壓力之一，是留學生比預期少，監管單位估計，英格蘭高教界這學年，因此少收十四億英鎊。",
        ["HE05"],
        stat(
            "全英格蘭高教界｜2026-27 學年｜OfS",
            "少收 14 億英鎊",
            "國際學生招生比 2025 年少約 15.3%",
        ),
        "uk_london",
    ),
    (
        "學校如果進入破產程序，教育部不保證學生能轉到別校念完。",
        "學校如果進入破產程序，教育部不保證學生能轉到別校念完。",
        ["HE04"],
        stat(
            "英格蘭教育部 DfE",
            "到別校續讀無保證",
            "進入破產程序時｜學生紀錄移交沒有標準流程｜是否介入視個案而定",
        ),
        "uk_gov",
    ),
    (
        "退費、補償也沒保證；符合資格可以向獨立申訴辦公室申訴，但補償要看學校在不在、有沒有錢。",
        "想拿回學費、拿到補償，也沒有保證。符合資格的，可以向獨立的申訴辦公室申訴，但補償，要看學校在不在、有沒有錢。",
        ["HE03", "HE04"],
        stat(
            "進入破產程序時｜OIA 申訴",
            "退費補償沒保證",
            "申訴須符合受理資格｜能否拿到看學校存續與資金",
        ),
        "uk_gov",
    ),
    (
        "到了還款起算日，而且收入超過方案規定的金額，才需要開始還。",
        "到了還款起算日，而且收入超過方案規定的金額，才需要開始還。",
        ["HE07"],
        stat(
            "英國政府學貸",
            "收入過門檻才還",
            "須到還款起算日｜門檻依還款方案不同｜超領款另行歸還",
        ),
        "uk_gov",
    ),
    (
        "在 OfS 登記的學校，要在官網公布學生保障計畫。",
        "有向學生事務辦公室登記的學校，要在官網，公布學生保障計畫。",
        ["HE08"],
        stat(
            "去哪裡看",
            "學生保障計畫",
            "列出停辦時可能的安排｜各校計畫看校方網站｜制度說明看 OfS 網站",
        ),
        "uk_london",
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
    "ms-10",
    "uk-01",
):
    REJECT |= set(EPS[e].get("reject", []))
REJECT |= {f"broll/tw_city_{n:02d}" for n in range(8)}
REJECT |= {f"broll/tw_res_{n:02d}" for n in range(9)}
# 12-10 抽格：近距離人臉、遊船品牌、加密貨幣廣告
REJECT |= {"broll/uk_london_%02d" % n for n in (0, 5, 9, 10, 12, 13, 17, 19, 21)}
REJECT |= {"broll/uk_gov_%02d" % n for n in (5, 6, 8, 10)}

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
    "title": "學校停辦了，學貸還要還嗎？",
    "caption": "資料：英國審計署 NAO、學生事務辦公室 OfS、OIA、GOV.UK",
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
d["episodes"]["ms-11"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
