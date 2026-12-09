"""把 ms-11（英格蘭 15 所高教機構有退出風險，學校停辦了學貸還要還嗎？）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-10。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

NAO = "英國審計署 NAO 報告 HC 773〈Planning for provider failure in the higher education market〉（2026-12-09，2026-12-10 查）"
NAO_U = "https://www.nao.org.uk/reports/planning-for-provider-failure-in-the-higher-education-market/"
NAOP = "英國審計署 NAO 新聞稿〈Department for Education must plan for possible closures, as number of higher education providers at risk more than doubles〉（2026-12-09，2026-12-10 查）"
NAOP_U = "https://www.nao.org.uk/press-releases/department-for-education-must-plan-for-possible-closures-as-number-of-higher-education-providers-at-risk-more-than-doubles/"
OFS = "英國學生事務辦公室 OfS〈Financial pressures and financial sustainability〉（2026-12-10 查）"
OFS_U = "https://www.officeforstudents.org.uk/for-providers/finance-and-funding/financial-pressures-and-financial-sustainability/"
OFSS = "英國學生事務辦公室 OfS〈Understanding university and college finances〉（2026-12-10 查）"
OFSS_U = "https://www.officeforstudents.org.uk/for-students/student-rights-and-welfare/financial-sustainability-of-universities-and-colleges/"
OIA = "英格蘭與威爾斯高等教育獨立申訴辦公室 OIA〈Course, campus or provider closure - FAQ's for students〉（2026-12-10 查）"
OIA_U = "https://www.oiahe.org.uk/resources-and-publications/learning-from-our-casework/closure-of-course-campus-or-provider/course-campus-or-provider-closure-faqs-for-students"
GOV = "GOV.UK〈Repaying your student loan: When you start repaying〉（2026-12-10 查）"
GOV_U = "https://www.gov.uk/repaying-your-student-loan/when-you-start-repaying"
YL = "Yorkshire Live〈15 universities in England at risk of closing within next 12 months〉（2026-12-09）"
YL_U = "https://www.examinerlive.co.uk/news/uk-world-news/15-universities-england-risk-closing-35029593"
UH = "University Herald〈University Financial Crisis: 44,000 Students Could Be Affected by Potential Closures〉（2026-12-09）"
UH_U = "https://www.universityherald.com/articles/80770/20261209/university-financial-crisis-44000-students-could-affected-potential-closures.htm"


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "HE01": {
        "claim": "截至 2026 年 11 月，英格蘭高教監管機構 OfS 評估 15 所高等教育機構若財務狀況未改善，12 個月內有退出市場風險；這 15 所在籍學生換算全時當量（FTE）約 4.4 萬人（NAO 2026-12-09 報告）",
        "tokens": ["2026", "11", "12", "15", "44000", "44,000", "4.4", "4"],
        "sources": [
            s(
                NAO,
                NAO_U,
                "Of the 73 providers identified, OfS assessed 15 providers to be at risk of market exit within 12 months. These providers had a total of around 44,000 students enrolled (full-time equivalent).",
                True,
            ),
            s(
                NAOP,
                NAOP_U,
                "Around 44,000 students in England are studying at 15 higher education providers that are at risk of market exit within 12 months unless their financial situation improves",
                True,
            ),
            s(
                YL,
                YL_U,
                "Around 44,000 students are enrolled at 15 higher education institutions in England which are at risk of market exit within 12 months unless their situation improves, the National Audit Office (NAO) has said.",
            ),
        ],
    },
    "HE02": {
        "claim": "OfS 評估短中期有退出市場風險的機構：2024 年 11 月 30 所（11%），2026 年 11 月 73 所（26%），兩年增加一倍以上，涵蓋約 39.4 萬名學生（19%，FTE）",
        "tokens": [
            "2024",
            "2026",
            "11",
            "30",
            "73",
            "26",
            "19",
            "394000",
            "394,000",
            "39.4",
            "2",
        ],
        "sources": [
            s(
                NAO,
                NAO_U,
                "As at November 2026, OfS had identified 73 (26%) providers, with 394,000 (19%) students, as having financial concerns that put them at risk of market exit in the short to medium term unless their situation improves. This compares with 30 (11%) providers in November 2024.",
                True,
            ),
            s(
                YL,
                YL_U,
                "has more than doubled in the last two years – from 30 (11%) in November 2024 to 73 (26%) in November 2026, the NAO said. ... nearly a fifth (19%) of students – around 394,000",
            ),
        ],
    },
    "HE03": {
        "claim": "英格蘭的學生即使因課程或學校停辦而無法完成學業，學費貸款與生活費貸款仍依貸款條款全額負擔，不會因停辦自動免除；學校進入破產程序時，學生沒有退費或賠償的保證（NAO）；OIA：停辦前已上的課通常不退學費",
        "tokens": [],
        "sources": [
            s(
                NAO,
                NAO_U,
                "Where a provider enters insolvency proceedings, students are not guaranteed a refund or compensation. Students remain liable for their tuition fee and maintenance loans in full, even if they cannot complete their studies due to course or provider closure, in accordance with the loan's terms and conditions.",
                True,
            ),
            s(
                OIA,
                OIA_U,
                "Students will not usually receive a refund of tuition fees for teaching that was delivered before a course, campus or provider closed.",
                True,
            ),
            s(
                YL,
                YL_U,
                "Students remain liable for their tuition fees and maintenance loans in full even if they cannot complete their studies in the event of a closure.",
            ),
        ],
    },
    "HE04": {
        "claim": "學校停辦後，英格蘭教育部 DfE 不保證學生能到別校繼續念，學籍移轉沒有標準流程；DfE 保留個案介入的權利。學生可向 OIA 申訴，但能否獲得補償取決於學校是否仍存在、有沒有足夠資金",
        "tokens": [],
        "sources": [
            s(
                NAO,
                NAO_U,
                "DfE does not guarantee students the right to continue their studies elsewhere. ... There is no standard process for transferring student records ... DfE reserves the right to intervene on a case-by-case basis ... Redress may be available to students through a complaint to the Office of the Independent Adjudicator for Higher Education. However, redress depends on the provider existing and having sufficient funds to pay compensation. ... (4.21) successful redress requires the provider to be a member of the scheme, still exist, and have sufficient funds available to pay the compensation.",
                True,
            ),
            s(
                YL,
                YL_U,
                "There is also currently no standard process to facilitate the transfer of student records following closure, and the DfE does not guarantee students a place to continue studying elsewhere.",
            ),
            s(
                OIA,
                OIA_U,
                "If your provider has closed completely this may limit what we can do to resolve complaints.",
                True,
            ),
        ],
    },
    "HE05": {
        "claim": "OfS：與 2025 年相比，國際學生招生約少 15.3%（業界原本預測成長 3.5%）；在整體層面，國際學生招生減少造成 2026-27 學年收入損失 14 億英鎊（£1.4 billion）",
        "tokens": ["2025", "2026", "27", "15.3", "3.5", "1.4", "14"],
        "sources": [
            s(
                OFS,
                OFS_U,
                "Compared with 2025 levels, overall international recruitment appears to be down by 15.3 per cent ... At a sector level, the reduction in international student recruitment has caused an income loss of £1.4 billion for 2026-27.",
                True,
            ),
            s(
                YL,
                YL_U,
                "England's higher education watchdog last week warned that higher education providers are facing a £1.4 billion shortfall in income as international student recruitment has fallen below expectations.",
            ),
            s(
                UH,
                UH_U,
                "Last week, the Office for Students warned that universities in England were facing a combined budget deficit of £1.4 billion this year. One of the main reasons is a sharp decline in income from international students.",
            ),
        ],
    },
    "HE06": {
        "claim": "OfS 通常不公布個別機構的風險評估（NAO：OfS 認為點名可能增加倒閉風險）；被列入高風險類別不代表一定會破產或停辦",
        "tokens": [],
        "sources": [
            s(
                OFS,
                OFS_U,
                "We do not usually publish our risk assessment for individual providers ... Being in a higher risk category does not mean that a provider will become insolvent or close.",
                True,
            ),
            s(
                NAO,
                NAO_U,
                "OfS considers naming providers it assesses as having financial concerns could increase the risk of failure ... OfS does not expect all providers with financial concerns to fail",
                True,
            ),
            s(
                OFSS,
                OFSS_U,
                "We don't publish information about an individual university or college's finances.",
                True,
            ),
        ],
    },
    "HE07": {
        "claim": "英國政府學貸不是立刻扣款：收入超過所屬還款方案的門檻才還，最早從離開課程後的 4 月開始；超領的學貸要另外歸還（GOV.UK）；NAO：學貸條款訂有開始還款的收入門檻與還款年限",
        "tokens": ["4"],
        "sources": [
            s(
                GOV,
                GOV_U,
                "You'll only repay your student loan when your income is over the threshold amount for your repayment plan. ... The earliest you'll start repaying is the April after you leave your course. ... The Student Loans Company (SLC) will write to you if you're paid more student loan or grant than you're entitled to. You must repay this separately from the rest of your student loan.",
                True,
            ),
            s(
                NAO,
                NAO_U,
                "The terms and conditions of the loans set out that there is an income threshold above which repayments commence, and a time limit on repayments.",
                True,
            ),
        ],
    },
    "HE08": {
        "claim": "在 OfS 註冊的大學與學院必須公布學生保障計畫（student protection plan），說明停辦課程或校區時學生可預期的安排；NAO：OfS 自 2018 年要求，但計畫不保證好結果",
        "tokens": ["2018"],
        "sources": [
            s(
                OFSS,
                OFSS_U,
                "If they are registered with us, they must also publish a student protection plan – a document that sets out what you can expect to happen if they have to make changes to the services they provide – for example, closing a course or campus.",
                True,
            ),
            s(
                NAO,
                NAO_U,
                "Since 2018, OfS has required providers to put in place Student Protection Plans (SPPs) outlining protection arrangements for their students in the event they close. However, SPPs do not guarantee good outcomes for students.",
                True,
            ),
        ],
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
