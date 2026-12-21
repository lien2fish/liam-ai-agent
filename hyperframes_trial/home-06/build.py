"""海鮮冷知識：冷凍蝦怎麼退冰。依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。事實與禁區見 事實表.md。
"""

import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = 0.35
LEAD = 0.15
TAIL = 1.8

CREDITS = json.load(open(os.path.join(HERE, "credits.json")))

CSS = """
@font-face { font-family: "PingFang TC"; src: local("PingFang TC"); }
:root { --ink:#fff9ea; --muted:#bad1d4; --gold:#efca87; --ice:#80e3d5; --warn:#ff9278; --rule:#49727a; }
* { margin:0; padding:0; box-sizing:border-box; }
html,body,#root { width:1080px; height:1920px; overflow:hidden; background:#04131d; }
body { font:600 48px/1.3 "PingFang TC",sans-serif; color:var(--ink); }
#root { position:relative; }
.clip,.stage { position:absolute; inset:0; }
#in-ask { clip-path:inset(0% 0% 0% 0%); }
.stage>* ,#head,#foot,.vnote { position:absolute; }
#bg { background:linear-gradient(153deg,#123941,#061d2a 46%,#04131d 78%); }
.glow { position:absolute; inset:-160px; background:radial-gradient(ellipse 52% 35% at 30% 28%,#24707488,transparent),linear-gradient(117deg,transparent 26%,#89e3db0d 30%,transparent 32%,#89e3db0a 36%,transparent 43%); }
.tides { position:absolute; top:810px; left:-200px; width:1500px; }
#head,#foot,.sub,#src { text-align:center; }
#head,#foot { width:100%; }
#head { top:100px; font-size:46px; color:var(--gold); letter-spacing:.06em; }
#head:before,#head:after { content:""; display:inline-block; width:112px; height:2px; background:#efca8780; vertical-align:middle; margin:0 36px; }
#foot { top:1830px; font-size:40px; color:var(--muted); letter-spacing:.14em; }
.sub { inset:1440px 50px auto; display:flex; justify-content:center; }
.sub span { padding:16px 24px; font-size:46px; line-height:1.4; background:#04131d; border-top:2px solid var(--rule); }
i { font-style:normal; color:var(--gold); }
.polar { border-top:3px solid var(--gold); }
.crop { overflow:hidden; }
.stage, .vclip, .vnote { opacity:0; visibility:hidden; }
#in-ask { opacity:1; visibility:visible; }
.crop img { width:100%; height:100%; display:block; object-fit:cover; }
.pc { text-align:center; font-size:26px; line-height:52px; font-weight:500; color:var(--muted); }
.note,.vnote { position:absolute; inset:24px 24px auto auto; background:#04131dec; padding:8px 18px; font-size:28px; }
#ap { top:209px; width:1080px; }
#ap .crop { height:740px; border-radius:0 0 240px 0; }
#ap img { object-position:50% 40%; }
.art { top:210px; width:100%; }
.art text { fill:var(--ink); font-size:54px; text-anchor:middle; }
.art .gold { fill:var(--gold); }
.art .mint { fill:var(--ice); }
.art .warn { fill:var(--warn); }
.art .small { font-size:34px; }
.label { left:78px; top:216px; font-size:32px; color:var(--muted); }
.word { width:100%; text-align:center; font-size:96px; color:var(--gold); }
.mid { top:1190px; font-size:72px; }
.warnw { color:var(--warn); }
.q3 { top:1010px; text-align:left; padding-left:82px; line-height:1.12; }
.q3 b { display:block; color:var(--ink); font-size:126px; }
.q4 { top:1282px; left:82px; font-size:60px; color:var(--muted); }
.stamp { top:1060px; left:302px; width:476px; border:5px solid; font-size:146px; }
.icon { width:96px; height:96px; flex:none; color:var(--ice); }
.bubbles { position:absolute; inset:0; width:100%; }
.chapters { position:absolute; top:1390px; left:316px; width:448px; display:flex; gap:12px; }
.chapters span { height:5px; flex:1; background:#45636b; border-radius:4px; }
.chapters:before,.chapters:after { content:""; position:absolute; top:-11px; width:206px; height:28px; opacity:.18; background:repeat-x center / 28px 28px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Cpath d='M0 14Q7 5 14 14T28 14' fill='none' stroke='%2380e3d5' stroke-width='4'/%3E%3C/svg%3E"); }
.chapters:before { right:480px; }
.chapters:after { left:480px; }
.chapters span.done { background:var(--gold); }

#ep { top:219px; width:900px; left:90px; border:0; }
#ep .crop { height:556px; border-radius:450px 450px 0 0 / 260px 260px 0 0; border-bottom:3px solid var(--gold); }
.chip2 { left:90px; width:900px; font-size:64px; display:flex; align-items:center; gap:32px; border-bottom:2px solid var(--rule); padding-bottom:22px; }
.chip2 i { margin-left:auto; }
#e1 { top:889px; } #e2 { top:1029px; } #e3 { top:1169px; }
#e3 .icon { color:var(--warn); }
#e3 i { color:var(--warn); }
#growth .germ, #go, #inner, #nope, #tap, #in-core .core { opacity:0; visibility:hidden; }
#src { left:24px; right:24px; top:1700px; font-size:25px; color:var(--muted); font-weight:500; line-height:1.55; }
"""


def credit(key):
    c = CREDITS[key]
    return f'Photo: {c["artist"]} / {c["license"]}'


def polar(pid, key, note="", at="{first}:0"):
    note = f'<div class="note">{note}</div>' if note else ""
    return (
        f'<div class="polar pop" id="{pid}" data-in="{at}"><div class="crop"><img src="assets/{key}.jpg" alt="" /></div>'
        f'{note}<div class="pc">{credit(key)}</div></div>'
    )


VIDEOS = {}
VNOTES = {}

# 等深線與微粒固定座標，跨程序取樣可重現。
TIDES = (
    '<svg class="tides" viewBox="0 0 1500 620" fill="none">'
    + "".join(
        f'<path d="M0 {120+i*20} C500 {620-i*9} 940 {i*14-210} 1500 {210+i*22}" stroke="#80e3d5" stroke-opacity=".09" stroke-width="2"/>'
        for i in range(12)
    )
    + "".join(
        f'<circle cx="{i*137%1500}" cy="{i*91%610}" r="{2+i%3}" fill="#80e3d5" opacity=".23"/>'
        for i in range(18)
    )
    + "</svg>"
)

BUBBLES = (
    '<svg class="bubbles" viewBox="0 0 1080 1920" fill="none" stroke="#80e3d5" stroke-width="2" opacity=".22">'
    + "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}"/>'
        for x, y, r in [
            (47, 760, 9),
            (63, 802, 4),
            (1012, 524, 7),
            (1030, 960, 11),
            (995, 1010, 4),
            (51, 1328, 6),
            (760, 1210, 5),
            (321, 688, 6),
        ]
    )
    + "</svg>"
)


ICONS = {
    "fridge": '<rect x="24" y="8" width="48" height="80" rx="7"/><path d="M24 36H72M33 18V27M33 46V62"/>',
    "water": '<path d="M10 50H86Q84 84 48 86Q12 84 10 50Z"/><path d="M34 12H62V52H34Z"/><path d="M34 20H62"/><path d="M20 64q7 -5 14 0t14 0t14 0t14 0"/>',
    "table": '<path d="M8 58H88M20 58V86M76 58V86"/><path d="M26 58Q26 30 48 30Q70 30 70 58"/><path d="M48 22V30"/>',
}


def icon(name, cross=False):
    mark = (
        (
            '<circle cx="79" cy="77" r="16" fill="#10232d" stroke="#ff9278"/>'
            '<path d="M73 71L85 83M85 71L73 83" stroke="#ff9278"/>'
        )
        if cross
        else ""
    )
    return (
        f'<svg class="icon {name}" viewBox="0 0 96 96" fill="none" stroke="currentColor" '
        f'stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{ICONS[name]}{mark}</svg>'
    )


def diagram(content):
    return f'<svg class="art" viewBox="0 0 1080 1140">{content}</svg><div class="label">示意圖</div>'


# 去殼蝦仁：以彎曲中心為原點的 C 形，開口朝右，尾扇在下方開口端。
def arc_point(r, deg):
    a = math.radians(deg)
    return round(r * math.cos(a), 1), round(r * math.sin(a), 1)


def shrimp(x, y, s, cls="", core=False):
    (x0, y0), (x1, y1) = arc_point(92, -48), arc_point(90, 30)
    body = f"M{x0} {y0}A92 92 0 1 0 {x1} {y1}"
    segs = "".join(
        f'<path d="M{arc_point(64, d)[0]} {arc_point(64, d)[1]}L{arc_point(119, d)[0]} {arc_point(119, d)[1]}"/>'
        for d in (-98, -136, -172, 152, 116, 80, 48)
    )
    ice = (
        (
            f'<path class="core" d="{body}" fill="none" stroke="#80e3d5" stroke-width="26" '
            f'stroke-linecap="round" stroke-dasharray="20 10"/>'
        )
        if core
        else ""
    )
    return f"""<g transform="translate({x} {y}) scale({s})"><g class="{cls}">
    <path d="M{x1} {y1}L{x1+58} {y1+40}L{x1+16} {y1+62}Z" fill="#e9a596" stroke="#fff9ea" stroke-width="5" stroke-linejoin="round"/>
    <path d="{body}" fill="none" stroke="#fff9ea" stroke-width="66" stroke-linecap="round"/>
    <path d="{body}" fill="none" stroke="#f2c4b6" stroke-width="56" stroke-linecap="round"/>
    <path d="M{arc_point(106, -60)[0]} {arc_point(106, -60)[1]}A106 106 0 1 0 {arc_point(106, 20)[0]} {arc_point(106, 20)[1]}" fill="none" stroke="#e39a8b" stroke-width="10" stroke-linecap="round"/>
    <g stroke="#d98f80" stroke-width="3" opacity=".8">{segs}</g>{ice}</g></g>"""


def germ(x, y, rot):
    return (
        f'<g transform="translate({x} {y}) rotate({rot})"><g class="germ">'
        f'<ellipse rx="30" ry="12" fill="#b9a4e8" fill-opacity=".85" stroke="#e6dcff" stroke-width="3"/>'
        f'<path d="M-30 0h-14M30 0h14" stroke="#e6dcff" stroke-width="3"/></g></g>'
    )


def snow(x, y, r, color="#80e3d5", w=5):
    arms = "".join(
        f'<path d="M0 0L{arc_point(r, d)[0]} {arc_point(r, d)[1]}M{arc_point(r*.55, d)[0]} {arc_point(r*.55, d)[1]}'
        f"L{arc_point(r*.85, d+18)[0]} {arc_point(r*.85, d+18)[1]}M{arc_point(r*.55, d)[0]} {arc_point(r*.55, d)[1]}"
        f'L{arc_point(r*.85, d-18)[0]} {arc_point(r*.85, d-18)[1]}"/>'
        for d in range(-90, 270, 60)
    )
    return f'<g transform="translate({x} {y})" stroke="{color}" stroke-width="{w}" stroke-linecap="round" fill="none">{arms}</g>'


def block(x, y, w, h, inner):
    frost = "".join(
        f'<path d="M{x+30+i*97%(w-80)} {y+24+i*61%(h-60)}l26 -16" />' for i in range(9)
    )
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="#80e3d5" fill-opacity=".16" stroke="#bad1d4" stroke-width="5"/>'
        f'{inner}<g class="frost" stroke="#fff9ea" stroke-width="4" stroke-linecap="round" opacity=".55">{frost}</g>'
    )


def bag(w, h, inner):
    return (
        f'<rect width="{w}" height="{h}" rx="26" fill="#bad1d42e" stroke="#fff9ea" stroke-width="5"/>'
        f'<path d="M0 34H{w}" stroke="#efca87" stroke-width="7"/>{inner}'
    )


def arrow(x0, y, x1, color="#efca87"):
    return (
        f'<path d="M{x0} {y}H{x1}M{x1-30} {y-26}L{x1} {y}L{x1-30} {y+26}" stroke="{color}" stroke-width="8" '
        f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def microwave(x, y, s):
    return f"""<g transform="translate({x} {y}) scale({s})">
    <rect width="470" height="330" rx="26" fill="#123941" stroke="#bad1d4" stroke-width="6"/>
    <rect x="34" y="40" width="300" height="250" rx="16" fill="#061d2a" stroke="#49727a" stroke-width="4"/>
    <ellipse cx="184" cy="236" rx="110" ry="20" fill="#49727a"/>
    {shrimp(184, 160, .55)}
    <rect x="364" y="56" width="76" height="46" rx="8" fill="#04131d" stroke="#49727a" stroke-width="3"/>
    <rect class="defrost" x="358" y="140" width="88" height="62" rx="12" fill="#efca87"/>
    <text x="402" y="183" style="font-size:30px;fill:#04131d">解凍</text>
    <circle cx="402" cy="250" r="24" fill="none" stroke="#bad1d4" stroke-width="4"/></g>"""


def pot(x, y):
    flames = "".join(
        f'<path d="M{x+i} {y+310}q-22 -36 0 -70q22 34 0 70Z"/>' for i in (90, 150, 210)
    )
    return f"""<g id="pot"><path d="M{x} {y+60}H{x+300}L{x+272} {y+200}Q{x+266} {y+226} {x+236} {y+226}H{x+64}Q{x+34} {y+226} {x+28} {y+200}Z" fill="#49727a" stroke="#fff9ea" stroke-width="6"/>
    <path d="M{x-30} {y+80}H{x}M{x+300} {y+80}H{x+330}M{x-12} {y+46}H{x+312}" stroke="#fff9ea" stroke-width="8" stroke-linecap="round"/>
    <g fill="#ff9278" stroke="#fff9ea" stroke-width="3">{flames}</g></g>"""


def fridge_big():
    return f"""<rect x="300" y="110" width="480" height="820" rx="40" fill="#123941" stroke="#bad1d4" stroke-width="7"/>
    <path d="M300 380H780" stroke="#bad1d4" stroke-width="7"/>
    <path d="M330 170V300M330 440V600" stroke="#bad1d4" stroke-width="10" stroke-linecap="round"/>
    <rect x="345" y="410" width="400" height="490" rx="20" fill="#267bcc45"/>
    <path d="M360 860H720" stroke="#49727a" stroke-width="6"/>
    {snow(722, 172, 30, "#80e3d5", 4)}
    <text x="905" y="265" class="mint">冷凍</text><text x="905" y="660" class="gold">冷藏</text>"""


BODY = {
    "ask": polar("ap", "bag")
    + '<div class="word q3" data-in="c01:0.12">冷凍蝦，<b>怎麼退冰？</b></div>'
    + '<div class="q4" data-in="c01:2.0">放在桌上等它退？</div>',
    "germ": diagram(
        '<text x="540" y="120" class="gold" style="font-size:96px">不建議</text>'
        + block(
            270,
            200,
            540,
            470,
            snow(410, 300, 44)
            + snow(700, 560, 36)
            + germ(470, 410, -18)
            + germ(640, 340, 24)
            + germ(560, 520, 8)
            + germ(390, 560, -32)
            + germ(700, 440, 60),
        )
        + '<text x="540" y="790" class="mint">冷凍＝暫時抑制</text>'
    )
    + '<div class="word stamp warnw" data-in="c02:2.7">沒殺死</div>',
    "room": diagram(
        '<text x="540" y="140" class="warn">外面退了</text>'
        + '<rect x="200" y="190" width="680" height="560" rx="44" fill="#ff927826" stroke="#ff9278" stroke-width="6"/>'
        + '<g id="cold">'
        + block(340, 310, 400, 320, shrimp(540, 470, 0.82))
        + snow(690, 360, 30)
        + "</g>"
        + '<g id="growth">'
        + "".join(
            germ(x, y, r)
            for x, y, r in [
                (262, 280, -20),
                (818, 300, 30),
                (250, 520, 80),
                (830, 560, -60),
                (420, 230, 0),
                (660, 712, 10),
                (270, 690, 40),
                (810, 700, -10),
            ]
        )
        + "</g>"
        + '<path d="M120 800H960" stroke="#49727a" stroke-width="6"/><path d="M220 800V900M860 800V900" stroke="#49727a" stroke-width="6"/>'
        + '<text x="540" y="975" class="mint">裡面還結著冰</text>'
    )
    + '<div class="word mid warnw" style="top:1250px" data-in="c03:3.5">外層長時間在危險溫度</div>',
    "fridge": diagram(
        fridge_big()
        + '<g transform="translate(400 200)"><g id="move">'
        + block(0, 0, 280, 160, shrimp(140, 82, 0.5))
        + "</g></g>"
    )
    + '<div class="word mid" data-in="c04:0.4">最推薦：冷藏慢慢退</div>',
    "water": diagram(
        '<g id="tap"><path d="M90 120H300Q340 120 340 160V190" stroke="#bad1d4" stroke-width="30" fill="none" stroke-linecap="round"/>'
        '<path id="stream" d="M340 210V600" stroke="#80e3d5" stroke-width="16" stroke-dasharray="30 18" stroke-linecap="round"/>'
        '<text x="200" y="300" class="mint">流水</text></g>'
        + '<path d="M150 520H930Q915 900 540 905Q165 900 150 520Z" fill="#061d2a" stroke="#bad1d4" stroke-width="6"/>'
        + '<g transform="translate(250 140)"><g id="dunk">'
        + bag(330, 260, shrimp(165, 150, 0.62))
        + "</g></g>"
        + '<path d="M156 580H924Q905 896 540 899Q175 896 156 580Z" fill="#80e3d5" fill-opacity=".34"/>'
        + '<g id="ripple" stroke="#80e3d5" stroke-width="5" fill="none" opacity=".7"><path d="M180 580q40 -16 80 0t80 0t80 0t80 0t80 0t80 0t80 0t80 0t80 0"/></g>'
        + '<g id="sealtag"><path d="M590 300L720 230H820" stroke="#efca87" stroke-width="4" fill="none"/><text x="880" y="245" class="gold">密封袋</text></g>'
    )
    + '<div class="word mid" data-in="c05:2.0">整包泡冷水</div>',
    "micro": diagram(
        microwave(70, 260, 1.0)
        + '<g id="go">'
        + arrow(580, 430, 700)
        + pot(730, 330)
        + "</g>"
    )
    + '<div class="word mid" data-in="c07:2.7">退完，馬上下鍋</div>',
    "core": diagram(
        shrimp(540, 470, 2.3, "big", core=True)
        + '<g id="outer"><path d="M330 220L250 150H160" stroke="#efca87" stroke-width="4" fill="none"/><text x="150" y="125" class="gold" style="text-anchor:start">外表退了</text></g>'
        + '<g id="inner"><path d="M560 680L690 860H780" stroke="#80e3d5" stroke-width="4" fill="none"/><text x="790" y="880" class="mint" style="text-anchor:start;font-size:46px">還有冰</text></g>'
    )
    + '<div class="word mid" style="color:#80e3d5" data-in="c08:1.8">裡面可能還有冰</div>',
    "refreeze": diagram(
        '<g transform="translate(110 170) scale(.6)">'
        + microwave(0, 0, 1.0)
        + "</g>"
        + '<text x="250" y="420" class="small">微波</text>'
        + '<g transform="translate(150 520)">'
        + bag(200, 160, shrimp(100, 95, 0.4))
        + "</g>"
        + '<path d="M120 640q30 -14 60 0t60 0t60 0t60 0" stroke="#80e3d5" stroke-width="5" fill="none"/>'
        + '<text x="250" y="760" class="small">流水</text>'
        + '<g id="back">'
        + arrow(470, 480, 620)
        + "</g>"
        + '<rect x="660" y="250" width="300" height="420" rx="30" fill="#123941" stroke="#bad1d4" stroke-width="6"/>'
        + '<path d="M660 420H960" stroke="#bad1d4" stroke-width="6"/>'
        + snow(810, 335, 44)
        + '<text x="810" y="760" class="small">冷凍庫</text>'
        + '<g id="nope" stroke="#ff9278" stroke-width="16" stroke-linecap="round"><path d="M690 290L930 630M930 290L690 630"/></g>'
    )
    + '<div class="word mid warnw" data-in="c09:1.6">不要再冰回冷凍庫</div>',
    "end": polar("ep", "bag2")
    + "".join(
        f'<div id="e{i}" class="chip2" data-in="c10:{at}">{icon(name, cross)}<i>{title}</i></div>'
        for i, (name, title, at, cross) in enumerate(
            [
                ("fridge", "有時間：放冷藏", 0.9, False),
                ("water", "趕時間：泡冷水", 2.2, False),
                ("table", "不要放在室溫退", 3.5, True),
            ],
            1,
        )
    )
    + '<div id="src">資料：衛福部食藥署藥物食品安全週報第1028期・香港食物安全中心・美國FDA・衛福部｜冰塊、細菌、冰箱、微波爐、蝦皆為示意圖<br>照片：Wikimedia Commons，非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]),
    ("germ", ["c02"]),
    ("room", ["c03"]),
    ("fridge", ["c04"]),
    ("water", ["c05", "c06"]),
    ("micro", ["c07"]),
    ("core", ["c08"]),
    ("refreeze", ["c09"]),
    ("end", ["c10"]),
]

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(
        f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});'
    )


# 細菌外層固定角度，內層只小幅往返。
motion(
    "c02", 0, "#in-germ .germ", "x:6,y:-5,repeat:3,yoyo:true", 1.2, None, "sine.inOut"
)
motion(
    "c03",
    3.5,
    "#growth .germ",
    "scale:1,autoAlpha:1",
    0.5,
    'scale:0,autoAlpha:0,transformOrigin:"50% 50%"',
    "power2.out",
)
motion(
    "c03", 4.0, "#growth .germ", "x:6,y:-5,repeat:3,yoyo:true", 0.7, None, "sine.inOut"
)
motion("c03", 0.6, "#cold .frost", "opacity:.2", 2.4)
motion("c04", 0.9, "#move", "y:470", 1.1, "y:0", "power2.inOut")
motion("c04", 2.2, "#move .frost", "opacity:0", 3.2)
motion("c05", 0.9, "#sealtag", "autoAlpha:0", 0.3, "autoAlpha:1")
motion("c05", 1.2, "#dunk", "y:360", 0.9, "y:0", "power2.in")
motion("c05", 2.1, "#ripple", "y:-10,repeat:5,yoyo:true", 0.4, None, "sine.inOut")
motion("c06", 0, "#tap", "autoAlpha:1", 0.38, "autoAlpha:0")
motion("c06", 0, "#stream", "strokeDashoffset:-480", 2.4)
motion("c07", 0.8, "#in-micro .defrost", 'fill:"#fff9ea",repeat:3,yoyo:true', 0.25)
motion("c07", 2.6, "#go", "autoAlpha:1,x:0", 0.45, "autoAlpha:0,x:-60", "power2.out")
motion("c08", 1.8, "#in-core .core", "autoAlpha:1", 0.6, "autoAlpha:0")
motion("c08", 2.0, "#inner", "autoAlpha:1", 0.4, "autoAlpha:0")
motion(
    "c09",
    1.4,
    "#nope",
    'autoAlpha:1,scale:1,svgOrigin:"810 460"',
    0.4,
    'autoAlpha:0,scale:.4,svgOrigin:"810 460"',
    "back.out(2)",
)
motion("c09", 0.6, "#back", "x:20,repeat:3,yoyo:true", 0.3, None, "sine.inOut")

# 各幕遮罩的收合方向。
MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "germ": "circle(0% at 50% 44%)",
    "room": "inset(50% 0% 50% 0%)",
    "fridge": "inset(100% 0% 0% 0%)",
    "water": "inset(0% 100% 0% 0%)",
    "micro": "inset(0% 50% 0% 50%)",
    "core": "inset(50% 0% 50% 0%)",
    "refreeze": "inset(100% 0% 0% 0%)",
    "end": "inset(0% 0% 0% 100%)",
}
VIDEO_LEAD = {}

DURS = json.load(open(os.path.join(HERE, "durations.json")))


def dur(key):
    return DURS[key]


def main():
    lines = {k: sub for k, _, sub in json.load(open(os.path.join(HERE, "lines.json")))}
    t, starts, ends, audio, scene_t = 0.0, {}, {}, [], []
    for _, keys in SCENES:
        scene_t.append(t)
        for k in keys:
            d = dur(k)
            starts[k], ends[k] = t, t + LEAD + d
            audio.append(
                f'<audio id="a-{k}" data-start="{t + LEAD:.2f}" data-duration="{d:.2f}" src="audio/{k}.wav"></audio>'
            )
            t += LEAD + d + GAP
    total = round(t - GAP + TAIL, 2)
    scene_t.append(total)

    html, tl, n = [], [], 0
    for i, (sid, keys) in enumerate(SCENES):
        s0, s1 = scene_t[i], scene_t[i + 1]
        body = BODY[sid].replace("{first}", keys[0])

        body += (
            '<div class="chapters">'
            + "".join(
                '<span class="done"></span>' if j <= i else "<span></span>"
                for j in range(len(SCENES))
            )
            + "</div>"
        )

        def tag(m):
            nonlocal n
            n += 1
            k, off = m.group(2).split(":")
            at = starts[k] + float(off)
            sel = f'[data-anim=\\"{n}\\"]'
            if at > s0 + 0.01:
                if "stamp" in m.group(1) or "q3" in m.group(1):
                    origin, target = "scale:1.14", "scale:1"
                elif sid == "end":
                    origin, target = ("x:68" if n % 2 else "x:-68"), "x:0"
                else:
                    origin, target = "y:44", "y:0"
                tl.append(
                    f'tl.fromTo("{sel}", {{autoAlpha:0, {origin}}}, {{autoAlpha:1, {target}, duration:0.46, ease:"power3.out"}}, {at:.2f});'
                )
            return f'{m.group(1)}data-anim="{n}"'

        body = re.sub(r'(<\w+[^>]*?)data-in="([^"]+)"', tag, body)
        html.append(
            f'<section id="sc-{sid}" class="clip" data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" data-track-index="{i + 2}">'
            f'<div class="stage" id="in-{sid}">{body}</div></section>'
        )
        mask = MASKS[sid]
        opened = (
            "circle(80% at 50% 44%)"
            if mask.startswith("circle")
            else "inset(0% 0% 0% 0%)"
        )
        layers = f"#in-{sid}"
        tl.append(f'tl.set("{layers}", {{autoAlpha:1}}, {s0:.2f});')
        if i:
            tl.append(
                f'tl.fromTo("{layers}", {{clipPath:"{mask}"}}, {{clipPath:"{opened}", duration:0.52, ease:"power2.out"}}, {s0:.2f});'
            )
        if i < len(SCENES) - 1:
            tl.append(
                f'tl.to("{layers}", {{clipPath:"{mask}", duration:0.28, ease:"power2.in"}}, {s1-.28:.2f});'
            )
        tl.append(f'tl.set("{layers}", {{opacity:0}}, {s1:.2f});')
        if "polar" in BODY[sid]:
            tl.append(
                f'tl.fromTo("#in-{sid} .polar img", {{scale:1}}, {{scale:1.05, duration:{s1 - s0:.2f}, ease:"none"}}, {s0:.2f});'
            )

    for c in CUSTOM:
        tl.append(re.sub(r"\{(c\d\d)\}", lambda m: f"{starts[m.group(1)]:.2f}", c))

    subs = [
        f'<div class="sub clip" data-start="{starts[k]:.2f}" data-duration="{ends[k] - starts[k] + GAP:.2f}" '
        f'data-track-index="20"><span>{sub.replace("|", "<br>")}</span></div>'
        for k, sub in lines.items()
    ]
    nl = "\n"
    page = f"""<!doctype html>
<html lang="zh-Hant" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>冷凍蝦怎麼退冰</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home06" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0"><div class="glow"></div>{TIDES}{BUBBLES}</div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="1"><div id="head">海鮮冷知識</div><div id="foot">連老闆 · 產地到餐桌</div></div>
{nl.join(html)}
{nl.join(subs)}
{nl.join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.to(".bubbles circle", {{y:-370, x:16, duration:18, stagger:1.4, repeat:1, yoyo:true, ease:"sine.inOut"}}, 0);
tl.to(".glow", {{x:145, y:-90, duration:{total}, ease:"none"}}, 0);
tl.to(".tides", {{x:160, y:-100, duration:{total}, ease:"none"}}, 0);
{nl.join(tl)}
window.__timelines["home06"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
