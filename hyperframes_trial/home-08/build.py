"""海鮮冷知識：透抽怎麼處理。依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。事實與禁區見 事實表.md。
"""

import json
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
.stage, .vclip, .vnote, #ep { opacity:0; visibility:hidden; }
#in-ask { opacity:1; visibility:visible; }
.crop img { width:100%; height:100%; display:block; object-fit:cover; }
.pc { text-align:center; font-size:26px; line-height:52px; font-weight:500; color:var(--muted); }
.note,.vnote { position:absolute; inset:24px 24px auto auto; background:#04131dec; padding:8px 18px; font-size:28px; }
#ap { top:209px; width:1080px; }
#ap .crop { height:740px; border-radius:0 0 240px 0; }
#ap img { object-position:50% 50%; }
#pp { top:250px; left:60px; width:960px; }
#pp .crop { height:470px; border-radius:0 200px 0 0; }
#pp img { object-position:50% 50%; }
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
.icon { width:80px; height:80px; flex:none; color:var(--ice); }
.bubbles { position:absolute; inset:0; width:100%; }
.chapters { position:absolute; top:1390px; left:316px; width:448px; display:flex; gap:12px; }
.chapters span { height:5px; flex:1; background:#45636b; border-radius:4px; }
.chapters:before,.chapters:after { content:""; position:absolute; top:-11px; width:206px; height:28px; opacity:.18; background:repeat-x center / 28px 28px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Cpath d='M0 14Q7 5 14 14T28 14' fill='none' stroke='%2380e3d5' stroke-width='4'/%3E%3C/svg%3E"); }
.chapters:before { right:480px; }
.chapters:after { left:480px; }
.chapters span.done { background:var(--gold); }

#ep { top:219px; width:900px; left:90px; border:0; }
#ep .crop { height:556px; border-radius:450px 450px 0 0 / 260px 260px 0 0; border-bottom:3px solid var(--gold); }
#v-end { inset:219px auto auto 90px; width:900px; height:556px; border-radius:450px 450px 0 0 / 260px 260px 0 0; }
#vn-end { top:300px; right:120px; }
.vclip { object-fit:cover; }
.chip2 { left:90px; width:900px; font-size:54px; display:flex; align-items:center; gap:32px; border-bottom:2px solid var(--rule); padding-bottom:16px; }
.chip2 i { margin-left:auto; }
#e1 { top:860px; } #e2 { top:972px; } #e3 { top:1084px; } #e4 { top:1196px; }
#e4 .icon { color:var(--gold); }
#reach, #reachhead, #towel, #knife { opacity:0; visibility:hidden; }
#src { left:24px; right:24px; top:1640px; font-size:25px; color:var(--muted); font-weight:500; line-height:1.45; }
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
VIDEOS = {"end": "vsquid"}
VNOTES = {"end": "實拍：Alloteuthis subulata"}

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
    "pull": '<path d="M84 48H18"/><path d="M38 28L18 48L38 68"/>',
    "feather": '<path d="M18 80C28 42 58 20 82 14C78 42 56 70 18 80Z"/><path d="M18 80L62 34"/>',
    "peel": '<path d="M14 72Q46 22 82 30"/><path d="M14 72Q42 62 60 84"/>',
    "eye": '<path d="M8 48Q48 10 88 48Q48 86 8 48Z"/><circle cx="48" cy="48" r="13"/>',
}


def icon(name):
    return (
        f'<svg class="icon {name}" viewBox="0 0 96 96" fill="none" stroke="currentColor" '
        f'stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{ICONS[name]}</svg>'
    )


def diagram(content):
    return f'<svg class="art" viewBox="0 0 1080 1140">{content}</svg><div class="label">示意圖</div>'


# 透抽側視，外套膜開口在原點、往右變細到尾尖；菱形的鰭在後段上下兩側（照實照：鰭在尾端、尾尖成箭頭狀）。
MANTLE = "M0 -90C210 -100 430 -70 550 0C430 70 210 100 0 90Z"
FIN_T = "M250 -84Q420 -196 546 -6Q430 -54 250 -84Z"
FIN_B = "M250 84Q420 196 546 6Q430 54 250 84Z"
SPOTS = [
    (60, -40, 7),
    (120, 30, 6),
    (190, -55, 8),
    (230, 40, 5),
    (300, -20, 7),
    (360, 45, 6),
    (420, -25, 5),
    (100, -70, 4),
    (270, 70, 4),
]
FLESH = "#f6eee6"
SKIN = "#b4664f"


def spots(fill, opacity):
    return "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity="{opacity}"/>'
        for x, y, r in SPOTS
    )


def mantle(fill=FLESH, fill_opacity=1, fins=True):
    fin = (
        f'<path d="{FIN_T}" fill="{fill}" fill-opacity="{fill_opacity}" stroke="#fff9ea" stroke-width="5" stroke-linejoin="round"/>'
        f'<path d="{FIN_B}" fill="{fill}" fill-opacity="{fill_opacity}" stroke="#fff9ea" stroke-width="5" stroke-linejoin="round"/>'
        if fins
        else ""
    )
    return f'{fin}<path d="{MANTLE}" fill="{fill}" fill-opacity="{fill_opacity}" stroke="#fff9ea" stroke-width="6" stroke-linejoin="round"/>'


# 頭與腕：頭在原點，八隻腕＋兩隻較長的觸腕往左；吸盤點在腕的下緣。
ARMS = [
    (-60, -40, -330, -120),
    (-62, -22, -360, -60),
    (-64, -6, -380, -10),
    (-64, 10, -370, 40),
    (-62, 26, -350, 90),
    (-60, 42, -320, 140),
]
TENTACLES = [(-60, -12, -440, -40), (-60, 16, -430, 60)]


def arm_path(x0, y0, x1, y1):
    mx = (x0 + x1) / 2
    return f"M{x0} {y0}C{mx} {y0 + (y1 - y0) * 0.2 - 18} {mx} {y1 + 18} {x1} {y1}"


def sucker_points(x0, y0, x1, y1):
    pts = []
    for t in (0.3, 0.45, 0.6, 0.75, 0.88):
        mx = (x0 + x1) / 2
        p = [(x0, y0), (mx, y0 + (y1 - y0) * 0.2 - 18), (mx, y1 + 18), (x1, y1)]
        u = 1 - t
        x = (
            u**3 * p[0][0]
            + 3 * u * u * t * p[1][0]
            + 3 * u * t * t * p[2][0]
            + t**3 * p[3][0]
        )
        y = (
            u**3 * p[0][1]
            + 3 * u * u * t * p[1][1]
            + 3 * u * t * t * p[2][1]
            + t**3 * p[3][1]
        )
        pts.append((round(x, 1), round(y + 9, 1)))
    return pts


def head(eye_id="", beak_id="", suckers=False):
    arms = "".join(
        f'<path d="{arm_path(*a)}" stroke="#e8c9b8" stroke-width="18" fill="none" stroke-linecap="round"/>'
        for a in ARMS
    )
    tents = "".join(
        f'<path d="{arm_path(*a)}" stroke="#e8c9b8" stroke-width="10" fill="none" stroke-linecap="round"/>'
        f'<ellipse cx="{a[2] + 18}" cy="{a[3]}" rx="30" ry="12" fill="#e8c9b8"/>'
        for a in TENTACLES
    )
    sk = (
        "".join(
            f'<circle class="sk" cx="{x}" cy="{y}" r="5" fill="#fff9ea" stroke="#c99a86" stroke-width="2"/>'
            for a in ARMS
            for x, y in sucker_points(*a)
        )
        if suckers
        else ""
    )
    eid = f' id="{eye_id}"' if eye_id else ""
    bid = f' id="{beak_id}"' if beak_id else ""
    return (
        f"{tents}{arms}{sk}"
        '<ellipse cx="0" cy="0" rx="72" ry="76" fill="#efd8ca" stroke="#fff9ea" stroke-width="6"/>'
        f'<g{bid}><path d="M-92 -14L-62 0L-92 14Z" fill="#2b2320" stroke="#fff9ea" stroke-width="3" stroke-linejoin="round"/></g>'
        f'<g{eid}><circle cx="-6" cy="-16" r="30" fill="#2f4f57" stroke="#fff9ea" stroke-width="5"/>'
        '<circle cx="-6" cy="-16" r="13" fill="#0b1a20"/><circle cx="-14" cy="-24" r="5" fill="#fff9ea"/></g>'
    )


def viscera(ink_id=""):
    iid = f' id="{ink_id}"' if ink_id else ""
    return (
        '<path d="M40 -20C140 -52 300 -42 380 -6C300 30 140 46 40 22Z" fill="#b07a63" stroke="#fff9ea" stroke-width="3" opacity=".92"/>'
        f'<g{iid}><path d="M62 -12C160 -30 260 -26 320 -14" stroke="#23262e" stroke-width="11" fill="none" stroke-linecap="round"/>'
        '<path d="M80 -15C170 -29 250 -26 300 -17" stroke="#9aa3ad" stroke-width="2.5" fill="none" stroke-linecap="round"/></g>'
    )


def gut_scene():
    # 外層 g 負責縮放定位，被 GSAP 動到的是裡面沒有 transform 的 g。
    return (
        '<text x="540" y="120" class="gold big">第一步：內臟</text>'
        '<g transform="translate(180 390) scale(.75)">'
        f'<g id="hg"><g transform="translate(380 0)">{viscera()}{head()}</g></g>'
        f'<g id="mt"><g transform="translate(430 0)">{mantle(FLESH, 0.55)}{spots(SKIN, 0.45)}</g></g>'
        "</g>"
        '<path id="reach" d="M300 250C380 230 450 300 520 368" pathLength="100" stroke-dasharray="100 100" stroke-dashoffset="100" '
        'fill="none" stroke="#efca87" stroke-width="12" stroke-linecap="round"/>'
        '<path id="reachhead" d="M520 368l-40 -4M520 368l-6 -40" stroke="#efca87" stroke-width="12" stroke-linecap="round" fill="none"/>'
    )


def ink_scene():
    return (
        '<text x="540" y="120" class="gold big">內臟上的墨囊</text>'
        '<g transform="translate(220 470) scale(1.6)">'
        '<path d="M40 -20C140 -52 300 -42 380 -6C300 30 140 46 40 22Z" fill="#b07a63" stroke="#fff9ea" stroke-width="3"/>'
        '<g id="inkmove"><path d="M62 -12C160 -30 260 -26 320 -14" stroke="#23262e" stroke-width="11" fill="none" stroke-linecap="round"/>'
        '<path d="M80 -15C170 -29 250 -26 300 -17" stroke="#9aa3ad" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
        '<path d="M190 -30V-96" stroke="#bad1d4" stroke-width="3"/>'
        '<text x="190" y="-108" class="small" style="font-size:36px">墨囊</text></g>'
        "</g>"
    )


def tap():
    return (
        '<g id="tap"><path d="M180 230H420Q460 230 460 270V300" stroke="#bad1d4" stroke-width="30" fill="none" stroke-linecap="round"/>'
        '<path id="stream" d="M460 320V640" stroke="#80e3d5" stroke-width="16" stroke-dasharray="30 18" stroke-linecap="round"/>'
        '<text x="290" y="340" class="mint">流水</text></g>'
    )


def rinse_scene():
    return (
        '<text x="540" y="120" class="gold big">裡面清乾淨</text>'
        f'<g transform="translate(460 560) rotate(90) scale(.7)">{mantle()}{spots(SKIN, 0.45)}</g>'
        '<ellipse cx="460" cy="562" rx="60" ry="14" fill="#0b2c36" stroke="#fff9ea" stroke-width="4"/>'
        + tap()
    )


def skin_scene():
    return (
        '<text x="540" y="120" class="gold big">第三步：外皮</text>'
        '<defs><clipPath id="skinclip"><rect id="skinrect" x="-20" y="-120" width="600" height="240"/></clipPath></defs>'
        '<g transform="translate(250 500)">'
        f'<g id="finT"><path d="{FIN_T}" fill="{SKIN}" stroke="#fff9ea" stroke-width="5" stroke-linejoin="round"/></g>'
        f'<g id="finB"><path d="{FIN_B}" fill="{SKIN}" stroke="#fff9ea" stroke-width="5" stroke-linejoin="round"/></g>'
        f'<path d="{MANTLE}" fill="{FLESH}" stroke="#fff9ea" stroke-width="6" stroke-linejoin="round"/>'
        f'<g clip-path="url(#skinclip)"><path d="{MANTLE}" fill="{SKIN}"/>{spots("#7a3a2c", 0.8)}</g>'
        f'<path d="{MANTLE}" fill="none" stroke="#fff9ea" stroke-width="6" stroke-linejoin="round"/>'
        '<g transform="translate(240 0)"><g id="towel"><g transform="rotate(-8)">'
        '<rect x="-46" y="-80" width="92" height="160" rx="10" fill="#fff9ea" stroke="#bad1d4" stroke-width="4"/>'
        '<path d="M-30 -50H30M-30 -20H30M-30 10H30M-30 40H30" stroke="#bad1d4" stroke-width="3"/></g></g></g>'
        "</g>"
    )


KNIFE_FROM = (-380, -150)
KNIFE_TO = (-120, 150)


def head_scene():
    return (
        '<text x="540" y="120" class="gold big">最後：頭</text>'
        f'<g transform="translate(700 500) scale(1.2)">{head("eye", "beak", suckers=True)}'
        f'<g transform="translate({KNIFE_FROM[0]} {KNIFE_FROM[1]})"><g id="knife">'
        '<path d="M0 0Q60 -26 130 -100L148 -82Q84 -20 0 0Z" fill="#bad1d4" stroke="#fff9ea" stroke-width="4" stroke-linejoin="round"/>'
        '<path d="M148 -92L196 -142" stroke="#49727a" stroke-width="22" stroke-linecap="round"/>'
        "</g></g></g>"
    )


BODY = {
    "ask": polar("ap", "whole")
    + '<div class="word q3" data-in="c01:0.12">買回家的透抽，<b>要怎麼處理？</b></div>',
    "gut": diagram(gut_scene())
    + '<div class="word line2" data-in="c02:1.6">把連著的地方撥開</div>'
    + '<div class="word mid" data-in="c03:0.8">頭和內臟一起拉出來</div>',
    "ink": diagram(ink_scene())
    + '<div class="word line2" style="color:#ff9278" data-in="c04:2.2">弄破會染黑</div>'
    + '<div class="word mid" data-in="c04:3.6">輕輕分開</div>',
    "pen": polar("pp", "pen")
    + '<div class="word line2" data-in="c05:0.3">第二步：抽掉軟骨</div>'
    + '<div class="word mid" data-in="c05:2.4">透明的軟骨</div>',
    "rinse": diagram(rinse_scene()),
    "skin": diagram(skin_scene())
    + '<div class="word line2" data-in="c07:1.0">先把鰭拉開，再撕皮</div>'
    + '<div class="word mid" style="color:#80e3d5" data-in="c08:0.4">用紙巾抓住，比較不滑</div>',
    "head": diagram(head_scene())
    + '<div class="word line2" data-in="c09:1.0">眼睛和硬硬的嘴拿掉</div>'
    + '<div class="word mid" data-in="c10:0.3">吸盤用刀刮掉</div>',
    "end": polar("ep", "vsquid")
    + "".join(
        f'<div id="e{i}" class="chip2" data-in="c11:{at}">{icon(name)}<i>{title}</i></div>'
        for i, (name, title, at) in enumerate(
            [
                ("pull", "拉內臟", 0.6),
                ("feather", "抽軟骨", 1.5),
                ("peel", "撕外皮", 2.4),
                ("eye", "去掉眼睛和嘴", 3.4),
            ],
            1,
        )
    )
    + '<div id="src">資料：千葉縣水產課・島根縣濱田市・Boston University・Kikkoman<br>透抽與工具為示意圖｜照片／影片：Wikimedia Commons，非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]),
    ("gut", ["c02", "c03"]),
    ("ink", ["c04"]),
    ("pen", ["c05"]),
    ("rinse", ["c06"]),
    ("skin", ["c07", "c08"]),
    ("head", ["c09", "c10"]),
    ("end", ["c11"]),
]

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(
        f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});'
    )


motion(
    "c02",
    0.5,
    "#reach",
    "autoAlpha:1,strokeDashoffset:0",
    1.0,
    "autoAlpha:1,strokeDashoffset:100",
    "power2.out",
)
motion("c02", 1.4, "#reachhead", "autoAlpha:1", 0.3, "autoAlpha:0")
motion("c03", 0.1, "#reach, #reachhead", "autoAlpha:0", 0.3)
motion("c03", 0.4, "#hg", "x:-140", 1.8, None, "power1.inOut")
motion("c03", 0.4, "#mt", "x:190", 1.8, None, "power1.inOut")
motion("c04", 3.6, "#inkmove", "y:-40", 1.2, None, "power1.inOut")
motion("c06", 0.0, "#stream", "strokeDashoffset:-480", 2.2)
motion("c07", 0.9, "#finT", "y:-60", 0.8, None, "power2.out")
motion("c07", 0.9, "#finB", "y:60", 0.8, None, "power2.out")
motion("c07", 2.2, "#skinrect", "attr:{width:280}", 2.4, None, "power1.inOut")
motion("c08", 0.1, "#towel", "autoAlpha:1", 0.3, "autoAlpha:0")
motion("c08", 0.5, "#skinrect", "attr:{width:0}", 2.3, None, "power1.inOut")
motion("c08", 0.5, "#towel", "x:-260", 2.3, None, "power1.inOut")
motion("c09", 1.2, "#eye", "autoAlpha:0,y:-50", 0.6, None, "power2.in")
motion("c09", 2.0, "#beak", "autoAlpha:0,x:-50", 0.6, None, "power2.in")
motion("c10", 0.1, "#knife", "autoAlpha:1", 0.3, "autoAlpha:0")
motion(
    "c10",
    0.2,
    "#knife",
    f"x:{KNIFE_TO[0] - KNIFE_FROM[0]},y:{KNIFE_TO[1] - KNIFE_FROM[1]}",
    1.4,
)
motion("c10", 0.3, ".sk", "autoAlpha:0,stagger:0.03", 0.25)

# 各幕遮罩的收合方向。
MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "gut": "inset(0% 50% 0% 50%)",
    "ink": "inset(50% 0% 50% 0%)",
    "pen": "circle(0% at 50% 44%)",
    "rinse": "inset(100% 0% 0% 0%)",
    "skin": "inset(0% 100% 0% 0%)",
    "head": "inset(0% 0% 100% 0%)",
    "end": "inset(0% 0% 0% 100%)",
}
VIDEO_LEAD = {"end": 0.0}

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
            media = f"#v-{sid}, #vn-{sid}, #ep"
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
<title>透抽怎麼處理</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home08" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["home08"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
