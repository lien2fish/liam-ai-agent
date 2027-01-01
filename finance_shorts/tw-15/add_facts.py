"""把 tw-15（台達電：新莊 15 人線圈小廠到年營收 5,548 億）查證表 research_codex.md 的 DE01–DE58 寫進 facts.json，再補 DEX1、DES1。
官方：台達年報、合併財報、股東會紀錄、董事會公告與悼文（公司自述）、證交所、經濟部、國貿署、產發署、教育部、台南市政府、成大、清大、光寶官方公告。
2027-01-02 Claude 親自核對：台達悼文（2026-12-30 辭世、享壽 92 歲、不發訃聞不辦公祭）。30 萬元創業資金口徑不一（DE50），片中不用。
"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent / "facts.json"
OFFICIAL = ("deltaww.com", "moea.gov.tw", "twse.com.tw", "trade.gov.tw", "nthu.edu.tw", "tainan.gov.tw", "nat.gov.tw", "ncku.edu.tw",
            "moe.gov.tw", "liteon.com", "dg.gov.cn")


def nums(s):
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    return sorted(set(found) | {n.replace(",", "") for n in found})


facts = {}
for row in (HERE / "research_codex.md").read_text().splitlines():
    m = re.match(r"\| (DE\d\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", row)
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

DEATH = "https://www.deltaww.com/zh-TW/press/62405"
facts["DEX1"] = {
    "claim": "台達悼文：創辦人暨榮譽董事長鄭崇華於 2026 年 12 月 30 日辭世，享壽 92 歲；遵照遺願不發訃聞、不辦公祭；自 1971 年創立台達，使命「環保 節能 愛地球」",
    "tokens": ["2026", "12", "30", "92", "1971", "31"],
    "sources": [{"name": "台達悼文（2026-12-31，2027-01-02 Claude 核對）", "url": DEATH, "official": True,
                 "quote": "台達集團創辦人暨榮譽董事長鄭崇華先生，於2026年12月30日在親人陪伴下安詳辭世，享壽92歲……自1971年創立台達以來……貫徹「環保 節能 愛地球」的使命……不發訃聞、不辦公祭"},
                {"name": "中央社（2026-12-31）", "url": "https://www.cna.com.tw/news/afe/202612310156.aspx", "official": False,
                 "quote": "轉述：台達電創辦人鄭崇華 12 月 30 日辭世，享壽 92 歲"}],
}
AR2019 = "https://filecenter.deltaww.com/ir/download/annual_report/ch/2019annual_c.pdf#page=8"
facts["DEX2"] = {
    "claim": "台達 2019 年報第 8 頁公司沿革：民國 80 年（1991 年）11 月，榮獲美國惠普 HP 頒發績優廠商獎（前一年 1990 年 4 月獲美國 IBM 績優廠商獎）",
    "tokens": ["1991", "80", "11", "1990"],
    "sources": [{"name": "台達 2019 年報 第 8 頁（2027-01-02 Claude 核對）", "url": AR2019, "official": True,
                 "quote": "民國80年 11月 榮獲美國惠普HP頒發績優廠商獎"}] + facts["DE08"]["sources"][1:],
}
facts["DEX3"] = {
    "claim": "台達 2012-06-28 董事會：海英俊接任董事長、鄭平擔任執行長；創辦人鄭崇華續任台達董事，並接受董事會敦請擔任榮譽董事長",
    "tokens": ["2012", "6", "28"],
    "sources": [{"name": "台達新聞稿（2012-06-28，2027-01-02 Claude 核對）", "url": "https://www.deltaww.com/zh-TW/press/728", "official": True,
                 "quote": "台達創辦人鄭崇華未來仍將續任台達董事並且已接受董事會敦請，擔任台達榮譽董事長"}] + facts["DE44"]["sources"][2:],
}
facts["DES1"] = {
    "claim": "本頻道換算：台達 2025 年合併營收 5,548.85 億元、營業利益 839.32 億元，營業利益率約 15.1%，也就是每 100 元營收，營業利益約 15 元",
    "tokens": ["2025", "5,548.85", "5548.85", "5,548", "5548", "839.32", "839", "15.1", "100", "15"],
    "exception": "本頻道依合併損益表換算",
    "sources": facts["DE14"]["sources"] + facts["DE15"]["sources"][:1],
}
for k, v in {"DE14": ["5,548", "5548", "2025"], "DE19": ["50.47", "50"], "DE24": ["35.55"], "DE25": ["15.31"], "DE26": ["11.96"],
             "DE49": ["5,548", "5548", "2025"], "DE20": ["32.8"], "DE22": ["6.7"], "DE14": ["5,548", "5548", "2025", "5,549", "5549"], "DE15": ["839", "2025"], "DE17": ["601", "2025"], "DE21": ["9.9"], "DE17": ["601", "2025"], "DE15": ["839", "2025"]}.items():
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
