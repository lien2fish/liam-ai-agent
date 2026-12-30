"""把 ms-22（《錢的誤會》議員每月 33 萬多助理費，是議員自己的錢嗎？）腳本寫進 scripts.json。只做 Short，不發長片。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "scripts.json"
B = {"kind": "broll"}


def stat(head, big, note=""):
    return {"kind": "stat", "head": head, "big": big, "note": note}


L = [
    (
        "很多人以為，直轄市議員每月最高 33 萬多的助理費，是議員自己的錢。",
        "很多人以為，直霞市議原每個月最高三十三萬多的助理費，是議原自己的錢。",
        ["AS02"],
        B,
        "tw_city",
    ),
    (
        "不是。法律寫明，這筆錢是用來補助議員聘請助理的。",
        "不是。法律寫明，這筆錢，是用來補助議原聘請助理的。",
        ["AS01", "AS05"],
        stat("條例第 6 條", "補助聘用助理", "議員本人另領研究費"),
        "mm_laptop",
    ),
    (
        "2026 年 7 月起，直轄市議員的助理費，每月上限 33 萬 6,880 元。",
        "二零二六年七月起，每位直霞市議原的助理費，每月上限三十三萬六千八百八十元。",
        ["AS02"],
        stat(
            "直轄市議員每月總額上限｜2026/7/1 起",
            "336,880 元",
            "縣（市）每月上限 169,440 元",
        ),
        "tw_mrt",
    ),
    (
        "用這筆補助，直轄市議員至少要聘 6 位助理，縣市議員至少聘 2 位。",
        "用這筆補助，每位直霞市議原，至少要聘六位助理，縣市議原至少聘兩位。",
        ["AS03"],
        stat("最少聘用人數：直轄市｜縣市", "6 人｜2 人", "用助理補助費聘用的助理"),
        "bk_law",
    ),
    (
        "以直轄市為例，假設 6 位助理用完額度平均分，每人約 5 萬 6 千元；法律沒規定要平分。",
        "以直霞市為例，假設六位助理用完額度平均分，每人大約五萬六千元；法律沒規定要平分。",
        ["ASFX", "AS03"],
        stat(
            "直轄市｜每人滿額均分試算",
            "約 5 萬 6 千元",
            "336,880÷6｜假設情境，非實際薪資",
        ),
        "mm_laptop",
    ),
    (
        "助理依法該由雇主負擔的勞健保等，由議會另外編，上限是補助費的兩成。",
        "助理依法該由雇主負擔的勞健保等，由議會另外編，上限是補助費的兩成。",
        ["AS04"],
        stat("議會另編預算・上限", "補助費的 20%", "助理適用勞基法｜勞健保、加班費、資遣費等雇主負擔"),
        "tw_tm",
    ),
    (
        "公費助理跟議員同進退，補助聘用以議員任期為限。",
        "公費助理跟議原同進退，用這筆錢聘用，最多到議原這一屆做完為止。",
        ["AS03", "AS07"],
        stat("與議員同進退", "補助以任期為限", "2026/12/25 新一屆議員就職"),
        "tw_city",
    ),
    (
        "議員本人領的是研究費；內政部解釋，性質是費用，不算薪資。",
        "議原本人領的是研究費；內政部解釋，性質是費用，不算薪資。",
        ["AS05"],
        stat("議員本人", "研究費", "內政部函釋｜屬費用，非薪資"),
        "tw_mrt",
    ),
    (
        "錢依法由地方編預算；2026 年下半年因地方預算已編好，增加的約 3 億元由中央支應。",
        "這筆錢依法由地方編預算；二零二六年下半年，因為地方預算已經編好，增加的大約三億元由中央支應。",
        ["AS06"],
        stat("依法由地方編預算｜兩項調增", "約 3 億元", "議員助理＋村里長｜2026 下半年由中央支應"),
        "tw_tm",
    ),
    (
        "依據：補助條例第 3、6、9 條，和內政部的公告、函釋。",
        "依據是補助條例，和內政部的公告、解釋。",
        ["AS01", "AS02", "AS05", "AS06"],
        stat("資料依據：補助條例", "第 3、6、9 條", "內政部公告及函釋"),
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
for e in [f"ms-{n:02d}" for n in range(1, 22)] + ["uk-01"]:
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
    "title": "直轄市議員每月 33 萬多助理費，是議員自己的錢嗎？",
    "caption": "資料：地方民意代表費用支給及村里長事務補助費補助條例、內政部",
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
d["episodes"]["ms-22"] = EP
P.write_text(json.dumps(d, ensure_ascii=False, indent=1))
print(len(L), "句", sum(len(x[0]) for x in L), "字")
