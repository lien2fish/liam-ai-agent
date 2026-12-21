"""海鮮冷知識：鮪魚的背鰭可以收進身體裡。實拍（Wikimedia CC）＋SVG 示意動畫。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。
事實與禁區見 事實表.md。實拍片段在 assets/（yf＝黃鰭鮪水族館、bf_cruise＝黑鮪巡游、bf_strike＝黑鮪捕食 0.5 倍慢動作）。
"""

import json
import os
import re
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = 0.35
LEAD = 0.15
TAIL = 1.8

SCENES = [
    ("ask", ["c01"]),
    ("dorsal", ["c02"]),
    ("pect", ["c03"]),
    ("flow", ["c04"]),
    ("real", ["c05"]),
    ("turn", ["c06"]),
    ("end", ["c07"]),
]
# 實拍片段：(場景, 檔名, 從素材第幾秒開始)
VIDEOS = {"ask": ("yf", 0.0), "real": ("bf_cruise", 0.0), "turn": ("bf_strike", 0.0)}

CSS = """
@font-face { font-family: "PingFang TC"; src: local("PingFang TC"); }
:root { --bg-top:#0a2236; --bg-bottom:#04101b; --card:rgba(14,38,56,.85); --ink:#eef4f9; --dim:#86a0b4; --line:#2f5c78;
  --gold:#e3b766; --teal:#7fd1c7; --coral:#ef8a5e; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:var(--bg-bottom); }
body { font-family:"PingFang TC",sans-serif; font-weight:600; color:var(--ink); -webkit-font-smoothing:antialiased; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; }
.clip { position:absolute; inset:0; }
#bg { background:linear-gradient(180deg, var(--bg-top) 0%, var(--bg-bottom) 100%); }
#bg .ray { position:absolute; top:-200px; width:180px; height:1500px; background:linear-gradient(180deg, rgba(127,209,199,.10), rgba(127,209,199,0));
  transform-origin:50% 0; filter:blur(6px); }
.abs { position:absolute; }
#head { position:absolute; left:0; right:0; top:96px; text-align:center; font-size:44px; color:var(--gold); letter-spacing:.08em; }
#foot { position:absolute; left:0; right:0; top:1836px; text-align:center; font-size:34px; color:var(--dim); letter-spacing:.14em; }
.sub { position:absolute; left:50px; right:50px; top:1450px; display:flex; justify-content:center; align-items:flex-start; }
.sub span { background:rgba(4,14,24,.85); border:1px solid var(--line); border-radius:14px; padding:16px 28px; font-size:46px; line-height:1.4;
  text-align:center; color:var(--ink); }
.vclip { position:absolute; left:60px; top:210px; width:960px; height:540px; object-fit:cover; border-radius:20px; }
.frame { position:absolute; left:56px; top:206px; width:968px; height:548px; border:4px solid rgba(127,209,199,.85); border-radius:24px;
  box-shadow:0 0 32px rgba(127,209,199,.3); }
.badge { position:absolute; left:84px; top:230px; font-size:30px; padding:4px 16px; border-radius:10px; background:rgba(4,14,24,.78); color:var(--teal); }
.big { position:absolute; left:0; right:0; text-align:center; font-size:76px; font-weight:900; white-space:nowrap; }
.big i { font-style:normal; color:var(--gold); }
.mid { position:absolute; left:0; right:0; text-align:center; font-size:52px; white-space:nowrap; }
.mid i { font-style:normal; color:var(--teal); }
.tag { position:absolute; font-size:36px; color:var(--ink); background:rgba(4,14,24,.8); border:2px solid var(--teal); border-radius:12px;
  padding:6px 18px; white-space:nowrap; }
.tag.gold { border-color:var(--gold); }
.lbl { position:absolute; font-size:40px; white-space:nowrap; }
#src { position:absolute; left:30px; right:30px; top:1690px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }

.study { position:absolute; inset:200px 48px auto; height:1150px; border:1px solid #31566c; border-radius:38px;
  background:radial-gradient(ellipse at 44% 42%,#194457 0%,#102c40 53%,#091c2d 100%); overflow:hidden; }
.study-title { position:absolute; inset:56px 44px auto; font-size:84px; line-height:1.12; letter-spacing:.03em; }
.study-note { position:absolute; inset:auto 44px 66px; font-size:58px; line-height:1.2; color:var(--teal); font-weight:800; }
.study-label { position:absolute; font-size:43px; font-weight:800; color:var(--gold); }
.study svg { display:block; position:absolute; width:100%; height:auto; overflow:visible; }
.study .current { left:8%; width:84%; }
.study .water { stroke-dasharray:24 15; }
.study .compare { position:absolute; left:44px; font-size:44px; font-weight:800; }
"""

UP = {
    "d1": "335,114 360,28 395,42 470,111",
    "p1": "245,206 440,282 418,262 262,230",
}
DOWN = {
    "d1": "338,119 466,114 470,117 468,119",
    "p1": "248,214 425,222 422,226 262,226",
}


def tuna(tid, x, y, w=960, d1="UP", p1="UP"):
    """側面鮪魚（頭朝左）。d1＝第一背鰭、p1＝胸鰭；groove＝背上的溝、dent＝體側凹槽。"""
    fl = "".join(
        f'<path d="M{px},{py} l14,-14 l6,13 Z" fill="#e3c24a"/>'
        for px, py in [
            (620, 146),
            (648, 153),
            (676, 160),
            (704, 167),
            (732, 173),
            (760, 179),
        ]
    ) + "".join(
        f'<path d="M{px},{py} l14,14 l6,-13 Z" fill="#e3c24a"/>'
        for px, py in [
            (620, 250),
            (648, 240),
            (676, 230),
            (704, 220),
            (732, 211),
            (760, 204),
        ]
    )
    return f"""
<svg id="{tid}" class="abs" style="left:{x}px; top:{y}px; overflow:visible" width="{w}" height="{w * 0.4:.0f}" viewBox="0 0 1000 400">
 <defs>
  <linearGradient id="{tid}g" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" stop-color="#1d3654"/><stop offset=".45" stop-color="#3f6a8c"/><stop offset=".6" stop-color="#b9c9d4"/><stop offset="1" stop-color="#e8eef2"/>
  </linearGradient>
 </defs>
 <path class="tail" d="M800,190 C840,150 900,90 965,55 C928,140 928,240 965,325 C900,290 840,230 800,190 Z" fill="#1d3654"/>
 <polygon class="d2" points="520,124 588,24 572,70 596,138" fill="#2a4a6c"/>
 <polygon class="an" points="540,268 604,362 590,318 600,256" fill="#c9d6df"/>
 <path d="M60,200 C90,150 200,108 330,110 C480,108 640,140 800,184 L800,196 C640,250 480,286 330,286 C200,286 90,250 60,200 Z" fill="url(#{tid}g)" stroke="#d9eef5" stroke-width="3"/>
 {fl}
 <path class="groove" d="M335,119 C380,115 430,113 472,116" fill="none" stroke="#0a1622" stroke-width="8" stroke-linecap="round"/>
 <ellipse class="dent" cx="335" cy="220" rx="100" ry="15" fill="#0f2235" opacity="0"/>
 <polygon class="d1" points="{UP['d1'] if d1 == 'UP' else DOWN['d1']}" fill="#2a4a6c" stroke="#9fc0d6" stroke-width="2"/>
 <polygon class="p1" points="{UP['p1'] if p1 == 'UP' else DOWN['p1']}" fill="#24425f" stroke="#9fc0d6" stroke-width="2"/>
<path class="grooveGlow" d="M335,119 C380,115 430,113 472,116" fill="none" stroke="#e3b766" stroke-width="10" stroke-linecap="round" opacity="0"/>
 <path d="M228,140 C250,180 250,230 222,268" fill="none" stroke="#9fb4c4" stroke-width="3" opacity=".7"/>
 <circle cx="135" cy="182" r="17" fill="#e8eef2" stroke="#10202d" stroke-width="3"/><circle cx="132" cy="182" r="9" fill="#10202d"/>
 <path d="M62,204 L118,214" stroke="#10202d" stroke-width="3"/>
</svg>"""


def study_fish(tid, top, *, raised=False, overhead=False, current=False):
    """原創外觀示意。側視第一背鰭以固定根部為軸轉動，斜俯視露出兩側胸鰭。"""
    skin = f"""<linearGradient id="{tid}-skin" x2="0%" y2="100%">
      <stop stop-color="#204252"/><stop offset=".29" stop-color="#36738a"/>
      <stop offset=".54" stop-color="#83b8c5"/><stop offset=".78" stop-color="#c2dbe0"/>
      <stop offset="1" stop-color="#527e97"/>
    </linearGradient>
    <linearGradient id="{tid}-fin" x2="0%" y2="100%">
      <stop stop-color="#ffdf92"/><stop offset="1" stop-color="#a96b35"/>
    </linearGradient>
    <linearGradient id="{tid}-dark" x2="0%" y2="100%">
      <stop stop-color="#66a4b4"/><stop offset=".48" stop-color="#2c566d"/><stop offset="1" stop-color="#183348"/>
    </linearGradient>"""
    metal = f"url(#{tid}-skin)"
    amber = f"url(#{tid}-fin)"
    dark = f"url(#{tid}-dark)"
    if overhead:
        upper = "185,150 219,128 330,62 265,140 195,153"
        lower = "185,250 219,272 330,338 265,260 195,247"
        art = f"""
        <path d="M626 197 Q701 133 758 109 Q735 165 715 200 Q739 251 758 291 Q693 262 626 203Z" fill="{dark}" stroke="#75a4b6" stroke-width="2"/>
        <path d="M41 200 C85 146 189 123 290 129 C414 131 507 171 643 193 Q656 200 643 207 C507 229 414 269 290 271 C189 277 85 254 41 200Z" fill="{metal}" stroke="#a5cbd3" stroke-width="2"/>
        <path d="M61 200 C137 174 238 166 319 176 Q483 190 628 200 Q471 214 319 224 C211 235 125 223 61 200Z" fill="#275266" opacity=".8"/>
        <path d="M179 156 Q198 199 179 244 M209 179 Q388 163 584 195 M209 221 Q388 237 584 205" fill="none" stroke="#b9dde2" stroke-opacity=".35" stroke-width="2"/>
        <circle cx="106" cy="172" r="8" fill="#132f40" stroke="#d6e8e6" stroke-width="3"/>
        <circle cx="106" cy="228" r="8" fill="#132f40" stroke="#d6e8e6" stroke-width="3"/>
        <path d="M185 150 Q234 144 326 143 Q260 165 194 158Z M185 250 Q234 256 326 257 Q260 235 194 242Z"
          fill="#123043" stroke="#fed583" stroke-width="2.5"/>
        <polygon class="near-fin" points="{lower}" fill="{amber}" stroke="#ffe7ab" stroke-width="2"/>
        <polygon class="far-fin" points="{upper}" fill="{amber}" stroke="#ffe7ab" stroke-width="2"/>
        """
    else:
        finlets = "".join(
            f'<path d="M{x} {y} l13 -13 l3 16Z M{x} {400-y} l13 13 l3 -16Z"/>'
            for x, y in [(521, 163), (548, 169), (573, 175), (597, 180), (619, 185)]
        )
        dorsal = f"""
        <g class="front-fin">
          <path d="M310 137 Q321 101 343 24 C351 64 384 111 431 140 Q373 132 310 143Z" fill="{amber}" stroke="#ffe3a3" stroke-width="2"/>
          <path d="M343 30 Q341 94 328 136 M346 49 Q356 109 353 134 M357 74 Q373 117 382 136 M375 104 Q398 130 411 137" fill="none" stroke="#8a592e" stroke-opacity=".65" stroke-width="2"/>
        </g>""" if raised else ""
        chest = "M181 207 Q222 214 287 274 Q255 268 212 239Z" if raised else "M181 207 Q225 206 287 216 Q228 225 198 217Z"
        art = f"""
        <path d="M628 195 C669 161 714 125 768 103 C753 143 726 173 707 200 C726 227 753 257 768 297 C714 275 669 239 628 205Z" fill="{dark}" stroke="#75a4b6" stroke-width="2"/>
        <path d="M449 143 Q478 102 510 88 Q494 113 511 159Z M451 258 Q478 296 510 308 Q492 280 511 243Z" fill="{dark}" stroke="#75a4b6" stroke-width="2"/>
        <g fill="#c5a55d">{finlets}</g>
        {dorsal}
        <path d="M41 205 C88 166 182 138 285 137 C406 129 522 155 642 192 Q654 198 642 208 C509 240 405 271 283 268 C166 270 86 240 41 205Z" fill="{metal}" stroke="#a5cbd3" stroke-width="2"/>
        <path d="M65 211 C166 204 246 185 375 190 Q517 193 621 199 C485 204 392 222 263 231 Q135 239 65 211Z" fill="#e7faf6" opacity=".20"/>
        <path d="M146 161 Q171 203 147 244 M156 166 Q180 203 157 239 M43 206 Q69 211 94 211" fill="none" stroke="#264859" stroke-width="2.4"/>
        <circle cx="101" cy="187" r="11" fill="#bcced0" stroke="#183345" stroke-width="2"/>
        <circle cx="99" cy="187" r="6" fill="#0a1d2c"/><circle cx="96" cy="184" r="2" fill="#eefaf7"/>
        <path d="{chest}" fill="{dark}" stroke="#a2c2ce" stroke-width="1.5"/>
        <path d="M309 140 Q365 136 433 144" fill="none" stroke="#152c3a" stroke-width="7" stroke-linecap="round"/>
        <path class="groove-light" d="M309 140 Q365 136 433 144" fill="none" stroke="#ffdb84" stroke-width="4" stroke-linecap="round" opacity="0"/>
        """

    water = ""
    if current:
        if raised:
            color = "#efa279"
            routes = [
                "M-20 113 C126 113 243 104 300 51 S367 6 401 54 S450 97 485 61 S528 39 561 71 S658 83 820 84",
                "M-20 268 C146 268 210 294 289 299 S359 258 406 292 S476 313 516 282 S609 279 664 285 S756 280 820 280",
                "M-20 152 C166 151 260 87 298 82 M439 106 Q477 121 513 99 T605 107 T820 110",
            ]
        else:
            color = "#82e3d1"
            routes = [
                "M-20 113 C164 112 225 84 340 85 S589 121 820 115",
                "M-20 152 C144 152 227 112 340 113 S590 151 820 145",
                "M-20 268 C166 269 225 299 340 297 S589 266 820 270",
            ]
        water = "".join(
            f'<path class="water" d="{route}" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'
            for route in routes
        )
    css_class = "current" if current else ""
    return f'<svg id="{tid}" class="{css_class}" style="top:{top}px" viewBox="0 0 800 380"><defs>{skin}</defs>{water}{art}</svg>'


def study_card(title, art, note=""):
    return f'<div class="study"><div class="study-title">{title}</div>{art}{note}</div>'


VFRAME = '<div class="frame"></div><div class="badge">實拍</div>'

BODY = {
    "ask": VFRAME
    + """
<div class="badge" style="left:auto; right:84px; color:var(--dim);">黃鰭鮪</div>
<div class="big" id="askT" style="top:880px;">背鰭可以<i>收進身體</i>？</div>"""
    + tuna("tAsk", 240, 1040, 600),
    "dorsal": study_card(
        "第一背鰭",
        study_fish("tD", 338, raised=True)
        + """
<div class="study-label" id="groove-label" style="left:465px; top:694px; opacity:0">背上的溝</div>
<svg style="top:338px" viewBox="0 0 800 380">
  <path id="groove-pointer" d="M431 145 L457 279 L382 279" fill="none" stroke="#ffdb84" stroke-width="2.5" opacity="0"/>
  <path id="fold-arc" d="M366 28 Q424 39 451 106 M434 99 L451 106 L454 88" fill="none" stroke="#ffdb84"
    stroke-width="3" stroke-linecap="round" opacity="0"/>
</svg>""",
        '<div class="study-note" data-in="c02:2.1">往後放倒，<br>整片收進溝裡</div>',
    ),
    "pect": study_card(
        "兩側胸鰭",
        study_fish("tP", 254, overhead=True)
        + '<div class="study-label" style="left:48px; top:846px;" data-in="c03:1.15">斜俯視・兩側凹槽</div>',
        '<div class="study-note" data-in="c03:2.65">貼平，收進凹槽</div>',
    ),
    "flow": study_card(
        "鰭收起來後",
        study_fish("tF1", 184, raised=True, current=True)
        + study_fish("tF2", 610, current=True)
        + """
<div class="compare" style="top:190px; color:var(--coral);">鰭立起來</div>
<div class="compare" style="top:590px; color:var(--teal);">鰭收起來</div>""",
        '<div class="study-note" data-in="c04:1.65">身體更流線，<br>游起來阻力比較小</div>',
    ),
    "real": VFRAME
    + """
<div class="badge" style="left:auto; right:84px; color:var(--dim);">大西洋黑鮪</div>
<div class="mid" id="rT" style="top:830px;" data-in="c05:1.0">直直游的時候</div>"""
    + tuna("tR", 240, 930, 600, d1="DOWN", p1="DOWN")
    + """
<div class="mid" id="rT2" style="top:1200px;" data-in="c05:2.6">前面那片背鰭 <i>收著</i></div>""",
    "turn": VFRAME
    + """
<div class="badge" style="left:auto; right:84px; color:var(--dim);">慢動作</div>"""
    + tuna("tT", 240, 860, 600, d1="DOWN", p1="DOWN")
    + """
<div class="big" id="tTx" style="top:1180px; font-size:68px;" data-in="c06:1.0">轉彎時<i>再立起來</i></div>""",
    "end": study_card(
        "下次看到<br>整尾鮪魚",
        study_fish("tE", 345)
        + """
<svg style="top:345px" viewBox="0 0 800 380">
  <circle id="groove-ring" cx="370" cy="137" r="75" fill="none" stroke="#ffdb84" stroke-width="2" opacity="0"/>
</svg>""",
        '<div class="study-note" data-in="c07:1.35">找找背上那條溝</div>',
    ) + """
<div id="src">資料：Science 2017（Pavlov et al.）・LSU AgCenter Louisiana Sea Grant・American Scientist・UN Atlas of the Oceans<br>
實拍：Doc James（CC BY-SA 4.0）、Justin Pater（CC BY 3.0），Wikimedia Commons<br>動畫為示意</div>""",
}


def morph(sel, key, to, at, dur=1.2):
    pts = (DOWN if to == "DOWN" else UP)[key]
    return f'tl.to("{sel} .{key}", {{attr:{{points:"{pts}"}}, duration:{dur}, ease:"power2.inOut"}}, {at});'


CUSTOM = [
    # 開場：小魚游進來
    'tl.fromTo("#tAsk", {x:-80, autoAlpha:0}, {x:0, autoAlpha:1, duration:0.8, ease:"power2.out"}, {c01}+0.6);',
    'tl.fromTo("#askT", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c01}+0.3);',
    # 在固定的鰭根往尾端旋轉，魚身遮住折入輪廓內的鰭。
    'tl.to("#tD .groove-light, #groove-label, #groove-pointer", {opacity:1, duration:0.4}, {c02}+0.55);',
    'tl.to("#fold-arc", {opacity:1, duration:0.3}, {c02}+1.35);',
    'tl.to("#tD .front-fin", {rotation:75, svgOrigin:"310 140", duration:1.2, ease:"power2.inOut"}, {c02}+1.85);',
    'tl.to("#tD .front-fin, #fold-arc", {opacity:0, duration:0.27}, {c02}+2.83);',
    # 兩片胸鰭以相同節奏向後貼回左右凹槽。
    'tl.to("#tP .far-fin", {attr:{points:"185,150 219,150 324,144 265,154 195,157"}, duration:1.25, ease:"power2.inOut"}, {c03}+1.95);',
    'tl.to("#tP .near-fin", {attr:{points:"185,250 219,250 324,256 265,246 195,243"}, duration:1.25, ease:"power2.inOut"}, {c03}+1.95);',
    'tl.to("#tP .far-fin, #tP .near-fin", {opacity:0.15, duration:0.45}, {c03}+3.0);',
    # 等速流線用來比較形狀，避開速度暗示。
    'tl.fromTo("#tF1 .water, #tF2 .water", {strokeDashoffset:0}, {strokeDashoffset:-234, duration:4.5, ease:"none"}, {c04});',
    # 實拍巡游：小圖示
    'tl.fromTo("#tR", {autoAlpha:0, x:-40}, {autoAlpha:1, x:0, duration:0.5}, {c05}+1.4);',
    # 轉彎：身體偏轉、鰭立起來
    'tl.fromTo("#tT", {autoAlpha:0}, {autoAlpha:1, duration:0.3}, {c06});',
    'tl.to("#tT", {rotation:-10, transformOrigin:"50% 50%", duration:0.8, ease:"power2.inOut"}, {c06}+0.4);',
    morph("#tT", "d1", "UP", "{c06}+0.5", 0.6),
    morph("#tT", "p1", "UP", "{c06}+0.5", 0.6),
    # 結尾停在整尾側視，圈選背上的溝。
    'tl.fromTo("#tE", {scale:0.95}, {scale:1, duration:0.85, ease:"power2.out"}, {c07}+0.25);',
    'tl.to("#tE .groove-light, #groove-ring", {opacity:1, duration:0.45}, {c07}+1.35);',
    'tl.to("#groove-ring", {opacity:0.65, duration:0.6, yoyo:true, repeat:2}, {c07}+2.15);',
]


def dur(key):
    with wave.open(os.path.join(HERE, "audio", f"{key}.wav")) as w:
        return w.getnframes() / w.getframerate()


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

    html, tl, vids, n = [], [], [], 0
    for i, (sid, keys) in enumerate(SCENES):
        s0, s1 = scene_t[i], scene_t[i + 1]
        body = BODY[sid]

        def tag(m):
            nonlocal n
            n += 1
            k, off = m.group(2).split(":")
            at = starts[k] + float(off)
            sel = f'[data-anim=\\"{n}\\"]'
            tl.append(
                f'tl.fromTo("{sel}", {{autoAlpha:0, y:30}}, {{autoAlpha:1, y:0, duration:0.5, ease:"power2.out"}}, {at:.2f});'
            )
            return f'{m.group(1)}data-anim="{n}"'

        body = re.sub(r'(<\w+[^>]*?)data-in="([^"]+)"', tag, body)
        html.append(
            f'<section id="sc-{sid}" class="clip" data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" data-track-index="{i + 3}">'
            f'<div class="clip" id="in-{sid}">{body}</div></section>'
        )
        if sid in VIDEOS:
            f, off = VIDEOS[sid]
            vids.append(
                f'<video class="clip vclip" id="v-{sid}" src="assets/{f}.mp4" muted data-volume="0" '
                f'data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" data-track-index="{i + 12}"></video>'
            )
        if i < len(SCENES) - 1:
            tl.append(
                f'tl.to("#in-{sid}", {{opacity:0, duration:0.25, ease:"power1.in"}}, {s1 - 0.25:.2f});'
            )
            tl.append(f'tl.set("#in-{sid}", {{opacity:0}}, {s1:.2f});')

    for c in CUSTOM:
        tl.append(re.sub(r"\{(c\d\d)\}", lambda m: f"{starts[m.group(1)]:.2f}", c))

    subs = [
        f'<div class="sub clip" data-start="{starts[k]:.2f}" data-duration="{ends[k] - starts[k] + GAP:.2f}" '
        f'data-track-index="20"><span>{sub.replace("|", "<br>")}</span></div>'
        for k, sub in lines.items()
    ]
    rays = "".join(
        f'<div class="ray" style="left:{x}px; transform:rotate({r}deg)"></div>'
        for x, r in [(120, 12), (420, 4), (760, -8)]
    )
    nl = "\n"
    page = f"""<!doctype html>
<html lang="zh-Hant" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>鮪魚的背鰭可以收進身體裡</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species08" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0">{rays}</div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="1"><div id="head">海鮮冷知識</div><div id="foot">連老闆 · 產地到餐桌</div></div>
{nl.join(vids)}
{nl.join(html)}
{nl.join(subs)}
{nl.join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{nl.join(tl)}
window.__timelines["species08"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
