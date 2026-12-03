"""把 us-04（巴菲特走了，1,500 多億美元遺產流去哪？）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-03。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

BR = "https://www.berkshirehathaway.com/news/"
D01 = "波克夏新聞稿〈Berkshire Hathaway Announces the Passing of Warren E. Buffett〉（2026-12-01）"
S18 = "波克夏新聞稿〈Warren E. Buffett Becomes Chairman Emeritus; Howard G. Buffett Elected Chairman〉（2026-09-18）"
N16 = "波克夏新聞稿：巴菲特感恩節捐贈（2026-11-16）"
J14 = "波克夏新聞稿：巴菲特捐贈（2026-07-14）"
N10 = "波克夏新聞稿：巴菲特感恩節致股東信（2025-11-10）"
J27 = "波克夏新聞稿：巴菲特捐贈與說明（2025-06-27）"
N25 = "波克夏新聞稿：巴菲特感恩節致股東信（2024-11-25）"
N21 = "波克夏新聞稿：巴菲特感恩節致股東信（2023-11-21）"
IRS = "美國國稅局 IRS〈Estate tax〉"
IRS_U = "https://www.irs.gov/businesses/small-businesses-self-employed/estate-tax"
IRSF = "美國國稅局 IRS〈Frequently asked questions on estate taxes〉"
IRSF_U = "https://www.irs.gov/businesses/small-businesses-self-employed/frequently-asked-questions-on-estate-taxes"
GF = "蓋茲基金會〈The next chapter〉比爾・蓋茲（2025-05-08）"
GF_U = "https://www.gatesfoundation.org/stories/next-chapter"
PBS = "PBS NewsHour〈Bill Gates pledges remaining fortune to Gates Foundation, which will close in 2045〉（2025-05）"
PBS_U = "https://www.pbs.org/newshour/nation/bill-gates-pledges-remaining-fortune-to-gates-foundation-which-will-close-in-2045"
YF = "Yahoo Finance BRK-A 歷史收盤價"
YF_U = "https://finance.yahoo.com/quote/BRK-A/history/"
LTN = "自由財經〈「股神」巴菲特過世享耆壽96歲 生平大事記一次看〉（2026-12-02）"
LTN_U = "https://ec.ltn.com.tw/article/breakingnews/5660134"
MGR = "經理人〈股神巴菲特辭世，享壽96歲，波克夏發聲明哀悼全文一次看〉（2026-12）"
MGR_U = "https://www.managertoday.com.tw/articles/view/73496"
BN1 = "數位時代〈巴菲特修改遺囑！身後不捐蓋茲基金會了〉（2024-11）"
BN1_U = "https://www.bnext.com.tw/article/79631/warren-buffett-will-2024"
BN2 = "數位時代〈巴菲特計畫捐出99.5%財產！1200字親筆信揭遺產分配心法〉（2024-11）"
BN2_U = "https://www.bnext.com.tw/article/81441/warren-buffett-will-2024ver"
OPB = "OPB／美聯社〈Billionaire Warren Buffett steps down as Berkshire Hathaway chairman〉（2026-09-18）"
OPB_U = "https://www.opb.org/article/2026/09/18/warren-buffett-berkshire-hathaway/"
BOT = "臺灣銀行牌告匯率（2026-12-01 07:31）"
BOT_U = "https://rate.bot.com.tw/xrt?Lang=zh-TW"


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "WB01": {
        "claim": "波克夏 2026 年 12 月 1 日宣布，名譽董事長巴菲特當天辭世，享壽 96 歲；將在下一屆股東年會追思",
        "tokens": ["2026", "12", "1", "96"],
        "sources": [
            s(
                D01,
                BR + "dec0126.pdf",
                "Warren E. Buffett, its Chairman Emeritus, passed away peacefully today at the age of 96 … will honor Warren's life at the next Berkshire annual meeting",
                True,
            ),
            s(LTN, LTN_U, "「股神」巴菲特過世享耆壽96歲"),
            s(MGR, MGR_U, "股神巴菲特辭世，享壽96歲，波克夏發聲明哀悼"),
        ],
    },
    "WB02": {
        "claim": "巴菲特 2025 年底把執行長交給阿貝爾；2026 年 9 月 18 日改任名譽董事長，兒子霍華德接任董事長",
        "tokens": ["2025", "2026", "9", "18"],
        "sources": [
            s(
                N10,
                BR + "nov1025.pdf",
                "Greg Abel will become the boss at yearend",
                True,
            ),
            s(
                S18,
                BR + "sep1826.pdf",
                "Warren E. Buffett has been named Chairman Emeritus, effective immediately … the Board has elected Howard G. Buffett … as Chairman of the Board",
                True,
            ),
            s(
                OPB,
                OPB_U,
                "His son, Howard, will become Berkshire Hathaway's new chairman … Greg Abel is CEO",
            ),
        ],
    },
    "WB03": {
        "claim": "2006 年 6 月 26 日巴菲特承諾分年捐贈五個基金會，當時持有 474,998 股 A 股、約 430 億美元、超過身家 98%；到 2025 年 6 月，五個基金會收到的股票在收到時價值約 600 億美元；當時剩下的 A 股約 1,450 億美元，超過身家 99%；遺囑約 99.5% 遺產用於慈善",
        "tokens": ["5", "19", "2", "3", 
            "2006",
            "6",
            "26",
            "474998",
            "474,998",
            "47",
            "43",
            "430",
            "98",
            "2025",
            "60",
            "600",
            "145",
            "1450",
            "1,450",
            "99",
            "99.5",
            "五",
        ],
        "sources": [
            s(
                J27,
                BR + "jun2725.pdf",
                "The schedule for annual grants was made on June 26, 2006 … I owned 474,998 Berkshire A shares worth about $43 billion and those shares represented more than 98% of my net worth … The five foundations have received Berkshire B shares that had a value when received of about $60 billion … my remaining A shares are worth about $145 billion, well over 99% of my net worth … My will provides that about 99½% of my estate is destined for philanthropic usage",
                True,
            ),
            s(BN2, BN2_U, "巴菲特計畫捐出99.5%財產"),
        ],
    },
    "WB04": {
        "claim": "巴菲特遺囑：三名子女是遺囑執行人，也是將收到 99% 以上財富的慈善信託的受託人；信託的決定必須三人一致同意；另指定三位較年輕的候補受託人；他不想建立家族王朝",
        "tokens": ["3", "99", "三"],
        "sources": [
            s(
                N21,
                BR + "nov2123.pdf",
                "My three children are the executors of my current will as well as the named trustees of the charitable trust that will receive 99%-plus of my wealth … the three must act unanimously",
                True,
            ),
            s(
                N25,
                BR + "nov2524.pdf",
                "three potential successor trustees have been designated … They are also somewhat younger than my children … I've never wished to create a dynasty or pursue any plan that extended beyond the children … all foundation actions will require a unanimous vote",
                True,
            ),
            s(
                BN1,
                BN1_U,
                "遺產將捐入一個新設立的慈善信託，由女兒蘇西、兩個兒子霍華德與彼得共同管理，三人必須一致決定",
            ),
        ],
    },
    "WB05": {
        "claim": "巴菲特對五個基金會（含蓋茲基金會信託）的分年捐贈承諾，在他過世時終止；他過世後蓋茲基金會不會再收到他的錢",
        "tokens": ["4", "2", "5", "五"],
        "sources": [
            s(
                J27,
                BR + "jun2725.pdf",
                "The lifetime commitments expire upon my death … 9,433,839 to the Bill & Melinda Gates Foundation Trust",
                True,
            ),
            s(
                BN1,
                BN1_U,
                "巴菲特修改遺囑！身後不捐蓋茲基金會了 … 在他去世後蓋茲基金會將不再收到任何資金",
            ),
        ],
    },
    "WB06": {
        "claim": "2024 年巴菲特說子女已 71、69、66 歲；2025 年 72、70、67 歲，因此加快生前捐給三個子女基金會；2026 年 7 月說目標在約 8 年內、2034 年 12 月 31 日前把波克夏股票全部捐出",
        "tokens": ["3", "4", "2", 
            "2024",
            "71",
            "69",
            "66",
            "2025",
            "72",
            "70",
            "67",
            "2026",
            "7",
            "8",
            "2034",
            "12",
            "31",
            "三",
        ],
        "sources": [
            s(
                N25,
                BR + "nov2524.pdf",
                "The expected life span of my children has materially diminished since the 2006 pledge. They are now 71, 69 and 66",
                True,
            ),
            s(
                N10,
                BR + "nov1025.pdf",
                "reached 72, 70 and 67 … I need to step up the pace of lifetime gifts to their three foundations",
                True,
            ),
            s(
                J14,
                BR + "jul1426.pdf",
                "My goal is to dispose of all of my Berkshire shares within about eight years … by December 31, 2034",
                True,
            ),
        ],
    },
    "WB07": {
        "claim": "2026 年捐贈：7 月 14 日 1,200 萬股 B 股（蘇珊基金會 900 萬股，三個子女基金會各 100 萬股）；11 月 16 日 922.5 萬股 B 股（蘇珊基金會 369 萬股，三個子女基金會各 184.5 萬股）；之後持有 182,140 股 A 股與 1,162 股 B 股",
        "tokens": ["2", "4", "3", 
            "2026",
            "7",
            "14",
            "1200",
            "1,200",
            "900",
            "100",
            "11",
            "16",
            "922.5",
            "369",
            "184.5",
            "182140",
            "182,140",
            "1162",
            "1,162",
            "4",
            "四",
        ],
        "sources": [
            s(
                J14,
                BR + "jul1426.pdf",
                "donate the 12,000,000 Class B shares to four foundations: 9,000,000 shares to the Susan Thompson Buffett Foundation and 1,000,000 shares to each of the Sherwood Foundation, Howard G. Buffett Foundation and Novo Foundation",
                True,
            ),
            s(
                N16,
                BR + "nov1626.pdf",
                "9,225,000 Class B shares … 3,690,000 shares to The Susan Thompson Buffett Foundation and 1,845,000 shares to each … Following the donations, Mr. Buffett's ownership of Berkshire will consist of 182,140 Class A shares and 1,162 Class B shares … All my Berkshire shares will be donated to the four foundations",
                True,
            ),
        ],
    },
    "WB08": {
        "claim": "波克夏 A 股 2026 年 12 月 1 日收盤 859,800 美元；本頻道試算 182,140 股約 1,566 億美元，約新台幣 5.2 兆元（臺灣銀行 12/1 即期中間價 32.955）",
        "tokens": [
            "2026",
            "12",
            "1",
            "859800",
            "859,800",
            "86",
            "182140",
            "1566",
            "1,566",
            "1500",
            "1,500",
            "5.2",
            "32.955",
        ],
        "sources": [
            s(YF, YF_U, "BRK-A 2026-12-01 close 859,800.00"),
            s(
                BOT,
                BOT_U,
                "美金 (USD) 即期匯率 32.88 / 33.03（牌價最新掛牌時間：2026/12/01 07:31）",
                True,
            ),
            s(N16, BR + "nov1626.pdf", "182,140 Class A shares", True),
        ],
        "exception": "市值為本頻道以收盤價試算，片中標明試算",
    },
    "WB09": {
        "claim": "2024 年巴菲特持有 206,363 股 A 股，比 2006 年承諾時少 56.6%；第一任妻子蘇珊 2004 年過世，遺產約 30 億美元，約 96% 給基金會",
        "tokens": [
            "2024",
            "206363",
            "206,363",
            "56.6",
            "57",
            "2006",
            "2004",
            "30",
            "3",
            "96",
        ],
        "sources": [
            s(
                N25,
                BR + "nov2524.pdf",
                "reduce my holdings of Berkshire Hathaway Class A shares to 206,363, a 56.6% decrease since my 2006 pledge … When Susie died, her estate was roughly $3 billion, with about 96% of this sum going to our foundation",
                True,
            ),
            s(BN2, BN2_U, "1200字親筆信揭遺產分配心法"),
        ],
    },
    "WB10": {
        "claim": "美國聯邦遺產稅：留給合格慈善機構的財產可從遺產總額扣除；2026 年基本免稅額 1,500 萬美元",
        "tokens": ["2026", "1500", "1,500", "15000000"],
        "sources": [
            s(
                IRS,
                IRS_U,
                "These deductions may include … property that passes to surviving spouses and qualified charities … 2026 $15,000,000",
                True,
            ),
            s(
                IRSF,
                IRSF_U,
                "Charitable deduction: If the decedent leaves property to a qualifying charity, it is deductible from the gross estate … 2026 $15,000,000",
                True,
            ),
        ],
    },
    "WB11": {
        "claim": "蓋茲基金會 2025 年 5 月宣布 2045 年 12 月 31 日關閉，之前 20 年預計花超過 2,000 億美元",
        "tokens": ["2025", "5", "2045", "12", "31", "20", "2000", "2,000", "200"],
        "sources": [
            s(
                GF,
                GF_U,
                "December 31, 2045, as the day the foundation will close its doors permanently … more than $200 billion",
                True,
            ),
            s(PBS, PBS_U, "Gates Foundation, which will close in 2045"),
        ],
    },
    "WB05b": {
        "claim": "2025 年 6 月 27 日巴菲特捐出 12,358,321 股 B 股，其中 9,433,839 股給蓋茲基金會信託",
        "tokens": ["2025", "6", "27", "12358321", "1235", "1,235", "9433839", "943"],
        "sources": [
            s(J27, BR + "jun2725.pdf", "donate 12,358,321 shares of Berkshire Hathaway B stock to five foundations: 9,433,839 to the Bill & Melinda Gates Foundation Trust", True),
            s(BN1, BN1_U, "先前他曾規劃大部分捐給蓋茲基金會與四個家族相關基金會"),
        ],
    },
    "WB04b": {
        "claim": "巴菲特解釋一致同意條款：管大筆錢的人會一直被請求捐款，有這條規定就能直接回答「我兄弟不會同意」，也讓孩子生活更好",
        "tokens": [],
        "sources": [
            s(N25, BR + "nov2524.pdf", "my children will forever be besieged with earnest requests … Hence, the unanimous decision provision. That restriction enables an immediate and final reply to grant-seekers: It's not something that would ever receive my brother's consent. And that answer will improve the lives of my children", True),
            s(BN2, BN2_U, "1200字親筆信揭遺產分配心法"),
        ],
    },
    "WB12": {
        "claim": "巴菲特 2025 年 6 月說：他過世時的遺囑會公開；2023 年 11 月公告的遺囑程序不太可能再改",
        "tokens": ["2025", "2023"],
        "sources": [
            s(J27, BR + "jun2725.pdf", "My November 21, 2023 release set forth procedures of my will that are unlikely to be changed before my death. My then-current will becomes public upon my death", True),
            s(N21, BR + "nov2123.pdf", "My three children are the executors of my current will", True),
        ],
    },
    "WB00": {
        "claim": "本集資料查詢日 2026 年 12 月 3 日",
        "tokens": ["2026", "12", "3"],
        "sources": [
            s(D01, BR + "dec0126.pdf", "December 1, 2026", True),
            s(N16, BR + "nov1626.pdf", "November 16, 2026", True),
        ],
    },
    "WB13": {
        "claim": "巴菲特 2026 年 9 月致股東信：1965 年起服務波克夏、34 歲接手、做了 60 多年仍是世上最好的工作；兒子霍華德任波克夏董事 33 年，阿貝爾管公司、霍華德守護文化",
        "tokens": ["2026", "9", "1965", "34", "60", "33"],
        "sources": [
            s(S18, BR + "sep1826.pdf", "I have served Berkshire since 1965. Sixty-plus years in, I still have the best job in the world … Howard has been a Berkshire Director for 33 years … before taking the reins at the age of 34 … Greg runs the company; Howard will guard its culture and values", True),
            s(OPB, OPB_U, "Warren Buffett steps down as Berkshire Hathaway chairman, a post he has held since 1970 … His son, Howard, will become Berkshire Hathaway's new chairman"),
        ],
    },
    "WB14": {
        "claim": "霍華德 1999 年起擔任霍華德・巴菲特基金會董事長兼執行長，重點是全球糧食安全與減少衝突",
        "tokens": ["1999"],
        "sources": [
            s(S18, BR + "sep1826.pdf", "Howard Buffett has served since 1999 as Chairman and Chief Executive Officer of the Howard G. Buffett Foundation, a charitable foundation focused on global food security and conflict mitigation", True),
            s(OPB, OPB_U, "His son, Howard, will become Berkshire Hathaway's new chairman"),
        ],
    },
    "WB15": {
        "claim": "巴菲特 2024 年信：蘇珊過世時給三個孩子每人 1,000 萬美元，是他們第一次收到大筆錢；有錢父母留給孩子的錢，要多到能做任何事，但不能多到什麼都不做；財富是「延後的消費」，可以轉給出生時抽到短籤的人；他和兩任太太都不相信家族王朝式財富，認為公平機會應從出生開始；2023 年信說生在美國很幸運",
        "tokens": ["2024", "1000", "1,000", "10", "3", "2", "2023", "三", "兩"],
        "sources": [
            s(N25, BR + "nov2524.pdf", "she left $10 million to each of our three children, the first large gift we had given to any of them … hugely wealthy parents should leave their children enough so they can do anything but not enough that they can do nothing … units of deferred consumption – that can be passed along to others who were given a very short straw at birth … Neither I, Susie Sr. nor Astrid … believed in dynastic wealth … equal opportunity should begin at birth and extreme “look-at-me” styles of living should be legal but not admirable", True),
            s(N21, BR + "nov2123.pdf", "the four of us feel lucky that we beat very long odds when we were born in the U.S.", True),
            s(BN2, BN2_U, "遺產分配心法：不能多到讓子女躺平"),
        ],
    },
    "WB16": {
        "claim": "巴菲特 2025 年信寫「善意不花錢，卻無價」；2026 年 11 月補充：善意會複利，而且報酬率比他和蒙格買過的任何東西都好；他從葛拉漢等老師得到不求回報的幫助",
        "tokens": ["2025", "2026", "11"],
        "sources": [
            s(N10, BR + "nov1025.pdf", "Kindness is costless but also priceless", True),
            s(N16, BR + "nov1626.pdf", "I would only add that it compounds, and at a better rate than anything Charlie and I ever bought. Both of us received beyond measurement costless benefits from a few teachers such as Ben Graham … This Thanksgiving, thank one of those selfless people in your own life. Better yet, be a benefactor for someone else.", True),
        ],
    },
    "WBCALC": {
        "claim": "本頻道試算：A 股從 2006 年 474,998 股到 182,140 股，少了約 62%；1,566 億美元的 99.5% 約 1,558 億美元；剩下 0.5% 約 7.8 億美元；1,558 億美元約是蓋茲基金會未來 20 年預計花費 2,000 億美元的 78%；1 股 A 股換 1,500 股 B 股（8,000 股 A 換 12,000,000 股 B）",
        "tokens": ["1500", "1,500", "8000", "12000000", "78", "八成", "2000", "2,000", "20", "2024", "206363", "206,363", "2006", 
            "474998",
            "182140",
            "62",
            "1566",
            "99.5",
            "1558",
            "1,558",
            "0.5",
            "7.8",
            "8",
        ],
        "sources": [
            s(
                J27,
                BR + "jun2725.pdf",
                "474,998 Berkshire A shares … about 99½% of my estate",
                True,
            ),
            s(N16, BR + "nov1626.pdf", "182,140 Class A shares", True),
        ],
        "exception": "比例為本頻道試算，片中標明試算",
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
