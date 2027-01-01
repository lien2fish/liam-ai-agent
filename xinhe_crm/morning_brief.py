#!/usr/bin/env python3
"""炘和業務晨報：每天早上推一則 LINE，告訴 Lien 今天找誰、為什麼、開口第一句。

2026-12-09 Lien 定（取代散在 5、6 封信裡的提醒，Email 那幾支照跑不動）。

挑人順序（每天最多 BRIEF_LIMIT 位，預設 4）：
  1. 開發名單「下次聯絡」到了（跟進）
  2. 生日在今天～後天（C 分群的「切入點 生日 M/D」，與炘和客戶的「生日」欄）
  3. 炘和客戶超過 60 天沒回購（最多 2 位，近 30 天聯絡過的跳過）
  4. 補滿：開發名單「未聯絡」，依 A 已下單 → B 企業團保 → D 鉅鑫舊客 → E 扶輪社友，名單順序
另附：昨日營運報告摘要（本機 daily_ops_report.py 寫進 Notion）；Notion「炘和待辦」還沒完成的事項（2026-12-31 Lien 要求每天提醒）；報稅截止的前一天與當天在最上面提醒：營業稅每奇數月 15 日、扣繳 1/31、營所稅結算 5/31、暫繳 9/30（2026-12-31 Lien 要求）；個人銷售超過 7 天未收款、本月個人銷售對 8 萬門檻的進度（達 70% 才顯示）。

一次推播 = 1 則總覽 ＋ 最多 4 則開場白（各自一個對話框，長按就能複製），LINE 額度只算 1 則。
⛔ 只推給 Lien 自己，不會傳給任何客戶。內容含客戶姓名與電話：只走 LINE，不 commit、不印進 Actions log。

本機試跑（只印不推）：python3 xinhe_crm/morning_brief.py --dry-run
"""
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from line_assistant.notify import notify  # noqa: E402
from xinhe_crm.notion import getter, query_all  # noqa: E402

DRY = "--dry-run" in sys.argv
LIMIT = int(os.environ.get("BRIEF_LIMIT", "4"))
REPURCHASE_DAYS = 60
THRESHOLD = 80000
TODAY = datetime.now(timezone(timedelta(hours=8))).date()
WEEK = "一二三四五六日"


def vat_alert(day):
    """營業稅每奇數月 15 日截止，申報前兩個月；14 日提醒明天、15 日提醒今天。"""
    if day.month % 2 == 0 or day.day not in (14, 15):
        return ""
    first = (day.month - 3) % 12 + 1
    when = "今天" if day.day == 15 else "明天"
    return f"🧾 營業稅{when}（{day.month}/15）截止：申報 {first}–{first + 1} 月（沒有銷售也要報）"


ANNUAL_TAX = {
    (1, 31): "扣繳憑單申報：申報去年付出的薪資、租金、執行業務報酬等（沒付過就不用報）；2/10 前把憑單給所得人",
    (5, 31): "營所稅結算申報：申報去年全年所得（從 2028 年起同時辦未分配盈餘）",
    (9, 30): "營所稅暫繳申報：去年應納稅額的一半，2,000 元以下免辦",
}


def annual_alert(day):
    """年度報稅截止日的前一天與當天提醒；截止日遇假日會順延，提早提醒不會錯過。"""
    for (m, dd), what in ANNUAL_TAX.items():
        due = date(day.year, m, dd)
        if 0 <= (due - day).days <= 1:
            when = "今天" if due == day else "明天"
            return f"🧾 {when}（{m}/{dd}）截止｜{what}"
    return ""
CLOSED = {"婉拒", "請勿再聯絡", "成交"}
COLD_ORDER = ["A 已下單", "B 企業團保", "D 鉅鑫舊客", "E 扶輪社友"]

# 開場白取自桌面 03_業務開發/話術.txt（2026-11-27 版），改那份時這裡要一起改。
OPENERS = {
    "①": "上次的海鮮還合口味嗎？想跟你說聲謝謝，炘和剛起步，你是最早支持的幾位。\n"
    "如果身邊有朋友重視吃的東西從哪裡來，或公司過年要送禮，再麻煩幫我介紹一下，我會好好照顧。",
    "③": "跟你說一件跟保險無關的事：我今年成立了炘和，做嚴選海鮮、世界名酒和台灣精品茶。\n"
    "公司過年如果有送客戶或員工的需求，我可以依預算和對象幫你搭配，海鮮是跟龜吼在地共捕漁船長期合作的貨。\n"
    "不急，有需要再跟我說就好。",
    "④": "好久不見！以前在我這裡買過{what}，一直很謝謝你。\n"
    "跟你說一下，我現在自己成立了炘和，一樣做海鮮、酒和茶，品質的標準沒變。之後要找，直接找我就好。",
    "⑤": "生日快樂！祝你新的一歲身體健康、一切順心。\n"
    "（順便說一聲，我今年成立了炘和，做嚴選海鮮和酒茶，之後如果家裡請客或送禮需要，可以找我。）",
    "⑥": "{nick}，跟你分享一下：我今年成立了炘和，做嚴選海鮮、世界名酒和台灣精品茶，海鮮是跟龜吼在地共捕漁船長期合作的貨。\n"
    "春節如果公司或家裡有送禮需要，我可以幫你搭配。社友之間不勉強，有需要再找我。",
}
OPENER_NOTE = {
    "⑤": "括號那句：不熟或最近才談過保單的，整句拿掉",
    "⑥": "一對一傳，不要發社團群組",
}


def d(s):
    return date.fromisoformat(s[:10]) if s else None


def opener(code, cut):
    if code not in OPENERS:
        return None
    if code == "④":
        what = "海鮮" if "海產" in cut else "酒" if "酒" in cut else "東西"
        return OPENERS["④"].format(what=what)
    if code == "⑥":
        m = re.search(r"暱稱\s*([^；;，,]+)", cut)
        return OPENERS["⑥"].format(nick=m.group(1).strip() if m else "（暱稱）")
    return OPENERS[code]


def birthday_in(md_text, days=2):
    m = re.search(r"(\d{1,2})/(\d{1,2})", md_text or "")
    if not m:
        return None
    for k in range(days + 1):
        t = TODAY + timedelta(days=k)
        if (t.month, t.day) == (int(m.group(1)), int(m.group(2))):
            return k
    return None


def when(k):
    return ["今天", "明天", "後天"][k]


def main():
    leads = query_all("leads_db")
    customers = {c["id"]: getter(c) for c in query_all("customer_db")}
    blocked = {g("姓名") for g in customers.values() if g("拒絕行銷")}
    sales = [getter(s) for s in query_all("personal_sales_db")]

    picks, seen = [], set()

    def add(name, why, phone="", code=None, cut="", note=""):
        if name in seen or name in blocked or len(picks) >= LIMIT:
            return
        seen.add(name)
        picks.append(
            dict(
                name=name,
                why=why,
                phone=phone,
                text=opener(code, cut),
                code=code,
                note=note,
            )
        )

    L = [(row, getter(row)) for row in leads]
    L.sort(key=lambda x: x[0].get("created_time", ""))
    recent = {
        g("姓名")
        for _, g in L
        if d(g("上次聯絡")) and (TODAY - d(g("上次聯絡"))).days < 30
    }

    # 1. 跟進
    for _, g in L:
        due = d(g("下次聯絡"))
        if due and due <= TODAY and g("狀態") not in {"婉拒", "請勿再聯絡"}:
            last = (g("紀錄") or "").strip().splitlines()
            late = f"（晚了 {(TODAY - due).days} 天）" if due < TODAY else ""
            add(
                g("姓名"),
                f"跟進{late}：{last[-1] if last else '上次約好今天再聯絡'}",
                g("手機"),
            )

    # 2. 生日
    for _, g in L:
        if (
            g("分群") == "C 生日問候"
            and g("狀態") not in CLOSED
            and g("姓名") not in recent
        ):
            k = birthday_in(g("切入點"))
            if k is not None:
                add(g("姓名"), f"{when(k)}生日", g("手機"), "⑤", note=OPENER_NOTE["⑤"])
    for g in customers.values():
        k = birthday_in(g("生日")[5:].replace("-", "/") if g("生日") else "")
        if k is not None and g("姓名") not in recent:
            add(
                g("姓名"),
                f"{when(k)}生日（炘和客戶）",
                g("手機"),
                "⑤",
                note=OPENER_NOTE["⑤"],
            )

    # 3. 回購
    due_rep = []
    for g in customers.values():
        last = d(g("最後下單日"))
        if last and (TODAY - last).days > REPURCHASE_DAYS and g("姓名") not in recent:
            due_rep.append((last, g))
    for last, g in sorted(due_rep, key=lambda x: x[0])[:2]:
        add(
            g("姓名"),
            f"回購：最後下單 {last:%m/%d}，{(TODAY - last).days} 天沒買",
            g("手機"),
            "①",
        )

    # 4. 補滿未聯絡
    for grp in COLD_ORDER:
        for _, g in L:
            if g("分群") == grp and g("狀態") == "未聯絡":
                code = (g("話術") or "")[:1]
                add(
                    g("姓名"),
                    f"{grp}｜{g('切入點')[:24]}",
                    g("手機"),
                    code,
                    g("切入點"),
                    OPENER_NOTE.get(code, ""),
                )

    # 未收款
    names = {cid: g("姓名") for cid, g in customers.items()}
    unpaid = []
    for s in sales:
        od = d(s("下單日"))
        if s("狀態") in ("已確認", "已出貨") and od and (TODAY - od).days >= 7:
            who = "、".join(names.get(i, "?") for i in s("客戶")) or "?"
            unpaid.append(
                f"{who} {s('金額') or 0:,.0f} 元（{od:%m/%d}，{(TODAY - od).days} 天）"
            )

    month_total = sum(
        (s("金額") or 0)
        for s in sales
        if s("狀態") != "取消"
        and d(s("下單日"))
        and d(s("下單日")).replace(day=1) == TODAY.replace(day=1)
    )

    todos = sorted(
        (t for t in map(getter, query_all("todo_db")) if t("狀態") != "完成"),
        key=lambda t: (not t("到期日"), t("到期日")),
    )

    yday = str(TODAY - timedelta(days=1))
    report = next(
        (
            r("LINE摘要")
            for r in map(getter, query_all("daily_report_db"))
            if r("日期") == yday
        ),
        "",
    )

    # 組訊息
    lines = [
        f"☀️ 炘和業務晨報 {TODAY:%m/%d}（{WEEK[TODAY.weekday()]}）",
        "",
    ]
    alerts = [a for a in (vat_alert(TODAY), annual_alert(TODAY)) if a]
    if alerts:
        lines += alerts + [""]
    lines += [
        f"今天找這 {len(picks)} 位：",
    ]
    bubbles = []
    for i, p in enumerate(picks, 1):
        tag = ""
        if p["text"] in bubbles:
            tag = f"　→ 開場白第 {bubbles.index(p['text']) + 2} 則"
        elif p["text"] and len(bubbles) < 4:
            bubbles.append(p["text"])
            tag = f"　→ 開場白第 {len(bubbles) + 1} 則"
        lines.append(f"{i}. {p['name']}｜{p['why']}{tag}")
        if p["phone"]:
            lines.append(f"　📞 {p['phone']}")
        if p["note"] and tag:
            lines.append(f"　※ {p['note']}")
    if unpaid:
        lines += ["", f"💰 超過 7 天未收款（{len(unpaid)} 筆）："] + [
            f"・{u}" for u in unpaid[:5]
        ]
    if month_total >= THRESHOLD * 0.7:
        lines += [
            "",
            f"📊 本月個人銷售 {month_total:,.0f}／{THRESHOLD:,}（{month_total / THRESHOLD:.0%}），接近稅籍門檻",
        ]
    if report:
        lines += ["", "📝 昨日工作（完整 PDF 在 09:15 彙整信）："] + report.splitlines()
    if todos:
        lines += ["", f"📋 炘和待辦（{len(todos)} 項）："]
        for t in todos[:10]:
            due = d(t("到期日"))
            mark = "⏳" if t("狀態") == "等對方" else "・"
            tail = ""
            if due:
                left = (due - TODAY).days
                mark = "🔴" if left < 0 else "⏰" if left <= 1 else mark
                tail = f"（{due:%m/%d}" + ("，逾期）" if left < 0 else "，今天）" if left == 0 else "）")
            lines.append(f"{mark} {t('事項')}{tail}")
        lines.append("（做完在 Notion 炘和待辦把狀態改「完成」）")
    lines += [
        "",
        "聯絡完回報：",
        "/聯絡 姓名 講了什麼 下次12/20",
        "（不想再聯絡：/聯絡 姓名 婉拒；請勿再聯絡：/聯絡 姓名 勿擾）",
    ]
    head = "\n".join(lines)

    if DRY:
        print(head)
        for i, b in enumerate(bubbles, 2):
            print(f"\n── 第 {i} 則 ──\n{b}")
        return
    ok = notify(head, silent_fail=False, extra=bubbles)
    print(
        f"推播 {'成功' if ok else '跳過（未設定 LINE 環境變數）'}：{len(picks)} 位、未收款 {len(unpaid)} 筆"
    )
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
