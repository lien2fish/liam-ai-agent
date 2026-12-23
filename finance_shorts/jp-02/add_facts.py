"""把 jp-02 查證表（research_codex.md 的 JM01–JM31）與本集試算寫進 facts.json。
官方網域的來源 official=true；媒體與民間整理只當佐證。"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent / "facts.json"
OFFICIAL = ("boj.or.jp", "bk.mufg.jp", "mizuhobank.co.jp", "smbc.co.jp", "netbk.co.jp",
            "paypay-bank.co.jp", "jhf.go.jp", "mlit.go.jp", "flat35.com", "cbc.gov.tw",
            "federalreserve.gov")


def nums(s):
    return sorted({n for n in re.findall(r"\d[\d,]*(?:\.\d+)?", s)} | {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", s)})


facts = {}
for row in (HERE / "research_codex.md").read_text().splitlines():
    m = re.match(r"\| (JM\d\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", row)
    if not m:
        continue
    fid, claim, quote, links, _, conf = m.groups()
    srcs = []
    for name, url in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", links):
        off = any(d in url for d in OFFICIAL)
        srcs.append({"name": name, "url": url, "official": off,
                     "quote": quote if off else "轉述：" + claim})
    facts[fid] = {"claim": claim, "tokens": nums(claim + " " + quote), "sources": srcs, "confidence": conf}


ORG = {"boj.or.jp": "日本銀行", "mizuhobank.co.jp": "瑞穗銀行", "smbc.co.jp": "三井住友銀行", "netbk.co.jp": "PayPay 銀行",
       "paypay-bank.co.jp": "PayPay 銀行", "jhf.go.jp": "住宅金融支援機構", "cbc.gov.tw": "中華民國中央銀行",
       "mlit.go.jp": "國土交通省", "bk.mufg.jp": "三菱 UFJ 銀行"}
for f in facts.values():  # 12-23：Shorts 說明欄直接列來源名，查證表的簡稱（「三井住友 查」）看不懂
    for src in f["sources"]:
        n = src["name"]
        looked = n.endswith(" 查")
        n = n.removesuffix(" 查")
        org = next((o for d, o in ORG.items() if d in src["url"]), "")
        if "4941_ext" in src["url"]:
            n = "2025 年度 Flat 35 利用者調查 " + n.removeprefix("機構")
        if n in ("三井住友", "三菱UFJ", "瑞穗", "銀行問答", "規則問答", "調整問答"):
            n = f"{org} " + ("房貸常見問答" if "faq" in src["url"] or "qa." in src["url"] else "房貸利率機制說明")
        elif org and not any(w in n for w in (org, org.split()[0], "日銀", "三菱UFJ", "國交省")):
            n = f"{org}｜{n.removeprefix('機構')}"
        src["name"] = n + ("（2026-12 查閱）" if looked else "")

EXTRA = {  # 日期換成「年 月」寫法、「三菱」「兩條規則」「9 位委員（7＋2）」等字面數字
    "JM01": ["3", "0", "0.1"], "JM02": ["7"], "JM03": ["1"], "JM04": ["12"], "JM05": ["6", "1.0", "1"],
    "JM06": ["9"], "JM07": ["9", "12", "18", "2026", "1.25", "21", "3"], "JM09": ["2", "1", "3"], "JM16": ["5", "125", "3", "2", "1.25"], "JM20": ["33.1", "2"], "JM21": ["16.5"],
    "JM19": ["2", "5", "125", "4", "10", "7", "1"],
}
for k, v in EXTRA.items():
    facts[k]["tokens"] = sorted(set(facts[k]["tokens"]) | set(v))

BOJ = facts["JM07"]["sources"][0]
FX = {"name": "美國聯準會 H.10 匯率（2026-12-11：新台幣 33.06／美元、日圓 161.33／美元；2026-12-14 發布）",
      "url": "https://www.federalreserve.gov/releases/h10/current/", "official": True,
      "quote": "JAPAN YEN Dec. 11 161.3300；TAIWAN DOLLAR Dec. 11 33.0600"}
facts["JMS1"] = {
    "claim": "本頻道試算：貸 4,000 萬日圓、35 年、本息平均攤還。0.75% 月付約 108,314 日圓、35 年利息合計約 549 萬；"
             "升 0.25 個百分點到 1.0%，月付約 112,914（多約 4,600）、利息合計約 742 萬（多約 193 萬）；"
             "假設累計升 1.4 個百分點到 2.15%，月付約 135,605（多約 2 萬 7,291）、利息合計約 1,695 萬（多約 1,146 萬）。"
             "5 年規則下：0.75% 繳滿 1 年後升到 1.0%，月付不變（多 0 日圓），當月利息約 24,373→32,497，還本金約 83,941→75,817（少約 8,124）；5 年後重新計算時月付上限 108,314×125%≈135,393；假設的 1.4 個百分點＝2024 年 3 月約 0.1% 到 2026 年 12 月 1.5%",
    "tokens": ["4,000", "4000", "35", "0.75", "108,314", "549", "0.25", "1.0", "1", "112,914", "4,600", "742", "193",
               "1.4", "2.15", "135,605", "27,291", "2", "7,291", "1,695", "1,146", "5", "24,373", "32,497", "83,941",
               "75,817", "8,124", "0", "135,393", "125", "2024", "3", "12", "0.1", "1.5", "2.4", "3.2", "8.4", "7.6", "8,100", "11", "13"],
    "sources": [
        {"name": "住宅金融支援機構 2026年1月調查：変動型利率以 0.5%〜1.0% 最多（試算取中間值 0.75%）",
         "url": "https://www.jhf.go.jp/files/topics/4955_ext_99_2.pdf", "official": True,
         "quote": "「年0.5％超～年1.0％以下」が53.4％と最も多く"},
        facts["JM22"]["sources"][0],
        facts["JM16"]["sources"][0],
        BOJ,
    ],
    "exception": "本頻道試算：本息平均攤還、未計手續費與團信；4,000 萬參照 Flat35 新建公寓平均融資 4,010.5 萬；1.4 個百分點是假設房貸利率跟著政策利率從 2024 年 3 月約 0.1% 升到 1.5%，實際依各銀行契約",
}
facts["JMFX"] = {
    "claim": "本頻道試算（聯準會 H.10 2026-12-11，1 日圓≈33.06÷161.33≈0.2049 新台幣）：4,000 萬日圓≈新台幣 820 萬；"
             "月付 108,314 日圓≈2 萬 2,200 元；多 4,600 日圓≈940 元；多 2 萬 7,291 日圓≈5,600 元；193 萬日圓≈40 萬；1,146 萬日圓≈235 萬",
    "tokens": ["0.2049", "4,000", "4000", "820", "108,314", "2", "2,200", "4,600", "940", "27,291", "7,291", "5,600",
               "193", "40", "1,146", "235"],
    "sources": [FX, facts["JM22"]["sources"][0]],
}
d = json.loads(P.read_text())
d["facts"].update(facts)
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
print(len(facts), "facts；來源數：", {k: (len(v["sources"]), sum(s["official"] for s in v["sources"])) for k, v in facts.items()})
