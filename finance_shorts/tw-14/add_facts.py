"""把 tw-14（外送平台抽成：一個便當誰拿多少）查證表 research_codex.md 的 FD01–FD53 寫進 facts.json，再補 FDX／FDS。
官方：公平會、經濟部、勞動部、財政部與國稅局、法規資料庫、行政院公報、交通部；平台公司官方頁面與年報也算原始出處（公司自述）。
2027-01-01 Claude 親自核對：公平會公結字第 115001 號（Grab 擬取得富胖達，禁止結合；foodpanda 市占達四分之一）、
公處字第 110066 號（富胖達限制店內外同價與強迫自取，處 200 萬元）、Uber Eats 台灣商家定價頁（外送 35%、取件 30%）。
"""

import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent / "facts.json"
OFFICIAL = ("ftc.gov.tw", "moea.gov.tw", "aoc.gov.tw", "law.moj.gov.tw", "mol.gov.tw", "gazette.nat.gov.tw", "ntbt.gov.tw",
            "ntbna.gov.tw", "etax.nat.gov.tw", "mof.gov.tw", "ntpc.gov.tw", "ubereats.com", "uber.com", "foodpanda.com.tw",
            "deliveryhero.com", "sec.gov")
UBER_PRICE = "https://merchants.ubereats.com/tw/zh-tw/pricing/"
FTC21 = "https://www.ftc.gov.tw/uploadDecision/29aff451-a191-4767-a467-c7ba8a91c3fc.pdf"
FTC26 = "https://www.ftc.gov.tw/uploadDecision/bb681d3b-7287-4649-97d9-6e466c3984d9.pdf"


def nums(s):
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    return sorted(set(found) | {n.replace(",", "") for n in found})


facts = {}
for row in (HERE / "research_codex.md").read_text().splitlines():
    m = re.match(r"\| (FD\d\d) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", row)
    if not m:
        continue
    fid, claim, quote, links, _, conf = m.groups()
    srcs = []
    for name, url in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", links.replace("<br>", " ")):
        off = any(d in url for d in OFFICIAL)
        srcs.append({"name": name, "url": url, "official": off, "quote": quote if off else "轉述：" + claim})
    facts[fid] = {"claim": claim, "tokens": nums(claim + " " + quote), "sources": srcs, "confidence": conf}

facts["FDX1"] = {
    "claim": "公平會 2021 年公處字第 110066 號（foodpanda 的商業模式＝向餐廳收抽成佣金、向消費者收外送服務費）：富胖達（foodpanda）限制餐廳在平台刊登的價格必須與店內一致、限制餐廳不得拒絕顧客自取訂單，"
    "違反公平交易法第 20 條第 5 款，處 200 萬元罰鍰；限制同價使餐廳無法將平台手續費反映在菜單價格",
    "tokens": ["2021", "110066", "20", "5", "200"],
    "sources": [{"name": "公平會處分書 公處字第 110066 號（2021-09-23）", "url": FTC21, "official": True,
                 "quote": "限制餐廳於被處分人經營之外送平臺刊登價格必須與實際店內價格一致，及限制餐廳不得拒絕「顧客自取」訂單……處新臺幣200萬元罰鍰……無法將平臺手續費反映在菜單價格……以向餐廳收取抽成佣金及向消費者收取外送服務費作為商業模式"},
                facts["FD15"]["sources"][-1]],
}
facts["FDX2"] = {
    "claim": "公平會 2026 年公結字第 115001 號：Grab 擬取得 Delivery Hero 旗下富胖達（foodpanda 台灣）全部股份，禁止結合；"
    "foodpanda 在台灣餐飲外送平台市占達四分之一；主要疑慮來自 Uber 與 Grab 之間的股權、人事與商業關係",
    "tokens": ["2026", "115001", "四分之一", "4", "1", "10", "27", "2024", "12", "25", "3", "23", "2"],
    "sources": [{"name": "公平會結合案件決定書 公結字第 115001 號（2026-10-27）", "url": FTC26, "official": True,
                 "quote": "foodpanda平臺於我國「餐飲外送平臺」之市場占有率達四分之一……依公平交易法第13條第1項規定禁止結合……主要競爭疑慮係源自非參與結合事業Uber Technologies Inc.與Grab間既有之股權、人事及商業關係連結……Grab於2026年3月23日與Delivery Hero達成協議……降低積極競爭或偏離協調之誘因，進而提高協調行為形成或維持之可能性……有高達○成之合作商家係同時在雙平臺上架……若某平臺調降對商家之佣金，商家有誘因通知其他平臺要求比照調降"},
                facts["FD37"]["sources"][-1]],
}
facts["FDS1"] = {
    "claim": "本頻道試算：含稅 120 元便當，照 Uber Eats 台灣市集公開費率，外送單抽 35%＝42 元、店家拿 78 元；顧客自取抽 30%＝36 元、店家拿 84 元；"
    "內含 5% 營業稅約 5.71 元；10 分鐘完成的外送單，外送員法定基本報酬下限 47.1 元，20 分鐘 85.5 元；42 元比 47.1 元少 5.1 元",
    "tokens": ["120", "35", "42", "78", "30", "36", "84", "5", "5.71", "10", "47.1", "20", "85.5", "5.1", "114.29"],
    "exception": "本頻道依公開費率與法定下限試算；假設佣金以含稅餐價計、無折扣與其他費用，實際以各店契約為準",
    "sources": [{"name": "Uber Eats 台灣商家定價頁（2027-01-01 查）", "url": UBER_PRICE, "official": True,
                 "quote": "市集價格 外送合作夥伴 35% 取件 30%"},
                facts["FD49"]["sources"][0], facts["FD52"]["sources"][0], facts["FD51"]["sources"][0]],
}
facts["FD10"]["sources"].insert(0, {"name": "Uber Eats 台灣商家定價頁（2027-01-01 查）", "url": UBER_PRICE, "official": True,
                                    "quote": "外送合作夥伴 35% 取件 30%"})
facts["FD10"]["tokens"] = sorted(set(facts["FD10"]["tokens"]) | {"35", "30"})

for k, v in {"FD06": ["2026", "120", "199", "1,990", "1990"], "FD51": ["2027", "47.1", "1.25"], "FD52": ["205", "10", "47.1", "20", "85.5"],
             "FD49": ["120", "5.71", "5"], "FD10": ["35", "30", "3"]}.items():
    facts[k]["tokens"] = sorted(set(facts[k]["tokens"]) | set(v))

d = json.loads(P.read_text())
d["facts"].update(facts)
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
bad = {k: (len(v["sources"]), sum(s["official"] for s in v["sources"])) for k, v in facts.items()
       if len(v["sources"]) < 2 or not any(s["official"] for s in v["sources"])}
print(len(facts), "facts；不足兩來源或缺官方：", bad)
