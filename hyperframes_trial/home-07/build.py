"""海鮮冷知識：蝦子去腸泥，牙籤挑還是開背。依旁白長度排時間軸，產生 index.html。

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
#ap img { object-position:50% 45%; }
#vp { top:219px; width:1080px; }
#vp .crop { height:640px; }
#vp img { object-position:46% 42%; }
.art { top:210px; width:100%; }
.art text { fill:var(--ink); font-size:54px; text-anchor:middle; }
.art .gold { fill:var(--gold); }
.art .mint { fill:var(--ice); }
.art .warn { fill:var(--warn); }
.art .small { font-size:34px; }
.art .big { font-size:96px; }
.label { left:78px; top:216px; font-size:32px; color:var(--muted); }
.word { width:100%; text-align:center; font-size:96px; color:var(--gold); }
.mid { top:1190px; font-size:72px; }
.line2 { top:1000px; font-size:64px; color:var(--ink); }
.q3 { top:1010px; text-align:left; padding-left:82px; line-height:1.12; }
.q3 b { display:block; color:var(--ink); font-size:126px; }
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
#ep img { object-position:50% 70%; }
.chip2 { left:90px; width:900px; font-size:60px; display:flex; align-items:center; gap:32px; border-bottom:2px solid var(--rule); padding-bottom:22px; }
.chip2 i { margin-left:auto; }
#e1 { top:889px; } #e2 { top:1029px; } #e3 { top:1169px; }
#e3 .icon { color:var(--gold); }
#pick, #tap, #steam, #knife, #w1, #w2 { opacity:0; visibility:hidden; }
#src { left:24px; right:24px; top:1640px; font-size:25px; color:var(--muted); font-weight:500; line-height:1.45; }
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
    "pick": '<path d="M18 84L78 14"/><path d="M30 46Q40 58 52 50T76 56"/>',
    "knife": '<path d="M16 80L64 32Q78 20 88 14Q86 30 74 42L30 88Z"/><path d="M16 80L6 90"/>',
    "check": '<path d="M16 50L38 72L80 26"/>',
    "eye": '<path d="M8 48Q48 10 88 48Q48 86 8 48Z"/><circle cx="48" cy="48" r="13"/>',
    "mouth": '<path d="M12 40Q48 30 84 40Q74 80 48 80Q22 80 12 40Z"/><path d="M12 40Q48 54 84 40"/>',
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


def arc_point(r, deg):
    a = math.radians(deg)
    return round(r * math.cos(a), 1), round(r * math.sin(a), 1)


def bez(p, t):
    u = 1 - t
    return tuple(
        round(
            u**3 * p[0][i]
            + 3 * u * u * t * p[1][i]
            + 3 * u * t * t * p[2][i]
            + t**3 * p[3][i],
            1,
        )
        for i in (0, 1)
    )


# 去頭剝殼的蝦身側視：頭端在左、背部朝上拱起，尾扇在右。腸泥沿背線內側。
BACK = [(190, 600), (300, 400), (620, 340), (830, 500)]
BELLY = [(250, 720), (380, 520), (700, 470), (860, 560)]
VEIN = [(214, 616), (318, 432), (618, 374), (816, 522)]


def cubic(p):
    return f"M{p[0][0]} {p[0][1]}C{p[1][0]} {p[1][1]} {p[2][0]} {p[2][1]} {p[3][0]} {p[3][1]}"


def shrimp_side(vein_id="", cut=False):
    b = BELLY
    body = (
        cubic(BACK)
        + f"L{b[3][0]} {b[3][1]}C{b[2][0]} {b[2][1]} {b[1][0]} {b[1][1]} {b[0][0]} {b[0][1]}"
        + f"Q150 690 {BACK[0][0]} {BACK[0][1]}Z"
    )
    segs = "".join(
        f'<path d="M{bez(BACK, t)[0]} {bez(BACK, t)[1]+6}L{bez(BELLY, t)[0]} {bez(BELLY, t)[1]-6}"/>'
        for t in (0.2, 0.34, 0.48, 0.62, 0.76, 0.88)
    )
    vid = f' id="{vein_id}"' if vein_id else ""
    cutline = (
        f'<path id="cutline" d="{cubic(BACK)}" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100" '
        f'fill="none" stroke="#efca87" stroke-width="8" stroke-linecap="round"/>'
        if cut
        else ""
    )
    # 尾扇：尾節加兩側尾肢，往右下張開；腹側一排泳足。
    fan = "".join(
        f'<g transform="translate(842 540) rotate({a})"><path d="M0 -15Q74 -30 {L} 0Q74 30 0 15Z" '
        f'fill="#e9a596" stroke="#fff9ea" stroke-width="5" stroke-linejoin="round"/></g>'
        for a, L in ((8, 118), (62, 118), (35, 132))
    )
    legs = "".join(
        f'<path d="M{bez(BELLY, t)[0]} {bez(BELLY, t)[1]-4}l-18 46"/>'
        for t in (0.22, 0.34, 0.46, 0.58, 0.7)
    )
    return f"""<g stroke="#e9a596" stroke-width="9" stroke-linecap="round">{legs}</g>{fan}
    <path d="{body}" fill="#f2c4b6" stroke="#fff9ea" stroke-width="7" stroke-linejoin="round"/>
    <path d="M232 690C380 520 680 480 842 560" fill="none" stroke="#e39a8b" stroke-width="10" stroke-linecap="round" opacity=".7"/>
    <g stroke="#d98f80" stroke-width="3" opacity=".8">{segs}</g>
    <path{vid} d="{cubic(VEIN)}" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="0" fill="none" stroke="#3b2b2b" stroke-width="10" stroke-linecap="round"/>{cutline}"""


def pot(x, y):
    flames = "".join(
        f'<path d="M{x+i} {y+310}q-22 -36 0 -70q22 34 0 70Z"/>' for i in (90, 150, 210)
    )
    return f"""<g id="pot"><path d="M{x} {y+60}H{x+300}L{x+272} {y+200}Q{x+266} {y+226} {x+236} {y+226}H{x+64}Q{x+34} {y+226} {x+28} {y+200}Z" fill="#49727a" stroke="#fff9ea" stroke-width="6"/>
    <path d="M{x-30} {y+80}H{x}M{x+300} {y+80}H{x+330}M{x-12} {y+46}H{x+312}" stroke="#fff9ea" stroke-width="8" stroke-linecap="round"/>
    <g fill="#ff9278" stroke="#fff9ea" stroke-width="3">{flames}</g></g>"""


PX, PY = bez(VEIN, 0.42)


def toothpick():
    return (
        f'<g transform="translate({PX} {PY})"><g id="pick">'
        f'<path d="M0 0L150 -330" stroke="#e8cf9a" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M0 0L22 -48" stroke="#efca87" stroke-width="16" stroke-linecap="round"/>'
        f"</g></g>"
    )


def strand():
    return (
        f'<path id="strand" d="M{PX} {PY}C{PX-10} {PY-80} {PX+30} {PY-140} {PX} {PY-190}" pathLength="100" '
        f'stroke-dasharray="100 100" stroke-dashoffset="100" fill="none" stroke="#3b2b2b" stroke-width="10" stroke-linecap="round"/>'
    )


# 刀尖在原點、刀身往右上；沿背線取點移動，刀尖貼著背走。
KNIFE_PATH = [bez(BACK, t) for t in (0.06, 0.3, 0.55, 0.8, 0.95)]


def knife():
    x0, y0 = KNIFE_PATH[0]
    return (
        f'<g transform="translate({x0} {y0 + 160})"><g id="knife">'
        '<path d="M0 0Q90 -40 190 -150L214 -122Q120 -30 0 0Z" fill="#bad1d4" stroke="#fff9ea" stroke-width="5" stroke-linejoin="round"/>'
        '<path d="M214 -136L290 -214" stroke="#49727a" stroke-width="30" stroke-linecap="round"/>'
        "</g></g>"
    )


def tap():
    return (
        '<g id="tap"><path d="M140 230H420Q460 230 460 270V300" stroke="#bad1d4" stroke-width="30" fill="none" stroke-linecap="round"/>'
        '<path id="stream" d="M460 320V560" stroke="#80e3d5" stroke-width="16" stroke-dasharray="30 18" stroke-linecap="round"/>'
        '<text x="270" y="340" class="mint">冷水</text></g>'
    )


SHIFT = '<g transform="translate(0 160)">'

BODY = {
    "ask": polar("ap", "pile")
    + '<div class="word q3" data-in="c01:0.12">蝦子去腸泥，<b>牙籤還是開背？</b></div>',
    "vein": polar("vp", "vein")
    + '<div class="word line2" data-in="c02:1.6">蝦背上那條黑黑的線</div>'
    + '<div class="word mid" data-in="c02:3.2">其實是蝦的消化道</div>',
    "ok": diagram(
        '<text x="540" y="120" class="gold big">不一定要去掉</text>'
        + '<g transform="translate(270 180) scale(.5)">'
        + shrimp_side()
        + "</g>"
        + '<g id="steam" stroke="#bad1d4" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8">'
        + '<path d="M450 560q-20 -30 0 -60t0 -60"/><path d="M540 560q-20 -30 0 -60t0 -60"/><path d="M630 560q-20 -30 0 -60t0 -60"/></g>'
        + pot(390, 560)
    )
    + '<div class="word mid" data-in="c03:1.6">煮熟，留著也可以吃</div>',
    "why": diagram(
        '<g transform="translate(170 260) scale(3)" fill="none" stroke="#80e3d5" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">'
        + ICONS["mouth"]
        + "</g>"
        + '<g transform="translate(622 260) scale(3)" fill="none" stroke="#efca87" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">'
        + ICONS["eye"]
        + "</g>"
        + '<text x="314" y="680" class="mint big" id="w1">口感</text>'
        + '<text x="766" y="680" class="gold big" id="w2">外觀</text>'
    )
    + '<div class="word mid" style="color:#fff9ea" data-in="c04:0.6">多半是為了口感和外觀</div>',
    "pick": diagram(
        '<text x="540" y="120" class="gold big">第一種：牙籤</text>'
        + SHIFT
        + shrimp_side("vein1")
        + strand()
        + toothpick()
        + "</g>"
    )
    + '<div class="word mid" data-in="c06:0.5">慢慢抽出來</div>',
    "cut": diagram(
        '<text x="540" y="120" class="gold big">第二種：開背</text>'
        + SHIFT
        + shrimp_side("vein2", cut=True)
        + "</g>"
        + knife()
        + tap()
    )
    + '<div class="word mid" style="color:#80e3d5" data-in="c08:0.6">冷水沖乾淨</div>',
    "end": polar("ep", "pile2")
    + "".join(
        f'<div id="e{i}" class="chip2" data-in="c09:{at}">{icon(name)}<i>{title}</i></div>'
        for i, (name, title, at) in enumerate(
            [
                ("pick", "牙籤：從蝦背挑出來", 0.9),
                ("knife", "開背：劃開再沖水", 2.4),
                ("check", "兩種都能去掉腸泥", 4.4),
            ],
            1,
        )
    )
    + '<div id="src">資料：漁業署《漁業推廣》第348期・Auburn大學推廣處・北卡州立大學推廣處・香蘭女子短期大學・Monterey Bay Aquarium<br>蝦、牙籤、刀、鍋為示意圖｜照片：Wikimedia Commons，非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]),
    ("vein", ["c02"]),
    ("ok", ["c03"]),
    ("why", ["c04"]),
    ("pick", ["c05", "c06"]),
    ("cut", ["c07", "c08"]),
    ("end", ["c09"]),
]

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(
        f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});'
    )


motion(
    "c03", 1.4, "#steam", "autoAlpha:.8,y:-20", 0.8, "autoAlpha:0,y:20", "power2.out"
)
motion("c03", 2.2, "#steam", "y:-34,repeat:3,yoyo:true", 0.5, None, "sine.inOut")
motion(
    "c04",
    0.2,
    "#w1, #w2",
    "autoAlpha:1,y:0,stagger:0.35",
    0.4,
    "autoAlpha:0,y:30",
    "power2.out",
)
motion("c05", 1.0, "#pick", "autoAlpha:1,y:0", 0.9, "autoAlpha:0,y:-220", "power2.out")
motion("c05", 3.0, "#pick", "x:6,y:-16", 0.6, None, "power2.out")
motion("c06", 0.1, "#pick", "x:10,y:-190", 1.6, None, "power1.inOut")
motion("c06", 0.1, "#strand", "strokeDashoffset:0", 1.6, None, "power1.inOut")
motion("c06", 0.1, "#vein1", "strokeDashoffset:100", 1.6, None, "power1.inOut")
motion(
    "c07",
    0.3,
    "#knife",
    "autoAlpha:1,x:0,y:0",
    0.5,
    "autoAlpha:0,x:60,y:-60",
    "power2.out",
)
motion("c07", 0.9, "#cutline", "strokeDashoffset:0", 1.8)
KX0, KY0 = KNIFE_PATH[0]
CUSTOM.append(
    'tl.to("#knife",{keyframes:['
    + ",".join(
        f'{{x:{x - KX0:.1f},y:{y - KY0:.1f},duration:0.45,ease:"none"}}'
        for x, y in KNIFE_PATH[1:]
    )
    + "]},{c07}+0.9);"
)
motion("c08", 0, "#knife", "autoAlpha:0", 0.3)
motion("c08", 0.1, "#tap", "autoAlpha:1", 0.38, "autoAlpha:0")
motion("c08", 0.1, "#stream", "strokeDashoffset:-480", 2.8)
motion("c08", 0.7, "#vein2", "strokeDashoffset:-100", 1.8, None, "power1.inOut")

# 各幕遮罩的收合方向。
MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "vein": "inset(0% 50% 0% 50%)",
    "ok": "inset(50% 0% 50% 0%)",
    "why": "circle(0% at 50% 44%)",
    "pick": "inset(100% 0% 0% 0%)",
    "cut": "inset(0% 100% 0% 0%)",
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
<title>蝦子去腸泥：牙籤挑還是開背</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home07" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["home07"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
