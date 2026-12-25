"""海鮮冷知識：透抽、小卷、花枝怎麼分。依旁白長度排時間軸，產生 index.html。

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
:root { --ink:#fff9ea; --muted:#bad1d4; --gold:#efca87; --ice:#80e3d5; --warn:#ff9278; --rule:#49727a; --rose:#f2b8bd; }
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
.crop { overflow:hidden; position:relative; }
.stage, .vclip, .vnote, #kp, #xp { opacity:0; visibility:hidden; }
#in-ask { opacity:1; visibility:visible; }
.crop img { width:100%; height:100%; display:block; object-fit:cover; }
.pc { text-align:center; font-size:26px; line-height:52px; font-weight:500; color:var(--muted); }
.note,.vnote { position:absolute; inset:24px 24px auto auto; background:#04131dec; padding:8px 18px; font-size:28px; }
#ap { top:209px; width:1080px; }
#ap .s1 { height:360px; }
#ap .s2 { height:372px; margin-top:8px; border-radius:0 0 240px 0; }
#ap .s1 img { object-position:50% 48%; }
#ap .s2 img { object-position:50% 40%; }
#pp,#bp { top:202px; left:100px; width:880px; }
#pp .crop { height:488px; border-radius:0 0 120px 0; }
#pp img { object-position:50% 80%; }
#bp .crop { height:488px; border-radius:0 120px 0 0; }
#bp img { object-position:50% 86%; }
#kp,#xp { left:84px; top:228px; width:912px; }
#kp .crop,#xp .crop { height:600px; background:#000; }
#v-kin,#v-cuttle { inset:231px auto auto 84px; width:912px; height:600px; }
#v-cuttle { border-radius:0 0 0 164px; }
#vn-kin,#vn-cuttle { top:252px; right:104px; }
.vclip { object-fit:cover; }
.art { top:210px; width:100%; }
.art text { fill:var(--ink); font-size:54px; text-anchor:middle; }
.art .gold { fill:var(--gold); }
.art .mint { fill:var(--ice); }
.label { left:78px; top:216px; font-size:32px; color:var(--muted); }
.word { width:100%; text-align:center; font-size:96px; color:var(--gold); }
.small { font-size:56px; color:var(--muted); }
.q3 { top:1010px; text-align:left; padding-left:82px; line-height:1.12; }
.q3 b { display:block; color:var(--ink); font-size:120px; }
.icon { width:96px; height:96px; flex:none; color:var(--ice); }
.nos { width:100%; display:flex; justify-content:center; align-items:center; gap:30px; }
.nos .icon { width:120px; height:120px; color:var(--gold); }
.bubbles { position:absolute; inset:0; width:100%; }
.chapters { position:absolute; top:1390px; left:336px; width:408px; display:flex; gap:12px; }
.chapters span { height:5px; flex:1; background:#45636b; border-radius:4px; }
.chapters:before,.chapters:after { content:""; position:absolute; top:-11px; width:226px; height:28px; opacity:.18; background:repeat-x center / 28px 28px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Cpath d='M0 14Q7 5 14 14T28 14' fill='none' stroke='%2380e3d5' stroke-width='4'/%3E%3C/svg%3E"); }
.chapters:before { right:440px; }
.chapters:after { left:440px; }
.chapters span.done { background:var(--gold); }

#ep { top:219px; width:900px; left:90px; border:0; }
#ep .crop { height:556px; border-radius:450px 450px 0 0 / 260px 260px 0 0; border-bottom:3px solid var(--gold); }
#ep img { object-position:50% 45%; }
.chip2 { left:90px; width:900px; font-size:60px; display:flex; align-items:center; gap:32px; border-bottom:2px solid var(--rule); padding-bottom:26px; }
.chip2 i { margin-left:auto; }
#e1 { top:889px; } #e2 { top:1032px; } #e3 { top:1211px; }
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
VIDEOS = {"kin": "vsq", "cuttle": "vcf"}
VIDEO_BOX = {"kin": "kp", "cuttle": "xp"}
VNOTES = {"kin": "槍魷科・實拍", "cuttle": "烏賊科・實拍"}
VIDEO_LEAD = {"kin": 0.0, "cuttle": 0.0}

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
    "grow": '<path d="M12 82H84"/><path d="M20 82V64H34V82M41 82V46H55V82M62 82V24H76V82"/>',
    "pen": '<path d="M14 82Q26 34 84 12Q70 64 14 82Z"/><path d="M14 82L84 12"/>',
    "bone": '<ellipse cx="48" cy="48" rx="22" ry="38"/><path d="M36 30Q48 36 60 30M32 46Q48 53 64 46M34 62Q48 69 62 62"/>',
    "hand": '<path d="M30 54V22Q30 14 38 14Q46 14 46 22V46M46 40V18Q46 10 54 10Q62 10 62 18V46M62 42V26Q62 18 70 18Q78 18 78 26V58Q78 86 52 86Q34 86 24 70L12 50Q8 42 16 40Q22 38 28 46Z"/>',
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


# 鎖管背視：頭朝左、尾尖朝右（局部座標 x -290～548）；外套膜細長圓錐，菱形鰭只在尾端後段，
# 八腕兩觸腕（觸腕較長、末端腕穗），外套膜上有紅褐色色素點，背中線隱約看得到內殼。
FIN = "M300 -38L462 -104L548 0L462 104L300 38Z"


def squid(x, y, s, gid, fin_id=""):
    arms = "".join(
        f'<path d="M-72 {o} Q-128 {o*1.5} -{176+abs(o)} {o*2.1}" stroke="#e6c2c4" stroke-width="11" fill="none" stroke-linecap="round"/>'
        for o in (-20, -12, -5, 5, 12, 20)
    )
    tent = "".join(
        f'<path d="M-72 {o} Q-170 {o*2.6} -262 {o*2.3}" stroke="#e6c2c4" stroke-width="6" fill="none" stroke-linecap="round"/>'
        f'<ellipse cx="-266" cy="{o*2.3}" rx="22" ry="9" fill="#e6c2c4"/>'
        for o in (-8, 8)
    )
    dots = "".join(
        f'<circle cx="{40+i*37}" cy="{((i*29)%50)-25}" r="{4+(i%3)}" fill="#b5505c" opacity=".7"/>'
        for i in range(13)
    )
    hl = f'<path id="{fin_id}" d="{FIN}" fill="#efca87" opacity="0"/>' if fin_id else ""
    return f"""<g id="{gid}" transform="translate({x} {y}) scale({s})">
    {tent}{arms}
    <path d="{FIN}" fill="#dba6ad" stroke="#fff9ea" stroke-width="4" stroke-linejoin="round"/>{hl}
    <path d="M0 -40C150 -46 380 -40 540 -4L550 0L540 4C380 40 150 46 0 40Z" fill="#efd3d3" stroke="#fff9ea" stroke-width="4"/>
    <path d="M12 0L520 0" stroke="#fff9ea" stroke-width="3" opacity=".45"/>
    {dots}
    <path d="M4 -34Q-30 -42 -72 -26Q-88 0 -72 26Q-30 42 4 34Z" fill="#e6c2c4" stroke="#fff9ea" stroke-width="4"/>
    <circle cx="-42" cy="-27" r="13" fill="#04131d"/><circle cx="-42" cy="27" r="13" fill="#04131d"/>
    <circle cx="-38" cy="-31" r="4" fill="#fff9ea"/><circle cx="-38" cy="23" r="4" fill="#fff9ea"/>
    </g>"""


# 花枝（虎斑烏賊）背視：頭朝左（局部座標 x -215～580）；外套膜寬扁橢圓、背上有橫向虎斑，
# 窄長的鰭像裙襬沿身體兩側從頭到尾，八腕短而粗，觸腕收著不露出。
def cuttle(x, y, s):
    stripes = "".join(
        f'<path d="M{x0} -104Q{x0+26} 0 {x0} 104" stroke="#7d6648" stroke-width="9" fill="none" opacity=".55"/>'
        for x0 in range(70, 500, 48)
    )
    arms = "".join(
        f'<path d="M-96 {o} Q-150 {o*0.9} -210 {o*0.35}" stroke="#b59c72" stroke-width="16" fill="none" stroke-linecap="round"/>'
        for o in (-40, -26, -12, 0, 12, 26, 40)
    )
    return f"""<g transform="translate({x} {y}) scale({s})">
    <ellipse cx="290" cy="0" rx="300" ry="142" fill="#7fb7bf" stroke="#fff9ea" stroke-width="3"/>
    <ellipse id="cfin" cx="290" cy="0" rx="300" ry="142" fill="#efca87" opacity="0"/>
    <g id="rip" fill="none" stroke="#80e3d5" stroke-width="5" stroke-dasharray="22 18" opacity="0">
    <path d="M10 -112Q290 -168 570 -60"/><path d="M10 112Q290 168 570 60"/></g>
    <ellipse cx="282" cy="0" rx="282" ry="118" fill="#d7c4a0" stroke="#fff9ea" stroke-width="4"/>
    {stripes}
    {arms}
    <ellipse cx="-40" cy="0" rx="72" ry="92" fill="#d7c4a0" stroke="#fff9ea" stroke-width="4"/>
    <ellipse cx="-34" cy="-70" rx="22" ry="14" fill="#04131d"/><ellipse cx="-34" cy="70" rx="22" ry="14" fill="#04131d"/>
    <circle cx="-28" cy="-73" r="5" fill="#fff9ea"/><circle cx="-28" cy="67" r="5" fill="#fff9ea"/>
    </g>"""


def arrowline(x0, x1, y):
    return (
        f'<path d="M{x0} {y}H{x1}M{x0+24} {y-16}L{x0} {y}L{x0+24} {y+16}M{x1-24} {y-16}L{x1} {y}L{x1-24} {y+16}" '
        f'stroke="#80e3d5" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    )


SIZES = [("s1", "小卷", 0.45, 260), ("s3", "中卷・透抽", 0.88, 680)]

BODY = {
    "ask": '<div class="polar pop" id="ap">'
    '<div class="crop s1"><img src="assets/sq.jpg" alt="" /><div class="note">槍魷科</div></div>'
    '<div class="crop s2"><img src="assets/cf.jpg" alt="" /><div class="note">烏賊科</div></div>'
    f'<div class="pc">{credit("sq")}｜{credit("cf")}</div></div>'
    + '<div class="word q3" data-in="c01:0.12">小卷、透抽、花枝，<b>到底怎麼分？</b></div>',
    "kin": polar("kp", "vsq")
    + '<div class="word small" style="top:900px" data-in="c02:1.9">其實是同一類</div>'
    + '<div class="word" style="top:990px;font-size:170px" data-in="c02:3.7">鎖管</div>',
    "size": diagram(
        "".join(
            f'{squid(540-129*s, y, s, gid+"q")}'
            f'<text x="540" y="{y-int(110*s)-24}" class="gold {gid}">{name}</text>'
            for gid, name, s, y in SIZES
        )
    )
    + '<div class="word" style="top:1150px;font-size:88px" data-in="c03:0.2">差在大小</div>',
    "fin": diagram(
        squid(385, 330, 1.2, "big", "finhl")
        + '<g id="finlab"><path d="M939 205V120" stroke="#efca87" stroke-width="4"/><text x="939" y="100" class="gold">鰭</text></g>'
        + f'<g id="len">{arrowline(40, 1043, 490)}<text x="540" y="570" class="mint">細細長長</text></g>'
    )
    + '<div class="word" style="top:1000px;font-size:84px" data-in="c04:1.7">鰭在身體的後段</div>',
    "pen": polar("pp", "pen", "槍魷科的內殼・博物館標本")
    + '<div class="word" style="top:780px;font-size:80px" data-in="c05:0.6">半透明、軟軟的內殼</div>'
    + f'<div class="word nos" style="top:930px;font-size:80px;color:var(--ice)" data-in="c05:2.6">{icon("hand")}料理前可以抽掉</div>',
    "cuttle": polar("xp", "vcf")
    + '<div class="word" style="top:900px;font-size:92px" data-in="c06:2.0">花枝＝烏賊科</div>'
    + '<div class="word small" style="top:1030px" data-in="c06:3.3">跟鎖管不是同一類</div>'
    + '<div class="word" style="top:1170px;font-size:88px;color:var(--ink)" data-in="c07:0.4">比較寬、比較扁</div>',
    "skirt": diagram(cuttle(312, 360, 1.25))
    + '<div class="word" style="top:1000px;font-size:84px" data-in="c08:0.3">鰭又窄又長</div>'
    + '<div class="word small" style="top:1130px" data-in="c08:1.6">像裙襬，沿著身體兩邊</div>',
    "bone": polar("bp", "bone", "烏賊科的內殼・博物館標本")
    + '<div class="word" style="top:800px;font-size:130px;color:var(--ink)" data-in="c09:0.9">白色硬殼</div>'
    + '<div class="word" style="top:990px;font-size:92px" data-in="c09:2.3">成分是碳酸鈣</div>',
    "end": polar("ep", "cf")
    + "".join(
        f'<div id="e{i}" class="chip2" data-in="c10:{at}">{icon(name)}<i>{title}</i></div>'
        for i, (name, title, at) in enumerate(
            [
                ("grow", "小卷、透抽：差在大小", 0.4),
                ("pen", "鎖管：半透明軟殼", 2.6),
                ("bone", "花枝：白色硬殼", 3.6),
            ],
            1,
        )
    )
    + '<div id="src">資料：農業部水產試驗所（鎖管教材、漁業問答）・農業部農業E報・FAO Cephalopods of the World・Field Museum｜鎖管與花枝圖解皆為示意圖<br>照片與影片：Wikimedia Commons（槍魷科與烏賊科近緣種），非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]),
    ("kin", ["c02"]),
    ("size", ["c03"]),
    ("fin", ["c04"]),
    ("pen", ["c05"]),
    ("cuttle", ["c06", "c07"]),
    ("skirt", ["c08"]),
    ("bone", ["c09"]),
    ("end", ["c10"]),
]

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(
        f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});'
    )


for gid, at in [("s1", 1.3), ("s3", 2.6)]:
    motion(
        "c03",
        at,
        f"#in-size .{gid}",
        "autoAlpha:1,x:0",
        0.45,
        "autoAlpha:0,x:-50",
        "power3.out",
    )
motion("c04", 0.3, "#len", "autoAlpha:1", 0.4, "autoAlpha:0")
motion("c04", 1.6, "#finlab", "autoAlpha:1", 0.3, "autoAlpha:0")
motion(
    "c04",
    1.6,
    "#finhl",
    "opacity:.7,repeat:3,yoyo:true",
    0.4,
    "opacity:0",
    "sine.inOut",
)
motion("c08", 0.2, "#cfin", "opacity:.85,repeat:3,yoyo:true", 0.45, "opacity:0", "sine.inOut")
motion("c08", 0.2, "#rip", "opacity:1", 0.4, "opacity:0")
motion("c08", 0.2, "#rip path", "strokeDashoffset:-400", 3.6, "strokeDashoffset:0")

MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "kin": "inset(0% 50% 0% 50%)",
    "size": "inset(0% 100% 0% 0%)",
    "fin": "circle(0% at 50% 44%)",
    "pen": "inset(50% 0% 50% 0%)",
    "cuttle": "inset(0% 50% 0% 50%)",
    "skirt": "inset(100% 0% 0% 0%)",
    "bone": "inset(50% 0% 50% 0%)",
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
                if "q3" in m.group(1):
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
        opened = "circle(80% at 50% 44%)" if sid == "fin" else "inset(0% 0% 0% 0%)"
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
<title>透抽、小卷、花枝怎麼分</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species15" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species15"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
