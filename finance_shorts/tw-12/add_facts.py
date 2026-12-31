"""把 tw-12（三商美邦怎麼了？）查證表 research_codex.md 的 ML01–ML60 寫進 facts.json，再補 MLX／MLS。
官方網域、主管機關與公司申報原文 official=true；重訊轉載、媒體只當佐證。ML55–ML60 是「查不到或矛盾」，稿子不引用。
12-31 Claude 已親自核對：立法院預算中心表 3（ML18–ML21 RBC／淨值比）、玉山金 9/1 與 12/1 新聞（ML39、ML41、ML48、ML49）、
三商壽 111 年自結（ML15、ML24、MLX1）、三商投控 114 年合併財報第 72～77 頁次順位債（ML29–ML31、MLS1）、玉山人壽公司簡介（ML01、ML41）。
"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent / "facts.json"
OFFICIAL = (
    "fsc.gov.tw",
    "ly.gov.tw",
    "mli.com.tw",
    "esunfhc.com",
    "esunbank.com",
    "esunlife.com.tw",
    "twse.com.tw",
    "ftc.gov.tw",
    "cbc.gov.tw",
    "tii.org.tw",
    "mercuries.com.tw",
    "mfb.com.tw",
    "simplemartretail.com",
    "tigf.org.tw",
    "vac.gov.tw",
    "cip.gov.tw",
    "skl.com.tw",
    "entrust.com.tw",
    "sinotrade.com.tw",
)
FS114 = "https://www.mercuries.com.tw/storage/system/investment/01/1-2/114-S4-merge.pdf"


def nums(s):
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    return sorted(set(found) | {n.replace(",", "") for n in found})


facts = {}
for row in (HERE / "research_codex.md").read_text().splitlines():
    m = re.match(r"\| (ML\d\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", row)
    if not m:
        continue
    fid, claim, quote, links, _, conf = m.groups()
    srcs = []
    for name, url in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", links.replace("<br>", " ")):
        off = any(d in url for d in OFFICIAL)
        srcs.append({"name": name, "url": url, "official": off, "quote": quote if off else "轉述：" + claim})
    facts[fid] = {"claim": claim, "tokens": nums(claim + " " + quote), "sources": srcs, "confidence": conf}

# 公司自結官方原文已親自核對（111 年自結），補第二來源
facts["ML15"]["sources"].append(
    {"name": "時報資訊（2023-06 股東會報導）", "url": "https://wantrich.chinatimes.com/news/20230719900139-420101",
     "official": False, "quote": "轉述：三商壽 2022 年稅後虧損 136.6 億元"}
)
for k, v in {"ML45": ["15"], "ML40": ["100"], "ML48": ["2026", "09", "01"], "ML54": ["100"], "ML20": ["136.3"], "ML21": ["6"]}.items():
    facts[k]["tokens"] = sorted(set(facts[k]["tokens"]) | set(v))
facts["ML19"]["tokens"] = sorted(set(facts["ML19"]["tokens"]) | {"2023", "200", "一半"})

facts["MLX1"] = {
    "claim": "三商美邦 2022 年 7 月以 83.5 億元處分內湖精英大樓，獲利 12.6 億元，作為補資本的資產活化方案之一",
    "tokens": ["2022", "7", "83.5", "12.6"],
    "sources": [
        {"name": "三商美邦人壽 111 年度自結說明", "url": facts["ML15"]["sources"][0]["url"], "official": True,
         "quote": "111年7月以83.5億處分內湖精英大樓，獲利12.6億元"},
        {"name": "工商時報 2022-07", "url": "https://ctee.com.tw/news/real-estate/673671.html", "official": False,
         "quote": "轉述：中國人壽以 83.5 億元標下三商美邦內湖精英大樓"},
    ],
}
facts["MLS1"] = {
    "claim": "本頻道加總：三商美邦 2024 年 9 月到 2025 年 12 月發行 6 期有擔保累積次順位公司債，20＋5＋14.4＋32＋36.4＋92.5＝200.3 億元；"
    "三商投控合併財報 2025 年底有擔保累積次順位公司債 20,030,000 仟元；其中 2025 年 4 期共 175.3 億元；票面利率 3.8%",
    "tokens": ["2024", "9", "2025", "12", "6", "20", "5", "14.4", "32", "36.4", "92.5", "200.3", "200", "20,030,000", "4", "175.3", "3.8", "六", "8", "10", "11", "31", "2026"],
    "exception": "本頻道依三商投控 2025 年合併財報附註逐期加總；2014、2016、2021 年發行的無到期日次順位債不計入",
    "sources": [
        {"name": "三商投控 2025 年度合併財報 第 72～77 頁 應付債券附註", "url": FS114 + "#page=72", "official": True,
         "quote": "有擔保累積次順位公司債 20,030,000 2,500,000……發行總額 20億元整 發行日 113年 9月 27日……發行總額 92.5億元整 發行日 114年 12月 30日 票面利率 固定年利率 3.8%"},
        facts["ML29"]["sources"][-1],
    ],
}

d = json.loads(P.read_text())
d["facts"].update(facts)
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
bad = {k: (len(v["sources"]), sum(s["official"] for s in v["sources"])) for k, v in facts.items()
       if len(v["sources"]) < 2 or not any(s["official"] for s in v["sources"])}
print(len(facts), "facts；不足兩來源或缺官方：", bad)
