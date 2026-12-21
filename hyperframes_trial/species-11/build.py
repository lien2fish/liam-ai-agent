"""海鮮冷知識：花枝骨是浮力艙。依旁白長度排時間軸，產生 index.html。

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
#qc .q2 { font-size:80px; font-weight:900; white-space:nowrap; } #qc .q2 i { font-style:normal; color:var(--gold); }
#qc .q3 { font-size:60px; margin-top:16px; white-space:nowrap; color:var(--dim); }

/* 浮力艙 */
#lp { left:130px; top:190px; } #lp img { width:820px; height:615px; }
#tk { left:180px; top:980px; }

/* 斷層掃描 */
#cp { left:130px; top:190px; } #cp img { width:820px; height:615px; }
#pc { left:80px; top:930px; width:920px; padding:40px; text-align:center; }
#pc .p1 { font-size:46px; color:var(--dim); } #pc .p2 { font-size:96px; font-weight:900; white-space:nowrap; margin-top:10px; }
#pc .p2 i { font-style:normal; color:var(--gold); }

/* 抽水 */
#pm { left:80px; top:230px; width:920px; height:1120px; }
#pm svg { position:absolute; left:60px; top:90px; width:800px; height:640px; }
#pm .pt { position:absolute; left:0; right:0; top:30px; text-align:center; font-size:40px; color:var(--dim); }
.pl { position:absolute; top:790px; width:400px; text-align:center; font-size:56px; font-weight:900; white-space:nowrap; }
#pl1 { left:30px; color:var(--teal); } #pl2 { right:30px; color:var(--gold); }
.pl small { display:block; font-size:36px; color:var(--dim); font-weight:600; margin-top:10px; }
#pm .glab { top:auto; bottom:24px; }

/* 日夜 */
#bp { left:130px; top:190px; } #bp img { width:820px; height:615px; }
.dn { position:absolute; left:80px; width:920px; padding:28px 40px; font-size:56px; font-weight:900; white-space:nowrap; }
#d1 { top:930px; } #d2 { top:1090px; } #d1 i { font-style:normal; color:var(--gold); } #d2 i { font-style:normal; color:var(--teal); }

/* 水壓 */
#dp { left:80px; top:230px; width:920px; height:1120px; }
#dp svg { position:absolute; left:40px; top:40px; width:840px; height:900px; }
#dp .seal { left:0; right:0; margin:auto; width:max-content; top:960px; font-size:64px; }
.cmp { position:absolute; top:960px; width:420px; text-align:center; font-size:44px; font-weight:900; white-space:nowrap; }
#cm1 { left:20px; color:var(--teal); } #cm2 { right:20px; color:var(--gold); }
.cmp small { display:block; font-size:32px; color:var(--dim); font-weight:600; margin-top:8px; }

/* 結尾 */
#ep { left:130px; top:190px; } #ep img { width:820px; height:615px; }
.chip2 { position:absolute; left:140px; width:800px; background:var(--card); border:2px solid var(--line); border-radius:16px;
  font-size:58px; font-weight:900; padding:20px 30px; text-align:center; box-shadow:var(--shadow); white-space:nowrap; }
#e1 { top:900px; } #e2 { top:1040px; } #e3 { top:1180px; }
#e1 i { font-style:normal; color:var(--gold); } #e2 i { font-style:normal; color:var(--teal); } #e3 i { font-style:normal; color:var(--seal); }
.vph { width:820px; height:615px; background:#000; }
.vclip { position:absolute; left:134px; top:194px; width:820px; height:615px; object-fit:cover; border-radius:20px 20px 0 0; }
.vnote { position:absolute; inset:auto; right:146px; top:214px; background:rgba(4,14,24,.75); color:var(--ink); font-size:24px; padding:4px 14px; border-radius:6px; }
#src { left:30px; right:30px; top:1700px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }
"""


def credit(key):
    c = CREDITS[key]
    return f'Photo: {c["artist"]} / {c["license"]}'


def polar(pid, key, note="", at="{first}:0"):
    if key in VIDEOS.values():  # 實拍影片另外疊在框上（見 main），框裡先放黑底佔位
        return (
            f'<div class="polar pop" id="{pid}" data-in="{at}"><div class="vph"></div>'
            f'<div class="pc">Video: {CREDITS[key]["artist"]} / {CREDITS[key]["license"]}</div></div>'
        )
    note = f'<div class="note">{note}</div>' if note else ""
    return (
        f'<div class="polar pop" id="{pid}" data-in="{at}"><img src="assets/{key}.jpg" alt="" />'
        f'{note}<div class="pc">{credit(key)}</div></div>'
    )


# 場景 → 實拍影片（assets/<key>.mp4）與畫面上的標註
VIDEOS = {"tank": "vfloat", "day": "vsand", "end": "vswim"}
VNOTES = {"tank": "烏賊・實拍", "day": "歐洲烏賊停在沙地・水族館實拍", "end": "大烏賊 Sepia apama・實拍"}


def chambers(x, y, w, h, n, wall, pillars, cls):
    """一疊隔間：n 層，每層有水（.w，從底部往上長）與柱子。"""
    ch = h / n
    out = [f'<g class="{cls}">']
    for i in range(n):
        cy = y + i * ch
        out.append(f'<rect x="{x}" y="{cy:.1f}" width="{w}" height="{ch:.1f}" fill="rgba(200,225,240,.10)" />')
        out.append(
            f'<rect class="w" x="{x}" y="{cy + ch * 0.7:.1f}" width="{w}" height="{ch * 0.3:.1f}" fill="#3d8bff" opacity=".75" '
            f'data-y0="{cy:.1f}" data-h="{ch:.1f}" />'
        )
        for j in range(1, pillars + 1):
            px = x + j * w / (pillars + 1)
            out.append(f'<line x1="{px:.1f}" y1="{cy:.1f}" x2="{px:.1f}" y2="{cy + ch:.1f}" stroke="#e9e2d2" stroke-width="5" />')
        out.append(f'<rect x="{x}" y="{cy:.1f}" width="{w}" height="{wall}" fill="#f1eadb" />')
    out.append(f'<rect x="{x}" y="{y + h - wall:.1f}" width="{w}" height="{wall}" fill="#f1eadb" />')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#f1eadb" stroke-width="6" rx="8" />')
    out.append("</g>")
    return "".join(out)


# 抽水示意：左邊氣多（輕、往上），右邊水多（重、往下）
PUMP_SVG = f"""
<svg viewBox="0 0 800 640">
 {chambers(60, 140, 280, 380, 5, 8, 3, "ta")}
 {chambers(460, 140, 280, 380, 5, 8, 3, "tb")}
 <g class="ar-up" fill="#7abee2" opacity="0"><path d="M200,20 L250,100 L215,100 L215,125 L185,125 L185,100 L150,100 Z" /></g>
 <g class="ar-dn" fill="#d6a85c" opacity="0"><rect x="585" y="15" width="30" height="35" /><path d="M550,50 L650,50 L600,125 Z" /></g>
 <text x="200" y="625" fill="#eef4f9" font-size="30" text-anchor="middle">氣體</text>
 <text x="600" y="625" fill="#eef4f9" font-size="30" text-anchor="middle">水</text>
</svg>"""

# 水壓：上淺下深，右邊是淺海種與深海種的隔間比較
DEPTH_SVG = f"""
<svg viewBox="0 0 840 900">
 <defs><linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f5f86" /><stop offset="1" stop-color="#03101c" /></linearGradient></defs>
 <g class="dsea"><rect x="0" y="0" width="840" height="900" rx="18" fill="url(#sea)" />
  <g fill="none" stroke="#7abee2" stroke-width="6" stroke-linecap="round" opacity=".7" class="press">
   <path d="M330,560 L380,600" /><path d="M510,560 L460,600" /><path d="M330,780 L380,740" /><path d="M510,780 L460,740" />
   <path d="M290,670 L355,670" /><path d="M550,670 L485,670" />
  </g>
  <g class="dbone">{chambers(370, 600, 100, 140, 4, 6, 2, "db")}</g>
  <g class="crack" stroke="#ef6a3e" stroke-width="8" fill="none" stroke-linecap="round" opacity="0">
   <path d="M380,610 L410,650 L395,690 L430,735" /><path d="M465,615 L440,660 L455,700" />
  </g>
 </g>
 <g class="cmpg" opacity="0">
  <rect x="0" y="0" width="840" height="900" rx="18" fill="#0b1c2b" />
  {chambers(60, 200, 320, 560, 5, 6, 2, "sh")}
  {chambers(460, 200, 320, 560, 5, 18, 6, "dpb")}
 </g>
</svg>"""

BODY = {
    "ask": polar("ap", "bone", "花枝骨（同屬的歐洲烏賊）")
    + """
<div class="card pop" id="qc" data-in="c01:2.2"><div class="q2">這塊<i>白色硬骨</i></div><div class="q3">是做什麼用的？</div></div>""",
    "tank": polar("lp", "vfloat")
    + """
<div class="seal stamp" id="tk" data-in="c02:1.0">浮力艙</div>""",
    "ct": polar("cp", "ct", "花枝骨的顯微斷層掃描")
    + """
<div class="card pop" id="pc" data-in="c03:0.4"><div class="p1">一層一層的小隔間</div><div class="p2 pop" data-in="c03:2.0"><i>九成以上</i>是空的</div></div>""",
    "pump": """
<div class="card pop" id="pm" data-in="c04:0">
 <div class="pt">把水抽進、抽出小隔間</div>"""
    + PUMP_SVG
    + """
 <div class="pl pop" id="pl1" data-in="c05:0.2">氣多 → 變輕<small>往上浮</small></div>
 <div class="pl pop" id="pl2" data-in="c05:1.8">水多 → 變重<small>往下沉</small></div>
 <div class="glab">示意圖</div>
</div>""",
    "day": polar("bp", "vsand")
    + """
<div class="card dn pop" id="d1" data-in="c06:0.3">白天：多半待在<i>海底沙地</i></div>
<div class="card dn pop" id="d2" data-in="c06:2.8">晚上：<i>游上來</i>找東西吃</div>""",
    "depth": """
<div class="card pop" id="dp" data-in="c07:0">"""
    + DEPTH_SVG
    + """
 <div class="seal stamp" id="dps" data-in="c07:2.6">太深會壓壞</div>
 <div class="cmp pop" id="cm1" data-in="c08:0.6">住淺海<small>隔板薄・柱子疏</small></div>
 <div class="cmp pop" id="cm2" data-in="c08:1.6">住深海<small>隔板厚・柱子密</small></div>
 <div class="glab">示意圖</div>
</div>""",
    "end": polar("ep", "vswim")
    + """
<div class="chip2 pop" id="e1" data-in="c09:1.6">花枝骨 ＝ <i>浮力艙</i></div>
<div class="chip2 pop" id="e2" data-in="c09:2.6">抽水<i>調輕重</i></div>
<div class="chip2 pop" id="e3" data-in="c09:3.6">潛太深<i>會壓壞</i></div>
<div class="abs" id="src">資料：Denton &amp; Gilpin-Brown 1961・Sherrard 2000 Biol Bull・Yang et al. 2020 PNAS・Otjacques et al. 2020・Scatà et al. 2017｜隔間、水位與水壓為示意圖<br>照片與影片：Wikimedia Commons，非實際販售商品</div>""",
}

SCENES = [
    ("ask", ["c01"]),
    ("tank", ["c02"]),
    ("ct", ["c03"]),
    ("pump", ["c04", "c05"]),
    ("day", ["c06"]),
    ("depth", ["c07", "c08"]),
    ("end", ["c09"]),
]

CUSTOM = [
    'const W = (f, o) => Object.assign({attr:{y:(i,e)=>+e.dataset.y0 + e.dataset.h*(1-f), height:(i,e)=>e.dataset.h*f}}, o);',
    # c04：兩疊隔間的水一起上上下下
    'tl.to("#pm .w", W(.85, {duration:1.1, repeat:3, yoyo:true, ease:"sine.inOut"}), {c04}+0.6);',
    # c05：左邊水退（氣多）往上，右邊水滿往下
    'tl.to("#pm .ta .w", W(.12, {duration:0.8}), {c05}+0.1);',
    'tl.to("#pm .ar-up", {opacity:1, duration:0.4}, {c05}+0.3);',
    'tl.to("#pm .ta, #pm .ar-up", {y:-40, duration:1.2, ease:"sine.out"}, {c05}+0.5);',
    'tl.to("#pm .tb .w", W(.92, {duration:0.8}), {c05}+1.6);',
    'tl.to("#pm .ar-dn", {opacity:1, duration:0.4}, {c05}+1.8);',
    'tl.to("#pm .tb, #pm .ar-dn", {y:40, duration:1.2, ease:"sine.in"}, {c05}+2.0);',
    # c07：隔間往下沉、水壓箭頭擠過來、裂開
    'tl.set("#dp .dbone", {y:-420}, 0);',
    'tl.set("#dp .press", {y:-420, opacity:0}, 0);',
    'tl.to("#dp .dbone", {y:0, duration:1.8, ease:"power1.in"}, {c07}+0.3);',
    'tl.to("#dp .press", {y:0, opacity:.8, duration:1.8, ease:"power1.in"}, {c07}+0.3);',
    'tl.to("#dp .crack", {opacity:1, duration:0.2}, {c07}+2.3);',
    # c08：換成淺海種／深海種比較
    'tl.to("#dp .dsea, #dps", {opacity:0, duration:0.3}, {c08}-0.1);',
    'tl.to("#dp .cmpg", {opacity:1, duration:0.4}, {c08}+0.1);',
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
        if sid in VIDEOS:
            html.append(
                f'<video class="clip vclip" id="v-{sid}" src="assets/{VIDEOS[sid]}.mp4" muted data-volume="0" '
                f'data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" data-track-index="{i + 12}"></video>'
                f'<div class="clip vnote" id="vn-{sid}" data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" '
                f'data-track-index="{i + 30}">{VNOTES[sid]}</div>'
            )
            if s0 > 0.2:
                tl.append(f'tl.set("#v-{sid}, #vn-{sid}", {{autoAlpha:0}}, 0);')
                tl.append(f'tl.fromTo("#v-{sid}, #vn-{sid}", {{autoAlpha:0, y:30}}, {{autoAlpha:1, y:0, duration:0.5, ease:"power2.out"}}, {s0:.2f});')
            if i < len(SCENES) - 1:
                tl.append(f'tl.to("#v-{sid}, #vn-{sid}", {{opacity:0, duration:0.25, ease:"power1.in"}}, {s1 - 0.25:.2f});')
                tl.append(f'tl.set("#v-{sid}, #vn-{sid}", {{opacity:0}}, {s1:.2f});')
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
<title>花枝骨是浮力艙</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species11" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species11"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
