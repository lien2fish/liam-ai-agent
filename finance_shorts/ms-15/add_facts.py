"""把 ms-15（英國私人停車場新規範：看診超時被收 100 英鎊，可以整張取消？）的事實寫進 facts.json；重跑會覆蓋同 id。查詢日期 2026-12-21。"""

import json
import pathlib

P = pathlib.Path(__file__).resolve().parent.parent / "facts.json"

CODE = "英國住房、社區及地方政府部 MHCLG〈Private Parking Code of Practice〉全文（GOV.UK，2026-12-21 查）"
CODE_U = "https://www.gov.uk/government/publications/private-parking-code-of-practice/private-parking-code-of-practice"
PUB = "英國住房、社區及地方政府部 MHCLG〈Private Parking Code of Practice〉發布頁（2026-12-02 更新，2026-12-21 查）"
PUB_U = "https://www.gov.uk/government/publications/private-parking-code-of-practice"
RESP = "英國住房、社區及地方政府部 MHCLG〈Private Parking Code of Practice: government response〉（GOV.UK，2026-12-21 查）"
RESP_U = "https://www.gov.uk/government/consultations/private-parking-code-of-practice/outcome/private-parking-code-of-practice-government-response"
MSE = "MoneySavingExpert〈Government's new Private Parking Code of Practice finalised – all you need to know〉（2026-12-02，2026-12-21 查）"
MSE_U = (
    "https://www.moneysavingexpert.com/news/2026/12/private-parking-government-code/"
)


def s(name, url, quote, official=False):
    return {"name": name, "url": url, "official": official, "quote": quote}


F = {
    "PK01": {
        "claim": "英國政府的私人停車規範（Private Parking Code of Practice，依 2019 年停車規範法）2026 年 12 月 2 日發布，12 月 21 日起在英格蘭、蘇格蘭、威爾斯的適用私人土地生效，取代業界自律規範；部分新標準另有執行過渡期，細節於生效時在 GOV.UK 公布。不適用北愛爾蘭，也不適用公共道路路邊停車與地方政府停車場",
        "tokens": ["2026", "12", "2", "21", "2019"],
        "sources": [
            s(
                PUB,
                PUB_U,
                "The code will come into force on relevant land in England, Scotland and Wales on 21 December 2026. There will be an enforcement transition period for some new standards where that is deemed appropriate, and these details will be published on GOV.UK when the code comes into force. … 2 December 2026 Updated to reflect that the the code has been issued in accordance with the appropriate procedure prescribed in the Parking (Code of Practice) Act 2019.",
                True,
            ),
            s(
                CODE,
                CODE_U,
                "This Code of Practice specifies requirements for the operation and management of parking by private companies engaged on relevant land in England, Wales and Scotland … This Code of Practice does not apply to the management of on-street parking on public highways, nor to parking places provided or controlled by local authorities",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "new rules due to come into force on Monday 21 December … The Government has today (Wednesday 2 December) issued its long-awaited Private Parking Code of Practice … This will replace the parking industry's own voluntary rules … in England, Scotland and Wales.",
            ),
        ],
    },
    "PK02": {
        "claim": "私人停車場開的是「停車費用通知」（notice of parking charge），規範的標準範本寫明「這不是罰款也不是罰鍰」，是依停車場條款收的費用；業者要遵守規範，才能向監理機關 DVLA 取得車輛登記持有人（keeper）資料寄單追討",
        "tokens": [],
        "sources": [
            s(
                CODE,
                CODE_U,
                "This is a notice of parking charge issued on land [which we are managing in accordance with the government’s Code of Practice for Private Parking . This is not a fine nor a penalty. … This Code of Practice sets the minimum standards that parking operators and debt recovery agents must follow in order to issue or enforce notices of parking charges and request Driver and Vehicle Licensing Agency ( DVLA ) data.",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "if they don't, they could risk losing access to the DVLA database which they depend on for sending parking charge notices to vehicle keepers.",
            ),
        ],
    },
    "PK03": {
        "claim": "停車違規費用上限 100 英鎊（業者可以收得更低）；開單後 14 天內付清，至少要給 40% 折扣。新規範維持業界原本的 100 英鎊上限",
        "tokens": ["100", "14", "40"],
        "sources": [
            s(
                CODE,
                CODE_U,
                "The parking charge cap is set at £100 and parking charges must not exceed this cap. Operators and landowners are able to issue charges at less than the cap. … A minimum 40% discount must be offered where payment is made within 14 days of the parking charge notice being issued.",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "The maximum charge for breaking a private car park's rules will remain at £100 under the new code. You'll still get at least a 40% discount on that charge if you pay within 14 days of the ticket being issued.",
            ),
        ],
    },
    "PK04": {
        "claim": "規範第 19 條申訴憲章：駕駛人能提出可靠證據時，下列情況申訴後應整張取消——駕駛或乘客突然生病、看診超時延誤、托育安排延誤、車子拋錨、繳費機故障且沒有合理的替代付款方式、已付費但車牌輸入出現 0 和 O 這類輕微誤植（且業者開單時未辨識出）；繳費機故障時，場規若要求無法付款者離場，須在考慮期內離開。仍要走申訴程序（先向業者申訴，被拒可再向第二階段申訴機構申訴）",
        "tokens": ["19", "0"],
        "sources": [
            s(
                CODE,
                CODE_U,
                "ii) Circumstances where a charge should be cancelled upon appeal when the motorist is able to provide reliable evidence: where the driver has paid the tariff but made a minor keying error, i.e. 0 instead of o … where the driver or a passenger in the vehicle suffers the onset of illness; where the driver or a passenger is delayed by overrunning medical appointment; where the driver suffers delays due to childcare arrangements; where the vehicle has broken down; where one or more payment machines were out of operation, and no reasonable alternative payment options were available",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "you should be able to get a parking charge cancelled altogether in some circumstances, where before it may have only been reduced to £20. These include: You or a passenger getting ill; Being delayed by an overrunning medical appointment; Being delayed by childcare issues; Your vehicle breaking down; Being unable to pay because of a broken payment machine. … To get a charge cancelled, you'll still have to appeal through the normal process and provide evidence.",
            ),
            s(
                "POPLA 停車申訴服務〈Keying Errors: What happens if you enter your registration incorrectly〉（2026-07-21，2026-12-21 查）",
                "https://www.popla.co.uk/news/keying-errors-what-happens-if-you-enter-your-registration-incorrectly",
                "The relevant section of the appeals charter states that a charge should be cancelled… \"where the driver has paid the tariff but made a minor keying error when registering their vehicle (for example, 0 instead of o; I instead of L; 1 instead of I)\"",
            ),
        ],
    },
    "PK05": {
        "claim": "申訴後改收 20 英鎊（14 天內付）的情況：已付費但輸入了別台車的車牌（例如伴侶的車或舊車）、有有效停車證但沒有出示、可以停卻離場前忘了登記車牌。這三種在新規範下不限第一次；藍色身障停車證忘了出示只有第一次適用 20 英鎊",
        "tokens": ["20", "14"],
        "sources": [
            s(
                CODE,
                CODE_U,
                "iii) Circumstances where reduced charge of £20 applies following first-stage appeal: where a parking permit has not been displayed but the driver subsequently supplies a copy of the permit they hold that would have been valid … where the driver has paid the tariff but entered the wrong car registration i.e. the registration of a partner or a previous car registration; where the vehicle would have been permitted to park, but the driver failed to enter their registration into a terminal/device before leaving the site … Circumstances where the parking charge should be reduced to £20 for a period of 14 days. … iv) Circumstances where reduced charge of £20 applies following first-stage appeal but only in the first instance: where a Blue Badge has not been displayed but the holder supplies a copy of the Blue Badge … All subsequent appeals should be considered at the operator’s discretion",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "At the moment, parking firms should reduce your charge to £20 if you appeal and it's the FIRST time you've: Failed to display a valid permit; Paid but entered another vehicle's registration; Failed to register a vehicle that was otherwise allowed to park. Under the new code, you'll qualify to pay £20 on later occasions, too",
            ),
        ],
    },
    "PK06": {
        "claim": "開放給公眾停車的私人停車場：至少給 5 分鐘考慮要不要停（事先線上預約者除外）；停車時間到後，至少再給 10 分鐘離場寬限，但標明短時停車的場地寬限為 0；寬限只在遵守其他條款時適用，兩段不能合併當成免費停車",
        "tokens": ["5", "10", "0"],
        "sources": [
            s(
                CODE,
                CODE_U,
                "Table B.1 Relevant land open to the general public for parking … Minimum consideration period (mins) … Minimum grace period (mins) … Tariff for parking – pay up front for specified period (for example, pay-and-display) n/a 5 10 … Short-stay n/a 5 0 … 2 In the event that parking is pre-booked, for example, online, there need be no consideration period where the terms and conditions of booking have been made available at the time the booking was made … The grace period applies where the driver has otherwise parked in compliance with the applicable terms and conditions … It does not apply in isolation so as to permit free parking equal to the combined consideration and grace periods.",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "At least five minutes to decide whether to park (unless you've booked ahead). … At least 10 minutes to leave after your parking session ends. However, this grace period won't apply at designated short-stay sites that offer less than 30 minutes' parking.",
            ),
        ],
    },
    "PK07": {
        "claim": "停車費用逾期未付，只為追討目的，業者最多可再加 70 英鎊；政府表示這個上限不代表每案都公平可收",
        "tokens": ["70"],
        "sources": [
            s(
                CODE,
                CODE_U,
                "Where a Parking Charge becomes overdue a sum of up to £70 may be added, for the purpose of debt recovery only. … The maximum amount of £70 permitted by Clause 9.1 does not mean that an additional fee will be fair, recoverable or payable in every case.",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "Firms will still be able to add up to £70 to recover an unpaid parking charge",
            ),
        ],
    },
    "PK08": {
        "claim": "政府公開諮詢時，回覆的駕駛人有 58.8%（2,421 人）反對維持 100 英鎊上限、37.8% 支持；政府最後仍維持 100 英鎊",
        "tokens": ["58.8", "2,421", "37.8", "100", "六成"],
        "sources": [
            s(
                RESP,
                RESP_U,
                "Q7a: Do you agree that the government should include the current industry cap of £100 in the proposed new government Code? … Motorist 1,555 (37.8%) 2,421 (58.8%) … The £100 cap remains a maximum national amount across England, Scotland and Wales",
                True,
            ),
            s(
                MSE,
                MSE_U,
                "In the Government consultation on the code, almost six in 10 motorists and 40% of motoring organisations opposed retaining the £100 cap, favouring a lower limit of £50 to £70.",
            ),
        ],
    },
}

d = json.loads(P.read_text())
d["facts"].update(F)
P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print(len(F), "條")
