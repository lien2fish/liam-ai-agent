"""海鮮家庭日常知識：鯖魚不新鮮為什麼像過敏。依旁白長度排時間軸，產生 index.html。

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
.stage, .vclip, .vnote, #hp, #cp { opacity:0; visibility:hidden; }
#in-ask { opacity:1; visibility:visible; }
.crop img { width:100%; height:100%; display:block; object-fit:cover; }
.pc { text-align:center; font-size:26px; line-height:52px; font-weight:500; color:var(--muted); }
.note,.vnote { position:absolute; inset:24px 24px auto auto; background:#04131dec; padding:8px 18px; font-size:28px; }
#ap { top:209px; width:1080px; }
#ap .crop { height:740px; border-radius:0 0 240px 0; }
#qc { left:80px; top:1040px; font-size:64px; letter-spacing:.04em; }
.q3 { font-size:146px; margin-top:32px; line-height:1.15; }
#nx,#tx { width:100%; text-align:center; }
#nx { top:923px; font-size:106px; color:var(--muted); }
.strike { position:absolute; left:216px; right:216px; top:49%; height:10px; background:var(--warn); transform-origin:left; }
#tx { top:1120px; font-size:148px; color:var(--warn); letter-spacing:.04em; }
.lens { width:904px; height:904px; left:88px; top:254px; border:2px solid #efca8755; border-radius:50%; background:radial-gradient(circle,#051926 45%,transparent 72%); outline:2px dashed #80e3d533; outline-offset:30px; }
#cv { inset:245px 68px auto; }
.pt { font-size:54px; }
#cv .slice { overflow:visible; display:block; width:944px; margin-top:114px; }
.cvl { margin-top:16px; font-size:66px; text-align:center; }
.cvl i,#e1 i { color:var(--warn); }
.glab { position:absolute; right:0; top:98px; color:var(--muted); font-size:32px; border-bottom:2px solid var(--rule); }
#h1 { top:208px; width:100%; text-align:center; }
.a { font-size:100px; letter-spacing:.08em; }
.b { color:var(--muted); font-size:46px; }
#hp { left:84px; top:444px; width:912px; }
#hp .crop { height:560px; }
#v-hide { inset:447px auto auto 84px; width:912px; height:560px; }
#vn-hide { top:468px; right:104px; }
.vclip { object-fit:cover; }

.icon { width:96px; height:96px; flex:none; color:var(--ice); }
.senses { top:1088px; left:84px; width:912px; display:flex; gap:12px; }
.test { width:219px; text-align:center; padding:24px 0; background:#102e38; border-top:3px solid var(--rule); font-size:41px; }
.test .icon { display:block; margin:0 auto 8px; color:var(--gold); }
.test small { display:block; font-size:36px; color:var(--muted); }
#tm { top:244px; left:74px; color:var(--muted); }
#tm b { display:block; font-size:87px; color:var(--gold); }
.dial { top:222px; right:52px; width:252px; }
#in-sym { background:radial-gradient(ellipse at 24% 41%,#9f4d363d,transparent 55%); }
#in-cold { background:radial-gradient(ellipse at 32% 46%,#267bcc45,transparent 62%); }
.figure { top:480px; left:60px; width:380px; }
.sy { left:464px; font-size:64px; border-bottom:2px solid var(--rule); width:536px; padding-bottom:18px; }
#y1 { top:522px; } #y2 { top:682px; } #y3 { top:842px; }
#ys { left:84px; top:1010px; font-size:60px; color:var(--muted); }
#yw { left:84px; top:1160px; width:912px; padding:36px 0; font-size:72px; text-align:center; background:#852f27; border-left:10px solid var(--warn); }
#cp { top:228px; left:405px; width:615px; border-color:var(--ice); }
#cp .crop { height:644px; }
#v-cold { inset:231px auto auto 405px; width:615px; height:644px; border-radius:0 0 0 164px; }
#vn-cold { top:252px; right:80px; }
#k0 { left:64px; top:270px; font-size:40px; }
#k0 i { display:block; width:300px; text-align:center; font-size:216px; line-height:1.12; }
#k0 i,#e3 i { color:var(--ice); }

.chip { left:84px; width:928px; display:flex; align-items:center; gap:36px; font-size:57px; height:140px; }
.chip .icon { background:#0b2e3d; border:2px solid #508d91; border-radius:50%; padding:10px; }
.chip:not(#k3):after { content:""; position:absolute; left:47px; top:118px; height:44px; border-left:2px solid var(--ice); }
#k1 { top:938px; } #k2 { top:1078px; } #k3 { top:1218px; }
.fish { left:76px; top:324px; width:928px; }
.alarm .icon { width:100%; height:auto; color:var(--warn); }
.alarm { top:668px; left:429px; width:222px; }
.sample { position:absolute; left:200px; top:70px; width:272px; }
.bubbles { position:absolute; inset:0; width:100%; }
.chapters { position:absolute; top:1390px; left:336px; width:408px; display:flex; gap:12px; }
.chapters span { height:5px; flex:1; background:#45636b; border-radius:4px; }
.chapters:before,.chapters:after { content:""; position:absolute; top:-11px; width:226px; height:28px; opacity:.18; background:repeat-x center / 28px 28px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Cpath d='M16 0Q4 7 14 14T12 28' fill='none' stroke='%2380e3d5' stroke-width='4'/%3E%3C/svg%3E"); }
.chapters:before { right:440px; }
.chapters:after { left:440px; }
.chapters span.done { background:var(--gold); }

#ep { top:219px; width:900px; left:90px; border:0; }
#ep .crop { height:556px; border-radius:450px 450px 0 0 / 260px 260px 0 0; border-bottom:3px solid var(--gold); }
#ep .note { inset:auto 16px 70px auto; }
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
VIDEOS = {"hide": "vbox", "cold": "vice"}
VNOTES = {"hide": "日本佐世保魚市・實拍（放慢）", "cold": "漁市碎冰機・實拍"}

# 等深線與微粒固定座標，跨程序取樣可重現。
TIDES = '<svg class="tides" viewBox="0 0 1500 620" fill="none">' + "".join(
    f'<path d="M0 {120+i*20} C500 {620-i*9} 940 {i*14-210} 1500 {210+i*22}" stroke="#80e3d5" stroke-opacity=".09" stroke-width="2"/>'
    for i in range(12)
) + "".join(f'<circle cx="{i*137%1500}" cy="{i*91%610}" r="{2+i%3}" fill="#80e3d5" opacity=".23"/>' for i in range(18)) + '</svg>'

BUBBLES = '<svg class="bubbles" viewBox="0 0 1080 1920" fill="none" stroke="#80e3d5" stroke-width="2" opacity=".22">' + "".join(
    f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in
    [(47,760,9),(63,802,4),(1012,524,7),(1030,960,11),(995,1010,4),(51,1328,6),(760,1210,5),(321,688,6)]
) + '</svg>'

DOTS = [(x + (j%2)*24, 170+j*82+(x%17)) for j in range(5)
        for x in range(252,780,84) if (x-505)**2/320**2 + (j-2)**2/6 < 1]
CONV_SVG = """
<svg class="slice" viewBox="0 0 840 700">
 <path d="M298 -29L359 129M326 -29L635 108" fill="none" stroke="#efca87" stroke-width="2" stroke-dasharray="6 7"/>
 <defs>
  <radialGradient id="tissue"><stop stop-color="#884c47"/><stop offset="1" stop-color="#422937"/></radialGradient>
  <radialGradient id="acid" cx=".32" cy=".27" r=".78"><stop stop-color="#f7ffdf"/><stop offset=".45" stop-color="#80e3d5"/><stop offset="1" stop-color="#278d86"/></radialGradient>
  <radialGradient id="amine" cx=".32" cy=".27" r=".78"><stop stop-color="#ffdfbf"/><stop offset=".45" stop-color="#ff9278"/><stop offset="1" stop-color="#d74138"/></radialGradient>
  <clipPath id="slice"><ellipse cx="520" cy="338" rx="306" ry="247"/></clipPath>
 </defs>
 <ellipse cx="520" cy="338" rx="306" ry="247" fill="url(#tissue)" stroke="#e4ad90" stroke-width="4"/>
 <g clip-path="url(#slice)" fill="none" stroke="#fac3a6" stroke-opacity=".19" stroke-width="9">
""" + "".join(f'<path d="M{x} 60 Q{x-116} 260 {x+28} 335 Q{x-80} 460 {x+50} 620"/>' for x in range(180,920,85)) + """
 </g>
 <rect x="72" y="84" width="56" height="446" rx="28" fill="#102330" stroke="#bad1d4" stroke-width="4"/>
 <circle cx="100" cy="525" r="46" fill="#ff9278" stroke="#fff9ea" stroke-width="4"/>
 <rect class="hg" x="89" y="400" width="22" height="110" rx="11" fill="#ff9278"/>
""" + "".join(f'<path d="M140 {y}h{30 if y%80==0 else 16}" stroke="#bad1d4" stroke-width="3"/>' for y in range(120,481,40)) + """
 <text class="room" opacity="0" x="100" y="58" text-anchor="middle" fill="#efca87" font-size="36">常溫</text><text x="100" y="652" fill="#fff9ea" font-size="34" text-anchor="middle">溫度</text>
""" + "".join(f'<circle cx="{x}" cy="{y}" r="19" fill="url(#acid)"/><circle class="r" cx="{x}" cy="{y}" r="20" fill="url(#amine)" opacity="0"/>' for x,y in DOTS) + "".join(
    f'<g transform="translate({x} {y}) rotate({a})"><g class="micro" opacity="0"><rect x="-25" y="-12" width="50" height="24" rx="12" fill="#d4baff" stroke="#fff" stroke-width="2"/><path d="M-12 0h16 M25 0q8 -12 16 0t16 0" stroke="#9571c6" stroke-width="4" fill="none"/></g></g>'
    for x,y,a in [(355,217,15),(555,298,-25),(465,380,15),(674,218,-12),(370,462,-20),(620,462,20)]
) + """
 <g fill="#fff9ea" font-size="34">
 <circle cx="258" cy="640" r="18" fill="url(#acid)"/><text x="290" y="652">組胺酸</text>
 <circle cx="474" cy="640" r="18" fill="url(#amine)"/><text x="506" y="652">組織胺</text>
 <ellipse cx="690" cy="640" rx="23" ry="12" fill="#d4baff"/><text x="726" y="652">細菌</text>
 </g>
</svg>"""


ICONS = {
    "eye": '<path d="M9 48Q48 -4 87 48Q48 100 9 48Z"/><circle cx="48" cy="48" r="14"/>',
    "nose": '<path d="M49 10Q47 34 30 52Q18 68 42 69Q51 80 61 66Q78 65 69 49M43 64Q49 60 54 65M10 35Q19 30 26 37M9 49H19"/>',
    "pot": '<path d="M17 32H79V49Q79 59 69 59H27Q17 59 17 49ZM8 38H17M79 38H88M13 23H83M38 23V14H58V23M48 65Q65 81 50 88Q30 89 39 71L44 77Z"/>',
    "ice": '<path d="M48 8V88M36 16L48 27L60 16M36 80L48 69L60 80M13 28L83 68M14 42L30 38L26 22M70 74L66 58L82 54M13 68L83 28M14 54L30 58L26 74M70 22L66 38L82 42"/>',
    "bag": '<path d="M19 30H77L84 83H12ZM34 40V24A14 14 0 0 1 62 24V40M35 59L45 69L63 50"/>',
    "fridge": '<rect x="20" y="8" width="56" height="78" rx="7"/><path d="M20 39H76M32 21V29M32 50V64M29 86V90M67 86V90"/>',
    "alert": '<path d="M42 14Q48 5 54 14L89 76Q93 84 82 84H14Q3 84 7 76Z" fill="#182932"/><path d="M48 34V56M48 69V70" stroke-width="7"/>',
}


def icon(name, cross=False):
    mark = ('<circle cx="79" cy="77" r="16" fill="#10232d" stroke="#ff9278"/>'
            '<path d="M73 71L85 83M85 71L73 83" stroke="#ff9278"/>') if cross else ""
    return (f'<svg class="icon {name}" viewBox="0 0 96 96" fill="none" stroke="currentColor" '
            f'stroke-width="4" stroke-linejoin="round" stroke-linecap="round">{ICONS[name]}{mark}</svg>')


# 同一尾魚用在揭曉與切面定位，背紋裁在魚身內。
def fish(kind):
    body = "M25 210Q192 34 522 87Q655 109 774 177L919 98L858 206L919 312L774 230Q385 439 25 210Z"
    bands = "".join(f'<path d="M{x} 62q-38 38 0 74t-7 72"/>' for x in range(187,770,38))
    return f"""
<svg class="{kind}" viewBox="0 0 944 400" fill="none" stroke="#efca87" stroke-width="4" stroke-linejoin="round">
 <defs><clipPath id="back-{kind}"><path d="{body}"/></clipPath>
 <linearGradient id="skin-{kind}" x2="0" y2="1"><stop stop-color="#408b8c"/><stop offset=".52" stop-color="#245767"/><stop offset="1" stop-color="#b1d6c8"/></linearGradient></defs>
 <path d="M303 99L412 20L464 94M535 293L663 342L615 260" fill="#245767"/>
 <path d="{body}" fill="url(#skin-{kind})"/>
 <g clip-path="url(#back-{kind})" stroke="#04131d" stroke-width="14" opacity=".36">{bands}</g>
 <path d="M25 210L95 222M180 127Q237 210 164 273M209 207Q441 165 781 204" stroke="#fff9ea" opacity=".7"/>
 <path d="M211 212Q286 199 358 241Q277 245 211 212Z" fill="#154052"/>
 <circle cx="120" cy="182" r="20" fill="#04131d"/><circle cx="114" cy="176" r="5" fill="#fff9ea"/>
 {('<ellipse cx="523" cy="202" rx="53" ry="106" stroke-width="10"/>' if kind == "sample" else "")}
</svg>"""


FIGURE = """
<svg class="figure" viewBox="0 0 380 500" fill="none" stroke="#efca87" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
 <path d="M26 480L34 321Q34 276 87 259L145 239V198H235V239L293 259Q346 276 346 321L354 480M94 480V340M286 480V340" fill="#19353e"/>
 <path d="M106 105Q98 17 190 17Q282 17 274 105L266 158Q248 220 190 224Q132 220 114 158Z" fill="#25424a"/>
 <path d="M107 101Q152 100 180 57Q209 88 274 96M143 122H160M220 122H237M190 127L182 149H193M170 182Q190 169 210 182M145 239Q190 284 235 239"/>
 <g id="flush" fill="#ff9278" stroke="none"><ellipse cx="145" cy="151" rx="21" ry="13"/><ellipse cx="235" cy="151" rx="21" ry="13"/></g>
 <g id="rash" fill="#ff9278" stroke="none"><circle cx="84" cy="293" r="8"/><circle cx="107" cy="310" r="6"/><circle cx="69" cy="318" r="6"/><circle cx="115" cy="282" r="5"/><circle cx="81" cy="341" r="8"/></g>
 <g id="gut" stroke="#ff9278"><path fill="#813e36" d="M178 318V349Q178 372 203 351C263 302 284 418 209 425Q165 411 154 450H132Q133 400 168 392Q152 369 157 318Z"/><path d="M116 360L102 378L120 381L107 401M272 349L286 363L274 371L289 383"/></g>
</svg>"""

BODY = {
    "ask": polar("ap", "mack", "鯖魚")
    + """
<div class="card pop" id="qc" data-in="c01:0.4"><div class="q2">臉紅・皮膚癢・起疹子</div><div class="q3 pop" data-in="c01:2.6">對魚<i>過敏</i>？</div></div>""",
    "tox": """
<div class="lens"></div>""" + fish("fish") + '<div class="alarm stamp" data-in="c02:1.3">' + icon("alert") + '</div>' + """
<div class="card pop" id="nx" data-in="c02:0">對魚過敏？<div class="strike"></div></div>
<div class="seal stamp" id="tx" data-in="c02:1.6">組織胺中毒</div>""",
    "conv": """
<div class="card pop" id="cv" data-in="c03:0">
 <div class="pt">鯖魚的肉裡，本來就有很多組胺酸</div>"""
    + fish("sample") + CONV_SVG
    + """
 <div class="cvl pop" data-in="c04:1.4">常溫放太久 → <i>組織胺</i>變多</div>
 <div class="glab">示意圖</div>
</div>""",
    "hide": polar("hp", "vbox")
    + """
<div class="card pop" id="h1" data-in="c05:0"><div class="a"><i>無色・無味</i></div><div class="b">看起來、聞起來都可能很正常</div></div>
<div class="senses">""" + "".join(
        f'<div class="test pop" data-in="{cue}">{icon(name, True)}{label}<small>{result}</small></div>'
        for name, label, result, cue in [
            ("eye", "看", "分不出", "c05:0.6"), ("nose", "聞", "分不出", "c05:1.1"),
            ("pot", "煮熟", "去不掉", "c06:1.2"), ("ice", "冷凍", "也去不掉", "c06:2.0")]
    ) + "</div>",
    "sym": FIGURE + """
<svg class="dial" viewBox="0 0 340 340" fill="none" stroke="#efca87"><circle cx="170" cy="170" r="150" stroke-width="20" stroke-dasharray="3 12.708"/><path id="minute" d="M170 170V55" stroke-width="7"/><path id="hour" d="M170 170L239 206" stroke-width="10"/><circle cx="170" cy="170" r="10" fill="#efca87"/></svg>
<div class="card pop" id="tm" data-in="c07:0">吃下去<b>幾分鐘～幾小時</b></div>
<div class="card sy pop" id="y1" data-in="c07:2.0">臉紅・皮膚癢</div>
<div class="card sy pop" id="y2" data-in="c07:3.0">起蕁麻疹</div>
<div class="card sy pop" id="y3" data-in="c07:4.2">想吐・拉肚子</div>
<div class="seal stamp" id="ys" data-in="c08:0.4">跟過敏體質無關</div>
<div class="card pop" id="yw" data-in="c08:2.4">呼吸困難 → 馬上就醫</div>""",
    "cold": polar("cp", "vice")
    + """
<div class="card pop" id="k0" data-in="c09:0">關鍵只有一個：<i>低溫</i></div>
<div class="chip sm pop" id="k1" data-in="c09:2.4">""" + icon("bag") + """買回家 → 盡快煮</div>
<div class="chip sm pop" id="k2" data-in="c09:4.0">""" + icon("ice") + """來不及 → 冷藏或冷凍</div>
<div class="chip sm pop" id="k3" data-in="c10:0.3">""" + icon("fridge") + """解凍放冷藏室・不反覆退冰</div>""",
    "end": polar("ep", "onice", "鯖魚鋪冰")
    + """
<div class="chip2 pop" id="e1" data-in="c11:1.0">""" + icon("pot") + """組織胺<i>煮不掉</i></div>
<div class="chip2 pop" id="e2" data-in="c11:1.8">""" + icon("eye") + """看、聞<i>都分不出</i></div>
<div class="chip2 pop" id="e3" data-in="c11:2.8">""" + icon("ice") + """<i>一直冰著</i>最重要</div>
<div class="abs" id="src">資料：衛福部食藥署・農業部・U.S. FDA・Queensland Health｜組胺酸轉換過程為示意圖<br>照片與影片：Wikimedia Commons，非實際販售商品</div>""",
}

SCENES = [
    ("ask", ["c01"]),
    ("tox", ["c02"]),
    ("conv", ["c03", "c04"]),
    ("hide", ["c05", "c06"]),
    ("sym", ["c07", "c08"]),
    ("cold", ["c09", "c10"]),
    ("end", ["c11"]),
]

CUSTOM = [
    'tl.to("#minute", {svgOrigin:"170 170", rotation:720, duration:13, ease:"none"}, {c07});',
    'tl.to("#hour", {svgOrigin:"170 170", rotation:60, duration:13, ease:"none"}, {c07});',
    'tl.from("#flush", {opacity:0, duration:.45}, {c07}+2);',
    'tl.from("#rash circle", {opacity:0, duration:.25, stagger:.07}, {c07}+3);',
    'tl.from("#gut", {opacity:0, duration:.45}, {c07}+4.2);',
    'tl.to(".room", {opacity:1, duration:.35}, {c04}+.5);',
    'tl.to(".micro", {x:6, y:-5, duration:.7, stagger:.08, repeat:4, yoyo:true, ease:"sine.inOut"}, {c04}+.8);',
    'tl.set("#nx .strike", {scaleX:0}, 0);',
    'tl.to("#nx .strike", {scaleX:1, duration:0.4, ease:"power2.out"}, {c02}+0.6);',
    'tl.to("#nx", {opacity:.8, duration:0.3}, {c02}+1.2);',
    # c04：溫度升高、細菌出現、組胺酸一顆顆變成組織胺
    'tl.to("#cv .hg", {attr:{y:110, height:400}, duration:1.4, ease:"power1.inOut"}, {c04}+0.1);',
    'tl.to("#cv .micro", {opacity:1, duration:0.3, stagger:0.1}, {c04}+0.8);',
    'tl.to("#cv .r", {opacity:1, duration:0.25, stagger:0.06}, {c04}+1.5);',
]


# 各幕遮罩的收合方向。影片與場景各自使用相同的局部座標。
MASKS = {
    "ask": "inset(0% 0% 100% 0%)",
    "tox": "inset(0% 50% 0% 50%)",
    "conv": "circle(0% at 50% 44%)",
    "hide": "inset(0% 100% 0% 0%)",
    "sym": "inset(50% 0% 50% 0%)",
    "cold": "inset(100% 0% 0% 0%)",
    "end": "inset(0% 0% 0% 100%)",
}
VIDEO_LEAD = {"hide": 2.3, "cold": 0.9}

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
                elif sid == "sym":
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
        opened = "circle(80% at 50% 44%)" if sid == "conv" else "inset(0% 0% 0% 0%)"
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
<title>鯖魚不新鮮為什麼像過敏</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home05" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0"><div class="glow"></div>{TIDES}{BUBBLES}</div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="1"><div id="head">海鮮家庭日常知識</div><div id="foot">連老闆 · 產地到餐桌</div></div>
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
tl.fromTo(".lens", {{scale:.76}}, {{scale:1, duration:1.1, ease:"power2.out"}}, {starts["c02"]:.2f});
{nl.join(tl)}
window.__timelines["home05"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
