"""保單資料 JSON → 家庭保單整理網頁（單一 HTML，手機電腦都能看）。

同時產出內部版與「_客戶版」：客戶版拿掉 advisor_note（顧問註記）與 flags（資料待核）；planned_exit（預計解約）的主附約兩版都保留並標示。

用法：python3 tools/policy_review/render.py <客戶資料夾>/policies.json [-o 輸出.html]
資料格式見同目錄 README.md。客戶資料與產出檔只放客戶資料夾，不進 repo。
"""

import argparse
import datetime as dt
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import check
import products

HERE = Path(__file__).parent
SERIES_LIGHT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
SERIES_DARK = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23"]
PROJECTION_YEARS = 25


def esc(s):
    return html.escape(str(s if s is not None else ""))


def roc_parts(s):
    m = re.match(r"^\s*(\d{2,3})\D+(\d{1,2})\D+(\d{1,2})", s or "")
    return tuple(int(x) for x in m.groups()) if m else None


def money(n):
    return f"{round(n):,}"


def this_roc_year(today):
    return today.year - 1911


class Policy:
    def __init__(self, d, fx):
        self.d = d
        self.fx = fx.get(d.get("currency", "TWD"), 1)
        p = roc_parts(d.get("start"))
        self.start_year, self.start_month = (p[0], p[1]) if p else (None, None)
        self.pay_years = d.get("pay_years")
        self.status = d.get("status", "有效")

    def __getattr__(self, k):
        return self.d.get(k)

    @property
    def one_year(self):
        return self.pay_years == 1

    @property
    def pay_end_year(self):
        if self.start_year is None or not self.pay_years or self.one_year:
            return None
        return self.start_year + self.pay_years - 1

    def premium_in(self, year):
        """該民國年度要繳的台幣保費（年繳）。"""
        if (
            self.status in ("失效", "解約")
            or self.start_year is None
            or year < self.start_year
            or year > self.d.get("until_year", 9999)
        ):
            return 0.0
        main = self.d.get("premium_main", 0) if self.d.get("include_main", True) else 0
        riders = self.d.get("premium_riders", 0)
        rider_until = self.d.get("riders_until_year")
        total = 0.0
        if self.one_year or self.pay_years is None or year <= self.pay_end_year:
            total += main
        if rider_until is None or year <= rider_until:
            total += riders
        return total * self.fx

    def premium_now(self, year):
        return self.premium_in(year)


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    std = json.loads((HERE / "standards.json").read_text(encoding="utf-8"))
    fx = {"TWD": 1, **data.get("fx", {})}
    lib = products.load_lib()
    for p in data["policies"]:
        if not p.get("coverage"):
            cov = products.expand(p, lib)
            if cov:
                p["coverage"], p["coverage_done"], p["coverage_from_lib"] = cov, True, True
    policies = [Policy(p, fx) for p in data["policies"]]
    return data, std, policies


def alerts_for(policies, members, year):
    out = []
    name = {m["id"]: m["name"] for m in members}
    for p in policies:
        who = name.get(p.insured, p.insured)
        label = f"{who}｜{p.company} {p.product}"
        if (
            p.one_year
            and p.start_year
            and p.start_year < year - 1
            and p.status != "有效（已確認）"
        ):
            out.append(
                (
                    "serious",
                    label,
                    "一年期保單，表上資料停在 "
                    f"{p.start_year} 年，需確認目前是否仍續保",
                )
            )
        if p.pay_end_year and year <= p.pay_end_year <= year + 3:
            out.append(
                (
                    "warning",
                    label,
                    f"{p.pay_end_year} 年繳費期滿，之後年繳減少 "
                    f"{money(p.d.get('premium_main', 0) * p.fx)} 元",
                )
            )
        for f in p.flags or []:
            out.append(("critical", label, f))
        if p.advisor_note:
            out.append(("note", f"保單 {p.policy_no}｜{p.company} {p.product}", p.advisor_note))
    for m in members:
        pending = [p for p in policies if p.insured == m["id"] and not p.coverage_done]
        if pending:
            out.append(
                (
                    "neutral",
                    f"{m['name']}｜{len(pending)} 項主附約",
                    "保障細項待從條款補上，九宮格缺口暫不判斷",
                )
            )
    order = {"note": 0, "critical": 1, "serious": 2, "warning": 3, "neutral": 4}
    return sorted(out, key=lambda a: order[a[0]])


ICON = {"note": "✎", "critical": "✖", "serious": "!", "warning": "⏳", "neutral": "…", "good": "✓"}
STATUS_WORD = {
    "note": "顧問註記",
    "critical": "資料待核",
    "serious": "需確認",
    "warning": "即將期滿",
    "neutral": "待補",
    "good": "足夠",
}


def render_alerts(alerts):
    if not alerts:
        return "<p class=muted>目前沒有待處理事項。</p>"
    rows = "".join(
        f"<li class='alert {k}'><span class=badge>{ICON[k]} {STATUS_WORD[k]}</span>"
        f"<div><b>{esc(t)}</b><span>{esc(m)}</span></div></li>"
        for k, t, m in alerts
    )
    return f"<ul class=alerts>{rows}</ul>"


def pay_end_date(p):
    if p.one_year:
        return "一年期（續保）"
    if not p.pay_years or not roc_parts(p.start):
        return "彈性／不定"
    y, m, d = roc_parts(p.start)
    return f"{y + p.pay_years:03d}/{m:02d}/{d:02d}"


def render_policy_table(policies, members, year):
    name = {m["id"]: m["name"] for m in members}
    order = {m["id"]: i for i, m in enumerate(members)}
    groups = {}
    for p in policies:
        groups.setdefault(p.policy_no or id(p), []).append(p)
    rows, total = [], 0
    for items in sorted(groups.values(), key=lambda g: (order.get(g[0].insured, 99), roc_parts(g[0].start) or (999,))):
        main = items[0]
        prem = sum(p.premium_in(year) for p in items)
        total += prem
        extra = f"<small>另含 {len(items) - 1} 項附約</small>" if len(items) > 1 else ""
        exiting = [p for p in items if p.d.get("planned_exit")]
        tag = "<span class=exit>預計解約</span>" if exiting and len(exiting) == len(items) else ""
        if exiting and not tag:
            extra += f"<small class=exitnote>其中 {esc('、'.join(p.product.split('（')[0] for p in exiting))} 預計解約</small>"
        rows.append(f"""<tr>
<td data-l="保單號碼" class=mono>{esc(main.policy_no)}</td>
<td data-l="要保人">{esc(main.applicant)}</td>
<td data-l="被保險人">{esc(name.get(main.insured, main.insured))}</td>
<td data-l="主約名稱" class=prod><b>{esc(main.company)} {esc(main.product)}</b>{tag}{extra}</td>
<td data-l="生效日">{esc(main.start)}</td>
<td data-l="繳費滿期日">{pay_end_date(main)}</td>
<td data-l="總保費" class=num><span>{money(prem)}</span></td></tr>""")
    head = "".join(f"<th>{h}</th>" for h in ["保單號碼", "要保人", "被保險人", "主約名稱", "生效日", "繳費滿期日", "總保費（今年）"])
    foot = f"<tfoot><tr><td colspan=6>合計 {len(groups)} 份保單</td><td class=num><b>{money(total)}</b></td></tr></tfoot>"
    return f"<div class=tablewrap><table class=pol><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody>{foot}</table></div>"


def gap_state(total, item, complete):
    mn = item.get("min")
    if mn is None:
        return None
    if not complete:
        return "neutral"
    if total >= mn:
        return "good"
    return "warning" if total >= mn / 2 else "critical"


def light_html(st, it):
    if not st:
        return ""
    word = {"neutral": "待補", "good": "足夠", "warning": "偏低", "critical": "不足"}[st]
    return f"<span class='light {st}' title='建議 ≥ {it['min']:g} {it['unit']}'>{ICON[st]} {word}</span>"


def item_value(mine, slot_id, it, unmapped):
    srcs, total, missing, texts, rng = [], 0, False, [], [0, 0]
    has_exit = False
    for p in mine:
        for c in p.coverage or []:
            if c["slot"] != slot_id or c["item"] != it["name"]:
                continue
            pname = p.product
            if p.d.get("planned_exit"):
                has_exit = True
                pname += "【預計解約】"
            v = c.get("value")
            if c.get("range"):
                rng[0] += c["range"][0]
                rng[1] += c["range"][1]
                srcs.append(f"{pname} {c['range'][0]:,}～{c['range'][1]:,}（{c.get('basis', '')}）")
                continue
            if c.get("text"):
                texts.append(c["text"])
                srcs.append(f"{pname}：{c['text']}（{c.get('basis', '')}）")
                continue
            if v is None:
                missing = True
                srcs.append(f"{pname}：{c.get('basis', '')}（待補）")
                continue
            total += v
            basis = f"（{c['basis']}）" if c.get("basis") else ""
            srcs.append(f"{pname} {v:g}{basis}")
    st = gap_state(total, it, not unmapped and not missing)
    val = "待補" if missing and not total else (f"{total:,g}" if total else "－")
    if missing and total:
        val = f"{total:g}＋?"
    if rng[1] and not total and not texts and not missing:
        val = f"{rng[0]:,}～{rng[1]:,}"
    elif texts and not total:
        val = "依條款＋待補" if missing else "依條款"
    elif texts:
        val += "＋依條款"
    return val, st, srcs, has_exit


def after_html(rest, slot_id, it, unmapped):
    va, sa, _, _ = item_value(rest, slot_id, it, unmapped)
    unit = "" if va == "－" else f"<small>{esc(it['unit'])}</small>"
    return f"<div class=after><span>解約後</span><b>{va}</b>{unit}{light_html(sa, it)}</div>"


def render_grid(policies, member, std):
    mine = [
        p
        for p in policies
        if p.insured == member["id"] and p.status not in ("失效", "解約")
    ]
    pending = [p for p in mine if not p.coverage_done]
    unmapped = [p for p in pending if not p.coverage]
    rest = [p for p in mine if not p.d.get("planned_exit")]
    un_rest = [p for p in unmapped if not p.d.get("planned_exit")]
    cells, appendix = [], []
    any_exit = False
    for slot in std["slots"]:
        if slot["id"] in std.get("hide_slots", []):
            continue
        items_html, details = [], []
        for it in slot["items"]:
            val, st, srcs, has_exit = item_value(mine, slot["id"], it, unmapped)
            any_exit = any_exit or has_exit
            light = light_html(st, it)
            if srcs:
                appendix.append(
                    f"<tr><td>{esc(slot['id'])}</td><td>{esc(it['name'])}</td><td class=num>{val}{esc(it['unit'])}</td>"
                    f"<td>{'<br>'.join(esc(x) for x in srcs)}</td></tr>")
                details.append(f"<dt>{esc(it['name'])}</dt>" + "".join(f"<dd>{esc(x)}</dd>" for x in srcs))
            items_html.append(
                f"<li{' class=nil' if val == '－' and not light else ''}><span class=iname>{esc(it['name'])}</span>"
                f"<span class=ival>{val}<small>{esc(it['unit'])}</small></span>{light}{after_html(rest, slot['id'], it, un_rest) if has_exit else ''}</li>"
            )
        cells.append(
            f"<div class=cell><h4>{esc(slot['id'])}<small>{esc(slot['hint'])}</small></h4>"
            f"<ul>{''.join(items_html)}</ul>"
            + (f"<details class=srcs><summary>看來源保單</summary><dl>{''.join(details)}</dl></details>" if details else "")
            + "</div>"
        )
    note = ""
    if pending:
        names = "、".join(
            f"{p.product}（{p.coverage_todo or '條款細項未建'}）" for p in pending
        )
        note = f"<p class='notice'>… 尚待補資料：{esc(names)}。標「待補」的項目缺口燈號暫不判斷。</p>"
    if any_exit:
        note += "<p class='notice'>紅字「解約後」＝預計解約的保單退掉之後，這一項剩下的保障；沒有紅字的項目不受影響。</p>"
    appx = ""
    if appendix:
        appx = ("<div class=appendix><h3>保障來源明細（" + esc(member["name"]) + "）</h3><table><thead><tr>"
                "<th>類別</th><th>項目</th><th>合計</th><th>來源保單與條款依據</th></tr></thead><tbody>"
                + "".join(appendix) + "</tbody></table></div>")
    return note + f"<div class=grid9>{''.join(cells)}</div>" + appx


def render_exit_compare(policies, year):
    exiting = [p for p in policies if p.d.get("planned_exit") and p.status not in ("失效", "解約")]
    if not exiting:
        return ""
    after = [p for p in policies if not p.d.get("planned_exit")]

    def contracts(ps):
        return len({p.policy_no or id(p) for p in ps})

    rows = [
        ("年繳保費", money(sum(p.premium_in(year) for p in policies)), money(sum(p.premium_in(year) for p in after))),
        ("保單份數", f"{contracts(policies)} 份", f"{contracts(after)} 份"),
        ("主附約項數", f"{len(policies)} 項", f"{len(after)} 項"),
    ]
    saved = sum(p.premium_in(year) for p in exiting)
    summary = "".join(f"<tr><th>{k}</th><td class=num>{b}</td><td class=num><b>{a}</b></td></tr>" for k, b, a in rows)
    gone = "".join(
        f"<li><span>{esc(p.company)} {esc(p.product.split('（')[0])}</span><b>{money(p.premium_in(year))}</b></li>"
        for p in exiting)
    return (
        f"<div class=cmpwrap><div><table class=cmp><thead><tr><th></th><th>解約前</th><th>解約後（{year + 1} 年起）</th></tr></thead>"
        f"<tbody>{summary}</tbody></table></div>"
        f"<div class=cmpgone><h4>預計解約的主附約<b>每年少繳 {money(saved)}</b></h4><ul>{gone}</ul></div></div>"
        + "<p class=notice>各項保障解約前後的差異，標在「保障九宮格」每一格的紅字「解約後」。</p>"
    )


def render_chart(policies, members, year):
    solo = len(members) == 1
    name = {m["id"]: m["name"] for m in members}
    years = list(range(year, year + PROJECTION_YEARS))
    series = [
        [sum(p.premium_in(y) for p in policies if p.insured == m["id"]) for y in years]
        for m in members
    ]
    totals = [sum(s[i] for s in series) for i in range(len(years))]
    top = max(totals) or 1
    step = 10 ** (len(str(int(top))) - 1)
    top = (int(top // step) + 1) * step
    W, H, L, B, T = 760, 300, 64, 28, 12
    bw = (W - L - 8) / len(years)
    bars = []
    for i, y in enumerate(years):
        base = H - B
        x = L + i * bw + 2
        for k, s in enumerate(series):
            h = s[i] / top * (H - B - T)
            if h <= 0:
                continue
            tip = f"{y} 年｜{members[k]['name']} {money(s[i])} 元｜全家 {money(totals[i])} 元"
            bars.append(
                f"<rect class='s{k}' x='{x:.1f}' y='{base - h:.1f}' width='{bw - 4:.1f}' "
                f"height='{max(h - 2, 0.5):.1f}' rx='2' data-tip='{esc(tip)}'/>"
            )
            base -= h
        bars.append(
            f"<rect class=hit x='{L + i * bw:.1f}' y='{T}' width='{bw:.1f}' height='{H - B - T}' "
            f"data-tip='{esc(f'{y} 年｜全家 {money(totals[i])} 元')}'/>"
        )
        if i % 5 == 0:
            bars.append(
                f"<text class=ax x='{x + (bw - 4) / 2:.1f}' y='{H - 8}' text-anchor=middle>{y}</text>"
            )
    grid = []
    for j in range(5):
        v = top * j / 4
        yy = H - B - (H - B - T) * j / 4
        grid.append(
            f"<line class=gl x1='{L}' x2='{W - 4}' y1='{yy:.1f}' y2='{yy:.1f}'/>"
            f"<text class=ax x='{L - 6}' y='{yy + 4:.1f}' text-anchor=end>{money(v / 10000)}萬</text>"
        )
    legend = "".join(
        f"<span><i class='sw s{k}'></i>{esc(m['name'])}</span>"
        for k, m in enumerate(members)
    )
    head = "" if solo else "".join(f"<th>{esc(m['name'])}</th>" for m in members)
    runs = []
    for i, y in enumerate(years):
        if runs and all(s[i] == s[runs[-1][0]] for s in series):
            runs[-1][1] = i
        else:
            runs.append([i, i])
    trs = []
    for a, b in runs:
        label = f"{years[a]}" if a == b else f"{years[a]}～{years[b]}"
        why = ""
        if a:
            prev = years[a] - 1
            groups = {}
            for p in policies:
                if p.premium_in(prev) > 0 and p.premium_in(years[a]) <= 0:
                    if p.d.get("planned_exit"):
                        r = "預計解約"
                    elif p.pay_end_year == prev:
                        r = "繳費期滿"
                    elif p.d.get("until_year") == prev:
                        r = "續保期滿"
                    else:
                        r = "停繳"
                    who = "" if solo else f"{name.get(p.insured, p.insured)} "
                    groups.setdefault(r, []).append(who + p.product.split("（")[0])
            why = "；".join(f"{r}：{'、'.join(dict.fromkeys(n))}" for r, n in groups.items())
        trs.append(
            f"<tr><td class=yrs>{label}</td>"
            + ("" if solo else "".join(f"<td class=num>{money(s[a])}</td>" for s in series))
            + f"<td class=num><b>{money(totals[a])}</b></td><td class=why>{esc(why)}</td></tr>")
    trs = "".join(trs)
    return f"""<div class=legend>{legend}</div>
<div class=chartbox><svg viewBox='0 0 {W} {H}' role=img aria-label='未來{PROJECTION_YEARS}年家庭年繳保費'>{''.join(grid)}{''.join(bars)}</svg><div class=tip hidden></div></div>
<h4 class=yrh>各年度保費（金額相同的年度合併）</h4><div class=tablewrap><table class=yr><thead><tr><th>民國年</th>{head}<th>{'年繳保費' if solo else '全家'}</th><th>變動原因</th></tr></thead><tbody>{trs}</tbody></table></div>"""


def render_calendar(policies, members, year):
    name = {m["id"]: m["name"] for m in members}
    months = {i: [] for i in range(1, 13)}
    for p in policies:
        amt = p.premium_in(year)
        if amt and p.start_month:
            months[p.start_month].append((name.get(p.insured, p.insured), p, amt))
    cells = []
    for mth in range(1, 13):
        items = months[mth]
        tot = sum(a for _, _, a in items)
        li = "".join(
            f"<li><span>{esc(p.company)} {esc(p.product.split('（')[0])}{'<i class=exitmark>（預計解約）</i>' if p.d.get('planned_exit') else ''}</span><b>{money(a)}</b></li>"
            for w, p, a in items
        )
        cells.append(
            f"<div class='mon{' empty' if not items else ''}'><h4>{mth} 月<b>{money(tot) if tot else ''}</b></h4><ul>{li}</ul></div>"
        )
    return f"<div class=cal>{''.join(cells)}</div>"


CSS = (
    """
:root{--bg:#f7f6f3;--card:#fff;--ink:#1d1d1f;--ink2:#6b6b70;--line:#e4e2dc;--accent:#1f3a5f;
--good:#0aac23;--warning:#fbb315;--serious:#f18a59;--critical:#dc3c3d;--neutral:#9c9c9c;
"""
    + "".join(f"--s{k}:{c};" for k, c in enumerate(SERIES_LIGHT))
    + """}
@media (prefers-color-scheme:dark){:root{--bg:#121212;--card:#1c1c1e;--ink:#efefef;--ink2:#9c9c9c;--line:#2e2e30;--accent:#9db8dc;
"""
    + "".join(f"--s{k}:{c};" for k, c in enumerate(SERIES_DARK))
    + """}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"PingFang TC","Noto Sans TC",sans-serif}
.wrap{max-width:1100px;margin:auto;padding:28px 20px 60px}
header{border-bottom:2px solid var(--accent);padding-bottom:14px;margin-bottom:22px}
header h1{margin:0;font-size:26px;letter-spacing:.06em;font-weight:600}
header p{margin:4px 0 0;color:var(--ink2);font-size:13px}
nav{position:sticky;top:0;z-index:5;background:var(--bg);display:flex;gap:6px;overflow-x:auto;padding:8px 0;margin-bottom:10px}
nav a{white-space:nowrap;color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:13px;background:var(--card)}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:20px;margin-bottom:18px}
h2{margin:0 0 14px;font-size:19px;font-weight:600;color:var(--accent)}h3{font-size:16px;margin:18px 0 8px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.kpi{border:1px solid var(--line);border-radius:8px;padding:12px}.kpi b{display:block;font-size:24px;font-variant-numeric:tabular-nums}.kpi span{color:var(--ink2);font-size:13px}
.muted,.src,small{color:var(--ink2)}small{display:block;font-size:12px}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{font-weight:500;color:var(--ink2);font-size:13px;white-space:nowrap}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.mono{font-family:ui-monospace,Menlo,monospace;font-size:13px}
section.internal{border-left:4px solid var(--accent)}section.internal h2 small{display:inline;margin-left:8px;font-size:12px;font-weight:400}.verdict{background:color-mix(in srgb,var(--accent) 8%,transparent);padding:10px 14px;border-radius:6px;font-size:14px}
.exit{display:inline-block;margin-left:6px;font-size:12px;font-weight:400;color:var(--critical);border:1px solid var(--critical);border-radius:4px;padding:0 5px;white-space:nowrap}.exitnote{color:var(--critical)!important}.exitmark{font-style:normal;color:var(--critical);margin-left:2px}.cmpwrap{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:12px}.cmp{width:100%;border-collapse:collapse}.cmp th,.cmp td{padding:6px 8px;border-bottom:1px solid #e5e7eb;text-align:left;font-size:14px}.cmp td.num{text-align:right;white-space:nowrap}.cmpgone{border:1px solid var(--critical);border-radius:8px;padding:8px 12px}.cmpgone h4{margin:0 0 6px;display:flex;justify-content:space-between;color:var(--critical)}.cmpgone ul{list-style:none;padding:0;margin:0}.cmpgone li{display:flex;justify-content:space-between;gap:8px;font-size:13px;padding:2px 0}.cmpgone li span{color:var(--ink2)}.cell li .after{flex-basis:100%;display:flex;justify-content:flex-end;align-items:baseline;gap:4px;color:var(--critical);font-size:12px;margin-top:-2px}.after b{font-variant-numeric:tabular-nums}.after small{color:var(--critical)}.yrh{margin:14px 0 6px;font-size:15px}.yr td.yrs{white-space:nowrap}.yr td.why{color:var(--ink2);font-size:13px}.appendix{display:none}.appendix td{font-size:11px}.appendix td:nth-child(-n+2),.appendix th:nth-child(-n+2){white-space:nowrap}.cell li.nil{opacity:.45}.srcs{margin-top:6px;font-size:12px}.srcs summary{color:var(--accent);cursor:pointer}.srcs dl{margin:6px 0 0}.srcs dt{font-weight:600;margin-top:6px}.srcs dd{margin:2px 0 0 10px;color:var(--ink2)}
.endo{font-size:12px;color:var(--accent);margin-top:2px}.advnote{font-size:12px;font-weight:600;color:var(--accent);margin-top:4px;padding:2px 6px;border-left:3px solid var(--accent)}
.note .badge{color:var(--accent);border-color:var(--accent)}
.alerts{list-style:none;padding:0;margin:0}.alert{display:flex;gap:10px;padding:8px 0;border-bottom:1px solid var(--line)}
.alert div{display:flex;flex-direction:column}.alert div span{color:var(--ink2);font-size:13px}
.badge,.light{flex:none;font-size:12px;border-radius:4px;padding:1px 6px;height:fit-content;white-space:nowrap;border:1px solid}
.critical .badge,.light.critical{color:var(--critical);border-color:var(--critical)}.serious .badge{color:var(--serious);border-color:var(--serious)}
.warning .badge,.light.warning{color:#b07d00;border-color:var(--warning)}.neutral .badge,.light.neutral{color:var(--ink2);border-color:var(--neutral)}.light.good{color:var(--good);border-color:var(--good)}
.notice{background:color-mix(in srgb,var(--neutral) 12%,transparent);padding:8px 12px;border-radius:6px;font-size:13px}
.grid9{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.cell{border:1px solid var(--line);border-radius:8px;padding:10px 12px}.cell h4{margin:0 0 6px;font-size:15px}.cell h4 small{display:inline;margin-left:6px}
.cell ul{list-style:none;padding:0;margin:0}.cell li{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px;padding:3px 0;border-top:1px dashed var(--line);font-size:13px}
.iname{flex:1}.ival{font-variant-numeric:tabular-nums;font-weight:600}.ival small{display:inline;margin-left:2px;font-weight:400}.src{width:100%;font-size:11px}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;margin-bottom:6px}.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px}
.chartbox{position:relative}svg{width:100%;height:auto;display:block}.gl{stroke:var(--line)}.ax{fill:var(--ink2);font-size:11px}
"""
    + "".join(
        f".s{k}{{fill:var(--s{k});background:var(--s{k})}}"
        for k in range(len(SERIES_LIGHT))
    )
    + """
.hit{fill:transparent}.hit:hover{fill:color-mix(in srgb,var(--ink) 6%,transparent)}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--bg);font-size:12px;padding:4px 8px;border-radius:4px;white-space:nowrap}
details{margin-top:10px}summary{cursor:pointer;color:var(--accent);font-size:14px}
.cal{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.mon{border:1px solid var(--line);border-radius:8px;padding:8px 10px}.mon.empty{opacity:.55}
.mon h4{margin:0;display:flex;justify-content:space-between;font-size:14px}.mon ul{list-style:none;padding:0;margin:4px 0 0}.mon li{display:flex;justify-content:space-between;gap:6px;font-size:12px}.mon li span{color:var(--ink2)}
footer{color:var(--ink2);font-size:12px;text-align:center;line-height:1.8}
@media screen and (max-width:760px){.grid9{grid-template-columns:1fr}.cmpwrap{grid-template-columns:1fr}.cal{grid-template-columns:repeat(2,1fr)}
table.pol thead{display:none}table.pol tr{display:block;border:1px solid var(--line);border-radius:8px;margin-bottom:10px;padding:6px 10px}
table.pol td{display:flex;justify-content:space-between;gap:10px;border:0;padding:3px 0}table.pol td::before{content:attr(data-l);color:var(--ink2);font-size:12px;flex:none}
table.pol td.prod{flex-direction:column}table.pol td.prod::before{margin-bottom:2px}.wrap{padding:18px 12px 40px}section{padding:14px}}
@media print{nav{display:none}#exitcmp{break-before:page}#grid{break-before:page;break-inside:avoid;padding:10px 12px}#grid h2{margin-bottom:4px}#grid h3{margin:2px 0 6px}.grid9{gap:6px}.cell{padding:6px 8px;break-inside:avoid}.cell h4{font-size:14px;margin-bottom:2px}.cell li{font-size:13px;padding:2px 0;line-height:1.4}.cell .light{font-size:10px;padding:0 4px}#trend,#cal{break-inside:avoid}#cal{break-before:page}.cal{break-inside:avoid}.appendix{display:block;break-before:page}.srcs{display:none}body{background:#fff}.cell,.mon,tr,.kpi,.alert{break-inside:avoid}h2,h3{break-after:avoid}.tip{display:none}}
"""
)

JS = """
document.querySelectorAll('.chartbox').forEach(box=>{const tip=box.querySelector('.tip');
box.addEventListener('pointermove',e=>{const t=e.target.dataset&&e.target.dataset.tip;if(!t){tip.hidden=true;return}
const r=box.getBoundingClientRect();tip.textContent=t;tip.hidden=false;
tip.style.left=Math.min(e.clientX-r.left+12,r.width-tip.offsetWidth)+'px';tip.style.top=(e.clientY-r.top-34)+'px'});
box.addEventListener('pointerleave',()=>tip.hidden=true)});
"""


def build(data, std, policies, today):
    year = this_roc_year(today)
    members = data["members"]
    alerts = alerts_for(policies, members, year)
    total_now = sum(p.premium_in(year) for p in policies)
    contracts = {p.policy_no or id(p) for p in policies}
    paying = len({p.policy_no or id(p) for p in policies if p.premium_in(year) > 0})
    unsure = sum(1 for a in alerts if a[0] in ("critical", "serious"))
    member_blocks = [render_policy_table(policies, members, year)]
    grids = "".join(
        f"<h3>{esc(m['name'])}</h3>" + render_grid(policies, m, std) for m in members
    )
    exit_cmp = render_exit_compare(policies, year)
    pages = data.get("internal_pages", [])
    extra_nav = "".join(f"<a href=#ip{i}>{esc(pg['nav'])}</a>" for i, pg in enumerate(pages))
    extra_sections = "".join(
        f"<section id=ip{i} class=internal><h2>{esc(pg['title'])}<small>內部評估・客戶版不顯示</small></h2>{pg['html']}</section>"
        for i, pg in enumerate(pages))
    fx_note = "、".join(f"{k} {v}" for k, v in data.get("fx", {}).items())
    std_note = (
        "缺口標準為草案，尚未定案" if std.get("standards_status") == "草案" else ""
    )
    return f"""<!doctype html><html lang=zh-Hant><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><meta name=robots content=noindex>
<title>{esc(data['family'])}｜保單整理</title><style>{CSS}</style></head><body><div class=wrap>
<header><h1>{esc(data['family'])}　保單整理</h1>
<p>檢視日期 {today:%Y-%m-%d}（民國 {year} 年）｜保單諮詢顧問 {esc(data.get('advisor', ''))}</p></header>
<nav><a href=#sum>總覽</a><a href=#todo>待確認</a><a href=#list>保單總表</a><a href=#grid>保障九宮格</a>{'<a href=#exitcmp>解約前後</a>' if exit_cmp else ''}<a href=#trend>保費走勢</a><a href=#cal>繳費月曆</a>{extra_nav}</nav>
<section id=sum><h2>總覽</h2><div class=kpis>
<div class=kpi><b>{money(total_now)}</b><span>今年全家年繳保費（元）</span></div>
<div class=kpi><b>{len(contracts)}</b><span>保單總數（{len(policies)} 項主附約）</span></div>
<div class=kpi><b>{paying}</b><span>今年仍在繳費的保單</span></div>
<div class=kpi><b>{unsure}</b><span>需要確認的事項</span></div></div></section>
<section id=todo><h2>待確認事項</h2>{render_alerts(alerts)}</section>
{extra_sections}
<section id=list><h2>家庭保單總表</h2>{''.join(member_blocks)}</section>
<section id=grid><h2>保障九宮格</h2>{grids}</section>
{f'<section id=exitcmp><h2>解約前後對比</h2>{exit_cmp}</section>' if exit_cmp else ''}
<section id=trend><h2>未來 {PROJECTION_YEARS} 年家庭年繳保費</h2>{render_chart(policies, members, year)}</section>
<section id=cal><h2>{year} 年繳費月曆</h2>{render_calendar(policies, members, year)}</section>
<footer>以上內容僅供參考，詳細內容以保單條款為準。<br>{('外幣保費以匯率 ' + esc(fx_note) + ' 換算台幣。') if fx_note else ''}{std_note}</footer>
</div><script>{JS}</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("-o", "--out")
    ap.add_argument("--today", help="YYYY-MM-DD，模擬檢視日期")
    ap.add_argument("--pdf", action="store_true", help="另外把客戶版轉成 A4 PDF")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    raw = json.loads(Path(a.json).read_text(encoding="utf-8"))
    errors, warns = check.run(raw, json.loads((HERE / "standards.json").read_text(encoding="utf-8")))
    check.report(errors, warns)
    if errors:
        sys.exit("有 ❌ 錯誤，沒有產出。改好 policies.json 再跑一次。")
    data, std, policies = load(a.json)
    std["hide_slots"] = data.get("hide_slots", [])
    out = (
        Path(a.out)
        if a.out
        else Path(a.json).with_name(f"{data['family']}_保單整理.html")
    )
    out.write_text(build(data, std, policies, today), encoding="utf-8")
    print(out)
    for pol in policies:
        pol.d.pop("advisor_note", None)
        pol.d.pop("flags", None)
    client_out = out.with_name(out.stem + "_客戶版.html")
    data = {**data, "internal_pages": []}
    client_out.write_text(build(data, std, policies, today), encoding="utf-8")
    print(client_out)
    if a.pdf:
        pdf = client_out.with_suffix(".pdf")
        if pdf.exists():
            shutil.copy2(pdf, pdf.with_name(pdf.stem + ".bak.pdf"))
            print(f"舊 PDF 備份：{pdf.stem}.bak.pdf")
        subprocess.run(["node", str(HERE / "to_pdf.js"), str(client_out), str(pdf)], check=True)
        raw_pdf = pdf.read_bytes()
        pages = raw_pdf.count(b"/Type /Page") - raw_pdf.count(b"/Type /Pages")
        print(f"PDF {pages} 頁")


if __name__ == "__main__":
    main()
