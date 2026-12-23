"""把 ms-17（美國可退還抵稅額新規則：在美國工作繳稅、孩子是美國人，抵稅額退回來的錢卻可能領不到？）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-24。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

FR = "美國聯邦公報 Federal Register Vol. 91, No. 245（2026-12-23）〈Application of PRWORA to the Refunded Portion of Certain Federal Refundable Tax Credits〉TD 10064 終局規則，FR Doc. 2026-26208（2026-12-24 查）"
FR_U = "https://www.govinfo.gov/content/pkg/FR-2026-12-23/pdf/2026-26208.pdf"
TR = "美國財政部新聞稿 sb0720〈Treasury, IRS Issue Final Rules … Refundable Tax Credits〉（2026-12-21，2026-12-24 查）"
TR_U = "https://home.treasury.gov/news/press-releases/sb0720"
IRS = "美國國稅局 IRS 新聞稿 IR-2026-153（2026-12-21，2026-12-24 查）"
IRS_U = "https://content.govdelivery.com/accounts/USIRS/bulletins/43740d9"
CNBC = "CNBC〈IRS, Treasury limit tax credit refunds for some immigrants. Up to 700,000 filers could be affected〉（2026-12-22，2026-12-24 查）"
CNBC_U = "https://www.cnbc.com/2026/12/22/irs-treasury-cuts-tax-credits-immigrants.html"
KPMG = "KPMG TaxNewsFlash〈Final regulations: PRWORA restrictions applicable to refunded portions of certain refundable tax credits〉（2026-12-21，2026-12-24 查）"
KPMG_U = "https://kpmg.com/us/en/taxnewsflash/news/2026/12/final-regulations-prwora-refundable-tax-credit-restrictions.html"


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "RC01": {
        "claim": "美國財政部與國稅局 2026 年 12 月 21 日發布終局規則（TD 10064），12 月 23 日刊登聯邦公報；規則 2027 年 2 月 22 日生效，各條適用於 2026 年 12 月 23 日以後結束的課稅年度，也就是從 2026 年度起適用（2027 年報稅時）",
        "tokens": ["2026", "12", "21", "23", "2027", "2", "22", "10064"],
        "sources": [
            s(
                FR,
                FR_U,
                "Federal Register / Vol. 91, No. 245 / Wednesday, December 23, 2026 / Rules and Regulations … [TD 10064] … ACTION: Final regulations. … Effective date: The final regulations are effective on February 22, 2027. … (g) Applicability date. This section applies to taxable years ending on or after December 23, 2026.",
                True,
            ),
            s(
                TR,
                TR_U,
                "December 21, 2026 WASHINGTON – The Department of the Treasury and the Internal Revenue Service issued final regulations … This applies starting in tax year 2026.",
                True,
            ),
            s(
                CNBC,
                CNBC_U,
                "The regulation applies to tax year 2026 — meaning affected households may see changes to their refunds when they file their tax returns in 2027.",
            ),
        ],
    },
    "RC02": {
        "claim": "規則涵蓋四種可退還抵稅額：收養抵稅、兒童抵稅、美國機會教育抵稅、勞動所得抵稅。抵稅額先抵當年所得稅，超過所得稅的可退還部分（refunded portion，可退成現金或沖抵欠款）才被定為聯邦公共福利；不符資格的人仍可用抵稅額抵掉自己的所得稅",
        "tokens": ["4", "四"],
        "sources": [
            s(
                TR,
                TR_U,
                "The final regulations apply PRWORA to four individual income tax credits: the adoption tax credit, the child tax credit, the American opportunity tax credit, and the earned income tax credit. … Only the refunded portion of the affected credits is treated as a federal public benefit. The refunded portion is the aggregate amount of the affected refundable credits that exceeds the income tax liability imposed for the tax year. A taxpayer who is not qualified to receive the refunded portion may still claim any portion of an affected credit for which the taxpayer otherwise qualifies that generally offsets income tax liability.",
                True,
            ),
            s(
                FR,
                FR_U,
                "final regulations providing that the refunded portion of certain refundable Federal income tax credits available to individuals is a ‘‘Federal public benefit’’ under the Personal Responsibility and Work Opportunity Reconciliation Act of 1996 (PRWORA). As a result, aliens who are not ‘‘qualified aliens’’ under PRWORA are ineligible to receive the refunded portion of these refundable credits.",
                True,
            ),
            s(
                CNBC,
                CNBC_U,
                "With refundable credits, households first use the credit's amount to offset any federal income taxes they owe, which can reduce their tax bill to zero. Any remainder is paid out as a tax refund. The Trump administration's new rule would prohibit certain immigrants from receiving the refundable portion of these tax credits.",
            ),
        ],
    },
    "RC03": {
        "claim": "能領退還部分的只有美國公民、美國國民、合格外國人（qualified alien：綠卡永久居民、獲得庇護者、難民及 PRWORA 列出的其他類別）。規則原文舉例：只持 H-1B 身分的人不是合格外國人，但待滿天數後在稅法上可能算居民",
        "tokens": ["1", "3", "三"],
        "sources": [
            s(
                FR,
                FR_U,
                "Conversely, an individual solely in H– 1B status, who is not a qualified alien under PRWORA, may satisfy the substantial presence test after spending sufficient time in the United States and be treated as a resident alien for tax purposes.",
                True,
            ),
            s(
                IRS,
                IRS_U,
                "Under PRWORA, only U.S. citizens, U.S. nationals, and qualified aliens are eligible to receive federal public benefits. … Qualified aliens include lawful permanent residents, asylees, refugees, and certain other groups defined or specified under PRWORA.",
                True,
            ),
            s(
                CNBC,
                CNBC_U,
                "The rule change would primarily affect lawfully present immigrants authorized to work in the U.S. and their families, according to the Institute on Taxation and Economic Policy … that group includes … some temporary visa holders",
            ),
        ],
    },
    "RC04": {
        "claim": "資格看報稅的納稅人，不看孩子的國籍（評論者指出公民孩子會因父母身分被差別對待，財政部回應這是國會立法的政策選擇）；夫妻合併申報只要一方是公民、國民或合格外國人。身分以該課稅年度第一次申報這項抵稅額那天為準，要在報稅表（新表 Schedule 3-A 或國稅局指定表格）以偽證罰則聲明符合資格",
        "tokens": ["3"],
        "sources": [
            s(
                FR,
                FR_U,
                "Other commenters were concerned that the regulations treat similarly situated U.S. citizen children differently based on their parents’ immigration status. … The Treasury Department and the IRS acknowledge these commenters’ concerns but view them as implicating policy choices made by Congress in enacting PRWORA … a taxpayer’s status as a U.S. citizen, U.S. national, or qualified alien is determined on the date the taxpayer files the taxpayer’s return for the taxable year that first claims the section 24 credit … Taxpayers will be able to provide this declaration by completing the new Schedule 3–A, or other form as determined by the Secretary",
                True,
            ),
            s(
                IRS,
                IRS_U,
                "The taxpayer must be a U.S. citizen, U.S. national, or qualified alien on the date the taxpayer files the federal income tax return first claiming the affected credit. … The taxpayer must declare on the tax return, under penalty of perjury, that the taxpayer is eligible to receive the refunded portion of the credit. For a joint return, only one spouse must be a U.S. citizen, U.S. national, or qualified alien.",
                True,
            ),
            s(
                KPMG,
                KPMG_U,
                "The final regulations generally determine eligibility based on the taxpayer’s status when the credit is first claimed on a return for the tax year. For joint returns, only one spouse would need to satisfy the status requirement.",
            ),
        ],
    },
    "RC05": {
        "claim": "政府在規則經濟分析估計：2026 年度申報至少一項受影響福利的約 2,400 萬申報戶中，約 20 萬到 70 萬戶（0.8%～2.8%）不符資格；每年不予退還的抵稅額約 7 億到 26 億美元（以平均每戶 3,656 美元推估，屬靜態估算）",
        "tokens": ["2400", "20", "70", "7", "26", "0.8", "2.8", "3656"],
        "sources": [
            s(
                FR,
                FR_U,
                "of the 24 million taxpayers claiming at least one Federal public benefit, a range of 200,000 to 700,000 taxpayers (0.8 to 2.8 percent) would likely be ineligible to receive it for tax year 2026 … The estimated average amount of Federal public benefits for a taxpayer whose claim includes the refunded portion of at least one affected refundable tax credit is $3,656 in 2026. Applying this average … translates into an estimate of $0.7 billion to $2.6 billion of disallowed credits annually. … These estimated numbers of affected taxpayers assume static behavior",
                True,
            ),
            s(
                CNBC,
                CNBC_U,
                "The Trump administration estimates that the rule would disqualify 200,000 to 700,000 taxpayers from receiving the four tax credits as a refund for tax year 2026. … The final rule would therefore restrict immigrants from getting up to $2.6 billion of tax credits annually",
            ),
        ],
    },
    "RCFX": {
        "claim": "規則原文第 24 條例 8（官方試算，非真實家庭）：符合 2,200 美元兒童抵稅額，其中可退還金額 955 美元；計算退還部分時適用的所得稅額（已扣除其他指定抵稅額）706 美元；955－706＝249 美元是退還部分（聯邦公共福利），不合格外國人不能領。同一人薪水另被預扣 250 美元，這筆預扣稅不算福利，照樣可以退",
        "tokens": ["2200", "955", "706", "249", "250", "8"],
        "sources": [
            s(
                FR,
                FR_U,
                "(8) Example 8: … Taxpayer G meets the section 24 requirements for a $2,200 child tax credit. The refundable amount of this credit, determined under section 24(d), is $955. G also has $250 of tax withheld from wages during the taxable year … G’s subtitle A tax liability … is $706. Therefore, the refunded portion of the section 24 credit is $249. … The $250 withholding credit is not included in the calculation of a Federal public benefit and can be received as a refund … If G is an alien who is not a qualified alien, G is not eligible to receive the Federal public benefit of $249 as a refund",
                True,
            ),
            s(
                TR,
                TR_U,
                "The refunded portion is the aggregate amount of the affected refundable credits that exceeds the income tax liability imposed for the tax year.",
                True,
            ),
        ],
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
