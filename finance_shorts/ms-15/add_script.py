"""把 ms-15（《錢的誤會》英國私人停車場被收 100 英鎊，看診超時可以整張取消？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "在英國私人停車場被開單，最高 100 英鎊，看診延誤也一定得付？",
        "在英國私人停車場被開單，最高一百英鎊，看診延誤，也一定得付？",
        ["PK02", "PK03", "PK04"],
        B,
        "uk_london",
    ),
    (
        "那張單不是罰款，是業者照條款收的費用；守政府規範，才能查車籍寄單。",
        "那張單不是罰款，是業者照條款收的費用；守政府規範，才能查車籍寄單。",
        ["PK02"],
        stat(
            "政府規範｜停車費用通知範本",
            "不是罰款",
            "This is not a fine nor a penalty｜守規範才能向 DVLA 取得車籍資料",
        ),
        "uk_gov",
    ),
    (
        "12 月 21 日起，英國政府新規範在英格蘭、蘇格蘭、威爾斯生效，部分標準有過渡期。",
        "十二月二十一日起，英國政府新規範，在英格蘭、蘇格蘭、威爾斯生效，部分標準有過渡期。",
        ["PK01"],
        stat(
            "Private Parking Code of Practice｜2026 年",
            "12 月 21 日生效",
            "私人土地停車場｜北愛爾蘭、公共道路路邊、地方政府停車場不適用｜過渡細節以 GOV.UK 為準",
        ),
        "uk_london",
    ),
    (
        "開車的人或乘客突然生病、看診超時延誤、車子故障，申訴並附可靠證據，應整張取消。",
        "開車的人，或乘客突然生病、看診超時延誤、車子故障，申訴並附上可靠的證據，應該整張取消。",
        ["PK04"],
        stat(
            "規範第 19 條｜申訴後應取消",
            "整張取消",
            "突然生病｜看診超時延誤｜駕駛托育延誤｜車子故障｜要申訴、附證據",
        ),
        "uk_gov",
    ),
    (
        "繳費機壞了又沒有合理替代方式，或已付款、只把 O 打成 0，也一樣。",
        "繳費機壞了，又沒有合理替代方式；或已經付款，只把字母歐，打成數字零，也一樣。",
        ["PK04"],
        stat(
            "同樣應取消",
            "機器故障或誤植",
            "無合理替代付款方式（場規要求離場就得離開）｜已付款、0 和 O 輕微誤植",
        ),
        "uk_london",
    ),
    (
        "已付款卻填了別台車車牌，或停車證沒擺出來、事後補交，申訴後改收 20 英鎊。",
        "已經付款，卻填了別台車的車牌；或停車證沒擺出來、事後補交，申訴之後，改收二十英鎊。",
        ["PK05"],
        stat(
            "第一階段申訴後減收",
            "20 英鎊",
            "補交當時有效證件副本｜14 天內付｜身障證首次減收，之後由業者裁量",
        ),
        "uk_gov",
    ),
    (
        "公眾停車場通常至少有 5 分鐘決定要不要停，時間到還有至少 10 分鐘寬限，短時停車場除外。",
        "公眾停車場，通常至少有五分鐘決定要不要停；時間到了，還有至少十分鐘寬限，短時停車場除外。",
        ["PK06"],
        stat(
            "停車時間到之後",
            "至少寬限 10 分鐘",
            "停車前考慮期通常至少 5 分鐘｜兩段不能合併當免費停車｜預約時已給條款可無考慮期",
        ),
        "uk_london",
    ),
    (
        "但上限沒降，還是 100 英鎊；政府問意見時，回應的開車族有 58.8% 反對。",
        "但上限沒降，還是一百英鎊；政府問意見的時候，回應的開車族，有百分之五十八點八反對。",
        ["PK03", "PK08"],
        stat(
            "政府諮詢｜回覆的駕駛人",
            "58.8% 反對",
            "反對維持 £100 上限｜開單 14 天內付清至少折 40%",
        ),
        "uk_gov",
    ),
    (
        "逾期不付，業者最多可再加 70 英鎊追討費，但不代表每一案都有權收。",
        "逾期不付，業者最多可以再加七十英鎊追討費，但不代表每一案都有權收。",
        ["PK07"],
        stat(
            "逾期未付",
            "最多加 70 英鎊",
            "只限追討用途｜政府：上限不代表每案都公平可收",
        ),
        "uk_london",
    ),
    (
        "申訴條件，列在英國政府私人停車規範的第 19 條。",
        "申訴條件，列在英國政府私人停車規範的，第十九條。",
        ["PK04"],
        stat(
            "去哪裡看",
            "GOV.UK",
            "Private Parking Code of Practice｜第 19 條 Appeals Charter",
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
    "uk-01",
):
    REJECT |= set(EPS[e].get("reject", []))
REJECT |= {f"broll/tw_city_{n:02d}" for n in range(8)}
REJECT |= {f"broll/tw_res_{n:02d}" for n in range(9)}
REJECT |= {"broll/bk_phone_14", "broll/bk_atm_11"}  # ms-10：videvo 浮水印、美元鈔票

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
    "title": "英國停車違規費最高 100 英鎊，看診超時能取消？",
    "caption": "資料：英國住房、社區及地方政府部 Private Parking Code of Practice",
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
d["episodes"]["ms-15"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
