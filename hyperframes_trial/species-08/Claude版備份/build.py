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


def flowlines(fid, x, y, rough):
    """魚身周圍的水流線。rough＝鰭立起來時，鰭後面的水流打亂。"""
    if rough:
        ds = [
            "M0,40 C200,40 300,40 380,30 C420,0 450,70 490,20 C530,60 560,0 600,40 C700,40 800,40 1000,40",
            "M0,350 C200,350 300,350 420,360 C460,390 490,320 520,370 C560,330 600,380 700,350 C800,350 900,350 1000,350",
        ]
    else:
        ds = [
            "M0,40 C200,40 400,30 600,40 C800,48 900,40 1000,40",
            "M0,350 C200,350 400,360 600,350 C800,342 900,350 1000,350",
        ]
    col = "#ef8a5e" if rough else "#7fd1c7"
    paths = "".join(
        f'<path class="fl" d="{d}" fill="none" stroke="{col}" stroke-width="5" stroke-dasharray="40 26" opacity=".85"/>'
        for d in ds
    )
    return f'<svg id="{fid}" class="abs" style="left:{x}px; top:{y}px; overflow:visible" width="600" height="240" viewBox="0 0 1000 400">{paths}</svg>'


VFRAME = '<div class="frame"></div><div class="badge">實拍</div>'

BODY = {
    "ask": VFRAME
    + """
<div class="badge" style="left:auto; right:84px; color:var(--dim);">黃鰭鮪</div>
<div class="big" id="askT" style="top:880px;">背鰭可以<i>收進身體</i>？</div>"""
    + tuna("tAsk", 240, 1040, 600),
    "dorsal": tuna("tD", 60, 380, 960)
    + """
<div class="tag" id="tagD1" style="left:250px; top:300px;" data-in="c02:0.2">第一背鰭</div>
<div class="tag gold" id="tagG" style="left:520px; top:300px; opacity:0">背上的溝</div>
<div class="mid" id="dT" style="top:1000px;" data-in="c02:2.6">往後一放，<i>整片收進去</i></div>""",
    "pect": tuna("tP", 60, 380, 960, d1="DOWN")
    + """
<div class="tag" id="tagP" style="left:420px; top:830px;" data-in="c03:0.2">胸鰭</div>
<div class="tag gold" id="tagDent" style="left:150px; top:830px; opacity:0">體側凹槽</div>
<div class="mid" id="pT" style="top:1000px;" data-in="c03:2.8">貼平，<i>收進凹槽</i></div>""",
    "flow": """
<div class="lbl" style="left:110px; top:250px; color:var(--coral);" data-in="c04:0">鰭立起來</div>"""
    + flowlines("flA", 260, 300, True)
    + tuna("tF1", 260, 330, 600)
    + """
<div class="lbl" style="left:110px; top:760px; color:var(--teal);" data-in="c04:1.0">鰭收起來</div>"""
    + flowlines("flB", 260, 810, False)
    + tuna("tF2", 260, 840, 600, d1="DOWN", p1="DOWN")
    + """
<div class="mid" id="fT" style="top:1200px;" data-in="c04:2.0">身體更流線，<i>阻力比較小</i></div>""",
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
    "end": tuna("tE", 60, 420, 960, d1="DOWN", p1="DOWN")
    + """
<div class="big" id="eT" style="top:1000px;" data-in="c07:1.6">找找背上<i>那條溝</i></div>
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
    # 第一背鰭：溝亮起來 → 鰭往後放倒
    'tl.fromTo("#tD", {x:60, autoAlpha:0}, {x:0, autoAlpha:1, duration:0.6, ease:"power2.out"}, {c02});',
    'tl.to("#tD .grooveGlow", {opacity:0.9, duration:0.4, yoyo:true, repeat:3}, {c02}+0.8);',
    'tl.to("#tagG", {opacity:1, duration:0.4}, {c02}+0.8);',
    morph("#tD", "d1", "DOWN", "{c02}+2.2"),
    # 胸鰭：凹槽出現 → 鰭貼平
    'tl.to("#tP .dent", {opacity:0.85, duration:0.5}, {c03}+1.0);',
    'tl.to("#tagDent", {opacity:1, duration:0.4}, {c03}+1.0);',
    morph("#tP", "p1", "DOWN", "{c03}+2.0"),
    # 水流
    'tl.fromTo("#flA .fl, #flB .fl", {strokeDashoffset:0}, {strokeDashoffset:-660, duration:4.6, ease:"none"}, {c04});',
    'tl.fromTo("#tF1, #flA", {autoAlpha:0}, {autoAlpha:1, duration:0.4}, {c04});',
    'tl.fromTo("#tF2, #flB", {autoAlpha:0}, {autoAlpha:1, duration:0.4}, {c04}+1.0);',
    # 實拍巡游：小圖示
    'tl.fromTo("#tR", {autoAlpha:0, x:-40}, {autoAlpha:1, x:0, duration:0.5}, {c05}+1.4);',
    # 轉彎：身體偏轉、鰭立起來
    'tl.fromTo("#tT", {autoAlpha:0}, {autoAlpha:1, duration:0.3}, {c06});',
    'tl.to("#tT", {rotation:-10, transformOrigin:"50% 50%", duration:0.8, ease:"power2.inOut"}, {c06}+0.4);',
    morph("#tT", "d1", "UP", "{c06}+0.5", 0.6),
    morph("#tT", "p1", "UP", "{c06}+0.5", 0.6),
    # 結尾：溝亮
    'tl.fromTo("#tE", {autoAlpha:0, scale:0.92}, {autoAlpha:1, scale:1, duration:0.6}, {c07});',
    'tl.to("#tE .grooveGlow", {opacity:0.9, duration:0.5, yoyo:true, repeat:3}, {c07}+1.0);',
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
