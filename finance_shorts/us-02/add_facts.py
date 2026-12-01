"""把 us-02（黃仁勳辭職 11 天又回來，輝達市值一天多了近 1 兆美元？）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-01。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

PR_OUT = "輝達新聞稿〈NVIDIA Announces CEO Transition〉（2026-11-12）"
PR_OUT_U = "https://nvidianews.nvidia.com/news/nvidia-announces-ceo-transition"
K_OUT = "輝達向美國證管會申報 Form 8-K Item 5.02（2026-11-12 申報）"
K_OUT_U = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000082/nvda-20261111.htm"
PR_IN = "輝達新聞稿〈NVIDIA Board Reinstates Jensen Huang as President, CEO and Board Director〉（2026-11-23）"
PR_IN_U = "https://nvidianews.nvidia.com/news/nvidia-board-reinstates-jensen-huang-as-president-ceo-and-board-director"
K_IN = "輝達向美國證管會申報 Form 8-K Item 5.02（2026-11-23 申報）"
K_IN_U = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000090/nvda-20261122.htm"
PR_Q3 = "輝達新聞稿〈NVIDIA Announces Financial Results for Third Quarter Fiscal 2027〉（2026-11-17）"
PR_Q3_U = "https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-third-quarter-fiscal-2027"
K_Q3 = "輝達向美國證管會申報 Form 8-K Item 2.02 財報（2026-11-17 申報）"
K_Q3_U = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000088/nvda-20261117.htm"
PR_COM = "輝達新聞稿〈NVIDIA Board of Directors Establishes National Security and Export Control Oversight Committee〉（2026-11-17）"
PR_COM_U = "https://nvidianews.nvidia.com/news/nvidia-board-of-directors-establishes-national-security-and-export-control-oversight-committee"
PR_CMP = "輝達新聞稿〈NVIDIA Announces Expanded National Security and Export Controls Compliance Programs〉（2026-11-30）"
PR_CMP_U = "https://nvidianews.nvidia.com/news/nvidia-announces-expanded-national-security-and-export-controls-compliance-programs"
K10 = "輝達 2026 會計年度年報 Form 10-K（2026-02-25 申報）"
K10_U = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm"
Q10 = "輝達 2027 會計年度第二季季報 Form 10-Q 封面：截至 2026-08-21 流通在外普通股 241 億股（24.1 billion）"
Q10_U = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm"
HSEL = "美國眾議院中國特別委員會新聞稿〈Moolenaar, Mast, and Crawford Seek Briefing from Jensen Huang on Ties to Chinese Intelligence Asset〉"
HSEL_U = "https://chinaselectcommittee.house.gov/media/press-releases/moolenaar-mast-and-crawford-seek-briefing-from-jensen-huang-on-ties-to-chinese-intelligence-asset"
HAGR = "美國眾議院中國特別委員會新聞稿〈Jensen Huang and NVIDIA Agree to Appear Before Congress〉"
HAGR_U = "https://chinaselectcommittee.house.gov/media/press-releases/jensen-huang-and-nvidia-agree-to-appear-before-congress"
HINT = "美國眾議院情報委員會新聞稿〈Jensen Huang and Nvidia Agree to Appear Before Congress〉（2026-11-17）"
HINT_U = "https://intelligence.house.gov/2026/11/17/jensen-huang-and-nvidia-agree-to-appear-before-congress/"
HFA = "美國眾議院外交委員會〈MEDIA ADVISORY: Jensen Huang To Appear Before House Foreign Affairs and Select Committee on CCP〉"
HFA_U = "https://foreignaffairs.house.gov/news/press-releases/media-advisory-jensen-huang-to-appear-before-house-foreign-affairs-and-select-committee-on-ccp"
NQ = "那斯達克交易所 NVDA 歷史行情（2026-10-26～11-30 收盤價，2026-12-01 查）"
NQ_U = "https://www.nasdaq.com/market-activity/stocks/nvda/historical"
YF = "Yahoo Finance NVDA 日線收盤（2026-12-01 查）"
YF_U = "https://finance.yahoo.com/quote/NVDA/history/"
TWSE_D = "臺灣證券交易所 個股日成交資訊 2330 台積電 115 年 11 月"
TWSE_D_U = "https://www.twse.com.tw/zh/trading/historical/stock-day.html"
TWSE_I = "臺灣證券交易所 市場成交資訊（發行量加權股價指數）115 年 11 月"
TWSE_I_U = "https://www.twse.com.tw/zh/trading/historical/fmtqik.html"
YTW = "Yahoo Finance 2330.TW、^TWII 日線收盤（2026-12-01 查）"
YTW_U = "https://finance.yahoo.com/quote/2330.TW/history/"
BOT = "臺灣銀行 2026-12-01 07:31 牌告匯率（美金即期買入 32.88／賣出 33.03）"
BOT_U = "https://rate.bot.com.tw/xrt?Lang=zh-TW"
CNN = "CNN〈Nvidia stock falls after investigation into CEO, bucking market rally〉（2026-11-09）"
CNN_U = "https://www.cnn.com/2026/11/09/investing/nvidia-stock-huang-investigation"
CNBC = "CNBC〈Nvidia stock falls 4% as scrutiny turns to Jensen Huang’s affair with alleged Chinese spy〉（2026-11-09）"
CNBC_U = (
    "https://www.cnbc.com/2026/11/09/nvidia-jensen-huang-chinese-spy-investigation.html"
)
YHN = "Yahoo Finance〈Nvidia stock has best day since May 2003, gaining nearly $1T in market cap after Jensen Huang is reinstated as CEO〉（2026-11-23）"
YHN_U = "https://finance.yahoo.com/technology/article/nvidia-reinstates-jensen-huang-as-ceo-stock-rockets-141145439.html"
AP = "PBS NewsHour／美聯社〈Nvidia board unanimously reinstates Jensen Huang as CEO and chairman〉（2026-11-23）"
AP_U = "https://www.pbs.org/newshour/nation/nvidia-board-unanimously-reinstates-jensen-huang-as-ceo-and-chairman"


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "NV01": {
        "claim": "2026-10-29 起有報導指黃仁勳成為外國情報行動的目標；11 月 4 日美國眾議院中國特別委員會、外交委員會、情報委員會三位主席去信，要求他出席閉門簡報（原訂 11 月 18 日）",
        "tokens": ["2026", "10", "29", "11", "4", "3", "三", "18"],
        "sources": [
            s(
                HSEL,
                HSEL_U,
                "sent a letter to NVIDIA CEO Jensen Huang requesting his participation in a joint, closed-door briefing … the chairmen requested that he brief the committees on November 18, 2026.（信件日期 November 4, 2026）",
                True,
            ),
            s(
                PR_IN,
                PR_IN_U,
                "in light of recent reporting that Mr. Huang has been the target of a foreign intelligence effort, the Board formed a committee comprised solely of independent directors to investigate",
                True,
            ),
            s(
                CNBC,
                CNBC_U,
                "Nvidia's board opened an independent investigation after reports that CEO Jensen Huang had been targeted by a foreign intelligence effort.",
            ),
        ],
    },
    "NV02": {
        "claim": "董事會由獨立董事組成委員會調查，並聘請獨立律師；11 月 8 日輝達聲明董事會沒有理由相信國安或公司機密外洩、但會檢視所有資訊；黃仁勳同時公開承認婚外情並道歉",
        "tokens": ["11", "8"],
        "sources": [
            s(
                PR_IN,
                PR_IN_U,
                "the Board formed a committee comprised solely of independent directors to investigate, and the committee retained independent counsel to assist it in that investigation.",
                True,
            ),
            s(
                CNN,
                CNN_U,
                "“While the Board has no reason to believe that either national security or NVIDIA secrets were compromised, the Board’s inquiry will examine all available information,” Nvidia said in a statement Sunday.（Sunday＝11 月 8 日）",
            ),
            s(
                CNBC,
                CNBC_U,
                "“I was unfaithful to my wife. My actions hurt her and our children. There is no excuse for what I did. I am deeply sorry,” Huang said in the email.",
            ),
        ],
    },
    "NV03": {
        "claim": "11 月 11 日董事會接受黃仁勳辭去總裁、執行長與董事，立即生效；11 月 12 日公布。財務長 Colette Kress（克瑞斯）兼任臨時執行長；Harvey Jones（瓊斯，1993 年起任董事）出任輝達史上第一位董事長；董事會開始找正式接班人、內外部都考慮",
        "tokens": ["11", "12", "1993", "33"],
        "sources": [
            s(
                K_OUT,
                K_OUT_U,
                "On November 11, 2026, the Board of Directors … accepted the resignation of Jen-Hsun Huang, as NVIDIA’s President, Chief Executive Officer and member of the Board, effective immediately. … appointed … Colette M. Kress … to serve as interim Chief Executive Officer … Mr. Jones has served on the Board since 1993.",
                True,
            ),
            s(
                PR_OUT,
                PR_OUT_U,
                "Harvey C. Jones Appointed First-Ever Chair of the Board … The Board is initiating a search for a permanent Chief Executive Officer and will consider internal and external candidates. … the extraordinary foundation Jensen created over the last 33 years",
                True,
            ),
            s(
                "NBC News〈Nvidia stock falls after Jensen Huang resigns〉",
                "https://www.nbcnews.com/business/markets/nvidia-stock-huang-resigns-rcna608958",
                "Nvidia CEO Jensen Huang resigned … finance chief Colette Kress was named interim CEO.",
            ),
        ],
    },
    "NV04": {
        "claim": "11 月 17 日（黃仁勳不在任內）輝達公布 2027 會計年度第三季：營收 1,158 億美元，比去年同期成長 103%；由臨時執行長 Kress 發布，她說「我們的動能是真的」；第四季預估營收 1,300 億美元，預估不含中國資料中心運算營收",
        "tokens": [
            "11",
            "17",
            "2027",
            "3",
            "115.8",
            "1158",
            "1,158",
            "103",
            "4",
            "130",
            "1300",
            "1,300",
        ],
        "sources": [
            s(
                PR_Q3,
                PR_Q3_U,
                "Revenue of $115.8 billion, up 103% from a year ago … “Our momentum is real. …” said Colette Kress, interim CEO … Revenue is expected to be $130.0 billion, plus or minus 3%. NVIDIA is not assuming any Data Center compute revenue from China in its outlook.",
                True,
            ),
            s(
                K_Q3,
                K_Q3_U,
                "Item 2.02 Results of Operations and Financial Condition（附財報新聞稿 Exhibit 99.1）",
                True,
            ),
            s(
                "CNBC〈Nvidia stock falls as investors price in fallout from Jensen Huang's resignation〉（2026-11-16）",
                "https://www.cnbc.com/2026/11/16/nvidia-stock-price-jensen-huang.html",
                "Nvidia is scheduled to report third-quarter earnings on Nov. 17",
            ),
        ],
    },
    "NV05": {
        "claim": "11 月 17 日董事會新設「國家安全與出口管制監督委員會」（全由獨立董事組成，至少每季開會一次）；11 月 30 日輝達宣布擴大國安與出口管制合規計畫，新設法遵長、全球情報與國安副總等職位",
        "tokens": ["11", "17", "30"],
        "sources": [
            s(
                PR_COM,
                PR_COM_U,
                "the Board of Directors has established the National Security and Export Control Oversight Committee, a new standing committee responsible for board-level oversight … It will meet at least quarterly",
                True,
            ),
            s(
                PR_CMP,
                PR_CMP_U,
                "Chief Compliance Officer: NVIDIA has created a new role, chief compliance officer … Vice President of Global Intelligence/National Security (GINS)",
                True,
            ),
            s(
                PR_IN,
                PR_IN_U,
                "The Board also recently formed a National Security and Export Control Committee comprised solely of independent directors to oversee trade compliance and national security risks.",
                True,
            ),
        ],
    },
    "NV06": {
        "claim": "11 月 22 日董事會一致決議讓黃仁勳回任總裁、執行長與董事，立即生效；11 月 23 日公布。董事會說：與他多次討論後，對他的坦誠與領導能力感到滿意；決策過程中聽取了美國政府高層的意見，據此相信他回任沒有國安風險；獨立調查會進行到底；Kress 回任財務長、Jones 續任董事長。Jones 說董事會相信黃仁勳是帶領輝達的合適人選；黃仁勳說會以最大的謙卑承擔這份責任",
        "tokens": ["11", "22", "23"],
        "sources": [
            s(
                K_IN,
                K_IN_U,
                "On November 22, 2026, the Board of Directors of NVIDIA Corporation reinstated Jen-Hsun Huang as NVIDIA’s President, Chief Executive Officer and member of the Board of Directors, effective immediately.",
                True,
            ),
            s(
                PR_IN,
                PR_IN_U,
                "The Board of Directors voted unanimously to reinstate Mr. Huang following a series of discussions and meetings with Mr. Huang, after which the Board was satisfied with respect to Mr. Huang’s candor and ability to lead NVIDIA. In the process of reaching its decision, the Board received input from senior levels of the United States government, and based on that input, the Board is confident that Mr. Huang’s reinstatement poses no national security risk. … the committee’s investigation will proceed to conclusion. … “The Board believes Jensen is the right person to lead NVIDIA …” … “I take this responsibility with the greatest humility and renewed commitment.”",
                True,
            ),
            s(AP, AP_U, "Nvidia's board on Monday reinstated CEO Jensen Huang"),
        ],
    },
    "NV07": {
        "claim": "回任前幾天，黃仁勳表示願意回任，董事會一度沒有接受；川普公開支持他回任，並說「基本上，我在董事會有代表」；政府說沒有證據顯示他有違法行為（川普貼文）",
        "tokens": [],
        "sources": [
            s(
                AP,
                AP_U,
                "just days after rejecting Huang's offer to return … Trump declined to say whether he called into the board meeting, though he said, “Basically, I was represented at the board.”",
            ),
            s(
                YHN,
                YHN_U,
                "“The United States Government has no reason to believe that Jensen's return to Nvidia poses any risk to National Security. The Attorney General of the United States has confirmed that the U.S. Government does not possess evidence that he has engaged in any unlawful conduct,” Trump continued",
            ),
        ],
        "exception": "政治人物發言與董事會內部過程只有媒體轉述（美聯社、Yahoo Finance 互相印證），片中只講「公開說過的話」，不推論動機；出處列說明欄",
    },
    "NV08": {
        "claim": "黃仁勳 12 月 1 日出席眾議院外交、中國特別、情報三委員會的閉門、留紀錄訪談；輝達法務長 Tim Teter 12 月 2 日；輝達說會繼續配合政府的調查與詢問",
        "tokens": ["12", "1", "2", "3", "三"],
        "sources": [
            s(
                HAGR,
                HAGR_U,
                "Jensen Huang will appear before the committees on December 1st, and NVIDIA General Counsel Tim Teter will appear on December 2nd, both for transcribed interviews.",
                True,
            ),
            s(
                HFA,
                HFA_U,
                "will hold a closed-door, transcribed interview with NVIDIA CEO Jensen Huang.",
                True,
            ),
            s(
                PR_IN,
                PR_IN_U,
                "NVIDIA will continue to cooperate with ongoing government investigations and inquiries.",
                True,
            ),
        ],
    },
    "NV09": {
        "claim": "輝達（NVDA）收盤價：10 月 28 日 215.38 美元；11 月 20 日 125.53 美元；11 月 23 日 165.05 美元（單日 +31.5%）；11 月 30 日 152.55 美元。11 月 17 日財報日收 155.46 美元，之後三個交易日跌到 125.53 美元。11 月 23 日是 2003 年 5 月以來最大單日漲幅。另：11 月 6 日 186.64→11 月 9 日 178.67（約 -4.3%）；11 月 11 日 173.73→11 月 12 日 166.19（約 -4.3%）",
        "tokens": [
            "10",
            "28",
            "215.38",
            "11",
            "20",
            "125.53",
            "23",
            "165.05",
            "31.5",
            "30",
            "152.55",
            "17",
            "155.46",
            "155",
            "125",
            "165",
            "2003",
            "5",
            "3",
        ],
        "sources": [
            s(
                NQ,
                NQ_U,
                "11/06/2026 $186.64；11/09/2026 $178.67；11/11/2026 $173.73；11/12/2026 $166.19；10/28/2026 $215.38；11/17/2026 $155.46；11/20/2026 $125.53；11/23/2026 $165.05；11/30/2026 $152.55（11/30 取自 Yahoo 同日資料）",
                True,
            ),
            s(
                YF,
                YF_U,
                "2026-10-28 215.38；2026-11-17 155.46；2026-11-20 125.53；2026-11-23 165.05；2026-11-30 152.55",
            ),
            s(
                YHN,
                YHN_U,
                "stock rocketed more than 30% Monday … posting its best day since May 2003.",
            ),
        ],
    },
    "NV10": {
        "claim": "台股：加權指數 11 月 11 日 44,257.15 點，11 月 20 日 36,033.29 點（約 -18.6%）；回任消息公布後第一個交易日 11 月 24 日上漲 3,310.46 點，收 40,122.35 點（約 +9.0%）。台積電 11 月 23 日收 2,030 元，11 月 24 日開盤、最高、最低、收盤都是 2,230 元（+200 元，漲停），成交 1,321 萬股，11 月 20 日是 8,818 萬股",
        "tokens": [
            "11",
            "44257.15",
            "44,257",
            "20",
            "36033.29",
            "36,033",
            "18.6",
            "24",
            "3310.46",
            "3,310",
            "40122.35",
            "40,122",
            "9.0",
            "9",
            "23",
            "2030",
            "2,030",
            "2230",
            "2,230",
            "200",
            "1321",
            "1,321",
            "8818",
            "8,818",
            "10",
        ],
        "sources": [
            s(
                TWSE_I,
                TWSE_I_U,
                "115/11/11 44,257.15；115/11/20 36,033.29；115/11/23 36,811.89；115/11/24 40,122.35 漲跌點數 3,310.46",
                True,
            ),
            s(
                TWSE_D,
                TWSE_D_U,
                "115/11/20 成交股數 88,179,393 收盤 2,000.00；115/11/23 收盤 2,030.00；115/11/24 成交股數 13,213,039 開盤 2,230.00 最高 2,230.00 最低 2,230.00 收盤 2,230.00 漲跌 +200.00",
                True,
            ),
            s(
                YTW,
                YTW_U,
                "2330.TW 2026-11-23 2030.0、2026-11-24 2230.0；^TWII 2026-11-23 36811.89、2026-11-24 40122.35",
            ),
        ],
    },
    "NV11": {
        "claim": "輝達年報把「留不住、找不到或無法激勵高階主管與關鍵員工」列為風險；黃仁勳 1993 年共同創辦輝達，從創立起就擔任總裁、執行長與董事",
        "tokens": ["1993", "33"],
        "sources": [
            s(
                K10,
                K10_U,
                "If we are unable to attract, retain and motivate our executives and key employees, our business may be harmed. … Jen-Hsun Huang co-founded NVIDIA in 1993 and has served as our President, Chief Executive Officer, and a member of the Board of Directors since our inception.",
                True,
            ),
            s(
                PR_OUT,
                PR_OUT_U,
                "the extraordinary foundation Jensen created over the last 33 years",
                True,
            ),
            s(CNN, CNN_U, "Huang founded Nvidia in 1993"),
        ],
    },
    "NVFX": {
        "claim": "本頻道試算：流通股數以 10-Q 封面 241 億股計。11 月 20 日→23 日每股 +39.52 美元，市值約增加 9,524 億美元（近 1 兆美元），以臺灣銀行 12 月 1 日美金即期中間價 32.955 換算約新台幣 31.4 兆元；10 月 28 日→11 月 20 日每股 -89.85 美元（-41.7%），市值約減少 2 兆 1,654 億美元，約新台幣 71.4 兆元；11 月 30 日 152.55 美元，比 10 月 28 日仍低約 29.2%。另有 AI 投資疑慮、通膨等因素同時影響股價，跌幅不能全部歸因於這件事",
        "tokens": [
            "241",
            "24.1",
            "11",
            "20",
            "23",
            "39.52",
            "9524",
            "9,524",
            "9500",
            "9,500",
            "1",
            "32.955",
            "31.4",
            "31",
            "10",
            "28",
            "89.85",
            "41.7",
            "42",
            "2",
            "21654",
            "2.17",
            "71.4",
            "71",
            "30",
            "152.55",
            "29.2",
            "29",
            "125.53",
            "165.05",
            "215.38",
            "31.5",
        ],
        "sources": [
            s(
                Q10,
                Q10_U,
                "As of August 21, 2026, there were 24.1 billion shares of the registrant's common stock outstanding（XBRL dei:EntityCommonStockSharesOutstanding 24,100,000,000）",
                True,
            ),
            s(
                NQ,
                NQ_U,
                "10/28/2026 $215.38；11/20/2026 $125.53；11/23/2026 $165.05",
                True,
            ),
            s(
                BOT,
                BOT_U,
                "美金 (USD) 即期匯率 32.88 / 33.03（牌價最新掛牌時間：2026/12/01 07:31）",
                True,
            ),
            s(YHN, YHN_U, "The chip giant added nearly $1 trillion to its market cap"),
            s(
                CNN,
                CNN_U,
                "Tech stocks in recent weeks had already tumbled over nerves about massive AI spending and demands to see more returns on investment.",
            ),
        ],
        "exception": "市值與新台幣為本頻道依官方股數、交易所收盤價與臺灣銀行匯率試算，片中標明試算",
    },
}


F["NV01"]["tokens"] += ["04"]
F["NV03"]["tokens"] += ["2013"]
F["NV03"]["sources"][0]["quote"] += " … Ms. Kress has served as NVIDIA’s Executive Vice President and Chief Financial Officer since 2013"
F["NV04"]["claim"] += "；資料中心營收 1,076 億美元，約占營收 93%（本頻道試算 107.6÷115.8）"
F["NV04"]["tokens"] += ["107.6", "1076", "1,076", "93", "九成"]
F["NV04"]["sources"][0]["quote"] += " … Data Center revenue of $107.6 billion, up 110% from a year ago"
F["NV05"]["claim"] += "；並要求非美國的新興雲端業者使用 Fleet Intelligence 工具確認晶片身分與位置，目前涵蓋超過 10 萬顆資料中心 GPU"
F["NV05"]["tokens"] += ["10", "100000", "10萬", "十萬"]
F["NV05"]["sources"][1]["quote"] += " … NVIDIA will require Fleet Intelligence, a secure tool that enables customers to verify the identity and location of their products … for non-US Neocloud providers. … Fleet Intelligence today covers over 100,000 datacenter GPUs in the field"
F["NV08"]["claim"] += "；11 月 17 日眾議院宣布兩人同意出席；三位主席說要聽他們在可能的國安漏洞中扮演什麼角色"
F["NV08"]["tokens"] += ["11", "17"]
F["NV08"]["sources"].append(s(HINT, HINT_U, "“We look forward to hearing from Jensen Huang and Tim Teter on their roles in a potential breach of our national security,” said Moolenaar, Mast, and Crawford.", True))
F["NV12"] = {
    "claim": "輝達年報：晶圓由台積電（TSMC）與三星等晶圓代工廠生產，供應鏈主要集中在亞洲；11 月 17 日輝達宣布與台積電、鴻海（Foxconn）、矽品（SPIL）、景碩（Kinsus）等夥伴擴大產能",
    "tokens": ["11", "17"],
    "sources": [
        s(K10, K10_U, "We utilize foundries, such as Taiwan Semiconductor Manufacturing Company Limited, or TSMC, and Samsung Electronics Co., Ltd., or Samsung, to produce our semiconductor wafers. … currently our supply chain is mainly concentrated in Asia", True),
        s("輝達新聞稿〈NVIDIA Expands Commitments With Supply Chain Partners to Support AI Infrastructure Buildout〉（2026-11-17）", "https://nvidianews.nvidia.com/news/nvidia-expands-commitments-with-supply-chain-partners-to-support-ai-infrastructure-buildout", "Working with Amkor Technology, Foxconn, Kinsus Interconnect Technology, Samsung Electro-Mechanics , Siliconware Precision Industries (SPIL) and TSMC, NVIDIA is expanding manufacturing capacity across substrates, advanced packaging, wafer and contract manufacturing", True),
    ],
}

F["NV09"]["tokens"] += ["6", "186.64", "9", "178.67", "4.3", "173.73", "12", "166.19"]

F["NV12"]["tokens"] += ["3", "三"]
F["NV03"]["claim"] += "；董事長說預期營運、對客戶的承諾與產品路線都不會中斷"
F["NV03"]["sources"][1]["quote"] += " … we expect the company’s operations, customer commitments and product roadmap to continue without interruption."
F["NV05"]["claim"] += "；黃仁勳說保護美國國家安全、推進美國科技領先是輝達的核心優先事項"
F["NV05"]["sources"][1]["quote"] += " … “Protecting U.S. national security and advancing U.S. technological leadership are core priorities for NVIDIA,” said Jensen Huang"
F["NV07"]["claim"] += "；參議院民主黨領袖舒默說，政府急著讓他回任，凸顯國會需要行動"
F["NV07"]["sources"][0]["quote"] += " … Senate Democratic Leader Chuck Schumer said the administration's rush to reinstate Huang “underscores the need for Congress to act.”"

F["NVFX"]["tokens"] += ["8", "21", "07", "31"]
F["NV08"]["claim"] += "；11 月 30 日外交委員會的場次公告列外交委員會與中國特別委員會舉行閉門訪談（12 月 1 日）"
F["NV10"]["tokens"] += ["11", "24"]

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
