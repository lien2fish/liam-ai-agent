"""全球金錢頻道：PPT 風格 16:9 投影片影片（只有旁白，沒有角色）。

每句台詞一頁：頁面從右推入、元素依序飛入、長條長出來、利率數字配上升箭頭彈出，
底部有頁碼與進度條。版面種類：title／rate／stat／bars／calendar／end。

用法：python3 finance_shorts/slides.py mw-01-zh [--render]
"""

import itertools
import math
import json
import re
import pathlib
import shutil
import subprocess
import sys

from build import (
    GAP,
    clone,
    HF,
    hf_render,
    REPO,
    ROOT,
    SCRIPTS,
    esc,
    fade_out,
    fit,
    scene_bounds,
    timeline,
)

W, H = 1920, 1080
BRAND = {"zh": "金錢怪物", "en": "Money Around the World"}
NOTE = {
    "zh": "資訊整理，非投資建議",
    "en": "For information only, not financial advice",
}

CSS = """
html, body, #root { width: 1920px; height: 1080px; }
#bg { background: radial-gradient(120% 90% at 20% 0%, #16294a 0%, #0b1426 55%, #070d1a 100%); }
#grid { position: absolute; inset: 0; opacity: 0.08;
  background-image: linear-gradient(#9fb3d1 1px, transparent 1px), linear-gradient(90deg, #9fb3d1 1px, transparent 1px);
  background-size: 96px 96px; }
.brand { position: absolute; left: 64px; top: 48px; font-size: 30px; color: var(--gold); letter-spacing: 0.12em; text-shadow: 0 2px 8px rgba(0,0,0,0.95); }
.disc { position: absolute; right: 64px; top: 52px; font-size: 22px; color: rgba(243,241,234,0.88); text-shadow: 0 1px 4px rgba(0,0,0,0.9); }
.pg { position: absolute; right: 64px; bottom: 34px; font-size: 24px; color: var(--dim); }
.prog { position: absolute; left: 0; bottom: 0; height: 8px; width: 1920px; background: var(--gold); transform-origin: left center; }
.sub2 { position: absolute; left: 50%; bottom: 74px; transform: translateX(-50%); width: max-content; max-width: 1560px;
  padding: 10px 30px; border-radius: 18px; background: rgba(7, 13, 26, 0.75); color: var(--ink);
  font-size: 42px; line-height: 1.35; text-align: center; text-wrap: balance; }
.h1 { position: absolute; left: 0; right: 0; text-align: center; color: var(--ink); font-weight: 800; }
.chip { position: absolute; padding: 8px 26px; border-radius: 999px; border: 3px solid var(--gold); color: var(--gold); font-size: 40px; }
.bank { position: absolute; left: 160px; top: 300px; font-size: 76px; font-weight: 800; color: var(--ink); }
.rate { position: absolute; left: 960px; top: 330px; font-size: 190px; font-weight: 800; color: var(--gold); white-space: nowrap; }
.rnote { position: absolute; left: 160px; top: 640px; font-size: 48px; color: var(--ink); }
.arrow { position: absolute; color: var(--warn); }
.card { position: absolute; border-radius: 30px; background: rgba(255,255,255,0.06); border: 3px solid var(--panel-line); }
.bl { position: absolute; left: 220px; font-size: 46px; color: var(--ink); }
.btrack { position: absolute; left: 480px; width: 1000px; height: 64px; border-radius: 32px; background: rgba(255,255,255,0.06); }
.bfill { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 32px; transform-origin: left center; }
.bv { position: absolute; font-size: 42px; color: var(--ink); }
.bgw { position: absolute; inset: 0; overflow: hidden; }
.vclip { position: absolute; inset: 0; width: 1920px; height: 1080px; object-fit: cover; }
.vshade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.85) 100%); }
.callout { position: absolute; left: 96px; bottom: 210px; padding: 18px 34px 22px; border-radius: 18px;
  background: rgba(7,13,26,0.82); border-left: 10px solid var(--gold); white-space: nowrap; }
.ctag, .cbig, .cnote { display: block; position: relative; }
.ctag { font-size: 34px; line-height: 1.4; color: var(--gold); font-weight: 700; }
.cbig { font-size: 120px; line-height: 1.25; margin: 4px 0; font-weight: 800; color: #ffd400; }
.cnote { font-size: 30px; line-height: 1.4; color: var(--ink); margin-top: 6px; }
.bgw img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transform-origin: 60% 40%; }
.shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(5,10,20,0.66) 0%, rgba(5,10,20,0.60) 45%, rgba(5,10,20,0.86) 100%); }
.sin .h1, .sin .bank, .sin .rate, .sin .rnote, .sin .bl, .sin .bv { text-shadow: 0 4px 18px rgba(0,0,0,0.85), 0 1px 3px rgba(0,0,0,0.9); }
.card { background: rgba(7,13,26,0.70) !important; }
.btrack { background: rgba(7,13,26,0.65) !important; }
"""


def fit(text, width, cap):
    """字級：英數字約半個中文字寬，否則英文標題會被縮得太小。"""
    longest = max(sum(0.55 if c.isascii() else 1 for c in t) for t in text.split("\n"))
    return min(cap, int(width / max(longest, 1)))


def card_lines(text):
    """卡片長句在標點（或 \\n）後斷成最多三行：最長那行越短越好，但不留兩三個字的孤行。回傳（各行, 最長行字寬）。"""
    w = lambda t: sum(0.55 if c.isascii() else 1 for c in t)
    segs = re.findall(r"[^，；、：｜→～\n]+[，；、：｜→～\n]*", text) or [text]
    best = None
    for k in range(1, min(3, len(segs)) + 1):
        for cuts in itertools.combinations(range(1, len(segs)), k - 1):
            edges = (0, *cuts, len(segs))
            parts = [
                "".join(segs[a:b]).strip().rstrip("｜").strip()
                for a, b in zip(edges, edges[1:])
            ]
            longest = max(w(p) for p in parts)
            cost = longest + sum(4 for p in parts if w(p) < 4)
            if best is None or cost < best[2]:
                best = (parts, longest, cost)
    return best[:2]


def sub_lines(text):
    """字幕放得下就一行；放不下在最靠近中間的標點後斷行，不從詞中間切開。"""
    if fit(text, 1400, 42) >= 42:
        return f'<span style="white-space: nowrap">{esc(text)}</span>'
    cuts = [i + 1 for i, c in enumerate(text[:-1]) if c in "，；：、。"]
    if not cuts:
        return esc(text)
    mid = min(cuts, key=lambda i: abs(i - len(text) / 2))
    return f"{esc(text[:mid])}<br>{esc(text[mid:])}"


# 維持不動用橫向箭頭：上升箭頭會讓觀眾以為也升息了（10-19 台灣央行那頁差點這樣發出去）
FLAT = (
    '<svg viewBox="0 0 100 100" width="100%" height="100%"><g fill="none" stroke="currentColor" stroke-width="12" '
    'stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="50" x2="86" y2="50"/><polyline points="58,22 88,50 58,78"/></g></svg>'
)
BELL = (
    '<svg viewBox="0 0 100 100" width="100%" height="100%"><g fill="none" stroke="currentColor" stroke-width="8" stroke-linejoin="round">'
    '<path d="M50 14 C30 14 26 32 26 46 L26 64 L16 76 L84 76 L74 64 L74 46 C74 32 70 14 50 14 Z"/><path d="M40 84 C42 92 58 92 60 84"/></g></svg>'
)
ARROW = (
    '<svg viewBox="0 0 100 100" width="100%" height="100%"><g fill="none" stroke="currentColor" stroke-width="12" '
    'stroke-linecap="round" stroke-linejoin="round"><line x1="50" y1="88" x2="50" y2="14"/><polyline points="18,44 50,12 82,44"/></g></svg>'
)


def enter(sel, at, dx=0, dy=40, d=0.45, ease="power3.out"):
    return f'tl.fromTo("{sel}", {{ autoAlpha: 0, x: {dx}, y: {dy} }}, {{ autoAlpha: 1, x: 0, y: 0, duration: {d}, ease: "{ease}" }}, {at:.3f});'


def slide(ln, n, total_pages, lang):
    sc, i, t0 = ln["screen"], ln["i"], ln["start"]
    sid = f"p{i}"
    b, js = [], []
    k = sc["kind"]
    if k == "title":
        b += [
            f'<div class="h1" id="{sid}-h" style="top: 360px; font-size: {fit(sc["head"], 1600, 120)}px">{esc(sc["head"])}</div>',
            f'<div class="h1" id="{sid}-s" style="top: 560px; font-size: 46px; font-weight: 600; color: var(--gold)">{esc(sc["sub"])}</div>',
        ]
        if sc.get("arrow", True):
            b.append(
                f'<div class="arrow" id="{sid}-a" style="left: 1580px; top: 180px; width: 150px; height: 150px">{ARROW}</div>'
            )
        js += [
            f'tl.fromTo("#{sid}-h", {{ autoAlpha: 0, scale: 0.85 }}, {{ autoAlpha: 1, scale: 1, duration: 0.6, ease: "back.out(1.6)" }}, {t0:.3f});',
            enter(f"#{sid}-s", t0 + 0.6),
        ]
        if sc.get("arrow", True):
            js.append(enter(f"#{sid}-a", t0 + 0.9, 0, 80, 0.5, "back.out(2)"))
    elif k == "rate":
        b += [
            f'<div class="bank" id="{sid}-b" style="font-size: {fit(sc["bank"], 640, 76)}px">{esc(sc["bank"])}</div>',
            f'<div class="chip" id="{sid}-d" style="left: 160px; top: 430px">{esc(sc["date"])}</div>',
            f'<div class="rate" id="{sid}-r" style="font-size: {min(190, int(880 / max(1, len(sc["rate"]) * 0.58)))}px{"; color: var(--ink)" if sc.get("held") else ""}">{esc(sc["rate"])}</div>',
            f'<div class="arrow" id="{sid}-a" style="left: 860px; top: 380px; width: 110px; height: 110px{"; color: var(--dim)" if sc.get("held") else ""}">{FLAT if sc.get("held") else ARROW}</div>',
            f'<div class="rnote" id="{sid}-n">{esc(sc["note"])}</div>',
        ]
        js += [
            enter(f"#{sid}-b", t0, -80, 0),
            enter(f"#{sid}-d", t0 + 0.3, -60, 0),
            f'tl.fromTo("#{sid}-r", {{ autoAlpha: 0, scale: 0.6 }}, {{ autoAlpha: 1, scale: 1, duration: 0.6, ease: "back.out(1.8)" }}, {t0 + 0.7:.3f});',
            enter(f"#{sid}-a", t0 + 1.1, 0, 70, 0.5, "back.out(2)"),
            enter(f"#{sid}-n", t0 + 1.6),
        ]
    elif k == "stat":
        b += [
            f'<div class="h1" id="{sid}-h" style="top: 170px; font-size: 54px; line-height: 1.2; color: var(--gold)">{esc(sc["head"])}</div>',
            f'<div class="h1" id="{sid}-big" style="top: 300px; font-size: 220px; line-height: 1.3; color: var(--warn)">{esc(sc["big"])}</div>',
            f'<div class="h1" id="{sid}-n" style="top: 640px; font-size: 48px; line-height: 1.2; font-weight: 600">{esc(sc["note"])}</div>',
        ]
        js += [
            enter(f"#{sid}-h", t0),
            f'tl.fromTo("#{sid}-big", {{ autoAlpha: 0, scale: 0.5 }}, {{ autoAlpha: 1, scale: 1, duration: 0.7, ease: "back.out(1.8)" }}, {t0 + 0.4:.3f});',
            enter(f"#{sid}-n", t0 + 1.3),
        ]
    elif k == "bars":
        vmax = max(float(x["v"]) for x in sc["bars"])
        colors = ["var(--warn)", "var(--gold)", "var(--ok)", "#7abee2"]
        step = max(0.35, (ln["dur"] - 1.0) / len(sc["bars"]))
        b.append(
            f'<div class="h1" id="{sid}-h" style="top: 170px; font-size: 54px; color: var(--gold)">{esc(sc["head"])}</div>'
        )
        js.append(enter(f"#{sid}-h", t0))
        # 超過 5 列就縮小間距，最後一列停在 y=800（底端 864），兩行字幕上緣約 873 也不會壓到
        gap = 140 if len(sc["bars"]) <= 5 else (800 - 300) // (len(sc["bars"]) - 1)
        # 11-30 Lien：pf-01 04:03「各戶消費比例」被長條蓋掉——長條起點跟著最長標籤往右推（最多到 760），再不夠才縮標籤字
        lw = max(
            sum(0.55 if c.isascii() else 1 for c in x["label"]) for x in sc["bars"]
        )
        tl_x = min(760, max(480, 220 + int(lw * 46) + 40))
        lfs = min(46, int((tl_x - 40 - 220) / max(lw, 1)))
        tw = 1480 - tl_x
        for j, x in enumerate(sc["bars"]):
            y = 300 + j * gap
            pct = float(x["v"]) / vmax * 100
            b += [
                f'<div class="bl" id="{sid}-l{j}" style="top: {y + 4 + (46 - lfs) // 2}px; font-size: {lfs}px">{esc(x["label"])}</div>',
                f'<div class="btrack" id="{sid}-t{j}" style="top: {y}px; left: {tl_x}px; width: {tw}px"><div class="bfill" id="{sid}-f{j}" style="right: {100 - pct:.2f}%; background: {colors[j % 4]}"></div></div>',
                f'<div class="bv" id="{sid}-v{j}" style="top: {y + 6}px; left: {tl_x + tw * pct / 100 + 24:.0f}px">{esc(x["show"])}</div>',
            ]
            at = t0 + 0.4 + j * step
            js += [
                enter(f"#{sid}-l{j}", at, -40, 0, 0.3),
                enter(f"#{sid}-t{j}", at, 0, 0, 0.2),
                f'tl.fromTo("#{sid}-f{j}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.7, ease: "power2.out" }}, {at + 0.1:.3f});',
                enter(f"#{sid}-v{j}", at + 0.6, 0, 0, 0.3),
            ]
    elif k == "calendar":
        b.append(
            f'<div class="h1" id="{sid}-h" style="top: 180px; font-size: 64px; color: var(--gold)">{esc(sc["head"])}</div>'
        )
        js.append(enter(f"#{sid}-h", t0))
        cnt = len(sc["items"])
        w = min(640, (1760 - (cnt - 1) * 80) // cnt)
        x0 = (1920 - cnt * w - (cnt - 1) * 80) // 2
        # 11-25 Lien：長句硬塞一行會縮到 20 幾 px 看不清——整頁改成最多三行、字放大，卡片加高
        # 在標點或 \\n 後斷行（不把「例外」拆成兩行），整頁用同一個字級
        wrap = any(fit(x["what"], w - 40, 50) < 44 for x in sc["items"])
        if wrap:
            lines = [card_lines(x["what"]) for x in sc["items"]]
            fs = min(56, min(int((w - 40) / longest) for _, longest in lines))
            texts = ["<br>".join(esc(p) for p in parts) for parts, _ in lines]
        for j, x in enumerate(sc["items"]):
            left = x0 + j * (w + 80)
            if wrap:
                what = f"left: {left + 20}px; right: auto; width: {w - 40}px; top: 500px; font-size: {fs}px; font-weight: 600; line-height: 1.25; white-space: nowrap"
            else:
                what = f'left: {left}px; right: auto; width: {w}px; top: 540px; font-size: {fit(x["what"], w - 40, 50)}px; font-weight: 600'
            b += [
                f'<div class="card" id="{sid}-c{j}" style="left: {left}px; top: 320px; width: {w}px; height: {420 if wrap else 360}px"></div>',
                f'<div class="h1" id="{sid}-cd{j}" style="left: {left}px; right: auto; width: {w}px; top: {360 if wrap else 380}px; font-size: 96px; color: var(--gold)">{esc(x["date"])}</div>',
                f'<div class="h1" id="{sid}-cw{j}" style="{what}">{texts[j] if wrap else esc(x["what"])}</div>',
            ]
            at = t0 + ln["card_at"][j] if ln.get("card_at") else t0 + 0.5 + j * 1.2
            if at + 0.85 > ln["s1"] - 0.3:
                sys.exit(
                    f"❌ 第{i}句 calendar 第{j + 1}張卡來不及播完：旁白要把每張卡唸出來，再設 card_at 與 hold"
                )
            js += [
                enter(f"#{sid}-c{j}", at, 0, 60, 0.5, "back.out(1.4)"),
                enter(f"#{sid}-cd{j}", at + 0.2),
                enter(f"#{sid}-cw{j}", at + 0.4),
            ]
    elif k == "split":
        # 12-23 jp-02：同一筆錢怎麼拆（例：同樣月付，本金／利息各占多少）。每列總長一樣，區塊依數值分寬
        rows = sc["rows"]
        if not rows or len(rows) > (2 if sc.get("foot") else 3):
            sys.exit(f"❌ 第{i}句 split 最多 3 列（有 foot 時 2 列），不然會壓到字幕")
        deadline = ln["s1"] - 0.3
        b.append(
            f'<div class="h1" id="{sid}-h" style="top: 170px; font-size: {fit(sc["head"], 1600, 58)}px; color: var(--gold)">{esc(sc["head"])}</div>'
        )
        js.append(enter(f"#{sid}-h", t0))
        colors = ["#4f8fd6", "var(--warn)", "var(--ok)", "var(--gold)"]
        step = max(0.6, (ln["dur"] - 1.6) / len(rows))
        gap = 210 if len(rows) <= 2 else 170
        for j, r in enumerate(rows):
            y = 330 + j * gap
            vals = [float(p["v"]) for p in r["parts"]]
            if min(vals) < 0 or sum(vals) <= 0:
                sys.exit(f"❌ 第{i}句 split 第{j + 1}列數值要 ≥0 且總和 >0")
            at = t0 + 0.5 + j * step
            b.append(
                f'<div class="bl" id="{sid}-l{j}" style="top: {y + 22}px; left: 160px; font-size: {fit(r["label"], 300, 46)}px">{esc(r["label"])}</div>'
            )
            js.append(enter(f"#{sid}-l{j}", at, -40, 0, 0.3))
            x = 500
            for m, (p, v) in enumerate(zip(r["parts"], vals)):
                w = max(1, round(1260 * v / sum(vals)) - 6)
                text = f'{p["name"]} {p["show"]}'.strip()
                fs = fit(text, w - 32, 46) if w > 32 else 0
                if fs < 28:  # 太窄就不放字，免得溢出
                    text, fs = "", 0
                b.append(
                    f'<div id="{sid}-s{j}_{m}" style="position: absolute; left: {x:.0f}px; top: {y}px; width: {w}px; height: 110px; '
                    f"border-radius: 14px; background: {colors[m % 4]}; color: #fff; font-weight: 800; white-space: nowrap; overflow: hidden; "
                    f'font-size: {fs}px; display: flex; align-items: center; justify-content: center; transform-origin: left center">{esc(text)}</div>'
                )
                done = at + 0.15 + m * 0.35
                if done + 0.5 > deadline:
                    sys.exit(
                        f"❌ 第{i}句 split 第{j + 1}列第{m + 1}塊來不及播完，旁白要更長或減少列數"
                    )
                js.append(
                    f'tl.fromTo("#{sid}-s{j}_{m}", {{ autoAlpha: 0, scaleX: 0 }}, {{ autoAlpha: 1, scaleX: 1, duration: 0.5, ease: "power2.out" }}, {done:.3f});'
                )
                x += w + 6
        if sc.get("foot"):
            ft = t0 + 0.5 + len(rows) * step
            if ft + 0.45 > deadline:
                sys.exit(f"❌ 第{i}句 split 底部說明來不及播完")
            b.append(
                f'<div class="h1" id="{sid}-ft" style="top: {330 + len(rows) * gap - 40}px; line-height: 1.2; font-size: {fit(sc["foot"], 1500, 52)}px; color: var(--warn)">{esc(sc["foot"])}</div>'
            )
            js.append(enter(f"#{sid}-ft", ft, 0, 20))
    elif k == "timeline":
        # 12-23 jp-02：日期時間軸，節點依旁白逐個亮起（card_at 可指定每個節點秒數，要遞增）
        items = sc["items"]
        cnt = len(items)
        if not cnt:
            sys.exit(f"❌ 第{i}句 timeline 沒有節點")
        deadline = ln["s1"] - 0.3
        b.append(
            f'<div class="h1" id="{sid}-h" style="top: 170px; font-size: {fit(sc["head"], 1600, 58)}px; color: var(--gold)">{esc(sc["head"])}</div>'
        )
        js.append(enter(f"#{sid}-h", t0))
        xs = [960] if cnt == 1 else [260 + 1400 * j / (cnt - 1) for j in range(cnt)]
        w = 600 if cnt == 1 else min(420, 1400 // (cnt - 1) - 20)
        if ln.get("card_at"):
            ats = ln["card_at"]
            if (
                len(ats) != cnt
                or ats[0] < 0
                or any(p >= q for p, q in zip(ats, ats[1:]))
            ):
                sys.exit(f"❌ 第{i}句 timeline 的 card_at 要跟節點一樣多、不為負、遞增")
            ats = [t0 + a for a in ats]
        else:
            span = max(0.5, ln["dur"] - 2.0)
            ats = [
                t0 + 0.4 + (span * j / (cnt - 1) if cnt > 1 else 0) for j in range(cnt)
            ]
        if ats[-1] + 0.7 > deadline:
            sys.exit(
                f"❌ 第{i}句 timeline 最後一個節點來不及播完，旁白要更長或設 card_at"
            )
        if cnt > 1:
            b.append(
                f'<div id="{sid}-ln" style="position: absolute; left: {xs[0]:.0f}px; top: 497px; width: {xs[-1] - xs[0]:.0f}px; height: 6px; background: var(--gold); transform-origin: left center"></div>'
            )
            # 軸線跟著節點一段一段畫，畫到哪亮到哪
            for j in range(cnt - 1):
                js.append(
                    f'tl.fromTo("#{sid}-ln", {{ scaleX: {j / (cnt - 1):.4f} }}, {{ scaleX: {(j + 1) / (cnt - 1):.4f}, duration: {max(0.2, ats[j + 1] - ats[j]):.3f}, ease: "none", immediateRender: false }}, {ats[j]:.3f});'
                )
            js.append(f'tl.set("#{sid}-ln", {{ scaleX: 0 }}, {t0:.3f});')
        for j, (x, it, at) in enumerate(zip(xs, items, ats)):
            fs = fit(it["date"], w, 56)
            if fs < 30:
                sys.exit(
                    f"❌ 第{i}句 timeline 日期「{it['date']}」太長，節點太多放不下"
                )
            b += [
                f'<div id="{sid}-d{j}" style="position: absolute; left: {x - 22:.0f}px; top: 478px; width: 44px; height: 44px; border-radius: 50%; '
                f'background: {"var(--warn)" if it.get("hot") else "var(--gold)"}; border: 6px solid #0b1424"></div>',
                f'<div class="h1" id="{sid}-t{j}" style="left: {x - w / 2:.0f}px; right: auto; width: {w}px; top: 370px; white-space: nowrap; font-size: {fs}px; color: var(--gold)">{esc(it["date"])}</div>',
                f'<div class="h1" id="{sid}-w{j}" style="left: {x - w / 2:.0f}px; right: auto; width: {w}px; top: 560px; font-size: {min(46, min(fit(p, w, 46) for p in it["what"].split(chr(10))))}px; font-weight: 600; line-height: 1.3">{esc(it["what"])}</div>',
            ]
            js += [
                f'tl.fromTo("#{sid}-d{j}", {{ autoAlpha: 0, scale: 0.3 }}, {{ autoAlpha: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, {at:.3f});',
                enter(f"#{sid}-t{j}", at + 0.1, 0, -30, 0.4),
                enter(f"#{sid}-w{j}", at + 0.25),
            ]
    elif k == "outro":
        # 片尾：大字＋頻道名＋會彈出的訂閱按鈕與鈴鐺
        b += [
            f'<div class="h1" id="{sid}-a" style="top: 250px; font-size: {fit(sc["a"], 1500, 130)}px">{esc(sc["a"])}</div>',
            f'<div class="h1" id="{sid}-b" style="top: 440px; font-size: 64px; color: var(--gold)">{esc(sc["b"])}</div>',
            f'<div id="{sid}-btn" style="position: absolute; left: 710px; top: 620px; width: 420px; height: 110px; border-radius: 22px; '
            f'background: #e53935; color: #fff; font-size: 48px; font-weight: 800; letter-spacing: 0.08em; display: flex; align-items: center; justify-content: center">{esc(sc["btn"])}</div>',
            f'<div id="{sid}-bell" style="position: absolute; left: 1160px; top: 630px; width: 90px; height: 90px; color: var(--gold)">{BELL}</div>',
        ]
        js += [
            f'tl.fromTo("#{sid}-a", {{ autoAlpha: 0, scale: 0.8 }}, {{ autoAlpha: 1, scale: 1, duration: 0.6, ease: "back.out(1.6)" }}, {t0:.3f});',
            enter(f"#{sid}-b", t0 + 0.5),
            f'tl.fromTo("#{sid}-btn", {{ autoAlpha: 0, scale: 0.4 }}, {{ autoAlpha: 1, scale: 1, duration: 0.5, ease: "back.out(2.2)" }}, {t0 + 1.0:.3f});',
            f'tl.fromTo("#{sid}-btn", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.35, ease: "sine.inOut", yoyo: true, repeat: 3 }}, {t0 + 1.6:.3f});',
            f'tl.fromTo("#{sid}-bell", {{ autoAlpha: 0, rotation: 0 }}, {{ autoAlpha: 1, rotation: 0, duration: 0.3 }}, {t0 + 1.4:.3f});',
            f'tl.fromTo("#{sid}-bell", {{ rotation: -18 }}, {{ rotation: 18, duration: 0.12, ease: "sine.inOut", yoyo: true, repeat: 7 }}, {t0 + 1.7:.3f});',
        ]
    elif k == "broll":
        # 窮奢極欲式：實拍片段滿版，只在左下角放一個小數字框，不蓋住畫面
        if sc.get("big"):
            b += [
                f'<div class="callout" id="{sid}-co">'
                + (
                    f'<span class="ctag" style="font-size: {fit(sc["tag"], 1400, 34)}px">{esc(sc["tag"])}</span>'
                    if sc.get("tag")
                    else ""
                )
                + f'<span class="cbig" style="font-size: {fit(sc["big"], 1400, 120)}px">{esc(sc["big"])}</span>'
                + (
                    f'<span class="cnote" style="font-size: {fit(sc["note"], 1400, 30)}px">{esc(sc["note"])}</span>'
                    if sc.get("note")
                    else ""
                )
                + "</div>"
            ]
            js.append(enter(f"#{sid}-co", t0 + 0.3, -40, 0, 0.45, "back.out(1.4)"))
    elif k == "end":
        b += [
            f'<div class="h1" id="{sid}-a" style="top: 320px; font-size: {fit(sc["a"], 1600, 80)}px">{esc(sc["a"])}</div>',
            f'<div class="h1" id="{sid}-b" style="top: 460px; font-size: {fit(sc["b"], 1600, 80)}px; color: var(--gold)">{esc(sc["b"])}</div>',
            f'<div class="h1" id="{sid}-c" style="top: 680px; font-size: 32px; font-weight: 500; color: var(--dim)">{esc(ln["caption"])}</div>',
        ]
        js += [
            enter(f"#{sid}-a", t0),
            enter(f"#{sid}-b", t0 + 0.5),
            enter(f"#{sid}-c", t0 + 1.0, 0, 20),
        ]

    if k != "end":
        b.append(
            f'<div class="sub2" id="{sid}-sub">{sub_lines(ln.get("sub", ln["text"]))}</div>'
        )
        js.append(
            f'tl.fromTo("#{sid}-sub", {{ autoAlpha: 0 }}, {{ autoAlpha: 1, duration: 0.15 }}, {t0:.3f});'
        )
    b.append(f'<div class="pg">{n} / {total_pages}</div>')

    s0, s1 = ln["s0"], ln["s1"]
    # 推入式轉場：整頁從右邊滑進來
    js.insert(
        0,
        (
            f'tl.fromTo("#{sid}-in", {{ autoAlpha: 0 }}, {{ autoAlpha: 1, duration: 0.2 }}, {s0:.3f});'
            if k == "broll"
            else f'tl.fromTo("#{sid}-in", {{ x: 160, autoAlpha: 0 }}, {{ x: 0, autoAlpha: 1, duration: 0.45, ease: "power3.out" }}, {s0:.3f});'
        ),
    )
    if ln is not None and s1 < 1e9:
        js += fade_out(f"#{sid}-in", s1 - 0.3, s1)
    bg = ""
    if ln.get("bg"):
        # 實景照片滿版＋緩慢推近（窮奢極欲式）；照片出處記在 shared/bg/credits.json
        bg = f'<div class="bgw" id="{sid}-bgw"><img id="{sid}-bgi" src="shared/bg/{ln["bg"]}.jpg" alt="" /><div class="shade"></div></div>'
        js += [
            f'tl.fromTo("#{sid}-bgw", {{ autoAlpha: 0 }}, {{ autoAlpha: 1, duration: 0.5, ease: "none" }}, {s0:.3f});',
            f'tl.fromTo("#{sid}-bgi", {{ scale: 1.0 }}, {{ scale: 1.1, duration: {s1 - s0:.3f}, ease: "none" }}, {s0:.3f});',
        ]
        js += fade_out(f"#{sid}-bgw", s1 - 0.3, s1)
    if ln.get("clips") or ln.get("pool"):
        bg = (
            '<div class="shade"></div>'
            if ln.get("dim")
            else '<div class="vshade"></div>'
        )
    html_ = (
        f'<section id="{sid}" class="clip" data-start="{s0:.3f}" data-duration="{s1 - s0:.3f}" data-track-index="{n + 1}">'
        + bg
        + f'<div class="sin" id="{sid}-in">'
        + "".join(b)
        + "</div></section>"
    )
    return html_, js


MAX_REUSE = 1.0  # 一支片裡，前面影片用過的素材最多占幾成。12-01 先只排序＋印比例；新來源接好後改 0.5 才開始擋（現況長片 54%、Shorts 75%，Shorts 自動開工規定不下載素材，太早擋會整輪失敗）


def blocked_clips():
    """全頻道停用的素材（片頭字卡、浮水印…），寫在 shared/broll/blocked.json。"""
    f = ROOT / "shared" / "broll" / "blocked.json"
    return set(json.loads(f.read_text())["clips"]) if f.exists() else set()


def published(ep_dir):
    """有上傳紀錄（youtube.json 或 shorts.json 寫了 video_id）才算用過；草稿、渲染失敗的不算。"""
    yt = ep_dir / "youtube.json"
    if yt.exists() and json.loads(yt.read_text()).get("video_id"):
        return True
    sh = ep_dir / "shorts.json"
    return sh.exists() and any(
        x.get("video_id") for x in json.loads(sh.read_text()).get("shorts", [])
    )


def clips_used_elsewhere(eid):
    """其他已上傳集數的 index.html 裡用過的 broll 片段。"""
    seen = set()
    for html in ROOT.glob("*/index.html"):
        if html.parent.name != eid and published(html.parent):
            seen |= set(
                re.findall(r'src="shared/(broll/[^"]+)\.mp4"', html.read_text())
            )
    return seen


def build(eid):
    ep = SCRIPTS["episodes"][eid]
    lang = ep.get(
        "ui", ep.get("lang", "zh")
    )  # 畫面文字語言；克隆英文旁白版用中文畫面＋中文字幕
    lines, total = timeline(eid)
    scene_bounds(lines, total, ep.get("gap", GAP))
    blocks, js = [], []
    for n, ln in enumerate(lines, 1):
        ln["caption"] = ep["caption"]
        h, j = slide(ln, n, len(lines), lang)
        blocks.append(h)
        js += j
    js.append(
        f'tl.fromTo(".prog", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {total}, ease: "none" }}, 0);'
    )
    # 素材池：句子只寫 pool（如 jp_res）時，依句長自動配片段——約 4 秒一刀（1.2 倍速後）、整支不重複
    reject = set(ep.get("reject", [])) | blocked_clips()
    seen = clips_used_elsewhere(eid)
    pools = {}
    for ln in lines:
        name = ln.get("pool")
        if name and name not in pools:
            files = sorted(
                f"broll/{f.stem}"
                for f in (ROOT / "shared" / "broll").glob(f"{name}_*.mp4")
            )
            pool = [
                c
                for c in ep.get("pool_extra", {}).get(name, []) + files
                if c not in reject
            ]
            # 12-01 Lien：別一直用前面影片用過的素材——沒用過的排前面，用過的墊後
            pools[name] = [c for c in pool if c not in seen] + [
                c for c in pool if c in seen
            ]
    cursor = {k: 0 for k in pools}
    for ln in lines:
        if ln.get("pool") and not ln.get("clips"):
            a, b_ = (0.0 if ln["i"] == 1 else ln["s0"]), ln["s1"]
            n = max(
                1, round((b_ - a) / ep.get("shot", 4.8))
            )  # shot：每刀秒數（渲染時間軸），es-01 起 3.0＝1.2 倍速後 2.5 秒
            n = max(
                n, math.ceil((b_ - a) / ep.get("clip_max", 7.9))
            )  # 每段素材最長能用幾秒（es-01 切成 4 秒半段）
            pool = pools[ln["pool"]]
            if not pool:
                sys.exit(
                    f"❌ 素材池 {ln['pool']} 是空的（全被 reject／停用清單排除），第 {ln['i']} 句沒有素材可用"
                )
            if cursor[ln["pool"]] + n > len(pool):
                print(f"  ⚠️ 素材池 {ln['pool']} 不夠用（{len(pool)} 段），開始重複")
            ln["clips"] = [pool[(cursor[ln["pool"]] + j) % len(pool)] for j in range(n)]
            cursor[ln["pool"]] += n
    # 11-24 Lien 定：同一段背景一支片最多出現 2 次，超過就停，先補素材或換池再渲染
    used = {}
    for ln in lines:
        for c in ln.get("clips") or []:
            used[c] = used.get(c, 0) + 1
    bad = sorted(c for c in used if c in blocked_clips())
    if bad:
        sys.exit(
            f"❌ 用到全頻道停用的素材（shared/broll/blocked.json）：{'、'.join(bad)}"
        )
    reused = sorted(c for c in used if c in seen)
    if used:
        shots = sum(
            k for c, k in used.items() if c.startswith("broll/")
        )  # 只算影片鏡頭，照片不算
        ratio = sum(used[c] for c in reused) / max(
            shots, 1
        )  # 依鏡頭次數算（Codex 12-01）
        print(
            f"  素材：{len(used)} 段、{shots} 個鏡頭，其中 {len(reused)} 段是前面影片用過的（占鏡頭 {ratio:.0%}）"
        )
        if ratio > ep.get("max_reuse", MAX_REUSE):
            sys.exit(
                "❌ 跟前面影片重複的素材太多（%.0f%%，上限 %.0f%%），先用 broll.py 補新素材：%s"
                % (
                    ratio * 100,
                    ep.get("max_reuse", MAX_REUSE) * 100,
                    "、".join(reused[:20]),
                )
            )
    over = {c: k for c, k in used.items() if k > ep.get("max_repeat", 2)}
    if over:
        sys.exit(
            "❌ 背景重複太多（上限 %d 次）：%s"
            % (ep.get("max_repeat", 2), "、".join(f"{c}×{k}" for c, k in over.items()))
        )
    # 實拍片段層（track 1）：每句的 clips 平均分配該句時間，一個接一個，約 4 秒一刀
    vids = []
    for ln in lines:
        clips = ln.get("clips") or []
        if not clips:
            continue
        a, b_ = (0.0 if ln["i"] == 1 else ln["s0"]), ln["s1"]
        step = (b_ - a) / len(clips)
        for j, c in enumerate(clips):
            cs, cid_ = a + j * step, f"c{ln['i']}_{j}"
            if c.startswith("bg/"):
                vids.append(
                    f'<img class="clip vclip" id="{cid_}" src="shared/{c}.jpg" data-start="{cs:.3f}" data-duration="{step:.3f}" data-track-index="1" alt="" />'
                )
                js.append(
                    f'tl.fromTo("#{cid_}", {{ scale: 1.0 }}, {{ scale: 1.08, duration: {step:.3f}, ease: "none" }}, {cs:.3f});'
                )
            else:
                src = ROOT / "shared" / f"{c}.mp4"
                have = float(
                    subprocess.run(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            "-show_entries",
                            "format=duration",
                            "-of",
                            "csv=p=0",
                            str(src),
                        ],
                        capture_output=True,
                        text=True,
                    ).stdout
                )
                if have + 0.05 < step:
                    raise SystemExit(
                        f"⛔ {c} 只有 {have:.1f} 秒，第 {ln['i']} 句要 {step:.1f} 秒，片段要剪長一點或多給一段"
                    )
                vids.append(
                    f'<video class="clip vclip" id="{cid_}" src="shared/{c}.mp4" muted data-volume="0" data-start="{cs:.3f}" data-duration="{step:.3f}" data-track-index="1"></video>'
                )
    bgm = ""
    if ep.get("bgm"):
        # 背景音樂墊底：窮奢極欲全片都有，音量約低人聲 20dB（10-21 實測）
        # 曲子比影片短就循環接上
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-stream_loop",
                "-1",
                "-i",
                str(pathlib.Path(ep["bgm"]["src"]).expanduser()),
                "-t",
                f"{total:.2f}",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "192k",
                str(ROOT / eid / "audio" / "bgm.mp3"),
            ],
            check=True,
        )
        bgm = f'<audio id="bgm" data-start="0" data-duration="{total}" data-volume="{ep["bgm"]["volume"]}" src="audio/bgm.mp3"></audio>'
    blocks = vids + blocks
    audio = "\n".join(
        f'<audio id="vo-{l["i"]}" data-start="{l["start"]:.3f}" data-duration="{l["dur"]:.3f}" src="audio/l{l["i"]}.mp3"></audio>'
        for l in lines
    )
    cid = eid.replace("-", "")
    page = f"""<!doctype html>
<html lang="{'zh-Hant' if lang == 'zh' else 'en'}" data-resolution="landscape">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>{esc(ep["title"])}</title>
<link rel="stylesheet" href="shared/brand.css" />
<style>{CSS}</style>
<script src="vendor/gsap.min.js"></script>
</head>
<body>
<div id="root" data-composition-id="{cid}" data-start="0" data-duration="{total}" data-fps="24" data-width="{W}" data-height="{H}">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0"><div id="grid"></div></div>
{chr(10).join(blocks)}
<div id="chrome" class="clip" data-start="0" data-duration="{total}" data-track-index="{len(lines) + 2}">
<div class="brand">{esc(BRAND[lang])}</div>
<div class="disc">{esc(ep.get("note", NOTE[lang]))}</div>
<div class="prog"></div>
</div>
{audio}
{bgm}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["{cid}"] = tl;
</script>
</body>
</html>
"""
    pdir = ROOT / eid
    (pdir / "index.html").write_text(page)
    (pdir / "meta.json").write_text(
        json.dumps({"id": eid, "name": ep["title"]}, ensure_ascii=False) + "\n"
    )
    shutil.copy(
        REPO / "hyperframes_trial/coldchain-03/hyperframes.json",
        pdir / "hyperframes.json",
    )
    for d in ("shared", "vendor"):
        if (pdir / d).exists():
            shutil.rmtree(pdir / d)
    shutil.copytree(
        ROOT / "shared",
        pdir / "shared",
        ignore=shutil.ignore_patterns("chars", "_candidates"),
        copy_function=clone,
    )
    shutil.copytree(
        REPO / "hyperframes_trial/vendor", pdir / "vendor", copy_function=clone
    )
    print(f"  {eid}：{len(lines)} 頁、{total:.1f} 秒")
    return pdir


def main():
    for eid in [a for a in sys.argv[1:] if not a.startswith("--")]:
        if (
            subprocess.run([sys.executable, str(ROOT / "verify.py"), eid]).returncode
            != 0
        ):
            raise SystemExit(f"⛔ {eid} 事實查核沒過，不產片")
        pdir = build(eid)
        if "--render" in sys.argv:
            subprocess.run(["npx", "--yes", HF, "check"], cwd=pdir, check=True)
            hf_render(pdir)
            from podcast_wide import speed_up

            speed_up(pdir, SCRIPTS["episodes"][eid])


if __name__ == "__main__":
    main()
