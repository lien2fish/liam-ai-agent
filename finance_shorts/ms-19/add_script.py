"""把 ms-19（《錢的誤會》日本小孩收壓歲錢，也可能要繳稅？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "在日本，小孩收到壓歲錢，一定不用繳稅？",
        "在日本，小孩收到壓歲錢，一定不用繳稅？",
        ["OY02"],
        B,
        "jp_city",
    ),
    (
        "一般的壓歲錢不用繳；但金額遠超過一般習慣，收錢的孩子就可能要繳贈與稅。",
        "一般的壓歲錢不用繳；但是金額遠遠超過一般習慣，收錢的孩子，就可能要繳贈與稅。",
        ["OY01", "OY02"],
        stat(
            "日本贈與稅｜收到的人繳",
            "收錢的孩子繳",
            "一般金額的壓歲錢免稅｜遠超過一般習慣，可能要繳",
        ),
        "jp_res",
    ),
    (
        "日本國稅廳列出：個人送的年末年始贈禮，符合社會常情的，免繳贈與稅。",
        "日本國稅廳列出來，個人送的年末年始贈禮，符合社會常情的，就不用繳贈與稅。",
        ["OY02"],
        stat(
            "日本國稅廳｜免繳贈與稅的財產",
            "符合社會常情",
            "個人送的年末年始贈禮、賀禮、慰問金等｜官方沒有寫多少錢算常情",
        ),
        "jp_shop",
    ),
    (
        "但多少才算常情，沒有明確的金額標準。",
        "但是多少錢才算一般習慣，沒有明確的金額標準。",
        ["OY02"],
        B,
        "jp_city",
    ),
    (
        "如果被認定要計入贈與，一年合計先扣 110 萬日圓，超過的部分才要繳稅。",
        "如果被認定要算進贈與，一年加起來，先扣一百一十萬日圓，超過的部分，才需要繳稅。",
        ["OY01", "OY02"],
        stat(
            "曆年課稅｜每位受贈人 1 月 1 日～12 月 31 日合計",
            "先扣 110 萬日圓",
            "合計 110 萬日圓以下不用繳、也不用申報｜110 萬不是壓歲錢上限",
        ),
        "jp_res",
    ),
    (
        "當年 1 月 1 日未滿 18 歲，用一般稅率；扣完後 200 萬日圓以內，稅率 10%。",
        "當年一月一號未滿十八歲，用一般稅率；扣完以後，兩百萬日圓以內，稅率百分之十。",
        ["OY03"],
        stat(
            "一般稅率｜受贈當年 1 月 1 日未滿 18 歲",
            "10%",
            "扣掉 110 萬日圓後｜200 萬日圓以下的部分",
        ),
        "jp_aerial",
    ),
    (
        "假設孩子一年收到 200 萬日圓，全部計入贈與：扣 110 萬，剩 90 萬，稅率 10%，要繳 9 萬日圓。",
        "假設孩子一年收到兩百萬日圓，全部算進贈與：扣掉一百一十萬，剩下九十萬，稅率百分之十，要繳九萬日圓。",
        ["OYFX"],
        stat(
            "本頻道假設試算｜非真實案例",
            "9 萬日圓",
            "（200 萬 − 110 萬）× 10%｜假設全年只有這 200 萬，全部計入一般贈與",
        ),
        "jp_city",
    ),
    (
        "申報繳納期間，原則上是隔年 2 月 1 日到 3 月 15 日。",
        "要繳的話，時間通常是隔年的二月一號到三月十五號。",
        ["OY01"],
        stat(
            "日本國稅廳｜申報與繳納",
            "隔年 2/1～3/15",
            "納稅義務人｜收到財產的人",
        ),
        "jp_res",
    ),
    (
        "台灣剛好相反：贈與稅原則上是送錢的人繳。",
        "台灣剛好相反，在台灣，贈與稅基本上，是送錢的人要繳。",
        ["OY04"],
        stat(
            "台灣《遺產及贈與稅法》第 7 條",
            "送錢的人繳",
            "原則上由贈與人繳｜贈與人行蹤不明等法定情形才改由受贈人繳",
        ),
        "mm_store",
    ),
    (
        "日本贈與稅的計算方式，可以看國稅廳的贈與稅問答。",
        "日本贈與稅的計算方式，可以看國稅廳的贈與稅問答。",
        ["OY01", "OY02", "OY03"],
        stat(
            "去哪裡看",
            "日本國稅廳",
            "Tax Answer No.4402、4405、4408、4429",
        ),
        "jp_city",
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
    "ms-18",
    "uk-01",
):
    REJECT |= set(EPS[e].get("reject", []))
REJECT |= {f"broll/tw_city_{n:02d}" for n in range(8)}
REJECT |= {f"broll/tw_res_{n:02d}" for n in range(9)}
REJECT |= {"broll/bk_phone_14", "broll/bk_atm_11"}
REJECT |= {
    "broll/jp_shop_02",
    "broll/jp_shop_05",
    "broll/jp_shop_07",
    "broll/jp_shop_10",
}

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
    "title": "日本小孩收壓歲錢，也可能要繳稅？",
    "caption": "資料：日本國稅廳 Tax Answer、台灣《遺產及贈與稅法》、財政部",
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
d["episodes"]["ms-19"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
