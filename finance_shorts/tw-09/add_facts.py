"""把 tw-09（新青安三年：造成了什麼、還有哪些未爆彈）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日 2026-12-17。
口徑：新青安＝青年安心成家購屋優惠貸款精進方案（青安 2.0），112/8/1～115/7/31 撥貸；撥貸數字以財政部國庫署月報「累計撥貸」相減。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

MOF23 = "財政部新聞稿〈財政部青安貸款自112年8月1日起放寬條件，貸款利率補貼提高至1.5碼至115年7月31日止〉（112-07-27）"
MOF23_U = "https://www.mof.gov.tw/singlehtml/384fb3077bb349ea973e7fc6f13b6974?cntId=53d6694072ee4bb6991738a1c35dced2"
MOF30 = "財政部新聞稿〈財政部青安貸款3.0，加碼支持婚育家庭，持續協助民眾購屋安居〉（115-07-16）"
MOF30_U = "https://www.mof.gov.tw/singlehtml/384fb3077bb349ea973e7fc6f13b6974?cntId=482aa9c142b34abc83750cb64c15cb11"
RATE = "財政部〈附表二、112年8月1日至115年7月31日撥貸案件〉利率計算表（115-07-16）"
RATE_U = "https://www.mof.gov.tw/download/3b32f91a4af94a9eb393d8d6f8ff82c7"
NTA = "財政部國庫署統計資料〈公股銀行辦理青年安心成家貸款〉"
NTA_U = "https://www.nta.gov.tw/multiplehtml/111"
MOF722 = "財政部新聞稿〈配合銀行法第72條之2規定鬆綁，公股銀行均將依規審貸管理新青安貸款，落實購屋自住政策協助目的〉（114-09）"
MOF722_U = "https://www.mof.gov.tw/singlehtml/384fb3077bb349ea973e7fc6f13b6974?cntId=4c1702994b51489fba7b4d14823172ae"
EY21 = "行政院院會議案〈新青安貸款推動成效及優化措施〉（113-06-27）"
EY21_U = "https://www.ey.gov.tw/Page/448DE008087A1971/21deb5f2-8ba9-483b-9b8a-e39a1a7e9d9b"
EY30 = "行政院院會議案〈青年安心成家購屋優惠貸款3.0方案〉（115-07-16）"
EY30_U = "https://www.ey.gov.tw/Page/448DE008087A1971/1cb37b62-d127-4876-9cce-95016f49bcbe"
CBC19 = "中央銀行〈中央銀行理監事聯席會議決議新聞稿〉（2024-09-19）"
CBC19_U = "https://www.cbc.gov.tw/tw/cp-302-175326-8fb7b-1.html"
CBC19S = "中央銀行理監事聯席會議後記者會參考資料（2024-09-19）"
CBC19S_U = "https://www.cbc.gov.tw/tw/dl-208938-3389ecf976a647e498e539d906f4a8b9.html"
FSR = "中央銀行《金融穩定報告》（2026年5月）"
FSR_U = "https://www.cbc.gov.tw/dl-227207-198fe3abe88c4346a805d046980135a4.html"
CBCR = "中央銀行〈中央銀行對金融機構辦理不動產抵押貸款業務規定〉修正規定（115-09-17 發布、09-18 生效）"
CBCR_U = "https://www.cbc.gov.tw/dl-227611-e262ea5d31724ec696a8e2fa75a94600.html"
CNA15 = "中央社〈青安3.0擬限未滿50歲申貸、寬限期5年 婚育家庭依實際情況調高上限〉（2026-07-15）"
CNA15_U = "https://www.cna.com.tw/news/aipl/202607150238.aspx"
CNA16 = "中央社〈青安3.0將上路 申請資格、補貼金額與新制重點一次看〉（2026-07-16）"
CNA16_U = "https://www.cna.com.tw/news/afe/202607160271.aspx"
CNA90 = "中央社〈銀行放款限制排除新青安 財政部估1257億資金活水將挹注〉（2025-09-04）"
CNA90_U = "https://www.cna.com.tw/news/afe/202509040290.aspx"
CNA42 = "中央社〈銀行放款限制排除新青安 央行指政策方向一致〉（2025-09-04）"
CNA42_U = "https://www.cna.com.tw/news/afe/202509040142.aspx"
CNYES = "鉅亨網〈新青安謝幕總計撥款近1.4兆元逾17萬戶受惠 青安3.0接棒將再衝〉（2026-08-28）"
CNYES_U = "https://news.cnyes.com/news/id/6590374"
UDNC = "經濟日報〈處理新青安 楊金龍坦承代價高〉（2025-12-19）"
UDNC_U = "https://udn.com/news/story/7238/9212635"
UDNN = "經濟日報〈新青安首波「只繳息」時代快結束了！國銀房貸逾放逼四年高峰〉（2026）"
UDNN_U = "https://money.udn.com/money/story/5613/9527345"
UDN7 = "經濟日報〈打房措施放寬了！ 央行鬆綁自然人第二戶購屋貸款成數上調至7成〉（2026-09-17）"
UDN7_U = "https://money.udn.com/money/story/5613/9761209"

MOIP = "內政部不動產資訊平台〈住宅價格指數〉歷季表"
MOIP_U = "https://pip.moi.gov.tw/v3/e/SCRE0106.aspx"
MOIQ2 = "內政部〈115年第2季住宅價格指數發布內容〉"
MOIQ2_U = "https://pip.moi.gov.tw/Upload/CustomFile/Doc/115Q2%E4%BD%8F%E5%AE%85%E5%83%B9%E6%A0%BC%E6%8C%87%E6%95%B8%E7%99%BC%E5%B8%83%E5%85%A7%E5%AE%B9.pdf"
FSR25 = "中央銀行《金融穩定報告》（2025年5月）"
FSR25_U = "https://www.cbc.gov.tw/dl-216259-7171155f5b5849e895b86f20333e377f.html"
CBCQ = "中央銀行季刊第47卷第4期〈評估2020年以來我國相關健全房市措施的政策效果〉（楊子霆、張翔，2025-12）"
CBCQ_U = "https://www.cbc.gov.tw/dl-223738-d44f24f79d91476ea339c9eb283382d9.html"
CBCR2 = "中央銀行收錄研究報告〈評估2020年以來我國相關健全房市措施的政策效果〉（2025）"
CBCR2_U = "https://www.cbc.gov.tw/dl-217640-b03db3e85cc14e14bf6b531e9874433f.html"
NTAY = "財政部國庫署〈青安貸款專區〉統計（截至115/10/31）"
NTAY_U = "https://www.nta.gov.tw/YouthHousingLoan"
CNAG = "中央社〈莊翠雲：新青安房貸戶 逾半沒申請寬限期〉（2024-10-16）"
CNAG_U = "https://www.cna.com.tw/news/afe/202410160165.aspx"
FSCL = "金管會《銀行資產評估損失準備提列及逾期放款催收款呆帳處理辦法》第7、8條"
FSCL_U = "https://law.fsc.gov.tw/LawContent.aspx?id=FL006396"
MOJL = "全國法規資料庫《銀行資產評估損失準備提列及逾期放款催收款呆帳處理辦法》"
MOJL_U = "https://law.moj.gov.tw/LawClass/LawAll.aspx?PCode=G0380019"
CIVIL = "《民法》第873、874條"
CIVIL_U = "https://mojlaw.moj.gov.tw/LawContent.aspx?LSID=FL001351&TypeSort=3&lawNumber=873"
JUD = "司法院〈民事執行〉說明"
JUD_U = "https://www.judicial.gov.tw/tw/cp-1452-58183-6d4ab-1.html"
JCIC = "財團法人金融聯合徵信中心〈信用資料的揭露期限〉"
JCIC_U = "https://member.jcic.org.tw/main_ch/docDetail.aspx?dWlkPTc4JnBpZD03OCZkb2NpZD04NA="
JCIC3 = "財團法人金融聯合徵信中心〈借款逾期、催收或呆帳紀錄〉導讀"
JCIC3_U = "https://www.jcic.org.tw/report/report_B3.html"
FSCC = "金管會《個人購車及購屋貸款定型化契約應記載事項》第五之一"
FSCC_U = "https://law.fsc.gov.tw/LawContent.aspx?id=FL006584"
BKC = "金管會銀行局法規查詢《個人購車及購屋貸款定型化契約應記載事項》"
BKC_U = "https://law.banking.gov.tw/Chi/FLAW/PrintFLAWDOC01.aspx?lno=1&lsid=FL006584"
EYP = "行政院〈青年安心成家購屋優惠貸款精進方案〉簡報（2023）"
EYP_U = "https://www.ey.gov.tw/File/23834D10EE0618F6?A=C"
NTA30 = "財政部國庫署〈公股銀行辦理青年安心成家購屋優惠貸款3.0原則〉"
NTA30_U = "https://www.nta.gov.tw/singlehtml/108?sectioninfo=5097763"
DEBT = "全國法規資料庫《消費者債務清理條例》第67、68、151條"
DEBT_U = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=B0010042"
TWIDRP = "銀行公會〈前置協商專區〉"
TWIDRP_U = "https://www.twidrp.org.tw/p01.jsp"
CHD = "臺灣彰化地方法院〈消費者債務清理條例問答集〉"
CHD_U = "https://chd.judicial.gov.tw/tw/dl-56494-f116ee9c905d40e4a1cd2fdafb88d28f.html"
FSR26 = "中央銀行《金融穩定報告》（2026年5月）"
FSR26_U = "https://www.cbc.gov.tw/dl-225875-4755c05d7686425f86b26ffcd6aa98d2.html"


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "QA00": {
        "claim": "新青安自 2023 年（民國 112 年）8 月 1 日起：最高貸款額度 1,000 萬元、貸款年限 40 年、寬限期最長 5 年；公股銀行減收半碼、政府補貼 1 碼，到 2026 年（民國 115 年）7 月 31 日止",
        "tokens": ["2023", "112", "8", "1", "1000", "1,000", "40", "5", "2026", "115", "7", "31", "3"],
        "sources": [
            s(MOF23, MOF23_U, "自112年8月1日起放寬各項條件，包括最高貸款額度新臺幣（下同）提高至1,000萬元、貸款年限延長至40年，寬限期延長至5年等；另現行公股銀行減收利息半碼續辦，再由政府補貼1碼至115年7月31日止", True),
            s(CNA15, CNA15_U, "再於112年8月起推出「青安貸款精進方案」（簡稱新青安貸款）。現行新青安貸款條件包含最高核貸8成、貸款額度最高新台幣1000萬元、貸款年限最長40年（含寬限期5年）…最低利率1.775%"),
        ],
    },
    "QA01": {
        "claim": "112/8/1～115/7/31 撥貸的一段式機動利率：自撥貸日起 3 年 1.775%，期滿後每年少補貼半碼：1.9%、2.025%、2.15%，第 4 年起回到 2.275%（郵儲 2 年期定儲機動利率 1.72% 加 0.555%）",
        "tokens": ["1.775", "1.9", "2.025", "2.15", "2.275", "1.72", "0.555", "3", "4", "5", "6", "7", "1.5", "2", "半碼"],
        "sources": [
            s(RATE, RATE_U, "自撥貸日起算，利息優惠2碼（政府補貼1.5碼及公股銀行減收半碼，優惠後利率為1.775%）至3年期滿，自屆滿次日起…以每年優惠減少半碼方式回復原貸款利率。一段式機動利率（+0.555%）1.775%｜期滿後第1年1.9%｜第2年2.025%｜第3年2.15%｜第4年2.275%…自113.3.27起為1.72%", True),
            s(CNA16, CNA16_U, "前3年補貼後的優惠利率為1.775%，第4年起逐年減少半碼，優惠利率將變成1.9%、2.025%、2.15%，直到第7年回歸原貸款利率，現為2.275%"),
        ],
    },
    "QA02": {
        "claim": "國庫署月報：累計撥貸 112 年 7 月底 344,770 戶、1 兆 4,418 億元（112 年 8 月底累計 347,369 戶 14,586.04 億、當月 2,599 戶 167.86 億回推）；115 年 7 月底 521,774 戶、28,259.96 億元。新青安三年撥貸約 17.7 萬戶、1 兆 3,842 億元（約 1.38 兆），每戶平均約 782 萬元；之前約 12 年 8 個月平均每戶約 418 萬元",
        "tokens": ["344,770", "34.4", "14,418", "1.44", "521,774", "28,259.96", "177,004", "17.7", "13,842", "1.38", "1.4", "782", "418", "12", "3", "2", "96", "1.87"],
        "sources": [
            s(NTA, NTA_U, "公股銀行辦理青年安心成家貸款 截至115年7月底：撥貸情形 累計 戶數 521,774 金額 28,259.96（億元）；截至112年8月底：撥貸 本月 2,599 戶 167.86 億元，累計 347,369 戶 14,586.04 億元", True),
            s(CNYES, CNYES_U, "總結青安2.0期間的撥貸狀況，3年間共撥貸約17.7萬戶，總金額將近1.4兆元！換算每戶平均撥貸金額達782萬元"),
        ],
        "exception": "17.7 萬戶、1.38 兆、平均 782 萬與 418 萬（1.87 倍）、約為前期總和的 96%，均由國庫署累計數相減計算",
    },
    "QA03": {
        "claim": "青安貸款自 2010 年（民國 99 年）12 月推動，到 2026 年 6 月底協助逾 51 萬戶，其中青安 2.0（新青安）核貸 17 萬餘戶",
        "tokens": ["2010", "99", "12", "2026", "6", "51", "17", "2.0"],
        "sources": [
            s(MOF30, MOF30_U, "財政部青安貸款由公股銀行以自有資金辦理，自99年12月1日推動，至115年6月底止，協助無自有住宅家庭逾51萬戶，其中青安2.0核貸17萬餘戶", True),
            s(CNYES, CNYES_U, "3年間共撥貸約17.7萬戶"),
        ],
    },
    "QA04": {
        "claim": "2024 年 6 月 27 日起，112 年 8 月 1 日以後核貸新青安者不得再次申貸（一生限貸一次）",
        "tokens": ["2024", "6", "27", "112", "8", "1", "2023"],
        "sources": [
            s(EY21, EY21_U, "新增「112年8月1日以後經銀行核貸本優惠貸款者，自113年6月27日起，不得再次申貸本優惠貸款」之規定", True),
            s(CNA16, CNA16_U, "新貸戶須徵提自住切結書，且借款人一生限貸1次"),
        ],
    },
    "QA05": {
        "claim": "央行金融穩定報告：2023 年下半年起，隨景氣復甦及新青安貸款施行，民眾看漲房價預期心理升高，房市交易升溫，房價漲勢擴及全國，帶動購置住宅貸款加速成長",
        "tokens": ["2023"],
        "sources": [
            s(FSR, FSR_U, "惟2023年下半年起，隨國內景氣復甦及新青安貸款施行，民眾看漲房價預期心理升高，房市交易逐漸升溫，房價漲勢擴及全國，帶動全體銀行購置住宅貸款加速成長", True),
            s(UDNC, UDNC_U, "新版「青年安心成家購屋優惠貸款」（新青安）自2023年8月推出後，陸續傳出轉租、人頭戶等違規案件，房市迅速升溫引起民怨"),
        ],
    },
    "QA06": {
        "claim": "2024 年 8 月底購置住宅貸款年增率 11.0%，為 2006 年 5 月以來新高；不動產貸款集中度 37.5%，接近歷史高點 37.9%（2009 年 10 月）",
        "tokens": ["2024", "8", "11.0", "11", "2006", "5", "37.5", "37.9", "2009", "10", "18"],
        "sources": [
            s(CBC19, CBC19_U, "購置住宅貸款年增率持續上升，至本年8月底為11.0%，係2006年5月以來新高…不動產貸款占總放款比率(不動產貸款集中度)居高，至本年8月底為37.5%，接近歷史高點之37.9%", True),
            s(CBC19S, CBC19S_U, "不動產貸款占總放款比率(不動產貸款集中度)走升，本年8月底為37.5%，接近2009年10月之37.9%歷史高點", True),
        ],
    },
    "QA07": {
        "claim": "央行 2024 年 9 月 20 日起第七度調整選擇性信用管制：名下有房屋者的第 1 戶購屋貸款不得有寬限期；第 2 戶最高成數 6 成降為 5 成並擴及全國；法人、高價住宅、第 3 戶以上與餘屋貸款降為 3 成；存款準備率調升 0.25 個百分點",
        "tokens": ["2024", "9", "20", "7", "1", "2", "6", "5", "3", "4", "0.25", "10"],
        "sources": [
            s(CBC19, CBC19_U, "自本年9月20日起實施…1. 新增規範自然人名下有房屋者之第1戶購屋貸款不得有寬限期。2. 自然人第2戶購屋貸款最高成數由6成降為5成，並擴大實施地區至全國。3. 公司法人購置住宅貸款、自然人購置高價住宅貸款及第3戶(含)以上購屋貸款之最高成數由4成降為3成。4. 餘屋貸款最高成數由4成降為3成…新台幣活期性及定期性存款準備率各調升0.25個百分點，自本年10月1日起實施", True),
            s(UDNC, UDNC_U, "中央銀行去年祭出第七波選擇性信用管制，並要求國銀管制不動產貸款總量"),
        ],
    },
    "QA08": {
        "claim": "2024 年 8 月底，不動產貸款餘額前 15 大銀行中有 13 家的銀行法第 72 條之 2 比率超過 26%，自行控管貸款額度，出現核貸期間拉長、撥款延後、暫停收件",
        "tokens": ["2024", "8", "15", "13", "72", "2", "26", "3"],
        "sources": [
            s(CBC19S, CBC19S_U, "部分銀行接近「銀行法」第72條之2規範上限或銀行內訂警戒值而自行控管貸款額度，致出現核貸期間拉長、撥款時間延後、暫停收件或銀行以價制量等情形。—以本年8月底為例，不動產貸款餘額規模前15大銀行中即有13家的銀行法第72條之2比率逾26%", True),
            s(CNA42, CNA42_U, "受央行去年9月實施選擇性信用管制，以及銀行法第72條之2規定，商業銀行辦理住宅建築及企業建築放款總額，不得超過…3成…近日市場接連傳出房貸荒"),
        ],
    },
    "QA09": {
        "claim": "2025 年 9 月 1 日起新青安撥款不計入銀行法第 72 條之 2 限額；2025 年 8 月 22 日公股銀行已核貸待撥款 12,923 件、約 1,257 億元，原預估等 0.5 到 4 個月",
        "tokens": ["2025", "9", "1", "72", "2", "8", "22", "12,923", "1.29", "1,257", "1257", "0.5", "4"],
        "sources": [
            s(MOF722, MOF722_U, "金管會宣布自114年9月1日起新青安貸款撥款案件，不計入銀行法第72條之2限額…經統計114年8月22日公股銀行受理新青安貸款已核貸尚待撥款計12,923件，金額達1,257億餘元，原預估撥貸時間約0.5個月至4個月", True),
            s(CNA90, CNA90_U, "經統計截至8月22日，公股銀行受理新青安貸款已核貸尚待撥款達1萬2923件，金額約新台幣1257億元，原預估撥貸時間約0.5個月至4個月"),
        ],
    },
    "QA10": {
        "claim": "截至 2025 年 7 月底，追回補貼利息：新青安 1,852 件、3,829 萬餘元；新舊青安合計 5,421 件、1 億 348 萬餘元",
        "tokens": ["2025", "7", "1,852", "3,829", "5,421", "1", "348"],
        "sources": [
            s(MOF722, MOF722_U, "督導公股銀行持續滾動查核人頭戶、貸後轉租及涉營業行為等未符自住目的之貸款…截至114年7月底，累計追回補貼利息的案件及金額，屬新青安部分追回1,852件、3,829萬餘元；舊青安部分追回3,569件、6,518萬餘元，合計已追回5,421件，金額1億348萬餘元", True),
            s(CNA90, CNA90_U, "截至2025年7月底，已追回5421件，當中也包括「舊青安」約3000餘件，收回利息補貼金額新台幣1億348萬餘元"),
        ],
    },
    "QA11": {
        "claim": "央行金融穩定報告：內政部住宅價格指數由 2024 年第 4 季（113Q4）高點 151 緩降至 2025 年第 4 季 146；不動產貸款集中度由 2024 年 6 月底 37.61% 降至 2026 年 4 月底 35.42%，為 2020 年 3 月以來低點",
        "tokens": ["2024", "4", "151", "2025", "146", "6", "37.61", "2026", "35.42", "2020", "3"],
        "sources": [
            s(FSR, FSR_U, "內政部住宅價格指數(成屋價格)自113年第4季之151高點緩降至114年第4季之146…115年4月底不動產貸款餘額升抵15.21兆元，占總放款比率則由113年6月底之37.61%高點回降至35.42%，為109年3月底以來低點", True),
            s(UDN7, UDN7_U, "房市交易持續降溫且投機炒作減少，民眾看漲房價預期心理趨緩"),
        ],
    },
    "QA12": {
        "claim": "房貸逾放比仍低：2025 年 1 月到 2026 年 4 月，購置住宅貸款逾放比介於 0.07% 至 0.08%（央行）；2025 年 7 月底青安貸款逾放比 0.04%",
        "tokens": ["0.07", "0.08", "2026", "4", "2025", "7", "0.04", "3", "1"],
        "sources": [
            s(FSR, FSR_U, "114年1月底本國銀行建築貸款逾放比率升至0.24%…115年4月底逾放比率為0.07%；同期間，購置住宅貸款逾放比率則介於0.07%至0.08%之間，均處低檔", True),
            s(UDNN, UDNN_U, "「逾期放款」是指借款人積欠本息超過三個月。4月底國銀房貸逾放餘額月增2.87億元…逾放比也較上月增加0.01個百分點至0.08%"),
            s(CNA90, CNA90_U, "2025年7月底青安貸款逾放比率為0.04%，低於本國銀行同期房貸逾放比0.08%"),
        ],
    },
    "QA13": {
        "claim": "央行 2026 年 3 月把自然人第 2 戶購屋貸款上限由 5 成調為 6 成，2026 年 9 月 18 日起再調為 7 成，仍維持無寬限期；2026 年起不動產貸款總量回歸銀行內部控管",
        "tokens": ["2026", "3", "2", "5", "6", "9", "18", "7"],
        "sources": [
            s(FSR, FSR_U, "115年起不動產貸款總量回歸由銀行內部控管；同年3月，本行適度調整全國自然人第2戶購屋貸款成數上限由5成調升至6成，惟仍維持無寬限期", True),
            s(CBCR, CBCR_U, "115年9月17日發布115年9月18日生效…已有一戶房貸者：除適用前點第一款及第三款規定外，貸款額度最高不得超過住宅(含基地)鑑價或買賣金額較低者之七成", True),
            s(UDN7, UDN7_U, "自然人第二戶購屋貸款最高貸款成數從6成鬆綁至7成，並維持無寬限期規定"),
        ],
    },
    "QA14": {
        "claim": "本頻道試算：貸 1,000 萬、40 年、寬限期 5 年，照財政部利率表：前 3 年只繳息每月約 14,792 元、第 4 年 15,833 元、第 5 年 16,875 元；第 6 年開始還本（35 年攤還、2.15%）約 33,901 元，第 7 年起（2.275%）約 34,539 元，約為前 3 年的 2.3 倍；不用寬限期則第 1 年起約 29,112 元；40 年利息合計：用滿寬限期約 542 萬、不用約 498 萬，差約 44 萬",
        "tokens": ["1,000", "1000", "40", "5", "3", "14,792", "1.48", "4", "15,833", "16,875", "6", "35", "2.15", "33,901", "3.39", "7", "2.275", "34,539", "3.45", "2.3", "29,112", "2.91", "542", "498", "44", "1.775", "1.9", "2.025", "2"],
        "sources": [
            s(RATE, RATE_U, "一段式機動利率 自撥貸日起算3年內1.775%｜期滿後第1年1.9%｜第2年2.025%｜第3年2.15%｜第4年2.275%", True),
            s(CNA16, CNA16_U, "前3年補貼後的優惠利率為1.775%，第4年起逐年減少半碼，優惠利率將變成1.9%、2.025%、2.15%，直到第7年回歸原貸款利率，現為2.275%"),
            s(MOF23, MOF23_U, "最高貸款額度新臺幣（下同）提高至1,000萬元、貸款年限延長至40年，寬限期延長至5年", True),
        ],
        "exception": "本頻道試算：本息平均攤還、利率照 115-07 財政部表（郵儲利率若調整會變動）、未計其他費用；實際依各銀行契約",
    },
    "QA15": {
        "claim": "青安 3.0：2026 年 8 月 1 日至 2029 年 7 月 31 日（115/8/1～118/7/31）；未滿 50 歲且年齡加年限不超過 80；本人年所得不超過 200 萬；房價上限台北 3,500 萬、新北與新竹 2,500 萬、其他 2,000 萬；一般最高 1,000 萬、新婚 1,200 萬、育兒 1,500 萬；寬限期最長 5 年",
        "tokens": ["3.0", "2026", "8", "1", "2029", "7", "31", "115", "118", "50", "80", "200", "3,500", "2,500", "2,000", "1,000", "1,200", "1,500", "5", "3"],
        "sources": [
            s(MOF30, MOF30_U, "借款人申貸時未滿50歲，且申貸年齡加計核貸年限，合計不得逾80。借款人本人年所得總額不得逾新臺幣（下同）200萬元。臺北市為3,500萬元、新北市及新竹縣（市）為2,500萬元、其他縣（市）為2,000萬元…新婚家庭…最高1,200萬元；育有未成年子女家庭額度最高1,500萬元", True),
            s(EY30, EY30_U, "寬限期最長5年，貸款年限最長40年…青安貸款3.0方案申辦日期自115年8月1日起至118年7月31日", True),
            s(CNA16, CNA16_U, "貸款額度維持最高新台幣1000萬元（婚育家庭可加碼至最高1500萬元），貸款成數最高8成，寬限期最長5年"),
        ],
    },
    "QA16": {
        "claim": "本集口徑：新青安＝青安 2.0，撥貸期間 2023 年 8 月到 2026 年 7 月；用滿 5 年寬限期者，最早 2028 年 8 月、最晚約 2031 年 7 月以後開始還本（由撥貸期間加 5 年推算）；最早撥貸者的利率補貼 2026 年 8 月起開始遞減；內容整理到 2026 年 12 月 17 日",
        "tokens": ["2.0", "2023", "8", "2026", "7", "5", "2028", "2031", "12", "17", "1.9", "3"],
        "sources": [
            s(MOF23, MOF23_U, "自112年8月1日起放寬各項條件…寬限期延長至5年等；另現行公股銀行減收利息半碼續辦，再由政府補貼1碼至115年7月31日止", True),
            s(CNA15, CNA15_U, "再於112年8月起推出「青安貸款精進方案」（簡稱新青安貸款）…貸款年限最長40年（含寬限期5年）…相關措施預計今年7月底屆期"),
        ],
        "exception": "2028、2031 年為本頻道由撥貸期間與 5 年寬限期推算；實際依各戶撥款日與是否使用寬限期而定",
    },
    "QA17": {
        "claim": "內政部全國住宅價格指數：2023 年第 2 季 130.80（年增 5.51%）；2024 年第 4 季高點 150.98（年增 10.85%）；2026 年第 2 季 144.68（年減 2.67%），比 2023 年第 2 季高約 10.6%",
        "tokens": ["2023", "2", "130.80", "130.8", "2024", "4", "150.98", "10.85", "2026", "144.68", "2.67", "10.6"],
        "sources": [
            s(MOIP, MOIP_U, "112年第2季 130.80…113年第4季 150.98…115年第2季 144.68", True),
            s(MOIQ2, MOIQ2_U, "本季（115年第2季）全國住宅價格指數為144.68…較114年同季下跌2.67%；113年各季 140.82、146.48、149.69、150.98", True),
            s(FSR25, FSR25_U, "房價方面，113年初以來房市熱絡，第4季內政部住宅價格指數升抵151高點", True),
        ],
        "exception": "10.6% 為 144.68÷130.80−1 計算；跨期變動不等於政策造成的漲幅",
    },
    "QA18": {
        "claim": "全國房價所得比與房貸負擔率：2023 年第 2 季 9.82 倍、42.09%；2024 年第 3 季高點 10.82 倍、46.80%；2026 年第 2 季 9.69 倍、42.37%",
        "tokens": ["2023", "2", "9.82", "42.09", "2024", "3", "10.82", "46.80", "46.8", "2026", "9.69", "42.37"],
        "sources": [
            s("內政部〈112年第2季房價負擔能力指標統計成果〉", "https://pip.moi.gov.tw/Upload/CustomFile/Doc/%28%E5%B9%B3%E5%8F%B0%29112Q2%E8%B2%A0%E6%93%94%E8%83%BD%E5%8A%9B%E7%99%BC%E5%B8%83%E5%85%A7%E5%AE%B9.pdf", "房價所得比本(112 年第 2 季)季為 9.82…全國房貸負擔率為 42.09%", True),
            s("內政部〈113年第3季住宅資訊統計彙報〉", "https://pip.moi.gov.tw/Upload/Statistics/season/113Q3/113Q3_113%E5%B9%B4%E7%AC%AC3%E5%AD%A3%E4%BD%8F%E5%AE%85%E8%B3%87%E8%A8%8A%E7%B5%B1%E8%A8%88%E5%BD%99%E5%A0%B1%E5%85%A8%E6%96%87.pdf", "113 年第 3 季全國房價所得比 10.82 倍、全國房貸負擔率 46.80%", True),
            s("內政部不動產資訊平台〈房價負擔能力統計〉（115年第2季）", "https://pip.moi.gov.tw/V3/e/scre0105.aspx", "全國房貸負擔率為 42.37%…房價所得比本季為9.69倍", True),
            s(FSR25, FSR25_U, "逐季上升至第3季之46.80%後", True),
        ],
    },
    "QA19": {
        "claim": "全國建物買賣移轉：2024 年 35 萬 525 棟，比 2023 年多 14.2%；2025 年 26 萬 1,308 棟，比 2024 年少 25.5%",
        "tokens": ["2024", "35", "525", "350,525", "2023", "14.2", "2025", "26", "1,308", "261,308", "26.1", "25.5"],
        "sources": [
            s("內政部內政統計通報（2025年第24週）", "https://www.moi.gov.tw/News_Content.aspx?n=9&s=339144&sms=9009", "113年買賣登記35萬525棟，較112年增加14.2%", True),
            s("內政部內政統計通報（2026年第25週）", "https://www.moi.gov.tw/News_Content.aspx?n=9&s=339144&sms=9009", "114年買賣登記26萬1,308棟，較113年減少25.5％", True),
            s("政大不動產研究中心〈家戶購屋比〉", "https://rer.nccu.edu.tw/article/detail/2210059087853", "2023 306,971；2024 350,525；2025 261,308"),
        ],
    },
    "QA20": {
        "claim": "中央銀行季刊刊登的研究（楊子霆、張翔）用 2023 年資料、以 8 月為界做差異中差異估計：新增青安貸款者相對第一戶非青安貸款者，所購住宅總價上升 17.1%、每平方公尺價格上升 19.9%；這是兩組借款人買多貴房子的比較，不是全國房價漲幅",
        "tokens": ["2023", "8", "17.1", "19.9", "2"],
        "sources": [
            s(CBCQ, CBCQ_U, "以新增青安貸款者作為實驗組…第一戶非青安貸款者作為對照組…房屋購買價格（Panel D）和每平方公尺房屋購買價格（Panel E）分別顯著上升 17.1% 和 19.9%", True),
            s(CBCR2, CBCR2_U, "房屋購買價格…和每平方公尺房屋購買價格…分別顯著上升 17.1% 和 19.9%", True),
        ],
        "exception": "同一研究兩個版本；不可解讀為新青安造成全國房價上漲 17.1%",
    },
    "QA21": {
        "claim": "國庫署統計截至 2026 年 10 月 31 日，青安貸款 2.0 未使用寬限期比率 50.45%（約一半有用寬限期）；2024 年財政部長也表示新青安房貸戶逾半沒申請寬限期",
        "tokens": ["2026", "10", "31", "2.0", "50.45", "2024"],
        "sources": [
            s(NTAY, NTAY_U, "寬限期年數情形(每季更新)-截至115/10/31 青安貸款2.0未使用寬限期比率 50.45%", True),
            s(CNAG, CNAG_U, "莊翠雲：新青安房貸戶 逾半沒申請寬限期"),
        ],
    },
    "QA22": {
        "claim": "逾期放款：積欠本金或利息超過清償期 3 個月（或已訴追、處分擔保品）；逾期放款應於清償期屆滿 6 個月內轉入催收款；抵押權人債權到期未受清償，得聲請法院拍賣抵押物，價金依抵押權次序分配；拍賣不足清償的部分，債務並未消滅",
        "tokens": ["3", "6"],
        "sources": [
            s(FSCL, FSCL_U, "第7條 本辦法稱逾期放款，指積欠本金或利息超過清償期三個月，或雖未超過三個月，但已向主、從債務人訴追或處分擔保品者。第8條 凡逾期放款應於清償期屆滿六個月內轉入催收款科目", True),
            s(MOJL, MOJL_U, "指積欠本金或利息超過清償期三個月…凡逾期放款應於清償期屆滿六個月內轉入催收款科目", True),
            s(CIVIL, CIVIL_U, "抵押權人，於債權已屆清償期，而未受清償者，得聲請法院，拍賣抵押物，就其賣得價金而受清償。抵押物賣得之價金，除法律另有規定外，按各抵押權成立之次序分配之", True),
            s(JUD, JUD_U, "金錢強制執行主要分三個階段：查封、拍賣及分配", True),
        ],
    },
    "QA23": {
        "claim": "聯徵中心：逾期、催收及呆帳紀錄，自清償之日起揭露 3 年，但呆帳紀錄最長不超過自轉銷之日起揭露 5 年",
        "tokens": ["3", "5"],
        "sources": [
            s(JCIC, JCIC_U, "逾期、催收及呆帳紀錄，自清償之日起揭露3年，但呆帳紀錄最長不超過自轉銷之日起揭露5年", True),
            s(JCIC3, JCIC3_U, "逾期、催收及呆帳紀錄，自清償之日起揭露3年", True),
        ],
    },
    "QA24": {
        "claim": "現行金管會《個人購屋貸款定型化契約應記載事項》（2014-11-12）：自用住宅貸款借款人於剩餘年限依原契約條件正常履約顯有重大困難者，得向金融機構申請延長還款期限；經審核確有其事並徵得保證人書面同意後，得延長還款期限至 6 年，延長期間本金仍依原約定利率計息；這是延長還款期限，不是延長只繳息的寬限期",
        "tokens": ["6", "5"],
        "sources": [
            s("金管會《個人購屋貸款定型化契約應記載事項》第七點（103-11-12 發布）", "https://law.fsc.gov.tw/LawContent.aspx?id=GL001398", "借款人如於剩餘年限依原契約條件正常履約顯有重大困難者，得向金融機構申請延長還款期限。經金融機構審核確有上開情事者，於徵得保證人書面同意後，得延長其還款期限至六年，另於延長之期限內，借款人仍應就本金部分依原契約約定利率計付利息。", True),
            s("渣打銀行〈抵押貸款約定書〉（115年9月版）", "https://www.sc.com/content/dam/sc/tw/zh_tw/regulatory-announcement/docs/%E9%99%84%E4%BB%B62-1_C-00174-%E6%8A%B5%E6%8A%BC%E8%B2%B8%E6%AC%BE%E7%B4%84%E5%AE%9A%E6%9B%B8-115%E5%B9%B49%E6%9C%88%E7%89%88-Final.pdf", "於徵得保證人書面同意後，得延長其還款期限至六年，另於延長之期限內，甲方仍應就本金部分依原契約約定利率計付利息"),
        ],
        "exception": "舊《個人購車及購屋貸款定型化契約應記載事項》最長 4 年的規定已於 103-12-15 廢止，不可引用；未查得財政部明定新青安用滿 5 年寬限期後可再延長的規定",
    },
    "QA25": {
        "claim": "轉貸到其他銀行，公股銀行減碼與政府利息補貼不適用",
        "tokens": [],
        "sources": [
            s(EYP, EYP_U, "公股銀行減半碼優惠及政府利息補貼部分，轉貸戶不適用。", True),
            s(NTA30, NTA30_U, "轉貸戶不適用公股銀行減收半碼及政府利息補貼", True),
        ],
    },
    "QA26": {
        "claim": "消費者債務清理條例：對金融機構負債者聲請更生或清算前，應先向最大債權金融機構請求協商，或向法院、調解委員會聲請調解；更生不影響有擔保債權人的權利，但認可的更生方案定有自用住宅借款特別條款時，該借款債權人受拘束",
        "tokens": [],
        "sources": [
            s(DEBT, DEBT_U, "應向最大債權金融機構請求協商債務清償方案…更生不影響有擔保或有優先權之債權人之權利…其定有自用住宅借款特別條款者，該借款債權人並受拘束", True),
            s(TWIDRP, TWIDRP_U, "應向最大債權金融機構請求協商債務清償方案…3個營業日內(僅限無擔保債權)停止催收", True),
            s(CHD, CHD_U, "更生方案定有自用住宅借款特別條款者，該借款債權人並受拘束", True),
        ],
    },
    "QA27": {
        "claim": "央行 2026 年 5 月金融穩定報告：宜持續關注新青安貸款寬限期屆滿後，對金融機構資產品質之影響；未查得針對新青安寬限期屆滿的專門紓困方案",
        "tokens": ["2026", "5"],
        "sources": [
            s(FSR26, FSR26_U, "宜持續關注新青安貸款寬限期屆滿後，對金融機構資產品質之影響", True),
            s(UDNN, UDNN_U, "隨新青安首波三年寬限期將於7月底到期，市場開始關注，是否掀起新一波房貸壞帳壓力"),
        ],
        "exception": "「沒有專門紓困方案」為截至 2026-12-17 查無官方公告，不代表未來不會有",
    },
    "QA28": {
        "claim": "央行 2026-12-17 決議升息半碼（0.125 個百分點），重貼現率由 2% 調為 2.125%，12 月 18 日起實施；財政部表示依例隨中華郵政調整利率同步修正青安基準利率；若足額反映，青安前 3 年 1.775% 變 1.9%，之後 2.025%、2.15%、2.275%，第 4 年起 2.4%",
        "tokens": ["2026", "12", "17", "18", "0.125", "2", "2.125", "1.775", "1.9", "2.025", "2.15", "2.275", "2.4", "3", "7"],
        "sources": [
            s("中央銀行〈理監事聯席會議決議新聞稿〉（2026-12-17）", "https://www.cbc.gov.tw/tw/cp-302-197347-b0c83-1.html", "本行重貼現率、擔保放款融通利率及短期融通利率各調升0.125個百分點，分別由年息2%、2.375%及4.25%調整為2.125%、2.5%及4.375%，自本年12月18日起實施。", True),
            s("中央社〈央行升息半碼房貸族壓力增　青安貸款利率1.9%起跳〉（2026-12-17）", "https://www.cna.com.tw/news/afe/202612170340.aspx", "倘若足額反映，青安貸款前3年優惠利率將由現行1.775%，上升至1.9%…補貼期滿後第1年利率增至2.025%、第2年增至2.150%、第3年增至2.275%、第4年起增至2.4%。財政部說明…依例於中華郵政調整利率，財政部同步修正青安貸款基準利率"),
        ],
        "exception": "財政部正式新聞稿與郵局新利率尚待公布；片中寫「如果足額反映」",
    },
    "QA29": {
        "claim": "央行 2026-12-17 調整選擇性信用管制，12 月 18 日起：刪除自然人第 2 戶購屋貸款成數上限（仍無寬限期）；公司法人、高價住宅、第 3 戶以上、餘屋貸款成數上限由 3 成調為 4 成；10 月底不動產貸款集中度 33.73%，較 2024 年 6 月底 37.61% 下降，為 2006 年 4 月以來低點",
        "tokens": ["2026", "12", "17", "18", "2", "3", "4", "10", "33.73", "2024", "6", "37.61", "2006"],
        "sources": [
            s("中央銀行〈理監事聯席會議決議新聞稿〉（2026-12-17）", "https://www.cbc.gov.tw/tw/cp-302-197347-b0c83-1.html", "（一）刪除自然人第2戶購屋貸款之貸款成數上限規定。（二）調整公司法人購置住宅貸款、自然人購置高價住宅貸款及第3戶以上購屋貸款、餘屋貸款之貸款成數上限，均由3成調升為4成。…本年10月底全體銀行不動產貸款占總放款比率(不動產貸款集中度)由本年9月底之34.02%降至33.73%，已較近期高點2024年6月底之37.61%下降3.88個百分點，並降至2006年4月以來低點", True),
            s("中央社〈央行升息半碼、房市管制4大鬆綁　房仲：正面助益大於衝擊〉（2026-12-17）", "https://www.cna.com.tw/news/afe/202612170341.aspx", "刪除自然人第2戶購屋貸款的貸款成數上限規定；調整公司法人購置住宅貸款、自然人購置高價住宅貸款及第3戶以上購屋貸款、餘屋貸款的貸款成數上限，均由3成調升為4成"),
        ],
    },
    "QA30": {
        "claim": "央行：2026 年 1 至 10 月住宅類預售屋解約 4,700 件，較上年同期 2,907 件增加 61.7%，其中 1,853 件（近 4 成）為 2024 年交易案件；原因為 2023 年 7 月起預售屋限制換約轉讓，2024 年下半年起交易降溫，部分投資客解約退場、部分買方財力無法補足自備款；2026 年 1 至 10 月新交易約 2.9 萬件僅解約 253 件，解約率由上年 3.3% 降至 0.9%，央行認為並無廣泛解約潮",
        "tokens": ["2026", "1", "10", "4,700", "4700", "2,907", "61.7", "1,853", "1853", "4", "2024", "2023", "7", "2.9", "253", "3.3", "0.9"],
        "sources": [
            s("中央銀行〈115年12月17日理監事會後記者會參考資料〉問答三（2026-12-17）", "https://www.cbc.gov.tw/tw/dl-231277-e9f8aec1c5454433bf46bd5802c800e0.html", "本年1至10月住宅類預售屋交易件數中解約案件達4,700件，較上年同期之2,907件增加61.7%，其中1,853件(近4成)為2024年交易案件…2023年7月起預售屋買賣限制換約轉讓，隨2024年下半年起預售屋交易降溫，部分投資客選擇解約退場，另部分買方因自身財力問題無法補足自備款，致解約件數增加…本年1至10月住宅類預售屋交易量約2.9萬件，僅解約253件，解約率由上年之3.3%降至0.9%…並無廣泛解約潮", True),
            s("中央銀行〈115年9月17日理監事會後記者會參考資料〉表4a（2026-09-17）", "https://knowledge.cbc.gov.tw/uploads/20260917/d18ee9f3-4c2e-4f84-b255-3ea64b5cdd4a.pdf", "預售屋解約件數 3,457 件，高於上年同期 1,906 件", True),
            s("天下雜誌〈新青安引爆預售屋解約潮　哪區最多？哪個建商違約最嚴重？〉（2026-12-11）", "https://www.cw.com.tw/article/5145761", "全台預售屋解約已達5150筆，是預售屋解約須申報以來的新高"),
        ],
        "exception": "媒體 5,150 筆與央行 4,700 件口徑與截止日不同，片中用央行數字",
    },
    "QA31": {
        "claim": "興富發建設（2542）2026 年第三季合併財報附註「其他收入」：解約收入前三季 878,601 千元（約 8.79 億元），2025 年同期 81,304 千元（約 8,130 萬元）；財報未拆分是否全為預售買方違約金，也不等於淨利",
        "tokens": ["2542", "2026", "878,601", "8.79", "2025", "81,304", "8,130", "8130", "0.81"],
        "sources": [
            s("興富發建設〈2026年第三季合併財務報告〉附註六（二十五）（2026-11-12，financialfilings 轉載）", "https://financialfilings.com/filings/highwealth-2542/interim-quarterly-report/2026/76173685/", "解約收入 $ 297,261 17,765 878,601 81,304", True),
            s("興富發建設〈2025年第三季合併財務報告〉附註六（二十七）（官網）", "https://www.highwealth.com.tw/upload/stakeholder/infor/financial/273832_114Q3_%E5%90%88%E4%BD%B5_%E5%AE%8C%E7%A8%BF%E8%B2%A1%E5%A0%B1_IMSv1-%E9%9B%BB%E5%AD%90%E6%9B%B8_IMSv1_U1.pdf", "解約收入 $ 17,765 7,795 81,304 12,524", True),
            s("天下雜誌〈新青安引爆預售屋解約潮　哪區最多？哪個建商違約最嚴重？〉（2026-12-11）", "https://www.cw.com.tw/article/5145761", "今年前三季的解約違約收入就達8.79億元，是去年全年2.01億元的4.4倍。"),
            s("聯合新聞網〈興富發前3季收逾8億違約金〉（2026-12-14）", "https://house.udn.com/house/story/123589/9938240", "2026年前三季更高達8.79億元"),
        ],
        "exception": "2026 年第三季財報官方原檔（公開資訊觀測站／官網）本次未直接取得，用轉載＋2025 官網財報比較欄＋兩家媒體",
    },
    "QA32": {
        "claim": "內政部《預售屋買賣定型化契約應記載事項》第 24 點：買方違反付款條件及方式，賣方得沒收房地總價款一定比例（最高不得超過 15%），但超過已繳價款者以已繳價款為限；《平均地權條例》第 47 條之 4：2023 年 7 月 1 日起預售屋買受人原則上不得讓與或轉售買賣契約",
        "tokens": ["24", "15", "47", "4", "2023", "7", "1"],
        "sources": [
            s("內政部《預售屋買賣定型化契約應記載及不得記載事項》（2023-07-01 生效，行政院消保處刊載）", "https://www.ey.gov.tw/File/17FD66C7511F7121?A=C", "賣方得沒收依房地總價款百分之__（最高不得超過百分之十五）計算之金額。但該沒收之金額超過已繳價款者，則以已繳價款為限", True),
            s("內政部〈平均地權條例修正施行〉新聞稿（2023-06-21）", "https://www.moi.gov.tw/news_content.aspx?n=145&s=280667&sms=9082", "預售屋或新建成屋買賣契約之買受人，於簽訂買賣契約後，不得讓與或轉售買賣契約與第三人", True),
            s("天下雜誌〈新青安引爆預售屋解約潮　哪區最多？哪個建商違約最嚴重？〉（2026-12-11）", "https://www.cw.com.tw/article/5145761", "最高不得超過百分之十五"),
        ],
    },
    "QA33": {
        "claim": "本頻道試算（升息足額反映）：貸 1,000 萬、40 年、用滿 5 年寬限期，利率 1.9%（1–3 年）、2.025%、2.15%、2.275%、2.4%（第 7 年起）：前 3 年每月約 15,833 元，第 7 年起約 35,200 元，約 2.2 倍",
        "tokens": ["1,000", "40", "5", "1.9", "2.4", "3", "7", "15,833", "15833", "35,200", "35200", "2.2"],
        "sources": [
            s("中央銀行〈理監事聯席會議決議新聞稿〉（2026-12-17）", "https://www.cbc.gov.tw/tw/cp-302-197347-b0c83-1.html", "本行重貼現率、擔保放款融通利率及短期融通利率各調升0.125個百分點", True),
            s("中央社〈央行升息半碼房貸族壓力增　青安貸款利率1.9%起跳〉（2026-12-17）", "https://www.cna.com.tw/news/afe/202612170340.aspx", "青安貸款前3年優惠利率將由現行1.775%，上升至1.9%…第4年起增至2.4%"),
            s(MOF23, MOF23_U, "最高貸款額度新臺幣（下同）提高至1,000萬元、貸款年限延長至40年，寬限期延長至5年", True),
        ],
        "exception": "試算",
    },

    # 12-18 Lien 追加：各國類似新青安的政策（Codex 查證、Claude 抽查官方原文）
    "QA34": {
        "claim": "英國 Help to Buy 股權貸款：英格蘭政府貸款最高房價 20%、倫敦最高 40%，前 5 年免息、第 6 年起收 1.75% 並逐年調升；2013-04-01 至 2023-05-31 共 387,195 戶靠它購屋，權益貸款合計 247 億英鎊",
        "tokens": ["2013", "2023", "5", "2", "4", "20", "40", "38.7", "387,195", "247", "24.7"],
        "sources": [
            s("GOV.UK〈Help to Buy: Equity Loan scheme data to 31 May 2023〉（2024-02-06 更新）", "https://www.gov.uk/government/statistics/help-to-buy-equity-loan-scheme-data-to-31-may-2023/help-to-buy-equity-loan-scheme-data-to-31-may-2023", "From 1 April 2013 to 31 May 2023, 387,195 properties were bought with an equity loan… The total value of these equity loans is £24.7 billion.", True),
            s("Homes England〈Homebuyers guide to the Help to Buy equity loan 2013 to 2021〉", "https://www.gov.uk/government/publications/help-to-buy-equity-loan-buyers-guide/homebuyers-guide-to-the-help-to-buy-equity-loan-2013-to-2021-accessible-version", "Up to a maximum of 20% in England and up to 40% in London…After five years you will be required to pay an interest fee of 1.75%", True),
            s("Chartered Institute of Housing《UK Housing Review 2024》", "https://www.cih.org/media/cv4lhqni/ukhr-2024full-version.pdf", "387,195 equity loans had been made…Some £24.7 billion of equity loans had been made in total"),
            s("MoneyHelper〈Help to Buy scheme: everything you need to know〉", "https://www.moneyhelper.org.uk/en/homes/buying-a-home/help-to-buy-scheme-everything-you-need-to-know", "In London, this was up to 40%.…The loan is interest-free for five years."),
        ],
    },
    "QA35": {
        "claim": "英國審計署 2019 年報告：約五分之三買家沒有 Help to Buy 也買得起房子，但不一定是想要的那一間（調查期間 2015/6～2017/3）",
        "tokens": ["2019", "5", "3"],
        "sources": [
            s("英國審計署 NAO〈Help to Buy: Equity Loan scheme – progress review〉新聞稿（2019-06-13）", "https://www.nao.org.uk/press-releases/help-to-buy-equity-loan-scheme-progress-review/", "around three-fifths of buyers could have bought a property without the support of Help to Buy, but not necessarily a property they wanted", True),
            s("Public Finance〈NAO: Help to Buy of little benefit to many homebuyers〉（2019-06）", "https://www.publicfinance.co.uk/news/2019/06/nao-help-buy-little-benefit-homebuyers", "63% of buyers could have bought a property – though not necessarily a property they wanted – without the scheme"),
        ],
    },
    "QA36": {
        "claim": "英國上議院建成環境委員會（2022）：Help to Buy 在最需要的地區推高房價的幅度超過補助價值；審計署（2019）：計畫有助於五大建商年度利潤增加；LSE 研究：在供給受限的大倫敦顯著推高房價、改善參與建商財務表現",
        "tokens": ["2022", "2019"],
        "sources": [
            s("House of Lords Built Environment Committee《Meeting housing demand》（2022-01-10）", "https://publications.parliament.uk/pa/ld5802/ldselect/ldbuiltenv/132/13203.htm", "the Government’s Help to Buy scheme…inflates prices by more than its subsidy value in areas where it is needed the most", True),
            s("英國審計署 NAO 新聞稿（2019-06-13）", "https://www.nao.org.uk/press-releases/help-to-buy-equity-loan-scheme-progress-review/", "thereby contributing to increases in their annual profits", True),
            s("LSE Centre for Economic Performance 研究摘要", "https://cep.lse.ac.uk/_NEW/PUBLICATIONS/abstract.asp?index=10612", "HtB significantly increased house prices…in severely supply constrained and unaffordable Greater London…it boosted the financial performance of developers participating in the scheme."),
        ],
    },
    "QA37": {
        "claim": "美國首購稅額抵減：首購族最高 8,000 美元，須在 2010 年 4 月 30 日前簽訂具約束力的契約",
        "tokens": ["2010", "4", "30", "8,000", "8000"],
        "sources": [
            s("美國國稅局 IR-2009-108〈First-Time Homebuyer Credit Extended to April 30, 2010〉（2009-11-24）", "https://www.irs.gov/pub/irs-news/ir-09-108.pdf", "The maximum credit amount remains at $8,000 for a first-time homebuyer", True),
            s("Washington Examiner〈Is another federal homebuyer tax credit coming?〉（2010-09-19）", "https://www.washingtonexaminer.com/news/business/1905993/is-another-federal-homebuyer-tax-credit-coming/", "To get the credit — $8,000 for first-time buyers…a contract had to be signed by April 30."),
        ],
    },
    "QA38": {
        "claim": "2010 年 7 月美國成屋銷售季調年率 383 萬戶，比 6 月下滑 27.2%（全美不動產經紀人協會數據）",
        "tokens": ["2010", "7", "6", "27.2", "383", "3.83"],
        "sources": [
            s("美國國會聯合經濟委員會〈Weekly Economic Update: August 23-27〉（2010）", "https://www.jec.senate.gov/posts_rep/weekly-economic-update-august-23-27-da0ece55/", "Existing home sales unexpectedly plunged 27.2% to an annual pace of 3.83 million units in July.", True),
            s("Los Angeles Times〈Existing-home sales plunge 27.2% in July〉（2010-08-24）", "https://www.latimes.com/archives/la-xpm-2010-aug-24-la-fiw-home-sales-20100824-story.html", "plunged 27.2% nationally in July -- fallout from the expiration of a popular federal tax credit"),
        ],
        "exception": "跌幅與抵減到期的關聯只陳述時序，旁白不寫成單一原因",
    },
    "QA39": {
        "claim": "南韓新生兒特例購屋貸款 2024-01-29 施行：每戶最高 5 億韓元，特例利率 1.6%～3.3%、適用 5 年（一名子女）",
        "tokens": ["2024", "5", "1.6", "3.3"],
        "sources": [
            s("韓國中央育兒支援中心收錄之政府制度說明（신생아 특례 디딤돌 구입대출）", "https://central.childcare.go.kr/ccef/community/common/DownloadBoardFile.jsp?ATCHMNFLSEQ=1&BBSGB=49&BID=95365", "(대출한도) 최대 5억원…특례금리는소득ㆍ만기에 따라 1.6~3.3%*, 5년간 지원(1자녀기준)", True),
            s("韓聯社〈2024 예산안〉（2023-08-29）", "https://www.yna.co.kr/view/AKR20230828134551003", "연 1.6∼3.3%에 최대 5억원 신생아 특례대출"),
        ],
    },
    "QA40": {
        "claim": "韓國銀行《2024 年度報告》：2024 年家庭貸款因住宅交易增加、政策貸款持續供應等，銀行房貸大增，增幅較上年擴大",
        "tokens": ["2024"],
        "sources": [
            s("韓國銀行《2024 연차보고서》", "https://www.bok.or.kr/portal/bbs/P0000596/view.do?depth=200071&menuNo=200071&nttId=10090587&oldMenuNo=201150&programType=newsData&relate=Y", "2024년 중 가계대출은 주택거래 증가, 정책 대출 공급 지속 등으로 은행 주택담보대출이 크게 증가하면서 지난해에 비해 증가폭이 확대되었다.", True),
            s("韓聯社〈7월 은행 가계대출〉（2024-08-12）", "https://www.yna.co.kr/view/AKR20240812059900002", "주택 거래가 늘어나는 가운데 대출금리가 낮아지고 정책자금 대출도 증가하면서 은행권 가계대출이 넉 달 연속 불었다."),
        ],
    },
    "QA41": {
        "claim": "南韓壓力 DSR：2024-02-26 起對銀行業房貸實施（把未來利率變動風險納入 DSR 計算），2024-09-01 起第二階段",
        "tokens": ["2024"],
        "sources": [
            s("韓國金融委員會〈2.26일(월)부터 은행권 주택담보대출을 대상으로 스트레스 DSR이 시행됩니다〉（2024-02-25）", "https://www.fsc.go.kr/po010106/81777", "미래 금리변동 위험을 DSR에 정교히 반영한 ‘스트레스 DSR’이 ’24.2.26일(월)부터 전 은행권 주택담보대출을 대상으로 시행된다.", True),
            s("KB국민은행〈스트레스 DSR〉說明", "https://kbthink.com/loan-guide/stressdsr.html", "1단계(2024년 2월 26일~2024년 8월 31일)…2단계(2024년 9월 1일~2025년 6월 30일)"),
        ],
    },
    "QA42": {
        "claim": "澳洲審慎監理局 APRA 2017 年 3 月將只繳息貸款占新增住宅房貸的上限訂為 30%，2019-01-01 起對符合條件者解除",
        "tokens": ["2017", "3", "30", "2019"],
        "sources": [
            s("APRA〈APRA to remove interest-only benchmark for residential mortgage lending〉（2018-12-19）", "https://www.apra.gov.au/news-and-publications/apra-remove-interest-only-benchmark-residential-mortgage-lending", "now significantly below the 30 per cent threshold…no longer be subject to the benchmark on interest-only lending from 1 January 2019", True),
            s("澳洲央行講稿（2019-06-18）", "https://www.rba.gov.au/speeches/2019/pdf/sp-so-2019-06-18.pdf", "In 2017, APRA imposed a 30 per cent benchmark for the maximum share of lenders' new loans that could be interest only.", True),
            s("realestate.com.au〈APRA to end cap on interest-only mortgages〉（2018-12-19）", "https://www.realestate.com.au/news/apra-to-end-cap-on-interestonly-mortgages/", "it would remove the cap on January 1…significantly below the 30 per cent threshold"),
        ],
    },
    "QA43": {
        "claim": "澳洲央行（2018-04-24）：代表性借款人 40 萬澳元、30 年、前 5 年只繳息，只繳息期滿後應繳金額約增加 30%～40%，每年約多 7,000 澳元",
        "tokens": ["2018", "3", "4", "30", "40", "5", "7,000"],
        "sources": [
            s("澳洲央行 Christopher Kent〈The Limits of Interest-only Lending〉（2018-04-24）", "https://www.rba.gov.au/speeches/2018/sp-ag-2018-04-24.html", "At the expiry of the interest-only period, required payments will increase by around 30–40 per cent", True),
            s("ABC News〈Mortgage prisoners〉（2018-07-25）", "https://www.abc.net.au/news/2018-07-25/mortgage-prisoners-new-class-of-borrowers-and-credit-tightens/10029594", "increase payments by about 30 to 40 per cent"),
        ],
    },
    "QA44": {
        "claim": "澳洲央行（2018-11-15）：部分借款人轉本息攤還後還款有困難，但許多人一年內已調整；尚未看到對逾期率的重大影響。標普（2019-03）：未觀察到轉換造成逾期明顯增加",
        "tokens": ["2018"],
        "sources": [
            s("澳洲央行 Guy Debelle〈Assessing the Effects of Housing Lending Policy Measures〉（2018-11-15）", "https://www.rba.gov.au/speeches/2018/sp-dg-2018-11-15.html", "some borrowers have encountered repayment difficulties after switching to P&I repayments…many have subsequently been able to adjust to higher payments within a year…we have yet to see it have a material effect on arrears rates.", True),
            s("S&P Global Ratings〈Softening Macroeconomic Conditions Will Test Australian RMBS〉（2019-03-04）", "https://www.macrobusiness.com.au/wp-content/uploads/2019/03/RatingsDirect_SofteningMacroeconomicConditionsWillTestAustralianRMBS_40974156_Mar-04-2019.pdf", "We have not observed a material increase in arrears as a result of this transition."),
        ],
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
