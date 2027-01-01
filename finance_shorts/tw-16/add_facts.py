"""把 tw-16（銀行帳戶管理費：存款不到 50 萬，對銀行值多少）查證表 research_codex.md 的 BK01–BK52 寫進 facts.json，再補 BKS1。
官方：渣打、星展、滙豐、摩根大通、花旗、澳盛等銀行官方公告與收費表（公司自述），金管會函令、法規資料庫、中央銀行、香港金管局。
2027-01-02 Claude 親自核對：渣打 2026-12-30 公告（一般客戶改免收、所有客戶均未收取、無收費時程、優逸 50 萬／優先 300 萬／私人 3,000 萬三級表列）。
"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent / "facts.json"
OFFICIAL = (
    "sc.com",
    "banking.gov.tw",
    "fsc.gov.tw",
    "law.moj.gov.tw",
    "cbc.gov.tw",
    "dbs.com",
    "hsbc.com",
    "hsbc.co.uk",
    "chase.com",
    "hkma.gov.hk",
    "citigroup.com",
    "anz.com",
    "cdic.gov.tw",
    "bot.com.tw",
    "ctbcbank.com",
)
SC1230 = "https://www.sc.com/tw/latest-announcement/account-management-fee-announcement-20261230/"


def nums(s):
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    return sorted(set(found) | {n.replace(",", "") for n in found})


facts = {}
for row in (HERE / "research_codex.md").read_text().splitlines():
    m = re.match(r"\| (BK\d\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", row)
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

facts["BKS1"] = {
    "claim": "本頻道試算（同假設：10 萬約 1,370 元、30 萬約 4,110 元）：2026 年第 2 季本國銀行加權平均存款利率 1.14%、放款利率 2.51%，利差 1.37 個百分點；"
    "50 萬元存款若同額按平均利率放款一年，利息差約 50 萬 × 1.37% ＝ 6,850 元，未扣任何營運成本、呆帳與稅，不是銀行從一位客戶身上的淨利",
    "tokens": [
        "2026",
        "2",
        "1.14",
        "2.51",
        "1.37",
        "50",
        "6,850",
        "6850",
        "500,000",
        "500000",
        "10",
        "1,370",
        "1370",
        "30",
        "4,110",
        "4110",
    ],
    "exception": "本頻道用央行公布的全體本國銀行平均利率試算；假設本金全年不變、單利、同額全數貸出，實際以各銀行為準",
    "sources": facts["BK20"]["sources"] + facts["BK19"]["sources"][:1],
}
for k, v in {
    "BK01": ["2026", "12", "30", "100", "50", "14"], "BK25": ["8"],
    "BK09": ["50", "100"],
    "BK10": ["300", "500"],
    "BK11": ["3,000", "3000", "1,000", "1000"],
    "BK03": ["2026", "12", "16", "100", "50"],
    "BK07": ["2026", "12", "28"],
    "BK08": ["60"],
    "BK15": ["60"],
}.items():
    facts[k]["tokens"] = sorted(set(facts[k]["tokens"]) | set(v))
facts["BK01"]["sources"].insert(
    0,
    {
        "name": "渣打銀行公告（2026-12-30，2027-01-02 Claude 核對）",
        "url": SC1230,
        "official": True,
        "quote": "本行原公告一般客戶新臺幣100元之「帳戶管理費」條款，調整為免收帳戶管理費",
    },
)

d = json.loads(P.read_text())
d["facts"].update(facts)
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
bad = {
    k: (len(v["sources"]), sum(s["official"] for s in v["sources"]))
    for k, v in facts.items()
    if len(v["sources"]) < 2 or not any(s["official"] for s in v["sources"])
}
print(len(facts), "facts；不足兩來源或缺官方：", bad)
