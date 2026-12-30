"""把 tw-11（一杯手搖飲，錢被誰分走？）查證表 research_codex.md 的 BT01–BT60 寫進 facts.json，再補 BTX／BTS。
官方網域與公司申報原文 official=true；媒體、產業分析只當佐證。BT17–BT20（六角 2022 年）只作歷史對照，稿子用 2025 年的 BT46–BT52。
12-31 Claude 已親自核對：經濟部 121278 新聞稿（BT01–08）、經濟部經營實況調查表 9／摘要（BT57–60）、立法院專報 25%～35%（BT31）、
公平會結合案（BT28–29）、勞動部 47.1 元（BT35）、財政部稅籍統計（BT09）、六角 2025 年報原檔第 5、97、112、114、130 頁（BT46–52、BTX1–2）。
"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent / "facts.json"
OFFICIAL = (
    "moea.gov.tw",
    "mof.gov.tw",
    "ftc.gov.tw",
    "mol.gov.tw",
    "moenv.gov.tw",
    "cha.gov.tw",
    "tbrs.gov.tw",
    "agrstat.moa.gov.tw",
    "mohw.gov.tw",
    "dgbas.gov.tw",
    "ly.gov.tw",
    "ntbt.gov.tw",
    "ntbsa.gov.tw",
    "investtaiwan.nat.gov.tw",
    "etax.nat.gov.tw",
    "law-out.mof.gov.tw",
    "lakaffagroup.com",
    "cdn.lakaffagroup.com",
    "weichuan.com.tw",
)
LK = "https://s3.ap-northeast-1.wasabisys.com/cdn.lakaffagroup.com/2026/07/2025-%E5%B9%B4%E5%BA%A6%E5%85%AC%E5%8F%B8%E5%B9%B4%E5%A0%B1.pdf"


def nums(s):
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    return sorted(set(found) | {n.replace(",", "") for n in found})


facts = {}
for row in (HERE / "research_codex.md").read_text().splitlines():
    m = re.match(r"\| (BT\d\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", row)
    if not m:
        continue
    fid, claim, quote, links, _, conf = m.groups()
    srcs = []
    for name, url in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", links.replace("<br>", " ")):
        off = any(d in url for d in OFFICIAL)
        srcs.append(
            {
                "name": name,
                "url": url,
                "official": off,
                "quote": quote if off else "轉述：" + claim,
            }
        )
    facts[fid] = {
        "claim": claim,
        "tokens": nums(claim + " " + quote),
        "sources": srcs,
        "confidence": conf,
    }

# 六角 2025 年報：financialfilings 是鏡像，改放公司官網原檔為第一來源
for fid, page, quote in [
    ("BT46", 130, "營業收入 4,299,913"),
    ("BT47", 130, "營業成本 2,079,824"),
    ("BT48", 130, "營業毛利 2,220,089"),
    ("BT49", 130, "營業費用 2,078,099"),
    ("BT50", 130, "營業淨利 140,114"),
    ("BT51", 112, "外銷 小計 1,328,429 30.9 內銷 2,971,484 69.1"),
    ("BT52", 114, "目前已於全球 63 個國家及地區設有超過 1,000 家門市"),
]:
    facts[fid]["sources"].insert(
        0,
        {
            "name": f"六角國際 2025 年度年報（公司官網原檔）第 {page} 頁",
            "url": f"{LK}#page={page}",
            "official": True,
            "quote": quote,
        },
    )

MOEA_SUM = (
    "https://www.moea.gov.tw/MNS/populace/news/wHandNews_File.ashx?file_id=128487"
)
for fid in ("BT57", "BT60"):
    facts[fid]["sources"].append(
        {
            "name": "經濟部統計處 批發、零售及餐飲業經營實況調查（114 年）摘要",
            "url": MOEA_SUM,
            "official": True,
            "quote": "飲料店 營業收入 1,426 億元 營業淨利 203 億元 營業利益率 14.2%",
        }
    )

EXTRA = {
    "BT02": ["2025", "9"],
    "BT04": ["2024", "1,300"],
    "BT06": ["2024", "19.1"],
    "BT07": ["2021", "2024", "10.4"],
    "BT08": ["12", "1"],
    "BT10": ["2023", "2025", "0.8", "12.4"],
    "BT14": ["5"],
    "BT15": ["2024", "9"],
    "BT21": ["2026", "196"],
    "BT22": ["2027", "1", "205"],
    "BT23": ["10"],
    "BT27": ["2024", "20", "4"],
    "BT28": ["2024", "12", "25"],
    "BT31": ["2024", "25", "35"],
    "BT33": ["2026", "7", "21"],
    "BT35": ["2027", "1", "45", "47.1"],
    "BT41": ["1"],
    "BT43": ["5"],
    "BT45": ["5"],
    "BT46": ["2025", "43"],
    "BT48": ["51.63"],
    "BT50": ["1.4", "3.26"],
    "BT51": ["2025", "30.9"],
    "BT52": ["63", "1,000"],
    "BT53": ["九成"],
    "BT57": ["2025", "1,426", "203"],
    "BT58": ["45.9"],
    "BT59": ["22.9"],
    "BT60": ["14.2", "203", "2025"],
}
EXTRA.update({"BT05": ["10", "1", "2025"], "BT20": ["2022", "3"], "BT16": ["7", "9", "7.9"]})
for k, v in EXTRA.items():
    facts[k]["tokens"] = sorted(set(facts[k]["tokens"]) | set(v))

facts["BTX1"] = {
    "claim": "六角國際 2020 年併購天恩粉圓，達到上游物料垂直整合；2025 年 1 月以 2.72 億元收購翰林茶館母公司翰林國際全部股權；集團另有段純貞牛肉麵、銀座杏子日式豬排、春上布丁蛋糕等餐飲品牌",
    "tokens": ["2020", "2025", "1", "2.72"],
    "sources": [
        {
            "name": "六角國際 2025 年度年報（公司官網原檔）第 97 頁",
            "url": f"{LK}#page=97",
            "official": True,
            "quote": "2020 年度併購天恩粉圓股份有限公司，達到上游物料垂直整合……2025年 1月上旬，斥資 2.72 億元收購擁旗下有珍奶創始品牌「翰林茶館」的翰林國際全數股權",
        },
        {
            "name": "中時新聞網 2025-01-07",
            "url": "https://chinatimes.com/realtimenews/20250107002091-260410",
            "official": False,
            "quote": "轉述：六角國際以 2.72 億元併購翰林茶館",
        },
        {
            "name": "數位時代（LINE TODAY 轉載）",
            "url": "https://today.line.me/tw/v3/article/DRXyQ68",
            "official": False,
            "quote": "轉述：六角國際併購翰林國際 2.72 億元、天恩粉圓等珍奶原料廠",
        },
    ],
}
facts["BTX2"] = {
    "claim": "六角國際 2025 年「加盟、代理及其他相關收入」1,529,733 仟元（約 15.3 億元）占合併營收 35.58%，直營收入占 64.42%；營運模式為向上游取得原物料，配送至直營店、代理商或加盟店",
    "tokens": ["2025", "1,529,733", "15.3", "35.58", "64.42"],
    "sources": [
        {
            "name": "六角國際 2025 年度年報（公司官網原檔）第 97 頁 營業比重",
            "url": f"{LK}#page=97",
            "official": True,
            "quote": "加盟、代理及其他相關收入 1,529,733 35.58 直營收入 2,770,180 64.42 合計 4,299,913 100.00",
        },
        {
            "name": "六角國際 2024 年永續報告書",
            "url": "https://s3.ap-northeast-1.wasabisys.com/cdn.lakaffagroup.com/2025/08/%E5%85%AD%E8%A7%92%E5%9C%8B%E9%9A%9B2024-ESG%E5%A0%B1%E5%91%8A%E6%9B%B8-0825.pdf",
            "official": True,
            "quote": "我們主要餐飲營運模式為：向上游供應商取得原物料，自行研發新口味飲品及設計餐點，將原物料配送至直營店、代理商或加盟店",
        },
    ],
}
TBRS = "https://www.tbrs.gov.tw/redirect_files.php?file_name=bi178vh8cB59U8NIShNZeYGfThts8WGPlusCGSQWGEqualWGEqualMzJQbXIfUB6j62OhKGm0ab3kJFbnR5OgLG7ahtXMrVY5MbblT716&id=4890#page=65"
facts["BTX3"] = {
    "claim": "台灣每年茶葉進口量約 3 萬公噸，其中越南占一半以上；農業部 2024 年年報茶葉及其製品進口 29,571 公噸",
    "tokens": ["3", "29,571", "2024"],
    "sources": [
        {
            "name": "農業部茶及飲料作物改良場 2025 年度計畫",
            "url": TBRS,
            "official": True,
            "quote": "臺灣每年茶葉進口量約3萬公噸，其中越南佔一半以上",
        },
        {
            "name": "農業部 農業統計年報 2024",
            "url": "https://agrstat.moa.gov.tw/moasdweb/book/Book_File.ashx?chapter_id=1427_35_2#page=3",
            "official": True,
            "quote": "茶葉及其製品 29 571 公噸",
        },
    ],
}

MOEA_T9 = facts["BT57"]["sources"]
facts["BTS1"] = {
    "claim": "本頻道試算：經濟部 2025 年飲料店業營業收入 142,563 百萬元，銷貨成本（原材物料及燃料）65,465 占 45.9%、薪資福利 32,623 占 22.9%、"
    "其他營業支出 24,164 占 17.0%（營業支出 122,252 減前兩項）、營業淨利 20,312 占 14.2%；換算一杯 60 元：原料約 27.6 元、人事約 13.7 元、"
    "其他約 10.2 元、淨利約 8.5 元；原料加人事約 41.3 元；其他 85.8 元；內容整理至 2026 年 12 月 31 日",
    "tokens": [
        "2025",
        "142,563",
        "65,465",
        "45.9",
        "32,623",
        "22.9",
        "24,164",
        "17",
        "17.0",
        "122,252",
        "20,312",
        "14.2",
        "60",
        "27.6",
        "13.7",
        "10.2",
        "8.5",
        "8",
        "41.3",
        "41",
        "85.8",
        "100",
        "2026",
        "12",
        "31",
    ],
    "sources": MOEA_T9,
    "exception": "本頻道試算：用整個飲料店業（含手搖飲以外的飲料店）的平均比例換算，不是單一店家的帳；調查沒有單列房租",
}
facts["BTS2"] = {
    "claim": "本頻道試算：一杯 60 元外送，抽成 35% 平台 21 元、店家收到 39 元；抽成 25% 平台 15 元、店家收到 45 元；平均原料加人事約 41.3 元",
    "tokens": ["60", "35", "21", "39", "25", "15", "45", "41.3", "41"],
    "sources": facts["BT31"]["sources"] + MOEA_T9[:1],
    "exception": "本頻道試算：抽成率用經濟部 2024 年估計區間的上下緣，未含月租、廣告費、設備租金；實際依各店合約",
}
facts["BTS3"] = {
    "claim": "本頻道試算：標價 60 元內含 5% 營業稅，60÷1.05×5%≈2.86 元",
    "tokens": ["60", "5", "1.05", "2.86"],
    "sources": facts["BT45"]["sources"] + facts["BT43"]["sources"][:1],
    "exception": "本頻道試算：適用一般加值型營業人；小規模營業人稅率 1%",
}
facts["BTS4"] = {
    "claim": "本頻道試算：2027 年最低時薪 205 元 ÷ 60 元 ≈ 3.4 杯",
    "tokens": ["2027", "205", "60", "3.4", "3"],
    "sources": facts["BT22"]["sources"],
    "exception": "本頻道試算：只比售價，不代表店家的人事成本結構",
}
facts["BTS5"] = {
    "claim": "本頻道試算：2022～2026 年每年 11 月外食費年增率 5.81%、4.21%、3.06%、3.51%、3.16%，連乘 5 年累計約 21.34%（約 21%）；每年都在 3% 以上",
    "tokens": [
        "2022",
        "2023",
        "2024",
        "2025",
        "2026",
        "11",
        "5.81",
        "4.21",
        "3.06",
        "3.51",
        "3.16",
        "21.34",
        "21",
        "5",
        "3",
    ],
    "sources": facts["BT36"]["sources"][:1] + facts["BT40"]["sources"],
    "exception": "本頻道試算：用公布的四捨五入年增率連乘；外食費包含所有外食，不是只有手搖飲",
}

# 12-31 Codex 審稿：調查的營業收入不含營業稅，一杯 60 元要先拆掉內含 5% 營業稅（57.14 元）再套比例
facts["BTS1"]["claim"] = (
    "本頻道試算：經濟部 2025 年飲料店業營業收入 142,563 百萬元，銷貨成本（原材物料、燃料及兼銷商品）65,465 占 45.9%、"
    "薪資福利 32,623 占 22.9%、其他營業支出 24,164 占 17.0%（營業支出 122,252 減前兩項）、營業淨利 20,312 占 14.2%；"
    "每賣 100 元（未稅）其他 85.8 元；一杯 60 元含 5% 營業稅，未稅約 57.14 元，照比例：銷貨成本約 26.2 元、人事約 13.1 元、"
    "其他約 9.7 元、營業利益約 8.1 元（約 8 元）；內容整理至 2026 年 12 月 31 日"
)
facts["BTS1"]["tokens"] = sorted(set(facts["BTS1"]["tokens"]) | {"57.14", "26.2", "13.1", "9.7", "8.1", "8", "5", "2.86"})
facts["BTS1"]["exception"] = "本頻道試算：用整個飲料店業（含手搖飲以外的飲料店）的平均比例換算，假設一般加值型營業人、售價 60 元含 5% 營業稅；不是單一店家的帳；調查沒有單列房租；營業利益未計業外損益與所得稅"
facts["BTS2"]["claim"] += "；兩種費率一杯差 6 元"
facts["BTS2"]["tokens"] = sorted(set(facts["BTS2"]["tokens"]) | {"6"})
facts["BTS2"]["exception"] = "本頻道試算：假設外送售價也是 60 元，抽成率用經濟部 2024 年估計區間的上下緣（不是上限），未含月租、廣告費、設備租金；實際依各店合約"
EXTRA2 = {"BT14": ["2022", "7", "5"], "BT13": ["2024"], "BT53": ["九成"]}
for k, v in EXTRA2.items():
    facts[k]["tokens"] = sorted(set(facts[k]["tokens"]) | set(v))

d = json.loads(P.read_text())
d["facts"].update(facts)
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
bad = {
    k: (len(v["sources"]), sum(s["official"] for s in v["sources"]))
    for k, v in facts.items()
    if len(v["sources"]) < 2 or not any(s["official"] for s in v["sources"])
}
print(len(facts), "facts；不足兩來源或缺官方：", bad)
