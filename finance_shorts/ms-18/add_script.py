"""把 ms-18（《錢的誤會》英格蘭房東寄信漲房租，房客申訴，結果可能比原本還少？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "在英格蘭租屋，房東寄信說要漲房租，房客只能照付？",
        "在英格蘭租房子，房東寄信說要漲房租，房客只能照付？",
        ["RH01"],
        B,
        "uk_home",
    ),
    (
        "不一定。房客可以申請裁判所定租金，結果不會比房東提的高，甚至可能更低。",
        "不一定。房客可以申請裁判所來定租金，結果不會比房東提的高，甚至可能更低。",
        ["RH02", "RH03"],
        stat(
            "英格蘭私人租屋｜定期滾動租約（assured periodic tenancy）",
            "不會比房東提的高",
            "申請裁判所裁定市場租金｜結果可能一樣或更低",
        ),
        "uk_gov",
    ),
    (
        "2026 年 5 月 1 日起，房東一年只能漲一次，新租約第一年不能漲，要用 Form 4A 提前兩個月通知。",
        "二零二六年五月一號起，房東一年只能漲一次，新租約第一年不能漲，要用政府規定的表格，提前兩個月通知。",
        ["RH01"],
        stat(
            "《租客權利法》｜2026 年 5 月 1 日起",
            "一年最多漲一次",
            "新租約第一年不能漲｜Form 4A｜至少提前 2 個月通知",
        ),
        "uk_home",
    ),
    (
        "覺得漲太多，要在通知寫的新租金起算日前申請，規費 47 英鎊。",
        "覺得漲太多，要在通知寫的新租金起算日以前申請，規費四十七英磅。",
        ["RH02"],
        stat(
            "向第一級裁判所（房產庭）申請",
            "規費 47 英鎊",
            "通知寫的起算日前提出｜存款極少且低收入或領特定津貼，可申請減免｜常採書面審理",
        ),
        "uk_gov",
    ),
    (
        "裁判所評估市場租金，跟房東提的金額比，用比較低的那個。",
        "裁判所會評估市場租金，跟房東提的金額比，用比較低的那個。",
        ["RH03"],
        stat(
            "《1988 年住房法》第 14ZB 條",
            "兩者取低",
            "看租約條件、屋況、附近成交租金｜沒有用原本租金當下限",
        ),
        "uk_home",
    ),
    (
        "假設月租 1,000 英鎊，房東要漲到 1,150；認定行情 950，新租金就是 950，比原本一年少付 600。",
        "假設月租一千英磅，房東要漲到一千一百五十；認定行情九百五十，新租金就是九百五十，比原本一年少付六百。",
        ["RHFX"],
        stat(
            "本頻道假設試算｜非真實案例",
            "1,150 → 950",
            "原本月租 £1,000｜行情 £950 就付 £950｜每月少 £50、一年少 £600",
        ),
        "uk_london",
    ),
    (
        "認定行情 1,200，也只付 1,150；申訴不保證不漲。",
        "如果認定行情一千兩百，也只付一千一百五十；申訴不保證不漲。",
        ["RHFX", "RH03"],
        stat(
            "行情比房東提的高",
            "照付 1,150",
            "不會變成 £1,200｜申訴不保證不漲",
        ),
        "uk_home",
    ),
    (
        "原定日期過了才裁定，從裁定當天或之後的第一個租期算起，不往前補收。",
        "原定日期過了才裁定，就從裁定當天或之後的第一個租期算起，不往前補收。",
        ["RH04"],
        stat(
            "第 14ZB 條｜新租金何時起算",
            "不往前補收",
            "原定日已過：裁定當天或之後第一個租期｜過度困難可延，裁定日起 2 個月內",
        ),
        "uk_gov",
    ),
    (
        "通知期不足或漲價間隔太短，裁判所若認定通知無效，就不用付這次提議的新租金。",
        "通知期不夠，或是漲價間隔太短，裁判所如果認定通知無效，就不用付這次提議的新租金。",
        ["RH05"],
        stat(
            "第 13 條通知",
            "通知可能無效",
            "通知期不足 2 個月｜兩次調漲生效日間隔不足 52 週等｜由裁判所認定",
        ),
        "uk_home",
    ),
    (
        "這些規定，在英國政府 GOV.UK 的房客指南都查得到。",
        "這些規定，在英國政府的房客指南，都查得到。",
        ["RH01", "RH03", "RH04"],
        stat(
            "去哪裡看",
            "GOV.UK",
            "Apply for an open market rent determination｜Housing Act 1988 s.14ZB",
        ),
        "uk_gov",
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
    "ms-11",
    "ms-12",
    "ms-13",
    "ms-14",
    "ms-15",
    "ms-16",
    "ms-17",
    "uk-01",
):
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
    "title": "英格蘭房東漲房租，房客申訴結果可能更低？",
    "caption": "資料：英國政府 GOV.UK、HMCTS、Housing Act 1988 s.14ZB",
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
d["episodes"]["ms-18"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
