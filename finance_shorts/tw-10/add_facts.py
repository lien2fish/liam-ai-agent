"""把 tw-10 查證表（research_codex.md 的 LB01–LB44）寫進 facts.json。
官方網域的來源 official=true；媒體與學術只當佐證。LB39–LB44 是「查不到或矛盾」，只作備註不進稿。"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent / "facts.json"
OFFICIAL = ("mol.gov.tw", "bli.gov.tw", "blf.gov.tw", "ey.gov.tw", "ly.gov.tw", "law.moj.gov.tw",
            "president.gov.tw", "gov.tw/News", "ssa.gov", "treasury.gov", "govinfo.gov", "rrb.gov",
            "mhlw.go.jp", "nenkin.go.jp")


def nums(s):
    return sorted({n for n in re.findall(r"\d[\d,]*(?:\.\d+)?", s)} | {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", s)})


facts = {}
for row in (HERE / "research_codex.md").read_text().splitlines():
    m = re.match(r"\| (LB\d\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", row)
    if not m:
        continue
    fid, claim, quote, links, _, conf = m.groups()
    srcs = []
    for name, url in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", links.replace("<br>", " ")):
        off = any(d in url for d in OFFICIAL)
        srcs.append({"name": name, "url": url, "official": off,
                     "quote": quote if off else "轉述：" + claim})
    facts[fid] = {"claim": claim, "tokens": nums(claim + " " + quote), "sources": srcs, "confidence": conf}

EXTRA = {
    "LB01": ["1", "21", "2022", "2025", "14"], "LB02": ["2020", "2023"], "LB03": ["3"],
    "LB04": ["132298", "132,298", "29,422", "2", "9,422", "10.29", "13.23"], "LB13": ["7", "2020"], "LB14": ["8"],
    "LB16": ["3", "2026", "1", "21"], "LB17": ["1", "3,035", "1,598", "1598"], "LB18": ["1", "6,498", "2,920", "2,921", "10"],
    "LB23": ["1"], "LB24": ["1"], "LB26": ["201", "5,310", "2025"], "LB29": ["1", "12", "2027", "11.5"],
    "LB30": ["13", "20", "0.5", "10", "1"], "LB34": ["2026", "4"],
}
for k, v in EXTRA.items():
    facts[k]["tokens"] = sorted(set(facts[k]["tokens"]) | set(v))

ACT = "https://www.bli.gov.tw/Files/24897"
facts["LBD1"] = {
    "claim": "精算負債＝現行參加人員過去年資產生的未來給付義務現值，加上已開始領取各項年金者的未來給付義務現值；精算負債大於基金資產的部分稱為未提存精算負債",
    "tokens": [],
    "sources": [{"name": "勞保局 勞工保險普通事故保險費率精算報告（113 年度）第 76 頁", "url": ACT + "#page=85", "official": True,
                 "quote": "現行參加人員過去服務年資按給付辦法所產生的未來給付義務現值，不再繳交保費且開始領取各項年金給付之所有未來給付義務現值，合計稱之為精算負債。當精算負債大於基金資產，稱之為未提存精算負債"}]
                + facts["LB04"]["sources"],
}
facts["LB07"]["claim"] = "本次假設：同時具備一次請領老年給付和老年年金請領資格者，選年金的比率為 92%"
facts["LB07"]["sources"].insert(0, {"name": "勞保局 精算報告（113 年度）第 57 頁 老年年金給付選擇比率", "url": ACT + "#page=66", "official": True,
                                     "quote": "針對同時具備一次請領老年給付和老年年金之請領資格者……當老年年金給付選擇比率由92%上升至95%時"})

S21 = facts["LB21"]["sources"]
facts["LBS1"] = {
    "claim": "本頻道試算：平均月投保薪資 45,800 元（2026、2027 年上限）、年資 30 年：第一式 45,800×30×0.775%＋3,000≈13,649 元，"
             "第二式 45,800×30×1.55%＝21,297 元，擇高 21,297 元；年資 20 年第二式 14,198 元（少 7,099 元）；"
             "提前 5 年 21,297×80%≈17,038 元，延後 5 年 21,297×120%≈25,556 元；內容整理至 2026 年 12 月 23 日",
    "tokens": ["45,800", "45800", "30", "0.775", "3,000", "13,649", "1.55", "21,297", "20", "14,198", "7,099",
               "5", "80", "17,038", "120", "25,556", "2026", "12", "23", "2027"],
    "sources": S21 + facts["LB22"]["sources"][:1] + facts["LB23"]["sources"][:1] + facts["LB27"]["sources"][:2],
    "exception": "本頻道試算：以投保薪資上限、平均月投保薪資等於上限計；未含其他年金或特殊身分；提前／延後按整年計",
}
d = json.loads(P.read_text())
d["facts"].update(facts)
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
print(len(facts), "facts；(來源, 官方)：", {k: (len(v["sources"]), sum(s["official"] for s in v["sources"])) for k, v in facts.items()})
