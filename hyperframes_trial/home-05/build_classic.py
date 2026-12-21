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
#qc { left:80px; top:960px; width:920px; padding:42px 40px; text-align:center; }
#qc .q2 { font-size:64px; font-weight:900; white-space:nowrap; }
#qc .q3 { font-size:76px; margin-top:16px; white-space:nowrap; font-weight:900; } #qc .q3 i { font-style:normal; color:var(--gold); }

/* 不是過敏 */
#nx { left:140px; top:470px; width:800px; padding:44px; text-align:center; font-size:84px; font-weight:900; color:var(--dim); }
#nx .strike { position:absolute; left:60px; right:60px; top:50%; height:12px; margin-top:-6px; background:var(--red); border-radius:6px; transform-origin:left center; }
#tx { left:0; right:0; margin:auto; width:max-content; top:860px; font-size:96px; }

/* 轉換 */
#cv { left:80px; top:230px; width:920px; height:1120px; }
#cv svg { position:absolute; left:40px; top:120px; width:840px; height:700px; }
#cv .pt { position:absolute; left:0; right:0; top:40px; text-align:center; font-size:44px; color:var(--ink); }
#cv .cvl { position:absolute; left:0; right:0; top:880px; text-align:center; font-size:58px; font-weight:900; white-space:nowrap; }
#cv .cvl i { font-style:normal; color:var(--red); }
#cv .glab { top:auto; bottom:24px; }

/* 看不出來 */
#hp { left:130px; top:190px; }
#h1 { left:80px; top:900px; width:920px; padding:30px 40px; text-align:center; }
#h1 .a { font-size:72px; font-weight:900; white-space:nowrap; } #h1 .a i { font-style:normal; color:var(--gold); }
#h1 .b { font-size:44px; color:var(--dim); margin-top:8px; white-space:nowrap; }
#h2 { top:1110px; } #h3 { top:1240px; }

/* 症狀 */
#tm { left:80px; top:220px; width:920px; padding:30px 40px; text-align:center; font-size:46px; color:var(--dim); }
#tm b { display:block; font-size:80px; color:var(--gold); font-weight:900; margin-top:6px; }
.sy { position:absolute; left:140px; width:800px; text-align:center; font-size:62px; font-weight:900; padding:22px 30px; white-space:nowrap; }
#y1 { top:500px; } #y2 { top:640px; } #y3 { top:780px; }
#ys { left:0; right:0; margin:auto; width:max-content; top:960px; font-size:64px; }
#yw { left:90px; width:900px; top:1180px; padding:26px 30px; text-align:center; font-size:56px; font-weight:900; color:#fff;
  background:rgba(150,40,20,.88); border-color:var(--red); white-space:nowrap; }

/* 低溫 */
#cp { left:130px; top:190px; }
#k0 { left:80px; top:880px; width:920px; padding:18px 40px; text-align:center; font-size:64px; font-weight:900; white-space:nowrap; }
#k0 i { font-style:normal; color:var(--teal); }
.chip.sm { font-size:46px; padding:16px 30px 16px 100px; } .chip.sm .ck { top:16px; }
#k1 { top:1010px; } #k2 { top:1115px; } #k3 { top:1220px; }

/* 結尾 */
#ep { left:130px; top:190px; } #ep img { width:820px; height:615px; }
.chip2 { position:absolute; left:140px; width:800px; background:var(--card); border:2px solid var(--line); border-radius:16px;
  font-size:58px; font-weight:900; padding:20px 30px; text-align:center; box-shadow:var(--shadow); white-space:nowrap; }
#e1 { top:900px; } #e2 { top:1040px; } #e3 { top:1180px; }
#e1 i { font-style:normal; color:var(--red); } #e2 i { font-style:normal; color:var(--gold); } #e3 i { font-style:normal; color:var(--teal); }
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
VIDEOS = {"hide": "vbox", "cold": "vice"}
VNOTES = {"hide": "日本佐世保魚市・實拍（放慢）", "cold": "漁市碎冰機・實拍"}

DOTS = [(300, 150), (372, 150), (444, 150), (516, 150), (588, 150), (660, 150), (732, 150), (300, 230), (372, 230), (444, 230), (516, 230), (588, 230), (660, 230), (732, 230), (300, 310), (372, 310), (444, 310), (516, 310), (588, 310), (660, 310), (732, 310), (300, 390), (372, 390), (444, 390), (516, 390), (588, 390), (660, 390), (732, 390), (300, 470), (372, 470), (444, 470), (516, 470), (588, 470), (660, 470), (732, 470)]
CONV_SVG = (
    '<svg viewBox="0 0 840 700">'
    '<rect x="85" y="60" width="30" height="430" rx="15" fill="rgba(255,255,255,.08)" stroke="#eef4f9" stroke-width="4" />'
    '<circle cx="100" cy="525" r="42" fill="#ef6a3e" />'
    '<rect class="hg" x="92" y="400" width="16" height="110" fill="#ef6a3e" />'
    '<text x="100" y="620" fill="#eef4f9" font-size="34" text-anchor="middle">溫度</text>'
    '<rect x="230" y="80" width="580" height="460" rx="40" fill="#8a4a44" stroke="#d99a8c" stroke-width="4" />'
    + "".join(f'<circle class="g" cx="{x}" cy="{y}" r="17" fill="#6cc47a" />' for x, y in DOTS)
    + "".join(f'<circle class="r" cx="{x}" cy="{y}" r="17" fill="#ff4a3a" opacity="0" />' for x, y in DOTS)
    + "".join(
        f'<ellipse class="b" cx="{x}" cy="{y}" rx="16" ry="9" fill="#c6a6ff" stroke="#fff" stroke-width="2" opacity="0" />'
        for x, y in [(336, 190), (552, 270), (444, 350), (660, 190), (372, 430), (624, 430)]
    )
    + '<circle cx="300" cy="640" r="17" fill="#6cc47a" /><text x="330" y="652" fill="#eef4f9" font-size="34">組胺酸</text>'
    '<circle cx="500" cy="640" r="17" fill="#ff4a3a" /><text x="530" y="652" fill="#eef4f9" font-size="34">組織胺</text>'
    '<ellipse cx="700" cy="640" rx="16" ry="9" fill="#c6a6ff" /><text x="726" y="652" fill="#eef4f9" font-size="34">細菌</text>'
    "</svg>"
)

BODY = {
    "ask": polar("ap", "mack", "鯖魚")
    + """
<div class="card pop" id="qc" data-in="c01:0.4"><div class="q2">臉紅・皮膚癢・起疹子</div><div class="q3 pop" data-in="c01:2.6">對魚<i>過敏</i>？</div></div>""",
    "tox": """
<div class="card pop" id="nx" data-in="c02:0">對魚過敏？<div class="strike"></div></div>
<div class="seal stamp" id="tx" data-in="c02:1.6">組織胺中毒</div>""",
    "conv": """
<div class="card pop" id="cv" data-in="c03:0">
 <div class="pt">鯖魚的肉裡，本來就有很多組胺酸</div>"""
    + CONV_SVG
    + """
 <div class="cvl pop" data-in="c04:1.4">常溫放太久 → <i>組織胺</i>變多</div>
 <div class="glab">示意圖</div>
</div>""",
    "hide": polar("hp", "vbox")
    + """
<div class="card pop" id="h1" data-in="c05:0.4"><div class="a"><i>無色・無味</i></div><div class="b">看起來、聞起來都可能很正常</div></div>
<div class="chip no pop" id="h2" data-in="c06:1.2"><span class="ck">✕</span>煮熟了 —— 去不掉</div>
<div class="chip no pop" id="h3" data-in="c06:2.0"><span class="ck">✕</span>冷凍了 —— 也去不掉</div>""",
    "sym": """
<div class="card pop" id="tm" data-in="c07:0">吃下去<b>幾分鐘～幾小時</b></div>
<div class="card sy pop" id="y1" data-in="c07:2.0">臉紅・皮膚癢</div>
<div class="card sy pop" id="y2" data-in="c07:3.0">起蕁麻疹</div>
<div class="card sy pop" id="y3" data-in="c07:4.2">想吐・拉肚子</div>
<div class="seal stamp" id="ys" data-in="c08:0.4">跟過敏體質無關</div>
<div class="card pop" id="yw" data-in="c08:2.4">呼吸困難 → 馬上就醫</div>""",
    "cold": polar("cp", "vice")
    + """
<div class="card pop" id="k0" data-in="c09:0.8">關鍵只有一個：<i>低溫</i></div>
<div class="chip sm pop" id="k1" data-in="c09:2.4"><span class="ck">✓</span>買回家 → 盡快煮</div>
<div class="chip sm pop" id="k2" data-in="c09:4.0"><span class="ck">✓</span>來不及 → 冷藏或冷凍</div>
<div class="chip sm pop" id="k3" data-in="c10:0.3"><span class="ck">✓</span>解凍放冷藏室・不反覆退冰</div>""",
    "end": polar("ep", "onice", "鯖魚鋪冰")
    + """
<div class="chip2 pop" id="e1" data-in="c11:1.0">組織胺<i>煮不掉</i></div>
<div class="chip2 pop" id="e2" data-in="c11:1.8">看、聞<i>都分不出</i></div>
<div class="chip2 pop" id="e3" data-in="c11:2.8"><i>一直冰著</i>最重要</div>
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
    'tl.set("#nx .strike", {scaleX:0}, 0);',
    'tl.to("#nx .strike", {scaleX:1, duration:0.4, ease:"power2.out"}, {c02}+0.6);',
    'tl.to("#nx", {opacity:.55, duration:0.3}, {c02}+1.2);',
    # c04：溫度升高、細菌出現、組胺酸一顆顆變成組織胺
    'tl.to("#cv .hg", {attr:{y:110, height:400}, duration:1.4, ease:"power1.inOut"}, {c04}+0.1);',
    'tl.to("#cv .b", {opacity:1, duration:0.3, stagger:0.1}, {c04}+0.8);',
    'tl.to("#cv .r", {opacity:1, duration:0.25, stagger:0.06}, {c04}+1.5);',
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
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0"><div class="glow"></div><div class="vignette"></div></div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="1"><div id="head">海鮮家庭日常知識</div><div id="foot">連老闆 · 產地到餐桌</div></div>
{nl.join(html)}
{nl.join(subs)}
{nl.join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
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
