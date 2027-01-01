#!/usr/bin/env python3
"""炘和出貨單：一份出貨 JSON → A4 PDF（預設客戶聯＋存根聯）。

  /usr/bin/python3 tools/xinhe_delivery_note.py 出貨單.json   # PDF 放在 JSON 旁邊，檔名＝出貨單號
  /usr/bin/python3 tools/xinhe_delivery_note.py --blank 空白出貨單.pdf

公司資料讀 config/xinhe_company.json（不進版控）。品項填 code 時，從商品主檔補品名、規格、單位、營業線。
JSON 格式見 ~/Desktop/01_炘和管理顧問/00_共用與開業準備/出貨單/README.md。
"""
from decimal import Decimal, ROUND_HALF_UP
import html
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPANY = json.loads((ROOT / "config/xinhe_company.json").read_text())
MASTER = Path.home() / "Desktop/01_炘和管理顧問/00_共用與開業準備/商品與供應商主檔.xlsx"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

STORAGES = ["常溫", "冷藏", "冷凍", "活體"]
ALL_COLS = ["#", "品名", "規格", "批次／效期", "數量", "單位", "單價", "金額", "備註"]
STORAGE_BY_LINE = {
    "嚴選海鮮": "冷凍",
    "肉品": "冷凍",
    "世界名酒": "常溫",
    "台灣精品茶": "常溫",
}
CARE = [
    (
        lambda i: i["storage"] == "冷凍",
        "冷凍品收貨時請確認仍為冷凍狀態，並立即放入冷凍庫（−18°C 以下）保存；解凍後請儘速食用，不建議再次冷凍。",
    ),
    (lambda i: i["storage"] == "冷藏", "冷藏品請置於 0–7°C 冷藏，並儘早食用。"),
    (lambda i: i["storage"] == "活體", "活體海鮮請儘快處理。"),
    (
        lambda i: i["line"] == "台灣精品茶",
        "茶葉請置於陰涼乾燥處，避免日照與異味；開封後請密封保存。",
    ),
    (
        lambda i: i["line"] == "世界名酒",
        "酒類請置於陰涼處、避免日照。依法不販售予未滿十八歲者。飲酒過量，有害健康；禁止酒駕。",
    ),
]
e = lambda s: html.escape(str(s if s is not None else ""))


def load_master():
    if not MASTER.exists():
        return {}
    from openpyxl import load_workbook

    ws = load_workbook(MASTER, read_only=True, data_only=True)["商品"]
    rows = ws.iter_rows(min_row=2, values_only=True)
    return {
        r[0]: {"name": r[1], "line": r[2], "spec": r[3], "unit": r[4]}
        for r in rows
        if r[0]
    }


def rounded_product(a, b):
    return int((Decimal(str(a)) * Decimal(str(b))).to_integral_value(rounding=ROUND_HALF_UP))


def fill(item, master):
    m = master.get(item.get("code"), {})
    i = {k: item.get(k) or m.get(k) or "" for k in ("name", "line", "spec", "unit")}
    i.update({k: item.get(k, "") for k in ("code", "batch", "expiry", "note")})
    i["qty"], i["price"] = item.get("qty"), item.get("price")
    i["line"] = i["line"].strip()
    for key in ("qty", "price"):
        v = i[key]
        if type(v) not in (int, float) or not Decimal(str(v)).is_finite() or v < 0 or (key == "qty" and v == 0):
            sys.exit(f"❌ {i['name'] or '品項'} 的 {key} 缺漏或不合法（贈品單價請填 0）")
    i["storage"] = item.get("storage") or STORAGE_BY_LINE.get(i["line"], "常溫")
    if i["storage"] not in STORAGES:
        sys.exit(f"❌ {i['name']} 的 storage 只能是 {'／'.join(STORAGES)}，收到「{i['storage']}」")
    i["amount"] = rounded_product(i["qty"], i["price"])
    return i


def num(v):
    if v is None:
        return ""
    text = format(Decimal(str(v)), ",f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def copy_html(d, items, copy, show_price, blank):
    co = COMPANY
    cu = d.get("customer", {})
    logo = Path(os.path.expanduser(co["logo"]))
    logo_svg = logo.read_text() if logo.exists() else f"<b>{e(co['name'])}</b>"
    cols = (
        ["#", "品名", "規格", "批次／效期", "數量", "單位"]
        + (["單價", "金額"] if show_price else [])
        + ["備註"]
    )
    cls = [f"c{ALL_COLS.index(c)}" for c in cols]
    head = "".join(f"<th class='{k}'>{c}</th>" for k, c in zip(cls, cols))
    body = ""
    for n, i in enumerate(items, 1):
        bx = "<br>".join(
            x for x in (e(i["batch"]), e(i["expiry"] and f"效期 {i['expiry']}")) if x
        )
        name = e(i["name"]) + (
            f"<div class='code'>{e(i['code'])}</div>" if i["code"] else ""
        )
        cells = [n, name, e(i["spec"]), bx, num(i["qty"]), e(i["unit"])]
        cells += [num(i["price"]), num(i["amount"])] if show_price else []
        cells += [e(i["note"])]
        body += (
            "<tr>"
            + "".join(f"<td class='{k}'>{v}</td>" for k, v in zip(cls, cells))
            + "</tr>"
        )
    for _ in range(max(0, (12 if blank else 3) - len(items))):
        body += "<tr class='empty'>" + "<td></td>" * len(cols) + "</tr>"

    total = foot = ""
    if show_price and not blank:
        amt = sum(i["amount"] or 0 for i in items)
        tag = {"含稅": "（含稅）", "未稅": "（未稅）"}.get(d.get("price_note", ""), "")
        if d.get("tax_rate"):
            tax = rounded_product(amt, d["tax_rate"])
            rate = f"{d['tax_rate'] * 100:g}%"
            lead = len(cols) - 2
            foot = "<tfoot>" + "".join(
                f"<tr class='{k}'><td colspan='{lead}'>{lab}</td><td class='c7'>{val}</td><td></td></tr>"
                for k, lab, val in (
                    ("ft", "總額", f"{amt:,}"),
                    ("ft", f"營業稅 {rate}", f"{tax:,}"),
                    ("ft grand", "稅後總金額", f"NT$ {amt + tax:,}"),
                )
            ) + "</tfoot>"
        else:
            total = f"<div class='total'><span>合計{tag}</span><b>NT$ {amt:,}</b></div>"
    qty_total = "" if blank else f"共 {len(items)} 項" + (
        f"・{e(d['packages'])} 件" if d.get("packages") else ""
    )

    storages = sorted(
        {i["storage"] for i in items}, key=STORAGES.index
    )
    chips = "".join(
        f"<span class='chip{' on' if s in storages else ''}'>{'■' if s in storages else '□'} {s}</span>"
        for s in STORAGES
    )
    care = [t for test, t in CARE if any(test(i) for i in items)]
    notes = "".join(
        f"<li>{e(t)}</li>"
        for t in care
        + [co["receipt_note"]]
        + ([d["note"]] if d.get("note") else [])
        + ([d["note_internal"]] if d.get("note_internal") and copy != "客戶聯" else [])
    )

    bk = co.get("bank")
    bank = (
        f"<div class='bank'><span>匯款帳戶</span>{e(bk['name'])}（代碼 {e(bk['code'])}）"
        f"<span>帳號</span><b>{e(bk['account'])}</b><span>戶名</span>{e(bk['holder'])}</div>"
        if bk and show_price
        else ""
    )

    def kv(k, v):
        return f"<div class='kv'><span>{k}</span><b>{e(v)}</b></div>"

    left = (
        kv("客戶", cu.get("name", ""))
        + kv("統一編號", cu.get("tax_id", ""))
        + kv(
            "收件人",
            " ".join(x for x in (cu.get("contact", ""), cu.get("phone", "")) if x),
        )
        + kv("收件地址", cu.get("address", ""))
    )
    right = (
        kv("出貨單號", d.get("no", ""))
        + kv("出貨日期", d.get("date", ""))
        + kv("訂單編號", d.get("order", ""))
        + kv("出貨類型", d.get("type", ""))
        + kv("配送方式", d.get("delivery", ""))
        + (kv("發票號碼", d["invoice"]) if d.get("invoice") else "")
    )
    contact = "　".join(
        x
        for x in (f"統編 {co['tax_id']}", f"電話 {co['phone']}", co.get("address", ""))
        if x
    )
    return f"""
<section class="page">
  <header>
    <div class="brand"><div class="logo">{logo_svg}</div><div class="co">{e(co['name'])}<small>{e(contact)}</small></div></div>
    <div class="title"><h1>出貨單</h1><span class="copy">{e(copy)}</span></div>
  </header>
  <div class="info"><div>{left}</div><div>{right}</div></div>
  <table><thead><tr>{head}</tr></thead><tbody>{body}</tbody>{foot}</table>
  <div class="sum"><div class="store">保存方式　{chips}</div><div class="cnt">{qty_total}</div>{total}</div>
  {bank}
  <ul class="notes">{notes}</ul>
</section>"""


CSS = """
@page { size: A4; margin: 13mm 14mm; }
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Source Han Sans TC', 'PingFang TC', sans-serif; color: #1d3a4f; font-size: 10pt; }
.page { page-break-after: always; min-height: 270mm; display: flex; flex-direction: column; }
.page:last-child { page-break-after: auto; }
header { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2px solid #1d3a4f; padding-bottom: 4mm; }
.brand { display: flex; align-items: center; gap: 4mm; }
.logo svg { height: 14mm; width: auto; display: block; }
.co { font-size: 13pt; font-weight: 500; letter-spacing: .08em; }
.co small { display: block; font-size: 8pt; font-weight: 400; letter-spacing: 0; color: #4a5f6e; margin-top: 1mm; }
.title { text-align: right; }
h1 { margin: 0; font-size: 22pt; font-weight: 500; letter-spacing: .5em; margin-right: -.5em; }
.copy { display: inline-block; margin-top: 1.5mm; font-size: 8.5pt; color: #fff; background: #b5562b; padding: .6mm 3mm; letter-spacing: .2em; }
.info { display: grid; grid-template-columns: 1.25fr 1fr; gap: 8mm; margin: 5mm 0 4mm; }
.kv { display: flex; border-bottom: 1px solid #d5dde2; padding: 1.6mm 0; min-height: 7.5mm; }
.kv span { width: 21mm; flex: none; color: #6b7f8c; font-size: 8.5pt; padding-top: .5mm; }
.kv b { font-weight: 500; }
table { width: 100%; border-collapse: collapse; table-layout: fixed; }
.c4 { width: 13mm; } .c8 { padding-left: 3mm; }
th { background: #1d3a4f; color: #fff; font-weight: 500; font-size: 8.5pt; padding: 2mm 1.5mm; text-align: left; }
td { border-bottom: 1px solid #d5dde2; padding: 2.2mm 1.5mm; vertical-align: top; }
tr.empty td { height: 9mm; }
.c0 { width: 7mm; text-align: center; } .c4, .c6, .c7 { text-align: right; white-space: nowrap; }
.c3 { font-size: 8.5pt; color: #4a5f6e; width: 27mm; } .c2 { width: 22mm; } .c5 { width: 11mm; text-align: center; }
th.c4, th.c6, th.c7 { text-align: right; } th.c3 { color: #fff; font-size: 8.5pt; }
.c6, .c7 { width: 17mm; } .c8 { width: 20mm; font-size: 8.5pt; } th.c5 { text-align: center; }
.code { font-size: 7.5pt; color: #8a9aa5; margin-top: .5mm; }
.sum { display: flex; align-items: center; gap: 6mm; margin-top: 3mm; padding: 2.5mm 0; border-bottom: 2px solid #1d3a4f; }
.store { font-size: 8.5pt; color: #6b7f8c; flex: 1; } .chip { margin-left: 3mm; color: #9aa8b1; } .chip.on { color: #1d3a4f; font-weight: 500; }
.cnt { font-size: 8.5pt; color: #6b7f8c; }
tfoot { display: table-row-group; }
tfoot td { padding: 1.6mm 2mm; text-align: right; font-size: 9.5pt; border: none; }
tfoot tr.ft:first-child td { border-top: 1.5px solid #1d3a4f; padding-top: 2.5mm; }
tfoot td.c7 { font-variant-numeric: tabular-nums; }
tfoot tr.grand td { font-size: 11pt; font-weight: 500; color: #b5562b; border-top: 1px solid #c9d2d9; }
.total.sub { font-size: 9pt; color: #4a5f6e; } .total.sub span { margin-left: 3mm; }
.total span { font-size: 8.5pt; color: #6b7f8c; margin-right: 3mm; } .total b { font-size: 13pt; font-weight: 500; color: #b5562b; }
.bank { margin-top: 3mm; padding: 2.5mm 3mm; background: #f3f5f7; font-size: 9pt; color: #1d3a4f; } .bank span { font-size: 8.5pt; color: #6b7f8c; margin: 0 2mm 0 5mm; } .bank span:first-child { margin-left: 0; } .bank b { font-weight: 500; letter-spacing: 0.3px; }
.notes { margin: 4mm 0 0; padding-left: 4.5mm; font-size: 8.5pt; color: #4a5f6e; line-height: 1.7; }
"""


def render(d, out, blank=False):
    if not blank and not d.get("items"):
        sys.exit("❌ 出貨單至少要有一個品項")
    master = load_master()
    items = [fill(i, master) for i in d.get("items", [])]
    if any(i["line"] == "世界名酒" for i in items) and "宅配" in d.get("delivery", ""):
        sys.exit("❌ 酒類只能面交或專人送達，不能宅配（11-01 定）。酒請另開一張面交的出貨單。")
    copies = d.get("copies") or ["客戶聯", "存根聯"]
    if not isinstance(copies, list) or any(c not in ("客戶聯", "存根聯") for c in copies):
        sys.exit("❌ copies 只能是 客戶聯／存根聯")
    pages = "".join(
        copy_html(
            d, items, c, blank or c != "客戶聯" or d.get("show_price", True), blank
        )
        for c in copies
    )
    doc = f"<!DOCTYPE html><html lang='zh-Hant'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{pages}</body></html>"
    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / "note.html"
        src.write_text(doc)
        subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                f"--user-data-dir={t}/profile",
                "--no-pdf-header-footer",
                f"--print-to-pdf={out}",
                src.as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )
    print(f"✅ {out}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--blank"]:
        render(
            {"copies": ["客戶聯", "存根聯"]}, Path(sys.argv[2]).resolve(), blank=True
        )
    else:
        src = Path(sys.argv[1]).resolve()
        d = json.loads(src.read_text())
        render(d, src.with_name(f"{d['no']}.pdf"))
        send = src.parent / "傳客戶" / d["no"]
        send.mkdir(parents=True, exist_ok=True)
        cu = d.get("customer", {})
        who = cu.get("short") or cu.get("name") or "客戶"
        render({**d, "copies": ["客戶聯"]}, send / f"{who}出貨單.pdf")
