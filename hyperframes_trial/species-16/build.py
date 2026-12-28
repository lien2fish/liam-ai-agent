"""海鮮冷知識：白肉魚、紅肉魚差在哪。依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。事實與禁區見 事實表.md。
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = 0.35
LEAD = 0.15
TAIL = 3.0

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
#ap .s1 { height:740px; border-radius:0 0 240px 0; }
#ap .s1 img { object-position:50% 38%; }
#mp { top:202px; left:84px; width:912px; }
#mp .crop { height:560px; border-radius:0 120px 0 0; }
#mp img { object-position:50% 50%; }
.cols { left:60px; right:60px; top:1010px; display:flex; gap:40px; }
.cols>div { flex:1; text-align:center; border-top:2px solid var(--rule); padding-top:26px; }
.cols b { display:block; font-size:84px; font-weight:600; }
.cols span { display:block; font-size:50px; color:var(--muted); margin-top:10px; }
.vclip { object-fit:cover; }
.art { top:210px; width:100%; }
.art text { fill:var(--ink); font-size:54px; text-anchor:middle; }
.art .gold { fill:var(--gold); }
.art .mint { fill:var(--ice); }
.art .rose { fill:var(--rose); }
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
#ep img { object-position:50% 50%; }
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
VIDEOS = {}
VIDEO_BOX = {}
VNOTES = {}
VIDEO_LEAD = {}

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
    "wave": '<path d="M8 50Q20 30 32 50T56 50T80 50L90 50"/>',
    "burst": '<path d="M54 8L28 52H50L40 88L70 40H48Z"/>',
    "fish": '<path d="M12 48Q40 16 70 40L88 26V70L70 56Q40 80 12 48Z"/><circle cx="28" cy="44" r="3"/>',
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


RED, WHITE = "#a8434b", "#f2ebe0"


# 鯖魚側視：頭朝右（局部座標 x -330～300）；紡錘形，背部藍綠帶波狀斑、腹部銀白，
# 尾鰭深叉、第二背鰭後有小離鰭，側線從鰓後沿身體中段到尾柄。紅肌帶畫在側線底下（皮下）。
def mackerel(x, y, s, band_id=""):
    bars = "".join(
        f'<path d="M{x0} -70Q{x0-18} -50 {x0-4} -30" stroke="#1f4a52" stroke-width="7" fill="none"/>'
        for x0 in range(-170, 170, 34)
    )
    finlets = "".join(
        f'<path d="M{x0} -44L{x0-14} -60L{x0-20} -40Z" fill="#7fb7bf"/>'
        for x0 in (-150, -175, -200)
    )
    band = (
        f'<path id="{band_id}" d="M170 -10C60 -14 -80 -8 -240 0" stroke="{RED}" stroke-width="30" '
        f'stroke-linecap="round" fill="none" opacity="0"/>'
        if band_id
        else ""
    )
    return f"""<g transform="translate({x} {y}) scale({s})">
    <path d="M-255 0L-332 -86L-306 0L-332 86Z" fill="#7fb7bf" stroke="#fff9ea" stroke-width="4" stroke-linejoin="round"/>
    <path d="M40 -84L84 -134L116 -82Z" fill="#7fb7bf" stroke="#fff9ea" stroke-width="3"/>
    <path d="M-70 -70L-46 -100L-22 -68Z" fill="#7fb7bf"/>{finlets}
    <path d="M300 0C240 -72 60 -96 -150 -60C-220 -45 -250 -20 -265 0C-250 20 -220 45 -150 60C60 96 240 72 300 0Z" fill="#dfe8e8" stroke="#fff9ea" stroke-width="4"/>
    <path d="M300 0C240 -72 60 -96 -150 -60C-220 -45 -250 -20 -265 0L300 0Z" fill="#5f9aa2"/>
    {bars}{band}
    <path d="M170 -12C60 -16 -80 -10 -250 0" stroke="#fff9ea" stroke-width="3" stroke-dasharray="10 8" fill="none" opacity=".8"/>
    <path d="M180 -56Q204 0 180 56" stroke="#fff9ea" stroke-width="3" fill="none" opacity=".7"/>
    <path d="M110 20L60 44L100 52Z" fill="#9fc6cb"/>
    <circle cx="232" cy="-14" r="17" fill="#04131d" stroke="#fff9ea" stroke-width="3"/>
    <circle cx="237" cy="-18" r="5" fill="#fff9ea"/>
    </g>"""


# 魚身橫切面（魚排）：外圈皮、中央脊椎、上下各兩組肌節弧線；深色肌肉在左右兩側水平隔膜處、緊貼皮下的楔形。
def xsec(x, y, s, k=1.0, hl_id=""):
    def wedge(sign):
        w, h = 92 * k, 58 * k
        return (
            f"M{sign*206} -24C{sign*(206-w*0.4)} {-24-h} {sign*(206-w)} {-24-h*0.4} {sign*(206-w)} -24"
            f"C{sign*(206-w)} {-24+h*0.4} {sign*(206-w*0.4)} {-24+h} {sign*206} -24Z"
        )

    arcs = "".join(
        f'<path d="M{sx*r} -30Q{sx*r*0.9} {sy*230} 0 {sy*(150+r*0.4)}" stroke="#c9bfae" stroke-width="3" fill="none"/>'
        for sx in (-1, 1)
        for sy in (-1, 1)
        for r in (70, 130, 180)
    )
    hl = (
        f'<g id="{hl_id}" opacity="0"><path d="{wedge(-1)}" fill="#ff9278"/><path d="{wedge(1)}" fill="#ff9278"/></g>'
        if hl_id
        else ""
    )
    return f"""<g transform="translate({x} {y}) scale({s})">
    <ellipse cx="0" cy="0" rx="214" ry="292" fill="#b8c9c9" stroke="#fff9ea" stroke-width="4"/>
    <ellipse cx="0" cy="0" rx="204" ry="282" fill="{WHITE}"/>
    {arcs}
    <path d="M-204 -24H204" stroke="#c9bfae" stroke-width="3"/>
    <path d="M0 -282V282" stroke="#c9bfae" stroke-width="3"/>
    <path d="{wedge(-1)}" fill="{RED}"/><path d="{wedge(1)}" fill="{RED}"/>{hl}
    <circle cx="0" cy="-24" r="26" fill="#fff9ea" stroke="#8aa3a6" stroke-width="4"/>
    <path d="M0 -50V-150M0 2V110" stroke="#fff9ea" stroke-width="7" stroke-linecap="round"/>
    </g>"""


# 底棲魚（石狗公類）側視：頭朝右，身體粗短、頭大，背鰭硬棘高低起伏，胸鰭大而圓、尾鰭圓。
def rockfish(x, y, s):
    spines = "M-150 -70L-128 -128L-104 -92L-80 -140L-56 -100L-30 -146L-6 -104L20 -138L44 -98L66 -120L90 -84Z"
    return f"""<g transform="translate({x} {y}) scale({s})">
    <path d="M-232 0L-300 -66Q-322 0 -300 66Z" fill="#a07e62" stroke="#fff9ea" stroke-width="4" stroke-linejoin="round"/>
    <path d="{spines}" fill="#a07e62" stroke="#fff9ea" stroke-width="3" stroke-linejoin="round"/>
    <path d="M262 4C236 -96 40 -120 -150 -70C-210 -52 -230 -22 -240 0C-230 26 -200 52 -150 64C40 104 236 90 262 4Z" fill="#c49a78" stroke="#fff9ea" stroke-width="4"/>
    <path d="M-120 -40Q-60 -10 -20 -50M20 10Q70 40 120 0M-160 20Q-120 50 -60 30" stroke="#7d5a43" stroke-width="10" fill="none" opacity=".6"/>
    <path d="M70 20Q0 70 40 110Q110 90 110 40Z" fill="#a07e62" stroke="#fff9ea" stroke-width="3"/>
    <circle cx="192" cy="-40" r="20" fill="#04131d" stroke="#fff9ea" stroke-width="3"/>
    <circle cx="198" cy="-44" r="6" fill="#fff9ea"/>
    <path d="M262 4L226 14" stroke="#fff9ea" stroke-width="4"/>
    </g>"""


def leader(x0, y0, x1, y1, text, cls, gid):
    return (
        f'<g id="{gid}"><path d="M{x0} {y0}L{x1} {y1}" stroke="#fff9ea" stroke-width="3"/>'
        f'<circle cx="{x0}" cy="{y0}" r="8" fill="#fff9ea"/>'
        f'<text x="{x1}" y="{y1 - 18}" class="{cls}">{text}</text></g>'
    )


SEABED = '<path d="M0 640Q180 600 360 632T720 624T1080 636V760H0Z" fill="#2c4f55" opacity=".9"/>'

BODY = {
    "ask": '<div class="polar pop" id="ap">'
    '<div class="crop s1"><img src="assets/red.jpg" alt="" /></div>'
    f'<div class="pc">{credit("red")}</div></div>'
    + '<div class="word q3" data-in="c01:0.12">白肉魚和紅肉魚，<b>到底差在哪？</b></div>',
    "cut": diagram(
        xsec(540, 400, 1.0, 1.0, "wl")
        + leader(650, 230, 900, 150, "白肌", "gold", "lab-white")
        + leader(380, 376, 200, 150, "紅肌", "rose", "lab-red")
    )
    + '<div class="word" style="top:1000px" data-in="c02:0.4">兩種肌肉</div>'
    + '<div class="word small" style="top:1130px" data-in="c02:2.0">大部分是白的</div>'
    + '<div class="word" style="top:1220px;font-size:72px;color:var(--rose)" data-in="c03:1.2">肌紅素比較多</div>',
    "side": diagram(
        mackerel(570, 400, 1.42, "band")
        + leader(440, 376, 440, 640, "側線", "gold", "ll")
    )
    + '<div class="word" style="top:1000px" data-in="c04:0.3">身體兩側</div>'
    + '<div class="word small" style="top:1130px" data-in="c04:1.6">皮下・靠近側線</div>',
    "swim": diagram(
        '<g id="trail"><path d="M30 330Q80 280 130 330T230 330T330 330" stroke="#80e3d5" stroke-width="6" fill="none" stroke-dasharray="20 16"/></g>'
        + f'<g id="lf">{mackerel(400, 330, 0.36)}</g>'
        + '<g id="rside"><g id="speed" stroke="#efca87" stroke-width="7" stroke-linecap="round">'
        '<path d="M600 290H690"/><path d="M570 330H690"/><path d="M600 370H690"/></g>'
        f'<g id="rf">{mackerel(860, 330, 0.36)}</g></g>'
        + '<path d="M540 160V500" stroke="#49727a" stroke-width="2"/>'
    )
    + '<div class="cols">'
    '<div data-in="c05:0.3"><b style="color:var(--rose)">紅肌</b><span>用氧氣產生能量</span><span>長時間不停地游</span></div>'
    '<div data-in="c06:0.2"><b style="color:var(--gold)">白肌</b><span>力氣大</span><span>短時間衝刺</span></div>'
    "</div>",
    "school": polar("mp", "mack")
    + '<div class="word small" style="top:880px" data-in="c07:0.2">鯖魚、沙丁魚</div>'
    + '<div class="word" style="top:970px" data-in="c07:1.4">一直在游的魚</div>'
    + '<div class="word" style="top:1110px;font-size:110px;color:var(--rose)" data-in="c07:2.9">紅肌比較多</div>',
    "bottom": diagram(
        SEABED
        + rockfish(360, 520, 0.95)
        + xsec(860, 300, 0.5, 0.35)
        + '<text x="860" y="490" class="mint" style="font-size:40px">切面</text>'
    )
    + '<div class="word" style="top:1000px" data-in="c08:0.3">偶爾才游一下</div>'
    + '<div class="word" style="top:1120px;color:var(--rose)" data-in="c08:2.0">紅肌很少</div>'
    + '<div class="word small" style="top:1250px" data-in="c08:3.2">肉幾乎都是白的</div>',
    "end": polar("ep", "red")
    + "".join(
        f'<div id="e{i}" class="chip2" data-in="c09:{at}">{icon(name)}<i>{title}</i></div>'
        for i, (name, title, at) in enumerate(
            [
                ("wave", "紅肌：長時間不停地游", 0.3),
                ("burst", "白肌：短時間衝刺", 1.2),
                ("fish", "紅肌多寡，看牠怎麼游", 2.1),
            ],
            1,
        )
    )
    + '<div id="src">資料：FAO 漁業技術報告 348・Frontiers in Marine Science 2025・Comp Biochem Physiol A 2019｜切面與魚形為示意圖<br>照片：Wikimedia Commons，非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]),
    ("cut", ["c02", "c03"]),
    ("side", ["c04"]),
    ("swim", ["c05", "c06"]),
    ("school", ["c07"]),
    ("bottom", ["c08"]),
    ("end", ["c09"]),
]

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(
        f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});'
    )


motion("c02", 1.9, "#lab-white", "autoAlpha:1", 0.4, "autoAlpha:0")
motion("c03", 0.2, "#lab-red", "autoAlpha:1", 0.4, "autoAlpha:0")
motion(
    "c03", 0.2, "#wl", "opacity:.75,repeat:3,yoyo:true", 0.4, "opacity:0", "sine.inOut"
)
motion("c04", 0.3, "#band", "opacity:.9", 0.6, "opacity:0", "power2.out")
motion("c04", 1.5, "#ll", "autoAlpha:1", 0.4, "autoAlpha:0")
motion("c05", 0.0, "#trail path", "strokeDashoffset:-360", 4.0, "strokeDashoffset:0")
motion("c05", 0.0, "#lf", "x:24,repeat:5,yoyo:true", 0.6, "x:0", "sine.inOut")
motion("c06", 0.1, "#rside", "autoAlpha:1", 0.2, "autoAlpha:0")
motion("c06", 0.1, "#rf", "x:0", 0.4, "x:-90", "power4.out")
motion("c06", 0.1, "#speed", "x:0,autoAlpha:1", 0.4, "x:-60,autoAlpha:0", "power4.out")

MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "cut": "circle(0% at 50% 44%)",
    "side": "inset(0% 100% 0% 0%)",
    "swim": "inset(50% 0% 50% 0%)",
    "school": "inset(0% 50% 0% 50%)",
    "bottom": "inset(100% 0% 0% 0%)",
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
        opened = (
            "circle(80% at 50% 44%)"
            if MASKS[sid].startswith("circle")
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
<title>白肉魚、紅肉魚差在哪</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species16" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species16"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
