"""海鮮冷知識：鮭魚為什麼是橘紅色。依旁白長度排時間軸，產生 index.html。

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
:root { --ink:#fff9ea; --muted:#bad1d4; --gold:#efca87; --ice:#80e3d5; --warn:#ff9278; --rule:#49727a; --salmon:#f08a5d; }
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
.stage, .vclip, .vnote, #wp, #fp { opacity:0; visibility:hidden; }
#in-ask { opacity:1; visibility:visible; }
.crop img { width:100%; height:100%; display:block; object-fit:cover; }
.pc { text-align:center; font-size:26px; line-height:52px; font-weight:500; color:var(--muted); }
.note,.vnote { position:absolute; inset:24px 24px auto auto; background:#04131dec; padding:8px 18px; font-size:28px; }
#ap { top:209px; width:1080px; }
#ap .crop { height:740px; border-radius:0 0 240px 0; }
#ap img { object-position:50% 60%; }
#tp { top:202px; left:100px; width:880px; }
#tp .crop { height:488px; border-radius:0 0 120px 0; }
#tp img { object-position:50% 40%; }
#mp { top:202px; left:100px; width:880px; }
#mp .crop { height:488px; border-radius:0 120px 0 0; }
#mp img { object-position:60% 55%; }
#wp,#fp { left:84px; top:228px; width:912px; }
#wp .crop,#fp .crop { height:600px; background:#000; }
#v-cant,#v-farm { inset:231px auto auto 84px; width:912px; height:600px; }
#v-farm { border-radius:0 0 0 164px; }
#vn-cant,#vn-farm { top:252px; right:104px; }
.vclip { object-fit:cover; }
.nos { width:100%; top:960px; display:flex; justify-content:center; align-items:center; gap:30px; font-size:88px; }
.nos .icon { width:150px; height:150px; }
#feed { top:960px; font-size:72px; color:var(--ink); }
#feed .icon { color:var(--gold); width:130px; height:130px; }
#feed i { color:var(--salmon); }
.art { top:210px; width:100%; }
.art text { fill:var(--ink); font-size:54px; text-anchor:middle; }
.art .gold { fill:var(--gold); }
.art .mint { fill:var(--ice); }
.art .sal { fill:var(--salmon); }
.label { left:78px; top:216px; font-size:32px; color:var(--muted); }
.word { width:100%; text-align:center; font-size:96px; color:var(--gold); }
.small { font-size:56px; color:var(--muted); }
.q3 { top:1010px; text-align:left; padding-left:82px; line-height:1.12; }
.q3 b { display:block; color:var(--ink); font-size:112px; }
.icon { width:96px; height:96px; flex:none; color:var(--ice); }
.bubbles { position:absolute; inset:0; width:100%; }
.chapters { position:absolute; top:1390px; left:336px; width:408px; display:flex; gap:12px; }
.chapters span { height:5px; flex:1; background:#45636b; border-radius:4px; }
.chapters:before,.chapters:after { content:""; position:absolute; top:-11px; width:226px; height:28px; opacity:.18; background:repeat-x center / 28px 28px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Cpath d='M0 14Q7 5 14 14T28 14' fill='none' stroke='%2380e3d5' stroke-width='4'/%3E%3C/svg%3E"); }
.chapters:before { right:440px; }
.chapters:after { left:440px; }
.chapters span.done { background:var(--gold); }
.tiles { top:850px; left:84px; width:912px; display:flex; gap:24px; }
.tile { flex:1; text-align:center; padding:26px 0; background:#102e38; border-top:3px solid var(--salmon); font-size:60px; }
.tile .icon { display:block; margin:0 auto 10px; width:120px; height:120px; color:var(--salmon); }

#ep { top:219px; width:900px; left:90px; border:0; }
#ep .crop { height:556px; border-radius:450px 450px 0 0 / 260px 260px 0 0; border-bottom:3px solid var(--gold); }
#ep img { object-position:50% 55%; }
.chip2 { left:90px; width:900px; font-size:64px; display:flex; align-items:center; gap:32px; border-bottom:2px solid var(--rule); padding-bottom:26px; }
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


# 場景 → 實拍影片（assets/<key>.mp4）、外框 id 與畫面上的標註
VIDEOS = {"cant": "vwild", "farm": "vfarm"}
VIDEO_BOX = {"cant": "wp", "farm": "fp"}
VNOTES = {"cant": "野生紅鮭・實拍", "farm": "鮭魚養殖水槽・實拍"}
VIDEO_LEAD = {"cant": 0.0, "farm": 0.0}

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
    "drop": '<path d="M48 10C48 10 20 44 20 62A28 28 0 0 0 76 62C76 44 48 10 48 10Z"/><path d="M36 62A12 12 0 0 0 48 74"/>',
    "algae": '<circle cx="32" cy="36" r="16"/><circle cx="64" cy="32" r="12"/><circle cx="50" cy="66" r="18"/><circle cx="50" cy="66" r="4"/><circle cx="32" cy="36" r="3"/>',
    "shrimp": '<path d="M74 22Q90 52 66 72Q44 88 22 74L30 64Q46 74 60 62Q74 48 64 28Z"/><path d="M74 22L86 10M70 24L72 8M22 74L10 84M22 74L10 68M44 66L40 80M54 60L54 76"/>',
    "lobster": '<path d="M40 40H56V78H40Z"/><path d="M42 40Q26 34 24 22M54 40Q70 34 72 22"/><path d="M14 22Q22 6 32 20Q24 30 14 22ZM64 20Q74 6 82 22Q72 30 64 20Z"/><path d="M40 78L30 90M56 78L66 90M48 78V90"/>',
    "bird": '<path d="M56 12Q70 10 70 24Q70 36 58 46"/><path d="M56 12L46 18L52 22"/><path d="M58 46Q82 46 84 60Q72 70 50 68Q36 64 34 52Q46 44 58 46Z"/><path d="M52 68L48 90M60 68L64 90"/>',
    "fish": '<path d="M10 48Q40 20 70 48Q40 76 10 48ZM70 48L88 32V64Z"/><circle cx="26" cy="44" r="3"/>',
    "pellet": '<circle cx="30" cy="62" r="13"/><circle cx="58" cy="64" r="13"/><circle cx="44" cy="38" r="13"/><circle cx="72" cy="38" r="10"/>',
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


# 鮭魚側視：吻端為原點、朝左；紡錘形、背鰭一枚、背鰭後有脂鰭、尾鰭分叉、背部小黑點、側面剖開一塊看到魚肉。
def salmon(x, y, s, fid):
    spots = "".join(
        f'<circle cx="{90+i*46}" cy="{-50+(i%3)*9}" r="4" fill="#26414a"/>'
        for i in range(8)
    )
    return f"""<g transform="translate({x} {y}) scale({s})">
    <path fill="#bad1d4" stroke="#fff9ea" stroke-width="4" d="M250 -78L292 -122L336 -74Z"/>
    <path fill="#bad1d4" stroke="#fff9ea" stroke-width="3" d="M462 -44Q480 -66 500 -38Z"/>
    <path fill="#d5e3e6" stroke="#fff9ea" stroke-width="4" d="M0 0Q40 -52 160 -72Q330 -88 470 -46Q520 -30 560 -14L626 -64Q608 0 626 64L560 14Q520 30 470 44Q330 84 160 70Q40 56 0 0Z"/>
    <path fill="#7f9aa4" opacity=".55" d="M30 -26Q120 -66 300 -74Q440 -70 540 -24Q420 -46 300 -46Q150 -44 30 -26Z"/>
    {spots}
    <path fill="#e9ddd2" d="M170 -28Q320 -48 450 -16Q330 46 170 34Q150 4 170 -28Z"/>
    <path id="{fid}" fill="#f08a5d" opacity="0" d="M170 -28Q320 -48 450 -16Q330 46 170 34Q150 4 170 -28Z"/>
    <path fill="none" stroke="#fff9ea" stroke-width="3" opacity=".6" d="M200 -24Q230 6 210 30M260 -32Q292 2 266 36M320 -34Q352 2 326 34M380 -28Q410 0 388 28"/>
    <path fill="none" stroke="#49727a" stroke-width="4" d="M96 -48Q120 0 96 48"/>
    <path fill="#bad1d4" stroke="#fff9ea" stroke-width="3" d="M120 30L178 62L172 30Z"/>
    <path fill="none" stroke="#205263" stroke-width="4" d="M2 2L34 10"/>
    <circle cx="52" cy="-16" r="12" fill="#fff9ea"/><circle cx="52" cy="-16" r="6" fill="#04131d"/>
    </g>"""


# 磷蝦側視：頭朝右；半透明細長身體、分節腹部、大黑眼、長觸角、胸足一排、綠色消化腺。
def krill(x, y, s):
    segs = "".join(
        f'<path d="M{20+i*30} {-16+i*0.4}V{10-i*0.2}" stroke="#80e3d5" stroke-width="2" opacity=".7"/>'
        for i in range(6)
    )
    legs = "".join(
        f'<path d="M{196+i*16} 14l{-6+i} 34" stroke="#bad1d4" stroke-width="3"/>'
        for i in range(7)
    )
    return (
        f"""<g transform="translate({x} {y}) scale({s})">
    <path fill="#bfe3e8" fill-opacity=".35" stroke="#fff9ea" stroke-width="3" d="M-40 -20L0 -10L-30 2L0 8L-42 22L-26 0Z"/>
    <path fill="#bfe3e8" fill-opacity=".35" stroke="#fff9ea" stroke-width="4" d="M0 -10Q90 -24 190 -22Q260 -36 304 -12Q308 8 266 16L190 18Q90 16 0 8Z"/>
    {segs}{legs}
    <ellipse cx="236" cy="-2" rx="30" ry="12" fill="#7ec46b" opacity=".85"/>
    <g class="kdot">"""
        + "".join(
            f'<circle cx="{40+i*34}" cy="{-4+(i%2)*6}" r="6" fill="#e0533c"/>'
            for i in range(6)
        )
        + """</g>
    <path fill="none" stroke="#bad1d4" stroke-width="3" d="M300 -14Q360 -60 440 -50M304 -8Q370 -20 430 0"/>
    <circle cx="300" cy="-4" r="14" fill="#04131d" stroke="#fff9ea" stroke-width="3"/>
    </g>"""
    )


cells = "".join(
    f'<g class="cell"><circle cx="{x}" cy="{y}" r="{r}" fill="#3f8f5a" fill-opacity=".75" stroke="#9fe0a4" stroke-width="3"/>'
    f'<circle class="red" cx="{x+3}" cy="{y-2}" r="{r*0.45:.0f}" fill="#e0533c"/></g>'
    for x, y, r in [
        (280, 190, 34),
        (360, 140, 26),
        (440, 196, 40),
        (540, 150, 30),
        (630, 200, 36),
        (720, 146, 28),
        (800, 196, 32),
    ]
)


def arrow(cls, y0, y1):
    return (
        f'<path class="{cls}" d="M540 {y0}V{y1}M516 {y1-26}L540 {y1}L564 {y1-26}" stroke="#efca87" stroke-width="6" '
        f'fill="none" stroke-linecap="round" stroke-dasharray="400" stroke-dashoffset="400"/>'
    )


# 蝦紅素示意：兩端各一個環，中間一條長鏈（Ambati 2014 結構描述：two terminal rings joined by a polyene chain）
ring = (
    lambda cx: "M"
    + "L".join(
        f"{cx+90*__import__('math').cos((a*60+30)/180*3.14159):.1f} {520+90*__import__('math').sin((a*60+30)/180*3.14159):.1f}"
        for a in range(6)
    )
    + "Z"
)
chain = (
    "M318 520"
    + "".join(f"L{318+i*34} {505 if i % 2 else 535}" for i in range(1, 14))
    + "L762 520"
)

BODY = {
    "ask": polar("ap", "fillet")
    + '<div class="word q3" data-in="c01:0.12">鮭魚的肉，<b>為什麼是橘紅色？</b></div>',
    "pig": polar("tp", "steaks")
    + '<div class="word small" style="top:830px" data-in="c02:0.6">吃進去的一種色素</div>'
    + '<div class="word" style="top:930px;font-size:170px;color:var(--salmon)" data-in="c02:{pig}">蝦紅素</div>',
    "mol": diagram(
        f"""<path id="r1" d="{ring(228)}" fill="none" stroke="#f08a5d" stroke-width="10" stroke-linejoin="round" stroke-dasharray="700" stroke-dashoffset="700"/>
        <path id="ch" d="{chain}" fill="none" stroke="#f08a5d" stroke-width="10" stroke-linejoin="round" stroke-dasharray="700" stroke-dashoffset="700"/>
        <path id="r2" d="{ring(852)}" fill="none" stroke="#f08a5d" stroke-width="10" stroke-linejoin="round" stroke-dasharray="700" stroke-dashoffset="700"/>
        <text x="540" y="300" class="sal" style="font-size:110px">蝦紅素</text>"""
    )
    + '<div class="word" style="top:1000px;font-size:92px" data-in="c03:1.0">天然的紅色色素</div>',
    "cant": polar("wp", "vwild")
    + f'<div class="word nos" style="color:var(--warn)" data-in="c04:{{cant}}">{icon("drop", True)}做不出這種色素</div>',
    "chain": diagram(
        f"""<g id="algae">{cells}<text x="540" y="300" class="mint">微小的藻類</text></g>
        {arrow("ar1", 330, 450)}
        <g id="kr">{krill(330, 560, 1.15)}<text x="540" y="680" class="mint">磷蝦</text></g>
        {arrow("ar2", 710, 820)}
        <g id="sa">{salmon(250, 960, 0.95, "flesh")}<text x="540" y="1110" class="sal">魚肉</text></g>"""
    ),
    "farm": polar("fp", "vfarm")
    + f'<div id="feed" class="word nos" data-in="c07:{{feed}}">{icon("pellet")}飼料裡會添加<i>蝦紅素</i></div>',
    "fda": diagram(
        """<rect x="150" y="90" width="780" height="470" rx="18" fill="#0b2c38" stroke="#bad1d4" stroke-width="4"/>
        <rect x="150" y="90" width="780" height="110" rx="18" fill="#123941"/>
        <text x="540" y="166" class="gold" style="font-size:60px">美國食品藥物管理局</text>
        <path d="M220 270H860M220 340H860M220 410H700" stroke="#49727a" stroke-width="10" stroke-linecap="round"/>
        <g id="rule"><rect x="200" y="240" width="680" height="200" fill="#04131d" opacity=".85"/>
        <text x="540" y="330" style="font-size:64px">蝦紅素可以加進</text><text x="540" y="410" class="sal" style="font-size:64px">鮭魚飼料</text></g>
        <defs><linearGradient id="gr" x1="0" x2="1"><stop offset="0" stop-color="#ead8cb"/><stop offset="1" stop-color="#f06a3c"/></linearGradient>
        <clipPath id="barclip"><rect id="barmask" x="150" y="700" width="0" height="120"/></clipPath></defs>
        <rect id="barbox" x="150" y="700" width="780" height="120" rx="60" fill="none" stroke="#49727a" stroke-width="3"/>
        <rect x="150" y="700" width="780" height="120" rx="60" fill="url(#gr)" clip-path="url(#barclip)"/>
        <text id="redder" x="540" y="940" class="gold" style="font-size:80px">讓肉色更紅</text>"""
    ),
    "same": polar("mp", "flamingo")
    + '<div class="tiles">'
    + "".join(
        f'<div class="tile" data-in="c09:{{t{j}}}">{icon(n)}{t}</div>'
        for j, (n, t) in enumerate(
            [("shrimp", "蝦子"), ("lobster", "龍蝦"), ("bird", "紅鶴")]
        )
    )
    + "</div>"
    + '<div class="word" style="top:1180px;font-size:84px" data-in="c09:{same}">同一種色素</div>',
    "end": polar("ep", "fillet")
    + "".join(
        f'<div id="e{i}" class="chip2" data-in="c10:{at}">{icon(name)}<i>{title}</i></div>'
        for i, (name, title, at) in enumerate(
            [
                ("drop", "蝦紅素", 0.3),
                ("algae", "藻類做出來的", 1.0),
                ("fish", "一口一口吃出來的", 1.8),
            ],
            1,
        )
    )
    + '<div id="src">資料：美國 FDA 21 CFR 73.35・UF IFAS FA192・奧斯陸大學・達爾豪斯大學・Ambati 2014｜圖解皆為示意圖<br>照片與影片：Wikimedia Commons，非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]),
    ("pig", ["c02"]),
    ("mol", ["c03"]),
    ("cant", ["c04"]),
    ("chain", ["c05", "c06"]),
    ("farm", ["c07"]),
    ("fda", ["c08"]),
    ("same", ["c09"]),
    ("end", ["c10"]),
]

# 依旁白講到該詞的時間點（秒，從該句開始算）
AT = json.load(open(os.path.join(HERE, "at.json")))
for sid in BODY:
    BODY[sid] = re.sub(
        r"\{(\w+)\}",
        lambda m: str(AT.get(m.group(1), "{" + m.group(1) + "}")),
        BODY[sid],
    )

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(
        f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});'
    )


motion("c03", 0.1, "#r1", "strokeDashoffset:0", 0.5, None, "power1.inOut")
motion("c03", 0.5, "#ch", "strokeDashoffset:0", 0.7, None, "power1.inOut")
motion("c03", 1.1, "#r2", "strokeDashoffset:0", 0.5, None, "power1.inOut")
motion(
    "c05",
    0.2,
    "#in-chain .cell",
    'autoAlpha:1,scale:1,transformOrigin:"50% 50%",stagger:.08',
    0.35,
    'autoAlpha:0,scale:.4,transformOrigin:"50% 50%"',
    "back.out(2)",
)
motion(
    "c05",
    1.2,
    "#in-chain .red",
    "opacity:.45,repeat:3,yoyo:true",
    0.4,
    "opacity:1",
    "sine.inOut",
)
motion("c06", 0.0, "#in-chain .ar1", "strokeDashoffset:0", 0.5, None, "power1.inOut")
motion("c06", 0.3, "#kr", "autoAlpha:1", 0.4, "autoAlpha:0")
motion(
    "c06", 0.8, "#in-chain .kdot circle", "autoAlpha:1,stagger:.06", 0.2, "autoAlpha:0"
)
motion(
    "c06",
    round(AT['sa0'], 2),
    "#in-chain .ar2",
    "strokeDashoffset:0",
    0.5,
    None,
    "power1.inOut",
)
motion("c06", round(AT['sa0']+0.3, 2), "#sa", "autoAlpha:1", 0.4, "autoAlpha:0")
motion("c06", round(AT['flesh'], 2), "#flesh", "opacity:1", 0.9, "opacity:0", "power1.inOut")
motion("c08", AT["rule"], "#rule", "autoAlpha:1", 0.4, "autoAlpha:0")
motion(
    "c08",
    round(AT['bar'], 2),
    "#barmask",
    "attr:{width:780}",
    1.2,
    "attr:{width:0}",
    "power1.inOut",
)
motion("c08", round(AT['bar'], 2), "#barbox", "autoAlpha:1", 0.2, "autoAlpha:0")
motion("c08", round(AT['bar']+0.6, 2), "#redder", "autoAlpha:1", 0.4, "autoAlpha:0")

MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "pig": "inset(0% 50% 0% 50%)",
    "mol": "circle(0% at 50% 44%)",
    "cant": "inset(50% 0% 50% 0%)",
    "chain": "inset(0% 100% 0% 0%)",
    "farm": "inset(0% 50% 0% 50%)",
    "fda": "inset(100% 0% 0% 0%)",
    "same": "inset(50% 0% 50% 0%)",
    "end": "inset(0% 0% 0% 100%)",
}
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
            media = f"#v-{sid}, #vn-{sid}, #{VIDEO_BOX[sid]}"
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
<title>鮭魚為什麼是橘紅色</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species14" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species14"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
