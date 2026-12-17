"""海鮮冷知識：白帶魚身上的銀粉是什麼。依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。事實與禁區見 事實表.md。
"""

import json
import os
import re
import wave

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
#ap img { object-position:60% 40%; }
#tp { top:202px; left:100px; width:880px; }
#tp .crop { height:488px; border-radius:0 0 120px 0; }
#tp img { object-position:50% 42%; }
.nos { top:850px; display:flex; justify-content:center; align-items:center; gap:36px; font-size:124px; }
.nos .icon { width:190px; height:190px; color:var(--ice); }
.art { top:210px; width:100%; }
.art text { fill:var(--ink); font-size:54px; text-anchor:middle; }
.art .gold { fill:var(--gold); }
.art .mint { fill:var(--ice); }
.label { left:78px; top:216px; font-size:32px; color:var(--muted); }
#in-taxi .label { top:758px; }
.word { width:100%; text-align:center; font-size:96px; color:var(--gold); }
.q3 { top:1010px; text-align:left; padding-left:82px; line-height:1.12; }
.q3 b { display:block; color:var(--ink); font-size:126px; }
.stamp { top:1040px; left:322px; width:436px; border:5px solid; font-size:146px; }
.icon { width:96px; height:96px; flex:none; color:var(--ice); }
.bubbles { position:absolute; inset:0; width:100%; }
.chapters { position:absolute; top:1390px; left:336px; width:408px; display:flex; gap:12px; }
.chapters span { height:5px; flex:1; background:#45636b; border-radius:4px; }
.chapters:before,.chapters:after { content:""; position:absolute; top:-11px; width:226px; height:28px; opacity:.18; background:repeat-x center / 28px 28px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Cpath d='M0 14Q7 5 14 14T28 14' fill='none' stroke='%2380e3d5' stroke-width='4'/%3E%3C/svg%3E"); }
.chapters:before { right:440px; }
.chapters:after { left:440px; }
.chapters span.done { background:var(--gold); }

#ep { top:219px; width:900px; left:90px; border:0; }
#ep .crop { height:556px; border-radius:450px 450px 0 0 / 260px 260px 0 0; border-bottom:3px solid var(--gold); }
#ep img { object-position:50% 30%; }
.chip2 { left:90px; width:900px; font-size:68px; display:flex; align-items:center; gap:32px; border-bottom:2px solid var(--rule); padding-bottom:26px; }
.chip2 i { margin-left:auto; }
#e1 { top:889px; } #e2 { top:1032px; } #e3 { top:1211px; }
#e3 i { margin:0 auto 0 0; }
#src { left:24px; right:24px; top:1700px; font-size:25px; color:var(--muted); font-weight:500; line-height:1.55; }
"""


def credit(key):
    c = CREDITS[key]
    return f'Photo: {c["artist"]} / {c["license"]}'


def polar(pid, key, note="", at="{first}:0"):
    if key in VIDEOS.values():  # 實拍影片另外疊在框上（見 main），框裡先放黑底佔位
        return (
            f'<div class="polar pop" id="{pid}" data-in="{at}"><div class="crop"></div>'
            f'<div class="pc">Video: {CREDITS[key]["artist"]} / {CREDITS[key]["license"]}</div></div>'
        )
    note = f'<div class="note">{note}</div>' if note else ""
    return (
        f'<div class="polar pop" id="{pid}" data-in="{at}"><div class="crop"><img src="assets/{key}.jpg" alt="" /></div>'
        f'{note}<div class="pc">{credit(key)}</div></div>'
    )


# 場景 → 實拍影片（assets/<key>.mp4）與畫面上的標註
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
    "scale": '<path d="M12 50Q30 22 48 50Q66 22 84 50M12 50Q12 78 30 78Q48 50 66 78Q84 78 84 50M30 78Q48 92 66 78"/>',
    "plates": '<path d="M14 24H56M66 24H82M14 42H32M42 42H82M14 60H50M60 60H82M14 78H26M36 78H82"/>',
    "mirror": '<path d="M48 8C70 8 82 24 82 42S70 76 48 76S14 60 14 42S26 8 48 8ZM48 76V88M32 88H64M32 30L44 20M30 46L56 22"/>',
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


# 白帶魚側視：吻端為原點、往右延伸約 1010 單位；下頜突出、眼大虹彩白、背鰭沿全背、無尾鰭、尾端細鞭。
def hairtail(x, y, s):
    rays = "".join(
        f'<path d="M{140+i*28} {-46+i*1.2} l10 -{18-i*0.45:.1f}"/>' for i in range(30)
    )
    return f"""<g transform="translate({x} {y}) scale({s})"><g class="ribbon">
    <path fill="#bad1d4" opacity=".55" d="M122 -44C300 -76 620 -66 820 -34Q930 -16 1004 -3L1004 -2Q930 -12 820 -22C620 -44 300 -52 122 -44Z"/>
    <g stroke="#bad1d4" stroke-width="2" opacity=".6">{rays}</g>
    <path fill="#d5e3e6" stroke="#fff9ea" stroke-width="4" d="M0 0Q34 -36 112 -45C300 -54 620 -44 820 -22Q930 -9 1010 -1L1010 2Q930 9 820 20C620 40 300 48 120 44Q52 36 0 0Z"/>
    <path fill="#d5e3e6" stroke="#fff9ea" stroke-width="4" d="M-26 9Q30 30 112 36L112 22Q40 14 -26 9Z"/>
    <path class="shine" fill="#ffffff" opacity=".75" d="M112 -32C300 -40 620 -32 820 -14Q620 -22 300 -24Q190 -24 112 -20Z"/>
    <path fill="none" stroke="#49727a" stroke-width="3" d="M128 -22Q168 18 262 22C500 28 760 16 990 1"/>
    <path fill="none" stroke="#205263" stroke-width="3" d="M-8 6L84 14"/>
    <path fill="#fff9ea" d="M14 4l5 -9l5 9ZM34 6l5 -10l5 10ZM20 13l5 8l5 -8Z"/>
    <path fill="#bad1d4" stroke="#fff9ea" stroke-width="2" d="M150 12L196 -6L200 24Z"/>
    <circle cx="70" cy="-17" r="16" fill="#fff9ea"/><circle cx="70" cy="-17" r="9" fill="#04131d"/>
    </g></g>"""


def diagram(content):
    return f'<svg class="art" viewBox="0 0 1080 1140">{content}</svg><div class="label">示意圖</div>'


def plates(x0, x1, y, h, length, gap, offset, cls="plate"):
    out, x = [], x0 - offset
    while x < x1:
        a, b = max(x, x0), min(x + length, x1)
        if b - a > 20:
            out.append(
                f'<rect class="{cls}" x="{a}" y="{y}" width="{b-a}" height="{h}" rx="{h/2}" fill="#e6f0f1"/>'
            )
        x += length + gap
    return "".join(out)


lens_plates = "".join(
    plates(250, 830, 430 + r * 52, 16, 150, 24, (r % 2) * 86) for r in range(9)
)
stack = "".join(
    f'<g class="layer">{plates(160, 920, 520 + i * 48, 14, 176, 18, (i % 3) * 64, "pl")}</g>'
    for i in range(8)
)
src = (200, 236)
rays = "".join(
    f'<path class="ray" d="M{src[0]} {src[1]}L{420+i*34} {520+i*48}L{2*(420+i*34)-src[0]} {src[1]}" '
    f'stroke="{"#efca87" if i % 2 else "#fff9ea"}" stroke-width="5" fill="none" stroke-dasharray="1400" stroke-dashoffset="1400"/>'
    for i in range(6)
)
sun = (
    f'<g id="sun"><circle cx="{src[0]}" cy="{src[1]}" r="34" fill="#efca87"/>'
    + "".join(
        f'<path d="M{src[0]+48*dx} {src[1]+48*dy}L{src[0]+70*dx} {src[1]+70*dy}" stroke="#efca87" stroke-width="6" stroke-linecap="round"/>'
        for dx, dy in [
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1),
            (0.7, 0.7),
            (-0.7, 0.7),
            (0.7, -0.7),
            (-0.7, -0.7),
        ]
    )
    + "</g>"
)
scales = "".join(
    f'<path class="sc" d="M{110+i*120} 430Q{190+i*120} 300 {270+i*120} 430Z" fill="#2c6170" stroke="#80e3d5" stroke-width="4"/>'
    for i in range(7)
)
hunter = """<g transform="translate(70 330) scale(.6)"><g id="hunter" fill="#8d4342" stroke="#ff9278" stroke-width="6" stroke-linejoin="round">
<path d="M-75 906L-179 759L32 862Q151 778 261 784L162 657Q310 684 407 791Q536 806 605 867L479 895L589 942Q384 1104 31 934L-170 1053Z"/>
<path d="M407 823Q334 900 414 979M314 875L136 945L278 871" fill="none"/>
<circle cx="483" cy="852" r="21" fill="#04131d"/><circle cx="490" cy="845" r="6" fill="#fff9ea"/></g></g>"""
dust = [
    (220, 250),
    (300, 262),
    (380, 240),
    (460, 258),
    (540, 236),
    (620, 255),
    (700, 244),
    (780, 260),
    (860, 248),
    (340, 300),
    (580, 296),
    (760, 290),
]
pearls = "".join(
    f'<g class="pearl"><circle cx="{540+330*__import__("math").cos(a/180*3.14159):.1f}" cy="{700+150*__import__("math").sin(a/180*3.14159):.1f}" r="30" fill="#f4eee0" stroke="#fff9ea" stroke-width="3"/>'
    f'<circle cx="{530+330*__import__("math").cos(a/180*3.14159):.1f}" cy="{690+150*__import__("math").sin(a/180*3.14159):.1f}" r="9" fill="#ffffff"/></g>'
    for a in range(10, 171, 16)
)

BODY = {
    "ask": polar("ap", "ice")
    + '<div class="word q3" data-in="c01:0.12">銀粉，<b>是鱗片嗎？</b></div>',
    "noscale": polar("tp", "whole")
    + f'<div class="word nos" data-in="c02:0.55">{icon("scale", True)}沒有鱗片</div>',
    "crystal": diagram(
        hairtail(80, 150, 0.9)
        + f"""<circle cx="560" cy="150" r="44" fill="none" stroke="#efca87" stroke-width="5"/>
        <path d="M522 176L268 440M598 176L812 440" stroke="#efca87" stroke-width="3" stroke-dasharray="12 10"/>
        <defs><clipPath id="lens"><circle cx="540" cy="620" r="300"/></clipPath></defs>
        <g clip-path="url(#lens)"><rect x="200" y="300" width="680" height="640" fill="#0b2c38"/>
        <rect x="200" y="300" width="680" height="96" fill="#d5e3e6" opacity=".35"/>
        <text x="540" y="368" style="font-size:44px">皮膚裡</text>{lens_plates}</g>
        <circle cx="540" cy="620" r="300" fill="none" stroke="#efca87" stroke-width="6"/>
        <text id="plabel" class="gold" x="540" y="1010" style="font-size:72px">鳥嘌呤結晶</text>"""
    ),
    "dna": diagram(
        """<g id="helix" stroke-width="5" fill="none">
        <path d="M-120 940Q-30 840 60 940T240 940T420 940T600 940T780 940T960 940T1140 940T1320 940" stroke="#80e3d5" opacity=".7"/>
        <path d="M-120 940Q-30 1040 60 940T240 940T420 940T600 940T780 940T960 940T1140 940T1320 940" stroke="#bad1d4" opacity=".7"/>"""
        + "".join(
            f'<path d="M{-75+i*45} {940-abs(__import__("math").sin((i*45+120)/180*3.14159))*62:.0f}V{940+abs(__import__("math").sin((i*45+120)/180*3.14159))*62:.0f}" stroke="{"#efca87" if i % 4 == 2 else "#49727a"}"/>'
            for i in range(32)
        )
        + "</g>"
        + '<text x="540" y="200" class="mint" style="font-size:120px">DNA</text>'
        + "".join(
            f'<g class="base" id="b{l}"><circle cx="{x}" cy="440" r="92" fill="{"#efca87" if l == "G" else "#10313d"}" stroke="{"#efca87" if l == "G" else "#bad1d4"}" stroke-width="5"/>'
            f'<text x="{x}" y="478" style="font-size:108px;fill:{"#04131d" if l == "G" else "#fff9ea"}">{l}</text></g>'
            for x, l in [(216, "A"), (432, "C"), (648, "G"), (864, "T")]
        )
        + '<text id="glabel" class="gold" x="648" y="620" style="font-size:58px">鳥嘌呤</text>'
    )
    + '<div class="word" style="top:880px;font-size:80px" data-in="c04:2.0">四種鹼基之一</div>',
    "stack": diagram(
        f"""<defs><clipPath id="slab"><rect x="160" y="500" width="760" height="420"/></clipPath></defs>
        <rect x="160" y="500" width="760" height="420" fill="#0b2c38"/>
        <g clip-path="url(#slab)">{stack}</g>{rays}{sun}"""
    )
    + '<div class="word" style="top:1170px;font-size:80px" data-in="c06:2.6">像金屬一樣的銀色</div>',
    "scaled": diagram(
        f"""<text x="540" y="100" style="font-size:66px">有鱗片的魚</text>
        <rect x="110" y="430" width="860" height="140" fill="#123941" stroke="#49727a" stroke-width="3"/>
        <g>{plates(122, 958, 452, 12, 120, 16, 0, "sp")}{plates(122, 958, 482, 12, 120, 16, 60, "sp")}{plates(122, 958, 512, 12, 120, 16, 20, "sp")}{plates(122, 958, 542, 12, 120, 16, 90, "sp")}</g>
        <rect x="110" y="570" width="860" height="220" fill="#6e3a38" opacity=".45"/>
        <g id="scales">{scales}<text x="540" y="270" class="mint" style="font-size:58px">鱗片</text></g>
        <rect id="silverbox" x="104" y="424" width="872" height="152" fill="none" stroke="#efca87" stroke-width="7" opacity="0"/>
        <text id="layerlabel" class="gold" x="540" y="900" style="font-size:72px" opacity="0">鱗片底下那層皮</text>"""
    ),
    "mirror": diagram(
        """<path d="M0 0H1080V1140H0Z" fill="#0d4254" opacity=".55"/>
        <g fill="#80e3d5" opacity=".08"><path d="M140 0L260 0L520 1140L400 1140Z"/><path d="M520 0L600 0L860 1140L780 1140Z"/><path d="M820 0L880 0L1080 900L1080 1140Z"/></g>
        <g id="hidefish">"""
        + hairtail(100, 470, 0.86)
        + """</g>"""
        + hunter
        + """<path id="sight" d="M440 822L620 540" stroke="#ff9278" stroke-width="5" stroke-dasharray="16 14" fill="none" opacity="0"/>
        <text id="huh" x="640" y="470" class="gold" style="font-size:110px" opacity="0">？</text>"""
    )
    + '<div class="word" style="top:300px;font-size:80px" data-in="c08:2.4">不容易被獵食者看見</div>',
    "pearl": diagram(
        hairtail(60, 230, 0.9)
        + "".join(
            f'<circle class="dust" cx="{x}" cy="{y}" r="7" fill="#fff9ea"/>'
            for x, y in dust
        )
        + """<g id="bottle"><path d="M510 440H570V480Q630 500 630 560V640Q630 660 610 660H470Q450 660 450 640V560Q450 500 510 480Z" fill="#123941" stroke="#bad1d4" stroke-width="5"/>
        <path d="M460 580H620V640Q620 650 610 650H470Q460 650 460 640Z" fill="#e6f0f1" opacity=".85"/>
        <text x="790" y="580" class="gold" style="font-size:66px">珍珠精</text></g>
        <g id="string">"""
        + '<path d="M210 700Q540 1010 870 700" fill="none" stroke="#bad1d4" stroke-width="3"/>'
        + pearls
        + '<text x="540" y="1030" style="font-size:66px">仿珍珠</text></g>'
    ),
    "end": polar("ep", "box")
    + "".join(
        f'<div id="e{i}" class="chip2" data-in="c10:{at}">{icon(name, cross)}<i>{title}</i></div>'
        for i, (name, cross, title, at) in enumerate(
            [
                ("scale", True, "沒有鱗片", 0.42),
                ("plates", False, "鳥嘌呤結晶", 1.6),
                ("mirror", False, "天然的鏡子", 3.0),
            ],
            1,
        )
    )
    + '<div id="src">資料：FAO・農業部水產試驗所・Obata 1950・UF IFAS・Zhao 2015・Physics World・NHGRI｜圖解皆為示意圖<br>照片：Wikimedia Commons，非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]),
    ("noscale", ["c02"]),
    ("crystal", ["c03"]),
    ("dna", ["c04"]),
    ("stack", ["c05", "c06"]),
    ("scaled", ["c07"]),
    ("mirror", ["c08"]),
    ("pearl", ["c09"]),
    ("end", ["c10"]),
]

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(
        f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});'
    )


motion("c03", 0.5, "#in-crystal .plate", "autoAlpha:1,stagger:.025", 0.3, "autoAlpha:0")
motion("c03", 1.4, "#plabel", "autoAlpha:1", 0.4, "autoAlpha:0")
motion(
    "c03",
    0,
    "#in-crystal .shine",
    "opacity:.2,repeat:5,yoyo:true",
    0.6,
    "opacity:.75",
    "sine.inOut",
)
motion("c04", 0, "#helix", "x:-180", 7, None)
motion(
    "c04",
    0.5,
    "#in-dna .base",
    "autoAlpha:1,y:0,stagger:.18",
    0.4,
    "autoAlpha:0,y:40",
    "power2.out",
)
motion("c04", 0.5, "#glabel", "autoAlpha:1", 0.4, "autoAlpha:0")
motion(
    "c04",
    1.4,
    "#bG",
    'scale:1.16,svgOrigin:"648 440",repeat:1,yoyo:true',
    0.35,
    'scale:1,svgOrigin:"648 440"',
    "sine.inOut",
)
motion(
    "c05",
    0.3,
    "#in-stack .layer",
    'autoAlpha:1,y:0,stagger:{each:.3,from:"end"}',
    0.35,
    "autoAlpha:0,y:-70",
    "power2.out",
)
motion(
    "c06",
    0.1,
    "#in-stack .ray",
    "strokeDashoffset:0,stagger:.2",
    1.1,
    None,
    "power1.inOut",
)
motion("c07", 1.6, "#scales", "y:-55,autoAlpha:.35", 0.6, None, "power2.out")
motion("c07", 2.2, "#silverbox", "opacity:1", 0.4, None)
motion("c07", 2.3, "#layerlabel", "opacity:1", 0.4, None)
motion("c08", 0, "#hunter", "x:120,y:-20", 2.0, "x:-260,y:40", "power1.out")
motion("c08", 2.0, "#sight", "opacity:1", 0.3, None)
motion("c08", 2.1, "#hidefish", "opacity:.22", 1.0, "opacity:1", "power1.inOut")
motion("c08", 3.0, "#huh", "opacity:1", 0.3, None)
motion(
    "c08",
    0,
    "#in-mirror .shine",
    "opacity:.15,repeat:7,yoyo:true",
    0.5,
    "opacity:.75",
    "sine.inOut",
)
for j, (x, y) in enumerate(dust):
    motion(
        "c09",
        0.8 + j * 0.12,
        f"#in-pearl .dust:nth-of-type({j+1})",
        f"x:{540-x},y:{560-y},autoAlpha:0",
        1.0,
        "x:0,y:0,autoAlpha:1",
        "power1.in",
    )
motion("c09", 0, "#bottle", "autoAlpha:1", 0.4, "autoAlpha:0")
motion("c09", 3.2, "#string", "autoAlpha:1,y:0", 0.5, "autoAlpha:0,y:40", "power2.out")
motion("c09", 3.4, "#in-pearl .pearl", "autoAlpha:1,stagger:.08", 0.25, "autoAlpha:0")

MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "noscale": "inset(0% 50% 0% 50%)",
    "crystal": "circle(0% at 50% 44%)",
    "dna": "inset(50% 0% 50% 0%)",
    "stack": "inset(0% 100% 0% 0%)",
    "scaled": "inset(0% 50% 0% 50%)",
    "mirror": "inset(100% 0% 0% 0%)",
    "pearl": "inset(50% 0% 50% 0%)",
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
                elif sid in ("hide", "end"):
                    origin, target = ("x:68" if n % 2 else "x:-68"), "x:0"
                elif sid == "fly":
                    target = 'clipPath:"inset(0% 0% 0% 0%)"'
                    origin = 'clipPath:"inset(0% 100% 0% 0%)"'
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
        opened = "circle(80% at 50% 44%)" if sid == "crystal" else "inset(0% 0% 0% 0%)"
        layers = f"#in-{sid}"
        tl.append(f'tl.set("{layers}", {{autoAlpha:1}}, {s0:.2f});')
        if i:
            tl.append(
                f'tl.fromTo("{layers}", {{clipPath:"{mask}"}}, {{clipPath:"{opened}", duration:0.52, ease:"power2.out"}}, {s0:.2f});'
            )
        if sid in VIDEOS:
            v0 = s0 + VIDEO_LEAD[sid]
            for prefix, track, content in (
                (
                    "v",
                    i + 12,
                    f'<video class="clip vclip" src="assets/{VIDEOS[sid]}.mp4" muted data-volume="0"',
                ),
                ("vn", i + 30, '<div class="clip vnote"'),
            ):
                closing = "</video>" if prefix == "v" else VNOTES[sid] + "</div>"
                html.append(
                    f'{content} id="{prefix}-{sid}" data-start="{v0:.2f}" data-duration="{s1-v0:.2f}" data-track-index="{track}">{closing}'
                )
            media = f"#v-{sid}, #vn-{sid}, #{'hp' if sid == 'hide' else 'cp'}"
            tl.append(
                f'tl.fromTo("{media}", {{autoAlpha:1, clipPath:"{mask}"}}, {{autoAlpha:1, clipPath:"{opened}", duration:0.55, immediateRender:false, ease:"power2.out"}}, {v0:.2f});'
            )
            layers += f", #v-{sid}, #vn-{sid}"
        if i < len(SCENES) - 1:
            tl.append(
                f'tl.to("{layers}", {{clipPath:"{mask}", duration:0.28, ease:"power2.in"}}, {s1-.28:.2f});'
            )
        tl.append(f'tl.set("{layers}", {{opacity:0}}, {s1:.2f});')
        if "polar" in BODY[sid] and sid not in VIDEOS:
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
<title>白帶魚身上的銀粉是什麼</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species13" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species13"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
