"""把 ms-14（英國國稅局不用上法院，就能從你戶頭扣欠稅？）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-20。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

SCH8 = "英國 Finance (No. 2) Act 2015 Schedule 8〈Enforcement by deduction from accounts〉（legislation.gov.uk 現行版，2026-12-20 查）"
SCH8_U = "https://www.legislation.gov.uk/ukpga/2015/33/schedule/8"
BRF = "英國稅務海關總署 HMRC〈Issue Briefing: Direct Recovery of Debts〉（2026-06-11 更新，2026-12-20 查）"
BRF_U = "https://www.gov.uk/government/publications/issue-briefing-direct-recovery-of-debts--2/issue-briefing-direct-recovery-of-debts"
REV = "英國稅務海關總署 HMRC〈Review of the direct debt recovery intervention〉（2019-04-16，2026-12-20 查）"
REV_U = "https://www.gov.uk/government/publications/direct-recovery-of-debts-intervention-review/review-of-the-direct-debt-recovery-intervention"
EN = "英國 Finance (No. 2) Act 2015 Explanatory Notes（legislation.gov.uk，2026-12-20 查）"
EN_U = "https://www.legislation.gov.uk/ukpga/2015/33/notes/division/3/index.htm"
TEL = "The Telegraph〈HMRC takes £2m straight from taxpayers' bank accounts〉（Yahoo News 轉載，2026-12-19）"
TEL_U = "https://www.yahoo.com/news/politics/articles/hmrc-takes-2m-straight-taxpayers-070000031.html"
YF = "Yahoo Finance UK〈HMRC now has powers to raid your bank account. This is what you need to know〉（2026，2026-12-20 查）"
YF_U = "https://uk.finance.yahoo.com/news/hmrc-now-powers-raid-bank-110347567.html"
TRS = "Tax Rebate Services〈Can HMRC Take Money From Your Bank Account?〉（2026，2026-12-20 查）"
TRS_U = "https://www.taxrebateservices.co.uk/hmrc-take-money-bank-account-2026/"
DBT = (
    "Debitam〈Can HMRC Take Money From Your Bank Account? 2026 Guide〉（2026-12-20 查）"
)
DBT_U = "https://www.debitam.com/can-hmrc-take-money-from-bank-account/"


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "HM01": {
        "claim": "英國稅務海關總署（HMRC）的「直接追討欠稅」（Direct Recovery of Debts, DRD）依 2015 年財政法（Finance (No. 2) Act 2015）附表 8，2015 年 11 月 18 日生效：屬行政權力，不必先取得法院命令，就能要求銀行與建築協會從欠稅人的活存、儲蓄帳戶（含現金 ISA）把錢付給 HMRC",
        "tokens": ["2015", "8", "11", "18"],
        "sources": [
            s(
                REV,
                REV_U,
                "The Direct Recovery of Debts ( DRD ) measure came into effect on 18 November 2015 under Schedule 8 of the Finance (No.2) Act 2015. This new legislation gave HMRC the administrative power to secure payment of tax debt directly from the debtor's bank and building society accounts under certain conditions.",
                True,
            ),
            s(
                BRF,
                BRF_U,
                "This policy allows HMRC to recover money owed by requiring banks and building societies to pay HMRC directly from a current or saving (including Cash Individual Saving Accounts) account held by a customer in debt to HMRC.",
                True,
            ),
            s(
                DBT,
                DBT_U,
                "DRD allows HMRC to recover unpaid tax directly from your bank or building society account, including cash ISAs. No court order required. But the conditions are strict",
            ),
        ],
    },
    "HM02": {
        "claim": "適用條件：欠稅（含稅務抵免溢領）達 1,000 英鎊以上（法條為至少 £1,000，HMRC 說明寫超過 £1,000）；必須是「已確定的欠稅」（不能再上訴：沒有上訴權、上訴期已過或上訴已終結）；HMRC 確認本人知道欠稅；HMRC 說明只用在有能力付卻選擇不付、多次不理會聯繫的人",
        "tokens": ["1,000", "1000"],
        "sources": [
            s(
                SCH8,
                SCH8_U,
                "Condition A is that the sum is at least £1,000. … A sum that is due and payable to the Commissioners is an “established debt” if there is no possibility that the sum, or any part of it, will cease to be due and payable to the Commissioners on appeal. … Condition C is that HMRC is satisfied that the person is aware that the sum is due and payable",
                True,
            ),
            s(
                BRF,
                BRF_U,
                "only taking action against those who have established debts, have passed the timetable for appeals, and have repeatedly ignored our attempts to make contact … only considering the use of DRD on those with tax and tax credits debts of more than £1,000 … It is used when an individual or business can afford to pay what they owe but are choosing not to.",
                True,
            ),
            s(
                TEL,
                TEL_U,
                'HMRC announced it would restart claiming money directly from the current and savings accounts of debtors who owe more than £1,000 under "direct recovery powers". … the timetable for appeals has passed.',
            ),
        ],
    },
    "HM03": {
        "claim": "HMRC 承諾：每一位個人欠稅人（公司與 LLP 通常不面訪）在被考慮動用 DRD 前，都會先有 HMRC 人員當面拜訪，確認身分與欠款、討論分期（Time to Pay）；被認定需要額外協助的人，DRD 會停止。面訪是 HMRC 的作業承諾，不是法條要件",
        "tokens": [],
        "sources": [
            s(
                BRF,
                BRF_U,
                "guaranteeing that every individual (not a company or limited liability partnership) in debt to HMRC will receive a face-to-face visit from HMRC agents before their debts are considered for recovery through DRD … discuss options to resolve the debt, including offering a Time to Pay payment plan … Where a customer is identified as needing extra support, DRD activity in progress will be stopped",
                True,
            ),
            s(
                REV,
                REV_U,
                "other non-legislative safeguards were introduced … ensuring that every debtor would receive a face-to-face visit from an HMRC agent before any DRD recovery action began",
                True,
            ),
            s(
                YF,
                YF_U,
                "Before HMRC can take any action it must have a face-to-face visit with the person in debt to confirm they are dealing with the right person. In this meeting they will also discuss other payment options and any vulnerabilities this person may have.",
            ),
        ],
    },
    "HM04": {
        "claim": "所有帳戶合計至少要留下 5,000 英鎊（法條的 safeguarded amount 至少 £5,000，但有外幣帳戶或 30 天內已有凍結時可較低）；例：存款 7,000 英鎊，最多能被拿走 2,000 英鎊",
        "tokens": ["5,000", "5000", "7,000", "7000", "2,000", "2000", "30"],
        "sources": [
            s(
                SCH8,
                SCH8_U,
                "The amount specified in the hold notice as the safeguarded amount must be at least £5,000; but this is qualified by sub-paragraphs (7) and (8).",
                True,
            ),
            s(
                BRF,
                BRF_U,
                "always leaving a minimum of £5,000 in the customer's accounts, so that we do not put a hold on money needed to pay wages, mortgages or essential business or household expenses",
                True,
            ),
            s(
                YF,
                YF_U,
                "at least £5,000 must be left untouched across all the debtor's accounts. That means if the person in debt has £7,000 in savings, the most that could be taken to repay the debt would be £2,000.",
            ),
        ],
    },
    "HM05": {
        "claim": "程序：HMRC 先通知銀行凍結（hold notice）相當於欠款的金額，錢仍留在銀行；本人自收到凍結通知起 30 天內可向 HMRC 提出異議（理由含造成特殊困難、第三人權益等）；HMRC 駁回後，30 天內可向郡法院（county court）上訴；異議期與上訴都走完，HMRC 才能發扣款通知（deduction notice）把錢轉走",
        "tokens": ["30"],
        "sources": [
            s(
                SCH8,
                SCH8_U,
                "Objections under this paragraph may only be made within the period of 30 days … An appeal under sub-paragraph (1) must be made— a in England and Wales, to the county court … An appeal under this paragraph may only be made within the period of 30 days … A deduction notice may not be given in respect of an account unless— a the period for making an objection under paragraph 10 has expired … b if objections were made and decided, the period for appealing under paragraph 12 has expired and any appeal or further appeal has been finally determined.",
                True,
            ),
            s(
                BRF,
                BRF_U,
                "providing a 30-day window for customers to send an objection to HMRC. … Money will still be held within the bank, and no funds will be transferred until this period has passed … If HMRC rejects an objection, customers can appeal against HMRC's decision to a county court on specified grounds, including hardship and third-party rights",
                True,
            ),
            s(
                EN,
                EN_U,
                "Debtors affected by this policy will have 30 days to object before any money is transferred to HMRC",
                True,
            ),
            s(
                TRS,
                TRS_U,
                "There's then a 30-day window to object once HMRC confirms it has frozen the money. Funds stay in the bank during that time and nothing moves until it ends. If HMRC turns the objection down, the person can take it to a county court, where hardship is one of the grounds allowed.",
            ),
        ],
    },
    "HM06": {
        "claim": "這套 DRD 規定（附表 8 第 1 部分）只適用英格蘭、威爾斯與北愛爾蘭；蘇格蘭不適用，HMRC 在蘇格蘭追欠稅走 summary warrant 程序",
        "tokens": ["8", "1"],
        "sources": [
            s(
                SCH8,
                SCH8_U,
                "Extent 24 This Part of this Schedule extends to England and Wales and Northern Ireland.",
                True,
            ),
            s(
                TRS,
                TRS_U,
                "Scotland is outside DRD and recovers tax debts through its own process, called a summary warrant, so the power applies only to the rest of the UK.",
            ),
        ],
    },
    "HM07": {
        "claim": "HMRC 2019 年檢討報告（2016 年 4 月～2018 年 12 月）：列入 DRD 考量的欠稅人 22,667 人；發出凍結通知 45 次、扣款通知 20 次，真正從帳戶扣款 19 次，金額 £361,678（約 36 萬英鎊）；同期合計收回約 1.78 億英鎊（£178 million），絕大部分是在面訪之前、經信件或電話催繳後付清",
        "tokens": [
            "2019",
            "2016",
            "4",
            "2018",
            "12",
            "22,667",
            "45",
            "20",
            "19",
            "361,678",
            "36",
            "178",
            "1.78",
        ],
        "sources": [
            s(
                REV,
                REV_U,
                "in total £178 million of outstanding tax debt has been successfully collected. The vast majority was collected before the face-to-face visit by the HMRC Agent, but after other attempts at recovery by HMRC. Such cases totalled 22,667 … Only a small proportion of debt, £361,678, needed recovery through direct DRD action … Total number of Hold notices issued: 45 Total number of deduction notices issued: 20 Total number of payments deducted: 19 (value of payments £361,678.00)",
                True,
            ),
            s(
                TEL,
                TEL_U,
                "HMRC previously had the power to claim tax from bank accounts between April 2016 and December 2018, during which time it was used just 19 times, raising only £361,678. But a 2019 report said the threat of having money removed from accounts had generated an additional £178m in tax revenue.",
            ),
        ],
    },
    "HM08": {
        "claim": "DRD 在新冠疫情期間暫停；英國政府 2025 年春季聲明宣布重啟，HMRC 2025 年 9 月以「試行」方式重新使用，2026 年 4 月起擴大到更多欠稅人",
        "tokens": ["2025", "9", "2026", "4"],
        "sources": [
            s(
                BRF,
                BRF_U,
                "HMRC paused the use of DRD during the COVID-19 pandemic and in September 2025 re-started its use in a controlled 'test and learn' phase, before rolling out DRD to more customers from April 2026 onwards.",
                True,
            ),
            s(
                TRS,
                TRS_U,
                "DRD took effect in 2015 and was paused during the pandemic. HMRC restarted it in a controlled trial in September 2025, then widened its use from April 2026.",
            ),
            s(
                TEL,
                TEL_U,
                "In September 2025, HMRC announced it would restart claiming money directly from the current and savings accounts of debtors who owe more than £1,000",
            ),
        ],
    },
    "HMFX": {
        "claim": "本頻道試算（依 HM07）：真正從帳戶扣走的 £361,678 ÷ 同期收回 £178 million ≈ 0.2%（0.203%）。扣款筆數與列入考量人數口徑不同，不相除",
        "tokens": ["361,678", "178", "0.2", "0.203"],
        "sources": [
            s(
                REV,
                REV_U,
                "in total £178 million of outstanding tax debt has been successfully collected … Such cases totalled 22,667 … Total number of payments deducted: 19 (value of payments £361,678.00)",
                True,
            ),
            s(
                TEL,
                TEL_U,
                "used just 19 times, raising only £361,678. But a 2019 report said the threat of having money removed from accounts had generated an additional £178m in tax revenue.",
            ),
        ],
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
