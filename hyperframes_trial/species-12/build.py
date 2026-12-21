"""海鮮冷知識：飛魚其實不會飛。依旁白長度排時間軸，產生 index.html。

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

#ap img { width:280%; height:280%; margin-left:-112%; margin-top:-77%; }
#tp { top:202px; left:100px; width:880px; }
#tp .crop { height:488px; border-radius:0 0 120px 0; }
#tp img { object-position:50% 33%; }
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
TIDES = '<svg class="tides" viewBox="0 0 1500 620" fill="none">' + "".join(
    f'<path d="M0 {120+i*20} C500 {620-i*9} 940 {i*14-210} 1500 {210+i*22}" stroke="#80e3d5" stroke-opacity=".09" stroke-width="2"/>'
    for i in range(12)
) + "".join(f'<circle cx="{i*137%1500}" cy="{i*91%610}" r="{2+i%3}" fill="#80e3d5" opacity=".23"/>' for i in range(18)) + '</svg>'

BUBBLES = '<svg class="bubbles" viewBox="0 0 1080 1920" fill="none" stroke="#80e3d5" stroke-width="2" opacity=".22">' + "".join(
    f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in
    [(47,760,9),(63,802,4),(1012,524,7),(1030,960,11),(995,1010,4),(51,1328,6),(760,1210,5),(321,688,6)]
) + '</svg>'


ICONS = {
    "wing": '<path d="M10 72Q34 17 86 14Q67 66 10 72L68 30M32 63L70 49M47 50L51 27"/>',
    "splash": '<path d="M46 65Q46 39 19 16L51 29L80 11Q57 44 56 64M10 74Q29 62 48 74T86 74M15 49L26 57M78 46L70 56"/>',
    "escape": '<path d="M10 76Q26 65 42 76T86 76M19 60Q35 27 78 19L64 42M78 19L53 12M11 31H24M8 45H16"/>',
}

def icon(name, cross=False):
    mark = ('<circle cx="79" cy="77" r="16" fill="#10232d" stroke="#ff9278"/>'
            '<path d="M73 71L85 83M85 71L73 83" stroke="#ff9278"/>') if cross else ""
    return (f'<svg class="icon {name}" viewBox="0 0 96 96" fill="none" stroke="currentColor" '
            f'stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{ICONS[name]}{mark}</svg>')



# 魚身局部座標以尾柄為原點，兩對鰭分開控制。
def fan(x, y, length, height, color, name):
    ribs = "".join(f'<path d="M0 0L{-length*(.69+.30*i/10)} {-height*(.07+.90*i/10)}"/>' for i in range(2, 10))
    return f"""<g transform="translate({x} {y})"><g class="{name}">
    <path d="M0 0Q{-length*.52} {-height*1.1} {-length} {-height}Q{-length+6} {-height*.38} {-length*.69} -8Q{-length*.4} 22 0 0" fill="{color}" stroke="#fff9ea" stroke-width="4"/>
    <g stroke="#164654" stroke-width="2" opacity=".55">{ribs}</g></g></g>"""


def fish(x, y, scale, pelvic=False):
    pair = (fan(275, -38, 232, 175, "#bb874c", "ventral") +
            fan(296, -42, 215, 110, "#efca87", "ventral")) if pelvic else ""
    return f"""<g transform="translate({x} {y}) scale({scale})"><g class="swimmer">
    {fan(440,-12,420,266,"#367f93","wing")}
    <g class="tail" stroke="#fff9ea" stroke-width="4">
    <path fill="#69b9be" d="M18 -9Q-27 -26 -78 -79Q-71 -27 -32 0L14 11Z"/>
    <path class="lower" fill="#80e3d5" d="M14 -6Q-30 13 -118 150Q-48 129 17 10Z"/>
    </g>
    <path fill="#39879b" stroke="#bad1d4" stroke-width="3" d="M80 -21L106 -70Q161 -69 207 -34M84 23L112 57L171 36"/>
    <path fill="#bad1d4" stroke="#fff9ea" stroke-width="5" d="M0 -10C135 -20 482 -115 600 -9Q610 11 559 32C409 96 171 22 0 10Z"/>
    <path fill="#195567" d="M4 -7C135 -17 482 -111 598 -8Q368 -25 4 2"/>
    <path fill="#fff9ea" d="M77 9Q434 48 566 25Q446 91 77 9"/>
    <path fill="none" stroke="#205263" stroke-width="4" d="M490 -42Q457 6 492 48M600 0L558 9"/>
    <circle cx="536" cy="-11" r="23" fill="#efca87"/><circle cx="536" cy="-11" r="16" fill="#04131d"/><circle cx="542" cy="-17" r="5" fill="white"/>
    <g transform="scale(1 -1)">{pair}</g>
    {fan(453,6,445,188,"#80e3d5","wing")}
    </g></g>"""


def diagram(content):
    return f'<svg class="art" viewBox="0 0 1080 1140">{content}</svg><div class="label">示意圖</div>'


def sea(y):
    ripples = "".join(f'<path d="M{i*173%980} {y+30+i*17}q54 -12 105 0" stroke="#80e3d5" opacity=".28" stroke-width="4"/>' for i in range((1110-y)//17))
    return f'<path d="M0 {y}H1080V1140H0Z" fill="#105065" opacity=".72"/><path d="M0 {y}H1080" stroke="#80e3d5" stroke-width="5"/>{ripples}'


def spray(x, y):
    return f'<g transform="translate({x} {y})"><g class="spray" fill="none" stroke="#fff9ea" stroke-width="7" stroke-linecap="round"><path d="M0 0Q-40 -77 -114 -60M-19 0Q-70 -37 -149 -19M8 0Q4 -52 28 -74"/><circle cx="-83" cy="-89" r="5"/><circle cx="-148" cy="-49" r="4"/></g></g>'


bird = """<g fill="#efca87"><path d="M90 400L42 351L185 373Q270 350 354 363Q408 307 434 362L480 380L431 389Q361 464 183 411L48 439Z"/>
<path id="flap" d="M301 390Q212 161 63 146L109 198L69 188L131 247L92 238Q165 357 237 398Z"/>
<circle cx="402" cy="359" r="6" fill="#04131d"/></g>"""
eagle = """<path fill="#efca87" d="M840 410Q809 363 757 364L644 305L681 350L641 337L682 380L650 373Q697 446 799 461L777 520Q848 542 897 520L875 460Q981 440 1028 367L997 378L1037 331L996 348L1030 302L918 363Q885 357 863 409Q862 376 834 382L820 397Z"/>"""
wind = "".join(f'<path d="M-130 {y}h140q100 0 189 {bend}t201 0t202 {-bend}" />'
               for y,bend in [(220,-36),(280,-52),(355,-98),(402,-60),(478,45),(541,52),(604,38)])

# 尾尖從水下衝出，貼水滑行，點水後再滑行。
glides = [
    (0,1.28,(32,915),(110,720),(172,720)),
    (1.28,3.82,(172,720),(347,720),(490,727)),
    (5.10,1.28,(490,727),(550,730),(606,760)),
    (6.38,.68,(606,760),(642,722),(683,722)),
    (7.06,2.08,(683,722),(750,722),(807,730)),
]
trail = "M32 915" + "".join(f"Q{u} {v} {x} {y}" for _,_,_,(u,v),(x,y) in glides)

BODY = {
    "ask": polar("ap","glide") + '<div class="word q3" data-in="c01:0.12">飛魚，<b>真的會飛嗎？</b></div>',
    "glide": diagram(bird + fish(658,397,.57) + """
        <path d="M540 114V739" stroke="#49727a" stroke-width="3"/>
        <text x="268" y="692">上下拍翅</text><text x="805" y="692" class="mint">翅膀固定不動</text>""")
        + '<div class="word stamp" data-in="c02:1.42">滑翔</div>',
    "fins": diagram(fish(215,537,1.26,True) + """
        <g id="pectoral"><path d="M518 351L660 134H787" stroke="#80e3d5" stroke-width="4" fill="none"/>
        <text x="721" y="111" class="mint">胸鰭</text></g>
        <g id="pelvic"><path d="M417 696L610 831H742" stroke="#efca87" stroke-width="4" fill="none"/>
        <text x="678" y="806" class="gold">腹鰭</text></g>""")
        + '<div class="word" style="top:1170px" data-in="c03:4.65">四片翅膀</div>',
    "taxi": polar("tp","takeoff") + diagram(sea(835) + """
        <g id="wake" stroke="#fff9ea" stroke-width="5" fill="none" stroke-dasharray="54 18">
        <path d="M-80 869L226 837M-80 953L226 841M-80 910L226 840"/></g>"""
        + spray(217,835) + '<g id="close">' + fish(279,754,1.04) + '</g>'
        + """<g id="leaf"><path d="M346 979L570 1024H845" stroke="#efca87" stroke-width="4" fill="none"/>
        <text class="gold" x="711" y="1001">尾鰭下葉</text></g>"""),
    "fly": diagram(sea(760) + f"""
        <defs><clipPath id="trace"><rect id="trail" width="0" height="1140"/></clipPath></defs>
        <path clip-path="url(#trace)" d="{trail}" fill="none" stroke="#efca87" stroke-width="6" stroke-dasharray="14 15"/>"""
        + spray(606,760) + fish(0,0,.34))
        + '<div class="word" style="top:328px" data-in="c06:1.5">貼著海面滑出去</div>',
    "tunnel": diagram(f"""<defs><clipPath id="duct"><rect x="52" y="149" width="470" height="530"/></clipPath></defs>
        <path d="M52 149H522M52 679H522M287 679V437" stroke="#bad1d4" stroke-width="8"/>
        <g clip-path="url(#duct)" id="wind" stroke="#80e3d5" fill="none" stroke-dasharray="35 25" stroke-width="4">{wind}</g>
        {fish(145,437,.57)}<g id="compare"><text x="578" y="449" class="gold" style="font-size:92px">≈</text>{eagle}</g>""")
        + '<div class="word" style="top:1000px;font-size:72px" data-in="c08:2.45">滑翔效率 ≈ 很會滑翔的鳥</div>',
    "why": diagram(sea(600) + """
        <g id="hunter" fill="#8d4342" stroke="#ff9278" stroke-width="6" stroke-linejoin="round">
        <path d="M-75 906L-179 759L32 862Q151 778 261 784L162 657Q310 684 407 791Q536 806 605 867L479 895L589 942Q384 1104 31 934L-170 1053Z"/>
        <path d="M407 823Q334 900 414 979M314 875L136 945L278 871" fill="none"/>
        <circle cx="483" cy="852" r="21" fill="#04131d"/><circle cx="490" cy="845" r="6" fill="#fff9ea"/></g>"""
        + spray(514,600) + fish(0,0,.48))
        + '<div class="word" style="top:310px" data-in="c09:2.65">為了逃命</div>',
    "end": polar("ep","deck") + "".join(
        f'<div id="e{i}" class="chip2" data-in="c10:{at}">{icon(name)}<i>{title}</i></div>'
        for i,(name,title,at) in enumerate([("wing","不拍翅膀，是滑翔",.42),("splash","尾巴拍水起飛",1.54),("escape","為了逃命",3.42)],1))
        + '<div id="src">資料：Australian Museum・Park & Choi 2010 J Exp Biol・Fish 1990 J Zool・Saro-Cortes et al. 2022｜鳥與魚的對比、鰭、尾巴、軌跡、風洞、獵食者皆為示意圖<br>照片：Wikimedia Commons，非實際販售商品</div>',
}

SCENES = [
    ("ask", ["c01"]), ("glide", ["c02"]), ("fins", ["c03"]),
    ("taxi", ["c04","c05"]), ("fly", ["c06","c07"]),
    ("tunnel", ["c08"]), ("why", ["c09"]), ("end", ["c10"]),
]

CUSTOM = []


def motion(key, offset, selector, props, duration, initial=None, ease="none"):
    method = "fromTo" if initial else "to"
    origin = "{" + initial + "}," if initial else ""
    CUSTOM.append(f'tl.{method}("{selector}",{origin}{{{props},duration:{duration},ease:"{ease}"}},{{{key}}}+{offset});')


motion("c02",0,"#flap",'scaleY:-.78,svgOrigin:"260 386",repeat:10,yoyo:true',.25,'scaleY:1,svgOrigin:"260 386"',"sine.inOut")
for key, scene, delay in [("c03","fins",.55),("c06","fly",.91),("c09","why",1.87)]:
    motion(key,delay,f"#in-{scene} .wing",'scaleY:1',.61,'scaleY:.06,transformOrigin:"0px 0px"',"power2.out")
motion("c03",3.04,".ventral","scaleY:1,autoAlpha:1",.68,'scaleY:0,autoAlpha:0,transformOrigin:"0px 0px"',"power2.out")
for k,delay,sel in [("c03",.8,"#pectoral"),("c03",3.42,"#pelvic"),("c05",.56,"#leaf"),("c08",2.3,"#compare")]:
    motion(k,delay,sel,"autoAlpha:1",.38,"autoAlpha:0")
motion("c04",0,"#in-taxi .wing","scaleY:.1,transformOrigin:\"100% 98%\"",0)
motion("c04",0,"#in-taxi .tail",'scaleX:.51,transformOrigin:"118px 79px",repeat:77,yoyo:true',.08,'scaleX:1,transformOrigin:"118px 79px"')
motion("c04",0,"#wake","strokeDashoffset:720",6.4)
motion("c04",0,"#in-taxi .spray","scaleY:.38,repeat:49,yoyo:true",.128,'scaleY:1,transformOrigin:"0px 0px"')
motion("c05",0,"#close",'scale:1.92,x:230,svgOrigin:"279 754"',.56,None,"power2.out")
motion("c05",.24,"#in-taxi .lower",'fill:"#efca87"',.32)
motion("c05",0,"#wake,#in-taxi .spray","autoAlpha:0",.18)
motion("c08",0,"#wind","strokeDashoffset:960",6.5)
motion("c09",0,"#hunter","x:113,y:-46",3.64,"x:-390,y:80","power1.out")

# 以尾鰭下葉尖端為軌跡錨點，虛線和魚共用曲線。
for start, length, a, b, c in glides:
    def point(t):
        return [round((1-t)**2*u+2*t*(1-t)*v+t*t*w,2) for u,v,w in zip(a,b,c)]

    for j in range(24):
        x,y = point((j+1)/24)
        at = start + j*length/24
        motion("c06",at,"#in-fly .swimmer",f"x:{x/.34+118},y:{y/.34-150}",length/24,
               "x:212.12,y:2541.18" if at == 0 else None)
        motion("c06",at,"#trail",f"attr:{{width:{x}}}",length/24)
motion("c07",2.28,"#in-fly .tail",'scaleX:.67,repeat:3,yoyo:true',.076,'scaleX:1,transformOrigin:"118px 79px"')
motion("c09",0,"#in-why .swimmer","x:1189,y:1100",1.94,"x:350,y:1660")
motion("c09",1.94,"#in-why .swimmer","x:1525,y:737",2.54,None,"power2.out")
for key,delay,scene in [("c07",2.28,"fly"),("c09",1.89,"why")]:
    sel = f"#in-{scene} .spray"
    motion(key,delay,sel,"autoAlpha:1,scale:1",.18,'autoAlpha:0,scale:.1,transformOrigin:"0px 0px"')
    motion(key,delay+.18,sel,"autoAlpha:0,y:34",.46)

# 各幕遮罩的收合方向。影片與場景各自使用相同的局部座標。
MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "glide": "inset(0% 50% 0% 50%)",
    "fins": "circle(0% at 50% 44%)",
    "taxi": "inset(0% 100% 0% 0%)",
    "fly": "inset(50% 0% 50% 0%)",
    "tunnel": "inset(0% 50% 0% 50%)",
    "why": "inset(100% 0% 0% 0%)",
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

        body += '<div class="chapters">' + "".join(
            '<span class="done"></span>' if j <= i else '<span></span>' for j in range(len(SCENES))
        ) + '</div>'

        def tag(m):
            nonlocal n
            n += 1
            k, off = m.group(2).split(":")
            at = starts[k] + float(off)
            sel = f'[data-anim=\\"{n}\\"]'
            if at > s0 + .01:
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
        opened = "circle(80% at 50% 44%)" if sid == "fins" else "inset(0% 0% 0% 0%)"
        layers = f"#in-{sid}"
        tl.append(f'tl.set("{layers}", {{autoAlpha:1}}, {s0:.2f});')
        if i:
            tl.append(f'tl.fromTo("{layers}", {{clipPath:"{mask}"}}, {{clipPath:"{opened}", duration:0.52, ease:"power2.out"}}, {s0:.2f});')
        if sid in VIDEOS:
            v0 = s0 + VIDEO_LEAD[sid]
            for prefix, track, content in (
                ("v", i+12, f'<video class="clip vclip" src="assets/{VIDEOS[sid]}.mp4" muted data-volume="0"'),
                ("vn", i+30, '<div class="clip vnote"'),
            ):
                closing = "</video>" if prefix == "v" else VNOTES[sid] + "</div>"
                html.append(f'{content} id="{prefix}-{sid}" data-start="{v0:.2f}" data-duration="{s1-v0:.2f}" data-track-index="{track}">{closing}')
            media = f"#v-{sid}, #vn-{sid}, #{'hp' if sid == 'hide' else 'cp'}"
            tl.append(f'tl.fromTo("{media}", {{autoAlpha:1, clipPath:"{mask}"}}, {{autoAlpha:1, clipPath:"{opened}", duration:0.55, immediateRender:false, ease:"power2.out"}}, {v0:.2f});')
            layers += f", #v-{sid}, #vn-{sid}"
        if i < len(SCENES)-1:
            tl.append(f'tl.to("{layers}", {{clipPath:"{mask}", duration:0.28, ease:"power2.in"}}, {s1-.28:.2f});')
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
<title>飛魚其實不會飛</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species12" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species12"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
