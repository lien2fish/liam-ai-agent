"""把 ms-20（《錢的誤會》產假變 14 週，多出來的 6 週薪水，老闆自掏腰包？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "產假變 14 週，多出來的 6 週薪水，要老闆自掏腰包？",
        "產假延長到十四週，多出來的六個禮拜薪水，要老版自己掏腰包嗎？",
        ["PL01", "PL03"],
        B,
        "tw_mrt",
    ),
    (
        "適用勞基法的，這 6 週薪水老闆先付，再向勞保局申請補助。",
        "在勞基法保障範圍內，這六個禮拜的薪水，老版先付，再向勞保局申請補助。",
        ["PL01", "PL03"],
        stat(
            "性別平等工作法第 15 條｜2027 年 1 月 1 日施行",
            "雇主先付再補助",
            "限依法給付的產假薪資｜不含代理人力等成本",
        ),
        "mm_laptop",
    ),
    (
        "2027 年 1 月 1 日起，分娩產假從 8 週延長到 14 週。",
        "二零二七年一月一號起，生孩子的產假，從八週延長到十四週。",
        ["PL01"],
        stat(
            "分娩產假",
            "8 週 → 14 週",
            "2027 年 1 月 1 日施行",
        ),
        "tw_city",
    ),
    (
        "但前 8 週的薪水，仍由老闆負擔，不在這次補助範圍內。",
        "但是前八週的薪水，仍然由老版負擔，不在這次補助的範圍內。",
        ["PL03"],
        B,
        "tw_tm",
    ),
    (
        "員工拿多少？適用勞基法、到職滿 6 個月，產假期間工資照給。",
        "員工拿多少？勞基法保障的員工，到職滿六個月，產假期間，薪水照樣全額發。",
        ["PL02"],
        stat(
            "勞動基準法第 50 條第 2 項",
            "滿 6 個月：照給",
            "未滿 6 個月：減半發給｜勞雇雙方約定更好的，從約定",
        ),
        "tw_alley",
    ),
    (
        "未滿 6 個月，法定標準是減半，新增的 6 週也一樣。",
        "未滿六個月，法定標準是減半，新增的六週，也一樣。",
        ["PL02"],
        B,
        "tw_mrt",
    ),
    (
        "第 9 週起，員工可以申請提前銷假；除非有正當理由無法安排提前復工，否則老闆必須同意。",
        "第九週起，員工可以申請提前銷假；除非有正當理由，沒辦法安排提前回去上班，不然老版就要同意。",
        ["PL04"],
        stat(
            "性別平等工作法第 15 條第 2 項",
            "可申請提前銷假",
            "第 9～14 週｜前 8 週強制休假｜由員工主動申請",
        ),
        "mm_laptop",
    ),
    (
        "1 月 1 日當天還在 8 週產假內，就算是最後一天，也延長到 14 週；之前休完的，不能補休。",
        "一月一號當天，還在八週產假裡面，就算是最後一天，也會延長到十四週；在這之前已經休完八週，就不能補休。",
        ["PL05"],
        stat(
            "新舊制銜接｜勞動部問答",
            "延長為 14 週",
            "2027 元旦仍在產假內｜已休週數算進去｜之前已休完不適用",
        ),
        "tw_tm",
    ),
    (
        "陪產檢及陪產假，也從 7 天增加到 14 天，薪水照給。",
        "陪產檢及陪產假，也從七天增加到十四天，薪水照給。",
        ["PL06"],
        stat(
            "陪產檢及陪產假",
            "7 天 → 14 天",
            "陪產檢及陪產假合計｜薪水照給",
        ),
        "tw_city",
    ),
    (
        "想知道細節，可以看勞動部的新制問答。",
        "想知道細節，可以看勞動部的新制問答。",
        ["PL01", "PL03", "PL05"],
        stat(
            "去哪裡看",
            "勞動部新制問答",
            "性別平等工作法部分條文修正新制 Q&A｜產假薪資補助由勞保局辦理",
        ),
        "tw_alley",
    ),
    (
        "訂閱金錢怪物，每週帶你看懂，跟你有關的錢。",
        None,
        [],
        {"kind": "outro", "a": "訂閱金錢怪物", "b": "每週看懂跟你有關的錢", "btn": "訂閱"},
        None,
    ),
]

EPS = json.loads(P.read_text())["episodes"]
REJECT = set()
for e in [f"ms-{n:02d}" for n in range(1, 20)] + ["uk-01"]:
    REJECT |= set(EPS[e].get("reject", []))
REJECT |= {f"broll/tw_city_{n:02d}" for n in range(8)}
REJECT |= {f"broll/tw_res_{n:02d}" for n in range(9)}
REJECT |= {"broll/bk_phone_14", "broll/bk_atm_11"}
REJECT |= {"broll/tw_alley_06"}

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
    "title": "產假變 14 週，多出來的 6 週薪水誰付？",
    "caption": "資料：性別平等工作法、勞動基準法、勞動部新制問答",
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
d["episodes"]["ms-20"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
