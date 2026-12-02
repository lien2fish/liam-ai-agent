"""把 us-03（黃仁勳國會作證：晶片怎麼流到中國、錢怎麼流）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-02。
界線：「承認」只照官方聲明原文轉述（民主黨米克斯的說法 vs 委員會說明「不否認」），不自己下結論；捐款與放行只講時間先後，不暗示對價；個人爭議不提。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

MEEKS = "美國眾議院外交委員會民主黨首席議員米克斯聲明〈Meeks Issues Statement on Transcribed Interview with NVIDIA CEO Jensen Huang〉（2026-12-01）"
MEEKS_U = "https://democrats-foreignaffairs.house.gov/2026/12/meeks-issues-statement-on-transcribed-interview-with-nvidia-ceo-jensen-huang/"
HFAC = "美國眾議院外交委員會〈Top Five Takeaways From Jensen Huang's Transcribed Interview With The House Foreign Affairs Committee〉（2026-12-01）"
HFAC_U = "https://foreignaffairs.house.gov/news/press-releases/top-five-takeaways-from-jensen-huang-s-transcribed-interview-with-the-house-foreign-affairs-committee"
MAST = "美國眾議院外交委員會〈Chairman Mast Sends Letter to Commerce Department on Megaspeed〉（2026-11-17）"
MAST_U = "https://foreignaffairs.house.gov/news/press-releases/chairman-mast-sends-letter-to-commerce-department-on-megaspeed"
MKD = "美國眾議院外交委員會民主黨〈Meeks, Kamlager-Dove Demand Answers from Commerce on Megaspeed〉（2026-11-20）"
MKD_U = "https://democrats-foreignaffairs.house.gov/2026/11/meeks-kamlager-dove-demand-answers-from-commerce-on-megaspeed/"
K10 = "輝達 2026 會計年度年報 Form 10-K（2026-02-25 申報）"
K10_U = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm"
Q10 = "輝達 2027 會計年度第二季季報 Form 10-Q（2026-08-26 申報）"
Q10_U = "https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm"
PR_Q3 = "輝達新聞稿〈NVIDIA Announces Financial Results for Third Quarter Fiscal 2027〉（2026-11-17）"
PR_Q3_U = "https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-third-quarter-fiscal-2027"
CNBC = "CNBC〈Jensen Huang admitted that Nvidia chips had been diverted to China, lawmakers say〉（2026-12-02）"
CNBC_U = "https://www.cnbc.com/2026/12/02/jensen-huang-nvidia-chips-china-testimony.html"
CNA = "中央社〈美民主黨議員米克斯：黃仁勳承認部分輝達晶片被轉運至中國〉（2026-12-02）"
CNA_U = "https://www.cna.com.tw/news/aopl/202612020266.aspx"
BT = "今周刊〈黃仁勳作證12小時翻供！認輝達晶片流向中國、爆白宮討捐款放行H200…〉（2026-12-02）"
BT_U = "https://www.businesstoday.com.tw/article/category/183025/post/202612020070/"
BBG = "Bloomberg〈Huang Says Nvidia Chips Diverted to China, Reversing Denials〉（2026-12-02）"
BBG_U = "https://www.bloomberg.com/news/articles/2026-12-02/jensen-huang-admits-nvidia-ai-chips-were-diverted-to-china"
TC = "TechCrunch〈The US imposes 25% tariff on Nvidia's H200 AI chips headed to China〉（2026-01-15）"
TC_U = "https://techcrunch.com/2026/01/15/the-us-imposes-25-tariff-on-nvidias-h200-ai-chips-headed-to-china"
AX = "Axios〈Trump imposes 25% tariff on some semiconductors, including Nvidia chips〉（2026-01-14）"
AX_U = "https://www.axios.com/2026/01/14/trump-tariff-nvidia-chips-china"
TC2 = "TechCrunch〈Nvidia expects to lose billions in revenue due to H20 chip licensing requirements〉（2025-05-28）"
TC2_U = "https://techcrunch.com/2025/05/28/nvidia-expects-to-lose-billions-in-revenue-due-to-h20-chip-licensing-requirements"
FT = "Fortune〈Nvidia earnings: China, Jensen Huang, H20, Trump export controls〉（2025-08-28）"
FT_U = "https://fortune.com/asia/2025/08/28/nvidia-earnings-china-jensen-huang-h20-trump-export-controls/"
FW = "FourWeekMBA〈Nvidia’s China Revenue: 19% Under Its New Count, Not 13%〉"
FW_U = "https://fourweekmba.com/ai-nvidias-china-revenue-19-under-its-new-count-not-13/"
G3D = "Guru3D〈NVIDIA Q3 FY2027: USD 115.8 billion revenue, data center USD 107.6 billion〉（2026-11）"
G3D_U = "https://www.guru3d.com/story/nvidia-q3-fy2027-usd-1158-billion-revenue-data-center-usd-1076-billion-usd-130-billion-q4/"
BOT = "臺灣銀行 2026-12-01 07:31 牌告匯率（美金即期買入 32.88／賣出 33.03）"
BOT_U = "https://rate.bot.com.tw/xrt?Lang=zh-TW"


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "NC01": {
        "claim": "2026 年 12 月 1 日，美國眾議院外交委員會與中國特別委員會對黃仁勳進行閉門、留紀錄的訪談，時間超過 11 個小時",
        "tokens": ["2026", "12", "1", "11", "十一", "2", "22"],
        "sources": [
            s(HFAC, HFAC_U, "Top Five Takeaways From Jensen Huang's Transcribed Interview With The House Foreign Affairs Committee（December 1, 2026）", True),
            s(CNBC, CNBC_U, "Huang faced more than 11 hours of closed-door questioning from lawmakers on Capitol Hill"),
            s(BT, BT_U, "對輝達（Nvidia）執行長黃仁勳進行了長達12個小時的閉門訪談"),
        ],
    },
    "NC02": {
        "claim": "12 月 1 日民主黨首席議員米克斯聲明：黃仁勳在宣誓下表示，他現在同意有部分輝達晶片被轉運到中國，這跟他先前否認轉運的說法不同；他說對輝達遵守出口管制的程序仍有許多疑問",
        "tokens": ["12", "1"],
        "sources": [
            s(MEEKS, MEEKS_U, "Mr. Huang admitted under oath that he now agrees that some NVIDIA chips had been diverted to China, which was not the case when he made prior statements denying diversion.", True),
            s(CNA, CNA_U, "在宣誓作證時承認，他如今同意，曾有部分輝達晶片被轉運至中國，這與他之前否認轉運的說法不同 … 關於輝達遵守美國出口管制的程序，我仍有許多疑問尚待釐清。"),
            s(CNBC, CNBC_U, "Mr. Huang admitted under oath that he now agrees that some NVIDIA chips had been diverted to China"),
        ],
    },
    "NC03": {
        "claim": "外交委員會（多數黨）的說明：黃仁勳說他看過晶片走私發生的報導，而且不否認；他也記不得輝達賣了多少 AI 晶片給 Megaspeed（12 月 1 日）",
        "tokens": ["12", "1"],
        "sources": [
            s(HFAC, HFAC_U, "Mr. Huang stated that he had seen reports that chip smuggling had occurred, and that he did not deny it. （委員會列出黃仁勳不記得或不知道的事項包括）how many AI chips NVIDIA sold to Megaspeed", True),
            s(BBG, BBG_U, "had seen reports that chip smuggling had occurred, and that he did not deny it"),
        ],
    },
    "NC04": {
        "claim": "黃仁勳的書面開場聲明：輝達遵守所有出口管制與國安法律，沒有把受管制晶片賣給它認為會轉運到中國的客戶；就他所知 Megaspeed 沒有轉運",
        "tokens": [],
        "sources": [
            s(CNBC, CNBC_U, "complied with all applicable export control and national security laws … any customer it believed was diverting or would divert chips to China … Megaspeed did not divert chips to China, to the best of my knowledge"),
            s(BBG, BBG_U, "Nvidia had not sold restricted chips to any customer it believed was diverting or would divert chips to China"),
            s(HFAC, HFAC_U, "Top Five Takeaways From Jensen Huang's Transcribed Interview（委員會公布的訪談重點，黃仁勳的立場以其書面聲明為準）", True),
        ],
        "exception": "業者說法：黃仁勳本人書面聲明，片中標明是他的說法",
    },
    "NC05": {
        "claim": "Megaspeed 是總部在新加坡的資料中心公司，被懷疑協助把輝達先進 AI 晶片轉運到中國、違反美國出口管制；11 月 17 日外交委員會主席馬斯特去信商務部，11 月 20 日民主黨議員也去信要求說明；馬斯特說越來越多報導指出 Megaspeed 及其企業網路可能有非常大規模的晶片走私，要查清楚中國拿到多少先進 AI 晶片；兩份聲明都沒有公布金額或晶片數量",
        "tokens": ["11", "17", "20", "2", "兩"],
        "sources": [
            s(MKD, MKD_U, "a Singapore-based data center company suspected of helping divert advanced Nvidia AI chips to China in violation of U.S. export controls", True),
            s(MAST, MAST_U, "chip smuggling and export licenses for investigations into Megaspeed and its affiliate Speedmatrix（November 17, 2026）… More and more reports are coming to light of possibly extraordinary levels of chip smuggling conducted by Megaspeed and its broader corporate network … We need to get to the bottom of how many advanced AI chips the Chinese Communist Party has gotten its hands on", True),
            s(CNBC, CNBC_U, "Singapore-based cloud computing firm and Nvidia customer"),
        ],
    },
    "NC06": {
        "claim": "米克斯聲明：政府曾向輝達募款蓋白宮宴會廳，輝達捐了，時間就在政府允許 H200 賣到中國之前不久；金額沒有公開；兩者有沒有關聯，聲明本身要求進一步查明",
        "tokens": ["200", "2", "兩"],
        "sources": [
            s(MEEKS, MEEKS_U, "the administration solicited donations from NVIDIA for the White House ballroom, which NVIDIA made shortly before allowing the sale of H200 chips to China.", True),
            s(BT, BT_U, "政府曾向輝達開口要白宮宴會廳的捐款，而輝達也確實進行了捐款，且時間點就在政府允許向中國銷售 H200 晶片的不久之前"),
        ],
    },
    "NC07": {
        "claim": "米克斯聲明：黃仁勳說他習慣定期刪除簡訊，可能包括跟總統的簡訊；他承諾之後會保留與總統和政府高層的訊息",
        "tokens": [],
        "sources": [
            s(MEEKS, MEEKS_U, "Mr. Huang stated that he regularly deletes his text messages, which likely included texts with the president. … committed to preserving his texts and other messages with the president and senior administration officials going forward.", True),
            s(CNBC, CNBC_U, "stated that he regularly deletes his text messages, which likely included texts with the president"),
            s(BT, BT_U, "黃仁勳表示自己經常刪除手機簡訊，包括和總統川普的通訊紀錄"),
        ],
    },
    "NC08": {
        "claim": "2025 年 4 月美國政府通知輝達，H20 晶片出口中國要申請許可；輝達因此在 2026 會計年度第一季認列 45 億美元的庫存與採購承諾損失",
        "tokens": ["2025", "4", "20", "2026", "1", "45", "4.5"],
        "sources": [
            s(K10, K10_U, "In April 2025, the USG informed us that a license is required for exports of our H20 product into the China market. As a result of these requirements, we incurred a $4.5 billion charge in the first quarter of fiscal year 2026", True),
            s(TC2, TC2_U, "Nvidia took a $4.5 billion charge in its first quarter tied to H20 excess inventory and purchase obligations"),
        ],
    },
    "NC09": {
        "claim": "2025 年 8 月美國政府發許可讓輝達賣部分 H20 給中國客戶，輝達靠這批許可只賺到約 6,000 萬美元；美國官員表示預期政府拿到這類銷售營收的 15% 以上，但沒有正式立法規定",
        "tokens": ["2025", "8", "20", "6000", "6,000", "60", "15"],
        "sources": [
            s(K10, K10_U, "In August 2025, the USG granted licenses that would allow us to ship certain H20 products to certain China-based customers. We generated approximately $60 million in H20 revenue under those licenses. USG officials expressed an expectation that the USG will receive 15% or more of the revenue generated from licensed sales of our products, but the USG did not publish a regulation codifying such requirement.", True),
            s(FT, FT_U, "the government had expressed an \"expectation\" of 15% of H20 revenue but had \"not published a regulation codifying such requirement\""),
        ],
    },
    "NC10": {
        "claim": "H200：2026 年 1 月 14 日川普宣布對 H200 等先進晶片課 25% 關稅；2 月美國發許可讓輝達少量賣 H200 給特定中國客戶，但晶片要先送到美國檢查，進口美國時課 25% 關稅，再出貨；中國政府限制購買，輝達 2027 會計年度上半年認列 4 億美元損失，實際出貨占最近一季資料中心營收不到 1%，關稅也無法轉嫁給客戶",
        "tokens": ["200", "2026", "1", "14", "25", "2", "2027", "4", "0.4", "1"],
        "sources": [
            s(K10, K10_U, "In February 2026, the USG granted a license that would allow us to ship small amounts of H200 products to specific China-based customers. … The license requires that the H200s go through an inspection process in the United States prior to any shipment to the customer. As a result, any H200 shipped under the new licensing program will be subject to a 25% tariff upon importation into the United States.", True),
            s(Q10, Q10_U, "such sales were restricted by the PRC government … During the first half of fiscal year 2027, we incurred a $0.4 billion charge associated with H200 … Those shipments account for less than 1% of Data Center revenue in our most recent quarter. … We have been unable to pass along any of the tariff to our customers", True),
            s(TC, TC_U, "The US imposes 25% tariff on Nvidia's H200 AI chips headed to China"),
            s(AX, AX_U, "Trump imposes 25% tariff on some semiconductors, including Nvidia chips（January 14, 2026）"),
        ],
    },
    "NC11": {
        "claim": "輝達依客戶總部所在地統計：中國（含香港）營收 2025 會計年度 250 億美元、2026 會計年度 197 億美元；2026 會計年度總營收 2,159 億美元，中國約占 9%（本頻道試算）。2026 會計年度第三季起改用客戶總部所在地統計；年報說明最終客戶與出貨地點可能跟客戶總部所在地不同",
        "tokens": ["2025", "250", "25048", "2026", "197", "19677", "2159", "215938", "9", "9.1", "3"],
        "sources": [
            s(K10, K10_U, "Geographic Revenue based upon Customer Headquarters Location … China (including Hong Kong) 19,677 25,048 … Total revenue $ 215,938 $ 130,497 … In the third quarter of fiscal year 2026, we changed to revenue based upon the location of our customers’ headquarters … end customer and shipping location may be different from our customers' headquarters location", True),
            s(FW, FW_U, "fiscal 2025 revenue from customers headquartered in China (including Hong Kong) at $25,048 million … $19,677 million for fiscal 2026 … 9.1%"),
        ],
        "exception": "占比為本頻道依 10-K 數字試算",
    },
    "NC12": {
        "claim": "輝達 2027 會計年度第三季（截至 2026 年 10 月 25 日）營收 1,158 億美元、資料中心 1,076 億美元；財測不假設任何來自中國的資料中心運算營收",
        "tokens": ["2027", "3", "2026", "10", "25", "1158", "115.8", "1076", "107.6"],
        "sources": [
            s(PR_Q3, PR_Q3_U, "revenue for the third quarter ended October 25, 2026, of $115.8 billion … Third-quarter revenue was $107.6 billion … NVIDIA is not assuming any Data Center compute revenue from China in its outlook.", True),
            s(G3D, G3D_U, "USD 115.8 billion revenue, data center USD 107.6 billion"),
        ],
    },
    "NCFX": {
        "claim": "本頻道試算（臺灣銀行 12 月 1 日美金即期中間價 32.955）：45 億美元約新台幣 1,483 億元；6,000 萬美元約新台幣 19.8 億元；4 億美元約新台幣 132 億元；196.77 億美元約新台幣 6,485 億元；1,158 億美元約新台幣 3.8 兆元",
        "tokens": ["12", "1", "32.955", "45", "4.5", "1483", "1,483", "1500", "6000", "6,000", "19.8", "20", "4", "132", "197", "196.77", "6485", "6,485", "6492", "6500", "1158", "3.8", "07", "31"],
        "sources": [
            s(BOT, BOT_U, "美金 (USD) 即期匯率 32.88 / 33.03（牌價最新掛牌時間：2026/12/01 07:31）", True),
            s(K10, K10_U, "$4.5 billion charge … approximately $60 million in H20 revenue … China (including Hong Kong) 19,677", True),
        ],
        "exception": "新台幣為本頻道依臺灣銀行匯率試算，片中標明試算",
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
