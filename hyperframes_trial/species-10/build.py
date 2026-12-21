"""海鮮冷知識：章魚有三顆心、藍色的血，還很會動腦。依旁白長度排時間軸，產生 index.html。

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
:root {
  --bg-top:#091a29; --bg-bottom:#040e18; --card:rgba(16,40,60,.82); --ink:#eef4f9; --dim:#8098ac; --line:#2f5c78;
  --gold:#d6a85c; --seal:#e0644a; --teal:#7abee2; --red:#ef6a3e;
  --shadow:0 18px 40px rgba(0,0,0,.45);
}
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:var(--bg-bottom); }
body { font-family:"PingFang TC",sans-serif; font-weight:600; color:var(--ink); -webkit-font-smoothing:antialiased; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; }
.clip { position:absolute; inset:0; }
#bg { background:linear-gradient(180deg, var(--bg-top) 0%, var(--bg-bottom) 100%); }
#bg .glow { position:absolute; left:0; right:0; top:0; height:1100px;
  background:radial-gradient(60% 55% at 50% 30%, rgba(122,190,226,.13), rgba(122,190,226,0) 70%); }
#bg .vignette { position:absolute; inset:0; background:radial-gradient(75% 60% at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55) 100%); }
.abs { position:absolute; }
.card { position:absolute; background:var(--card); border:2px solid var(--line); border-radius:22px; box-shadow:var(--shadow); }
.kraft { position:absolute; left:80px; top:200px; background:rgba(214,168,92,.12); color:var(--gold); border:2px solid var(--gold);
  font-size:40px; padding:12px 30px; border-radius:10px; white-space:nowrap; letter-spacing:.06em; z-index:3; }
.seal { position:absolute; color:var(--seal); border:8px solid var(--seal); border-radius:16px; padding:4px 24px;
  font-size:84px; font-weight:900; letter-spacing:.12em; outline:3px solid var(--seal); outline-offset:7px; white-space:nowrap;
  background:rgba(4,14,24,.75); z-index:4; }
.polar { position:absolute; background:#0a1018; padding:0 0 46px; border:4px solid rgba(122,190,226,.85); border-radius:24px; overflow:hidden;
  box-shadow:0 0 32px rgba(122,190,226,.35), var(--shadow); }
.polar img { display:block; object-fit:cover; }
.polar .pc { position:absolute; left:0; right:0; bottom:10px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; white-space:nowrap; overflow:hidden; }
.polar .note { position:absolute; right:20px; top:20px; background:rgba(4,14,24,.75); color:var(--ink); font-size:24px; padding:4px 14px; border-radius:6px; }
.chip { position:absolute; left:90px; width:900px; background:var(--card); border:2px solid var(--line); border-radius:16px;
  font-size:50px; padding:22px 30px 22px 100px; box-shadow:var(--shadow); white-space:nowrap; }
.chip .ck { position:absolute; left:28px; top:24px; width:52px; height:52px; border-radius:50%; background:var(--teal);
  color:var(--bg-bottom); font-size:34px; display:flex; align-items:center; justify-content:center; }
.chip.no .ck { background:#4d6475; color:var(--ink); } .chip.no s { color:var(--dim); }
#head { position:absolute; left:0; right:0; top:100px; text-align:center; font-size:46px; color:var(--gold); letter-spacing:.06em; }
#foot { position:absolute; left:0; right:0; top:1830px; text-align:center; font-size:40px; color:var(--dim); letter-spacing:.14em; }
.sub { position:absolute; left:50px; right:50px; top:1440px; bottom:auto; display:flex; justify-content:center; align-items:flex-start; }
.sub span { background:rgba(4,14,24,.82); border:1px solid var(--line); border-radius:12px; padding:16px 28px; font-size:46px; line-height:1.4;
  text-align:center; color:var(--ink); }

/* 開場 */
#ap { left:130px; top:190px; } #ap img { width:820px; height:615px; }
#qc { left:80px; top:960px; width:920px; padding:46px 40px; text-align:center; }
#qc .q2 { font-size:88px; font-weight:900; white-space:nowrap; } #qc .q2 i { font-style:normal; color:var(--seal); }
#qc .q3 { font-size:88px; font-weight:900; white-space:nowrap; margin-top:10px; } #qc .q3 i { font-style:normal; color:#5aa8ff; }

/* 三顆心 */
#hc { left:80px; top:220px; width:920px; height:1140px; }
#hc svg { position:absolute; left:40px; top:60px; width:840px; height:1000px; }
.hl { position:absolute; font-size:40px; font-weight:900; background:rgba(4,14,24,.85); padding:6px 18px; border-radius:10px; white-space:nowrap; }
#hl1 { left:40px; top:690px; color:#ff8a8a; } #hl2 { right:40px; top:690px; color:#ff8a8a; }
#hl3 { left:0; right:0; margin:auto; width:280px; text-align:center; top:880px; color:var(--gold); }
.glab { position:absolute; right:30px; top:20px; font-size:30px; color:var(--dim); }

/* 藍色的血 */
#bl { left:80px; top:260px; width:920px; height:1060px; text-align:center; }
.vial { position:absolute; top:120px; width:300px; }
.vial .tube { width:150px; height:420px; margin:0 auto; border:6px solid #cfe3f2; border-top:none; border-radius:0 0 75px 75px; position:relative; overflow:hidden; }
.vial .liq { position:absolute; left:0; right:0; bottom:0; height:78%; }
.vial .vt { font-size:48px; font-weight:900; margin-top:24px; } .vial .vs { font-size:36px; color:var(--dim); margin-top:10px; }
#v1 { left:90px; } #v1 .liq { background:linear-gradient(180deg,#b3202a,#7a1018); }
#v2 { right:90px; } #v2 .liq { background:linear-gradient(180deg,#3d8bff,#1d4fb8); }
#cu { position:absolute; left:0; right:0; top:800px; font-size:56px; font-weight:900; white-space:nowrap; }
#cu i { font-style:normal; color:#d98b4a; } #cu b { color:#5aa8ff; }
#cun { position:absolute; left:0; right:0; top:900px; font-size:38px; color:var(--dim); }

/* 神經細胞 */
#nb { left:80px; top:240px; width:920px; height:1100px; text-align:center; }
#nb .k1 { position:absolute; left:0; right:0; top:60px; font-size:44px; color:var(--dim); }
#nb .k2 { position:absolute; left:0; right:0; top:130px; font-size:150px; font-weight:900; color:var(--gold); white-space:nowrap; }
#nb .k2 small { font-size:60px; color:var(--ink); }
#nb .k3 { position:absolute; left:0; right:0; top:330px; font-size:50px; white-space:nowrap; }
#nb svg { position:absolute; left:110px; top:430px; width:700px; height:560px; }
#nb .k4 { position:absolute; left:0; right:0; top:990px; font-size:52px; font-weight:900; white-space:nowrap; }
#nb .k4 i { font-style:normal; color:var(--teal); }

/* 玻璃罐 */
#jr { left:80px; top:240px; width:920px; height:1100px; text-align:center; }
#jr svg { position:absolute; left:160px; top:120px; width:600px; height:760px; }
#jr .jt { position:absolute; left:0; right:0; top:40px; font-size:44px; color:var(--dim); }
#jr .jb { position:absolute; left:0; right:0; top:930px; font-size:58px; font-weight:900; white-space:nowrap; }
#jr .jb i { font-style:normal; color:var(--gold); }

/* 椰子殼 */
#sp { left:130px; top:190px; } #sp img { width:820px; height:615px; }
#cc { left:80px; top:930px; width:920px; padding:40px 40px; text-align:center; }
#cc .c1 { font-size:58px; font-weight:900; white-space:nowrap; } #cc .c1 i { font-style:normal; color:var(--gold); }
#cc .c2 { font-size:36px; color:var(--dim); margin-top:18px; }

/* 結尾 */
#ep { left:130px; top:190px; } #ep img { width:820px; height:615px; }
.chip2 { position:absolute; left:140px; width:800px; background:var(--card); border:2px solid var(--line); border-radius:16px;
  font-size:58px; font-weight:900; padding:20px 30px; text-align:center; box-shadow:var(--shadow); white-space:nowrap; }
#e1 { top:900px; } #e2 { top:1040px; } #e3 { top:1180px; }
#e1 i { font-style:normal; color:var(--seal); } #e2 i { font-style:normal; color:#5aa8ff; } #e3 i { font-style:normal; color:var(--gold); }
#src { left:30px; right:30px; top:1700px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }
"""


def credit(key):
    c = CREDITS[key]
    return f'Photo: {c["artist"]} / {c["license"]}'


def polar(pid, key, note="", at="{first}:0"):
    note = f'<div class="note">{note}</div>' if note else ""
    return (
        f'<div class="polar pop" id="{pid}" data-in="{at}"><img src="assets/{key}.jpg" alt="" />'
        f'{note}<div class="pc">{credit(key)}</div></div>'
    )


HEART = "M0,-14 C-10,-30 -38,-24 -38,-2 C-38,18 -14,32 0,46 C14,32 38,18 38,-2 C38,-24 10,-30 0,-14 Z"

# 章魚外套膜剖面示意：中間主心臟，兩邊各一片鰓、鰓旁一顆小心臟
HEARTS_SVG = f"""
<svg viewBox="0 0 840 1000">
 <ellipse cx="420" cy="420" rx="330" ry="400" fill="rgba(214,150,120,.16)" stroke="#c9967a" stroke-width="5" />
 <g fill="#7f6a8f" opacity=".85">
  <path d="M150,330 C110,420 120,560 170,640 C200,560 205,420 190,330 Z" />
  <path d="M690,330 C730,420 720,560 670,640 C640,560 635,420 650,330 Z" />
 </g>
 <text x="170" y="300" fill="#cbb7d9" font-size="34" text-anchor="middle">鰓</text>
 <text x="670" y="300" fill="#cbb7d9" font-size="34" text-anchor="middle">鰓</text>
 <g class="flow-g" stroke="#5aa8ff" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="18 22" opacity="0">
  <path d="M250,560 C230,500 210,440 190,400" /><path d="M590,560 C610,500 630,440 650,400" />
 </g>
 <g class="flow-b" stroke="#5aa8ff" stroke-width="12" fill="none" stroke-linecap="round" stroke-dasharray="20 22" opacity="0">
  <path d="M420,700 L420,930" /><path d="M420,700 C330,780 260,850 200,930" /><path d="M420,700 C510,780 580,850 640,930" />
  <path d="M420,640 L420,120" />
 </g>
 <g class="h-br" fill="#ff6b6b">
  <path transform="translate(255,600) scale(1.05)" d="{HEART}" />
  <path transform="translate(585,600) scale(1.05)" d="{HEART}" />
 </g>
 <g class="h-main" fill="#e2414f"><path transform="translate(420,640) scale(1.9)" d="{HEART}" /></g>
</svg>"""

NEURO_SVG = """
<svg viewBox="0 0 700 560">
 <ellipse cx="350" cy="150" rx="150" ry="130" fill="#6d5a50" />
 <circle class="brain" cx="350" cy="180" r="46" fill="#d6a85c" opacity=".9" />
 <g class="arms" stroke="#7abee2" stroke-width="30" stroke-linecap="round" fill="none" opacity=".35">
  <path d="M260,250 C180,330 90,360 30,470" /><path d="M285,265 C240,370 190,440 150,540" />
  <path d="M320,275 C305,380 290,460 280,550" /><path d="M345,280 C345,390 345,470 345,555" />
  <path d="M370,278 C390,380 405,460 420,550" /><path d="M400,270 C450,370 500,440 545,540" />
  <path d="M430,255 C510,330 600,360 665,470" /><path d="M250,230 C170,270 90,270 20,330" />
 </g>
</svg>"""

JAR_SVG = """
<svg viewBox="0 0 600 760">
 <rect x="110" y="190" width="380" height="520" rx="60" fill="rgba(170,215,240,.12)" stroke="#cfe3f2" stroke-width="8" />
 <rect x="170" y="140" width="260" height="70" rx="14" fill="none" stroke="#cfe3f2" stroke-width="8" />
 <g class="plug"><rect x="185" y="70" width="230" height="110" rx="20" fill="#b07a4c" /></g>
 <g transform="translate(300,560)">
  <ellipse cx="0" cy="0" rx="110" ry="70" fill="#e0644a" />
  <circle cx="-38" cy="-70" r="12" fill="#1d1d1d" /><circle cx="38" cy="-70" r="12" fill="#1d1d1d" />
  <path d="M-110,-10 C-170,-60 -190,-110 -150,-140" stroke="#e0644a" stroke-width="22" fill="none" stroke-linecap="round" />
  <path d="M110,-10 C170,-60 190,-110 150,-140" stroke="#e0644a" stroke-width="22" fill="none" stroke-linecap="round" />
 </g>
 <g class="tent" stroke="#c9967a" stroke-width="28" fill="none" stroke-linecap="round" opacity="0">
  <path d="M300,-40 C300,60 300,200 300,420" /><path d="M250,-40 C230,80 220,250 240,420" />
 </g>
</svg>"""

BODY = {
    "ask": polar("ap", "common", "真蛸（常見的章魚）")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q2"><i>3</i> 顆心臟</div><div class="q3 pop" data-in="c01:1.6">血是<i>藍色</i>的</div></div>""",
    "hearts": """
<div class="card pop" id="hc" data-in="c02:0">"""
    + HEARTS_SVG
    + """
 <div class="hl pop" id="hl1" data-in="c02:1.0">鰓心臟</div><div class="hl pop" id="hl2" data-in="c02:1.0">鰓心臟</div>
 <div class="hl pop" id="hl3" data-in="c03:0.3">主心臟</div>
 <div class="glab">示意圖</div>
</div>""",
    "blood": """
<div class="card pop" id="bl" data-in="c04:0">
 <div class="vial" id="v1"><div class="tube"><div class="liq"></div></div><div class="vt">人</div><div class="vs">血紅素</div></div>
 <div class="vial pop" id="v2" data-in="c04:0.6"><div class="tube"><div class="liq"></div></div><div class="vt">章魚</div><div class="vs">血藍蛋白・含銅</div></div>
 <div id="cu" class="pop" data-in="c04:3.0">帶氧氣的是<i>銅</i> → 血呈<b>藍色</b></div>
 <div id="cun" class="pop" data-in="c04:3.6">示意，非實際血液照片</div>
</div>""",
    "brain": """
<div class="card pop" id="nb" data-in="c05:0">
 <div class="k1">章魚的神經細胞</div>
 <div class="k2 pop" data-in="c05:1.6">約 5 億<small> 個</small></div>
 <div class="k3 pop" data-in="c05:3.4">數量跟<b>狗</b>差不多</div>"""
    + NEURO_SVG
    + """
 <div class="k4 pop" data-in="c06:0.4">約 <i>2/3</i> 在八隻腳上</div>
</div>""",
    "jar": """
<div class="card pop" id="jr" data-in="c07:0">
 <div class="jt">實驗：玻璃罐＋塞子＋螃蟹</div>"""
    + JAR_SVG
    + """
 <div class="jb pop" data-in="c07:2.4">自己<i>拔掉塞子</i>抓螃蟹</div>
</div>""",
    "shell": polar("sp", "shell", "椰子章魚・這張躲在貝殼裡")
    + """
<div class="card pop" id="cc" data-in="c08:0.6"><div class="c1">把<i>半個椰子殼</i>抱著走</div><div class="c2">要躲的時候就鑽進去・研究者稱為工具使用</div></div>""",
    "end": polar("ep", "common")
    + """
<div class="chip2 pop" id="e1" data-in="c09:2.4"><i>三顆</i>心</div>
<div class="chip2 pop" id="e2" data-in="c09:3.4"><i>藍色</i>的血</div>
<div class="chip2 pop" id="e3" data-in="c09:4.3">很會<i>動腦</i></div>
<div class="abs" id="src">資料：Oellermann et al. 2015・Kato et al. 2020・Fiorito et al. 1990・Finn et al. 2009 Current Biology・OIST｜心臟與罐子為示意圖<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}

SCENES = [
    ("ask", ["c01"]),
    ("hearts", ["c02", "c03"]),
    ("blood", ["c04"]),
    ("brain", ["c05", "c06"]),
    ("jar", ["c07"]),
    ("shell", ["c08"]),
    ("end", ["c09"]),
]

CUSTOM = [
    # 鰓心臟跳動＋血流進鰓
    'tl.to("#hc .flow-g", {opacity:1, duration:0.4}, {c02}+1.8);',
    'tl.fromTo("#hc .flow-g path", {strokeDashoffset:0}, {strokeDashoffset:-160, duration:3, ease:"none"}, {c02}+1.8);',
    'tl.fromTo("#hc .h-br path", {scale:1.05}, {scale:1.25, duration:0.3, repeat:9, yoyo:true, ease:"sine.inOut", transformOrigin:"50% 50%"}, {c02}+0.6);',
    # 主心臟跳動＋送到全身
    'tl.fromTo("#hc .h-main path", {scale:1.9}, {scale:2.25, duration:0.32, repeat:7, yoyo:true, ease:"sine.inOut", transformOrigin:"50% 50%"}, {c03}+0.2);',
    'tl.to("#hc .flow-b", {opacity:1, duration:0.4}, {c03}+1.0);',
    'tl.fromTo("#hc .flow-b path", {strokeDashoffset:0}, {strokeDashoffset:-200, duration:2.5, ease:"none"}, {c03}+1.0);',
    # 腳亮起來
    'tl.to("#nb .arms", {opacity:1, duration:0.8}, {c06}+0.4);',
    'tl.to("#nb .brain", {opacity:.35, duration:0.8}, {c06}+0.8);',
    # 罐子：腳伸進去、塞子拔掉
    'tl.to("#jr .tent", {opacity:1, duration:0.5}, {c07}+1.7);',
    'tl.to("#jr .plug", {y:-120, x:150, rotation:35, duration:0.6, ease:"power2.out", transformOrigin:"50% 50%"}, {c07}+1.0);',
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

    html, tl, n = [], [], 0
    for i, (sid, keys) in enumerate(SCENES):
        s0, s1 = scene_t[i], scene_t[i + 1]
        body = BODY[sid].replace("{first}", keys[0])

        def tag(m):
            nonlocal n
            n += 1
            k, off = m.group(2).split(":")
            at = starts[k] + float(off)
            sel = f'[data-anim=\\"{n}\\"]'
            if at < 0.2:  # 開場第一格就要完整可讀，不做淡入
                pass
            elif "stamp" in m.group(1):
                tl.append(
                    f'tl.fromTo("{sel}", {{autoAlpha:0, scale:1.7}}, {{autoAlpha:1, scale:1, duration:0.35, ease:"power3.in"}}, {at:.2f});'
                )
            else:
                tl.append(
                    f'tl.fromTo("{sel}", {{autoAlpha:0, y:30}}, {{autoAlpha:1, y:0, duration:0.5, ease:"power2.out"}}, {at:.2f});'
                )
            return f'{m.group(1)}data-anim="{n}"'

        body = re.sub(r'(<\w+[^>]*?)data-in="([^"]+)"', tag, body)
        html.append(
            f'<section id="sc-{sid}" class="clip" data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" data-track-index="{i + 2}">'
            f'<div class="clip" id="in-{sid}">{body}</div></section>'
        )
        if i < len(SCENES) - 1:
            tl.append(
                f'tl.to("#in-{sid}", {{opacity:0, duration:0.25, ease:"power1.in"}}, {s1 - 0.25:.2f});'
            )
            tl.append(f'tl.set("#in-{sid}", {{opacity:0}}, {s1:.2f});')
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
<title>章魚三顆心藍色血</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species10" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0"><div class="glow"></div><div class="vignette"></div></div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="1"><div id="head">海鮮冷知識</div><div id="foot">連老闆 · 產地到餐桌</div></div>
{nl.join(html)}
{nl.join(subs)}
{nl.join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{nl.join(tl)}
window.__timelines["species10"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
