"""把 ms-18（英格蘭房東寄信漲房租，房客申訴到裁判所，結果可能比原本還少？）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-25。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

TEN = "英國政府 GOV.UK〈Renters’ Rights Act overview for tenants〉（2026-05-01 更新，2026-12-25 查）"
TEN_U = "https://www.gov.uk/guidance/renters-rights-act-overview-for-tenants"
APT = "英國政府 GOV.UK〈Assured periodic tenancies: a guide for tenants〉（2026-04-07 更新，2026-12-25 查）"
APT_U = "https://www.gov.uk/assured-periodic-tenancies-tenants"
LL = "英國政府 GOV.UK〈Assured periodic tenancies: a guide for landlords〉租金調漲一節（2026-12-25 查）"
LL_U = (
    "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/rent-increases"
)
MR = "英國法院及裁判所服務署 HMCTS〈Apply for an open market rent determination〉（GOV.UK，2026-12-11 更新，2026-12-25 查）"
MR_U = "https://www.gov.uk/guidance/apply-for-an-open-market-rent-determination"
LAW = "英國《1988 年住房法》第 14ZB 條（由《2025 年租客權利法》第 7 條增訂，legislation.gov.uk 現行版，2026-12-25 查）"
LAW_U = "https://www.legislation.gov.uk/ukpga/2025/26/section/7"
GUIDE = "英國政府 GOV.UK〈Guide to the Renters’ Rights Act〉（2025-11-06 更新，2026-12-25 查）"
GUIDE_U = "https://www.gov.uk/government/publications/guide-to-the-renters-rights-act"
LZ = "LandlordZONE〈Tribunals cut 70% of landlords' proposed rent increases〉（2026-11-02，2026-12-25 查）"
LZ_U = "https://www.landlordzone.co.uk/news/tribunals-cut-70-of-landlords-proposed-rent-increases"
LLCR = "LLCR〈First Tribunal Rent Decisions Under the Renters' Rights Act〉（2026-08，2026-12-25 查）"
LLCR_U = (
    "https://www.llcr.uk/articles/first-tribunal-rent-decisions-renters-rights-act.html"
)


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "RH01": {
        "claim": "《租客權利法》2026 年 5 月 1 日起改變英格蘭私人租屋的規則（約 1,100 萬私人租屋族；多數既有租約當天自動轉為定期滾動租約 assured periodic tenancy）：房東一年只能漲一次房租、新租約第一年不能漲，要用政府表格 Form 4A（第 13 條程序）、至少提前 2 個月通知；即使雙方已談好漲價，也要走這個程序。向住宅協會或地方政府租屋、學生宿舍、分租房客（lodger）另有規則",
        "tokens": ["2026", "5", "1", "1100", "11", "4A", "13", "2", "12", "一", "兩"],
        "sources": [
            s(
                TEN,
                TEN_U,
                "The Renters’ Rights Act changes how landlords let out private properties on or from 1 May 2026. … Different rules apply if you: rent from a housing association or local council; live in student halls of residence; are a lodger … Most existing assured shorthold tenancies automatically became assured periodic tenancies on 1 May 2026. … Your landlord can only increase the rent once a year and not in the first 12 months of a new tenancy. They must use Form 4A and give you at least 2 months’ notice. You can challenge a proposed rent increase that is above the market rent.",
                True,
            ),
            s(
                LL,
                LL_U,
                "You can only increase the rent once a year. You will not be able to increase the rent in the first year of the tenancy. … You must give notice to your tenant by giving them the completed form at least 2 months before you want the rent increase to start. This is known as the ‘section 13 process’. You need to follow the section 13 process every time you increase the rent, even if you have already agreed the increase with your tenants.",
                True,
            ),
            s(
                GUIDE,
                GUIDE_U,
                "The Act will improve the current system for both the 11 million private renters and 2.3 million landlords in England.",
                True,
            ),
            s(
                LZ,
                LZ_U,
                "Since the Renters’ Rights Act made Form 4A under Section 13 the only way to raise the rent, that has jumped to between 116 and 195 a month.",
            ),
        ],
    },
    "RH02": {
        "claim": "房客覺得漲太多，可以向英格蘭第一級裁判所（房產庭，First-tier Tribunal (Property Chamber)）申請裁定這間房子的「市場租金」；一定要在通知寫的新租金生效日之前申請；規費 47 英鎊（2026 年 5 月 1 日前的通知、社會住宅免費；存款極少或沒有，且領特定津貼或低收入者可申請減免）。多半只看書面資料決定",
        "tokens": ["47", "2026", "5", "1", "一"],
        "sources": [
            s(
                MR,
                MR_U,
                "If you think they are increasing it by too much … you can apply to the First-tier Tribunal (Property Chamber) to decide the open market value rent of the property. … You must apply before the start date of the new rent given in the notice, even if you’re still collecting your supporting evidence. … This application costs £47. You do not have to pay the fee if: you apply after receiving a notice proposing a new rent and the notice is dated before 1 May 2026; you live in a social rented property … You may be able to get help with paying some or all of the fee if you have little or no savings, and either: get certain benefits; are on a low income … The decision is often made just on the documents submitted.",
                True,
            ),
            s(
                LLCR,
                LLCR_U,
                "Both were referrals of a Section 13 rent increase notice to the First-tier Tribunal (Property Chamber) for determination of a market rent … Both were decided on the papers, without an oral hearing and without an inspection … A £47 application produced a £125 per month reduction.",
            ),
        ],
    },
    "RH03": {
        "claim": "裁判所評估市場租金（房東重新出租預期收到的租金）。法條規定：市場租金比房東提議的低，就用市場租金；否則用房東提議的金額——所以結果不會比房東提的高，可能一樣、可能更低；法條沒有用原本的租金當下限（媒體分析判決，確有定得比原租金還低的案例）。申訴不保證不漲",
        "tokens": ["14ZB", "5", "1988", "2025", "7", "2", "兩"],
        "sources": [
            s(
                LAW,
                LAW_U,
                "14ZB Effect of determination: proposed new rent … (5) The new rent amount is— (a) the open-market rent, if lower than the proposed rent, and (b) otherwise, the proposed rent.",
                True,
            ),
            s(
                MR,
                MR_U,
                "The tribunal’s role under the Housing Act 1988 is to decide what the open market rent should be. This market rent might end up being lower or the same as the rent mentioned in the landlord’s notice of increase.",
                True,
            ),
            s(
                APT,
                APT_U,
                "The open market rent is the rent that your landlord would expect to receive if they were to relet the property on the open market.",
                True,
            ),
            s(
                LZ,
                LZ_U,
                "In 28 decisions since 1 May (4%), the tribunal set the rent below the current rent, typically because similar homes nearby let for less, or the property needed repairs. … Since May, tenants who challenged still paid more in 85% of cases.",
            ),
            s(
                LLCR,
                LLCR_U,
                "Under section 14ZB(5) the rent is the open market rent if that is lower than the rent you proposed, and otherwise the proposed rent. Your notice figure operates as a ceiling.",
            ),
        ],
    },
    "RH04": {
        "claim": "新租金何時起算：裁定若在通知寫的生效日當天或之前做出，就照通知的日子；若通知的日子已經過了才裁定，從裁定當天或之後開始的第一個租期起算，不往前補收（也不會早於通知寫的日子）；照付會造成過度困難（undue hardship）、經裁判所認定的，可另定日期，但要在裁定日起 2 個月內",
        "tokens": ["14ZB", "3", "4", "7", "2", "一"],
        "sources": [
            s(
                LAW,
                LAW_U,
                "(3) The rent payable under the tenancy following the determination takes effect from— (a) the beginning of the new period specified in the notice under section 13(2) or 13A(2), if that date is on or after the date of the determination, (b) the beginning of the first new period of the tenancy which begins on or after the date of the determination, if the beginning of the new period specified in the notice … is before the date of the determination, or (c) if it appears to the tribunal that applying paragraph (a) or (b) would cause undue hardship to the tenant, a date that the appropriate tribunal directs. (4) A date specified under subsection (3)(c) must fall before the end of the period of two months beginning with the date of the determination.",
                True,
            ),
            s(
                MR,
                MR_U,
                "The tribunal usually decides that the new rent is payable from the proposed new rent start date in the landlord’s notice if this is after the date of the tribunal’s decision. If the tribunal’s decision is after the new proposed new rent date has started, any new rent will usually start from the next payment date after the tribunal’s decision. … If you want to postpone the payment date, you must provide full details of your financial circumstances in the application.",
                True,
            ),
            s(
                LLCR,
                LLCR_U,
                "The date in the notice has already passed when the determination is made: The first new rent period beginning on or after the determination date … Applying either of the above would cause undue hardship: A date directed by the tribunal, which must fall within two months of the determination",
            ),
        ],
    },
    "RH05": {
        "claim": "有效的第 13 條通知要符合：通知期至少 2 個月、距上次調漲未滿 52 週不得再漲（指兩次調漲生效日的間隔，法條另有例外）、起算日正確、資料正確、用對表格並由房東簽名；房客可一併質疑通知的效力，裁判所若認定通知無效，就不裁定租金，房客不必付這次提議的新租金",
        "tokens": ["2", "52", "13"],
        "sources": [
            s(
                MR,
                MR_U,
                "You can use this form to challenge the legal validity of the landlord’s notice as part of your open market rent application. A valid section 13 notice must: give the correct notice period of at least 2 months … not increase the rent within 52 weeks of the last increase, or during a fixed-term tenancy; start the increase on the correct date … be on the correct form and signed by the landlord … If it decides the notice is invalid it will not determine the rent and you do not need to pay the new proposed rent.",
                True,
            ),
            s(
                LZ,
                LZ_U,
                "It suggests landlords should make sure they get the notice right as 63 notices since May were found invalid, usually because of the start date.",
            ),
        ],
    },
    "RHFX": {
        "claim": "本頻道假設試算（非真實案例）：原本月租 1,000 英鎊，房東通知要漲到 1,150 英鎊（多 150、漲 15%）。①裁判所認定市場租金 950 → 新租金 950（取較低者），比原本每月少 50、一年少 600；②認定 1,080 → 付 1,080，比房東要的每月少 70；③認定 1,200 → 仍只付 1,150，不會更高",
        "tokens": [
            "1000",
            "1150",
            "150",
            "15",
            "950",
            "50",
            "600",
            "1080",
            "70",
            "1200",
            "12",
            "一",
            "兩",
        ],
        "sources": [
            s(
                LAW,
                LAW_U,
                "(5) The new rent amount is— (a) the open-market rent, if lower than the proposed rent, and (b) otherwise, the proposed rent.",
                True,
            ),
            s(
                MR,
                MR_U,
                "This market rent might end up being lower or the same as the rent mentioned in the landlord’s notice of increase.",
                True,
            ),
        ],
        "exception": "本頻道試算：金額為假設；實際租金由裁判所依市場行情與雙方證據決定",
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
