"""海鮮家庭日常知識：買回家的魚怎麼看新不新鮮：依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。
發音替代：c03「魚鰓」TTS 唸成「餘句」→ 配音用「魚腮」，字幕保留「鰓」。

事實出處（雙來源，其一官方）：
- 魚鰓用 SVG 示意圖：Commons 的兩張魚鰓照片一張暗紅像內臟、一張從內側看偏淡粉，都會跟「鮮紅」字卡對不上（2026-11-18 抽格發現）
- 眼睛清澈有光澤、鰓鮮紅、肉結實壓了會彈回、聞起來清淡不該魚腥／酸／阿摩尼亞味：
  U.S. FDA「Selecting and Serving Fresh and Frozen Seafood Safely」＋衛福部食藥署選購建議（魚眼清澈明亮、鰓鮮紅、魚體僵直不軟爛、無腐臭味）
- 曾冷凍過的魚不一定有這些特徵：FDA（Codex 審查建議放進片中，2026-11-18）
- 買回來盡快冰、不會很快吃就包緊冷凍：FDA＋USDA FSIS（freeze items you won't use quickly sooner rather than later）
⛔ 不寫冷藏天數與溫度（只有 FDA 單一來源）；結尾必須保留「光靠看跟聞不能保證一定安全」。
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
    ("eye", ["c02"]),
    ("gill", ["c03"]),
    ("press", ["c04"]),
    ("frozen", ["c05"]),
    ("smell", ["c06"]),
    ("store", ["c07"]),
    ("end", ["c08", "c09"]),
]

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
#ap { left:150px; top:190px; } #ap img { width:780px; height:585px; }
#qc { left:80px; top:930px; width:920px; height:360px; padding:56px 40px; text-align:center; }
#qc .q1 { font-size:56px; color:var(--dim); } #qc .q2 { font-size:92px; font-weight:900; margin-top:24px; white-space:nowrap; }
#qc .q2 i { font-style:normal; color:var(--gold); }

/* 檢查點卡片 */
.pp { left:150px; top:190px; } .pp img { width:780px; height:585px; }
.ck2 { left:80px; top:930px; width:920px; height:340px; padding:50px 40px; text-align:center; }
.ck2 .n { font-size:56px; color:var(--gold); } .ck2 .big { font-size:96px; font-weight:900; margin-top:24px; white-space:nowrap; }
.ck2 .big i { font-style:normal; color:var(--teal); }


/* 魚鰓示意圖 */
#gd { left:110px; top:190px; width:860px; height:640px; }
#gsvg { position:absolute; left:50px; top:50px; width:760px; height:520px; }
#gd .tag { position:absolute; right:20px; top:20px; background:rgba(4,14,24,.75); color:var(--ink); font-size:24px; padding:4px 14px; border-radius:6px; }

/* 壓一下 */
#pr { left:80px; top:240px; width:920px; height:1080px; }
#pr .n { position:absolute; left:0; right:0; top:60px; text-align:center; font-size:56px; color:var(--gold); }
#flesh { position:absolute; left:160px; top:420px; width:600px; height:220px; border-radius:110px 110px 40px 40px;
  background:linear-gradient(180deg,#f2cdb8 0%,#e3a98c 100%); box-shadow:inset 0 -10px 30px rgba(120,50,30,.35); transform-origin:50% 100%; }
#finger { position:absolute; left:410px; top:170px; width:100px; height:200px; border-radius:50px 50px 40px 40px;
  background:linear-gradient(180deg,#d9b08c,#c4936c); border:3px solid rgba(0,0,0,.15); }
#prt { position:absolute; left:0; right:0; top:760px; text-align:center; font-size:76px; font-weight:900; white-space:nowrap; }
#prt i { font-style:normal; color:var(--teal); }

/* 曾冷凍 */
#fz { left:80px; top:520px; width:920px; padding:70px 40px; text-align:center; border-color:var(--gold); }
#fz .w { font-size:60px; color:var(--gold); } #fz .t { font-size:84px; font-weight:900; margin-top:30px; white-space:nowrap; }

/* 聞一聞 */
#sk { left:80px; top:330px; }
#sok { top:440px; } #sx1 { top:580px; } #sx2 { top:720px; } #sx3 { top:860px; }
.chip.no .ck { background:var(--seal); color:var(--ink); }

/* 保存 */
#st { left:80px; top:360px; width:920px; height:900px; }
.srow { position:absolute; left:40px; width:840px; height:300px; border-radius:18px; background:rgba(122,190,226,.08); padding:44px 36px; text-align:center; }
#s1 { top:90px; } #s2 { top:470px; }
.srow .t { font-size:50px; color:var(--dim); white-space:nowrap; } .srow .r { font-size:82px; font-weight:900; margin-top:30px; white-space:nowrap; }
.srow .r i { font-style:normal; color:var(--teal); }

/* 結尾 */
#ep { left:150px; top:190px; } #ep img { width:780px; height:585px; }
#ew { left:80px; top:900px; width:920px; padding:40px 40px; text-align:center; }
#ew .a { font-size:66px; font-weight:900; white-space:nowrap; } #ew .a i { font-style:normal; color:var(--seal); }
#ew .b { font-size:52px; font-weight:900; margin-top:26px; white-space:nowrap; color:var(--gold); }
#src { left:30px; right:30px; top:1700px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }
"""


def credit(key):
    c = CREDITS[key]
    return f'Photo: {c["artist"]} / {c["license"]}'


def polar(pid, key, note="", anim="pop", at="{first}:0"):
    note = f'<div class="note">{note}</div>' if note else ""
    cls = "polar pop" if anim == "pop" else "polar"
    din = f' data-in="{at}"' if anim == "pop" else ""
    return (
        f'<div class="{cls}" id="{pid}"{din}><img src="assets/{key}.jpg" alt="" />'
        f'{note}<div class="pc">{credit(key)}</div></div>'
    )


GILLS = '<path d="M318,150 C360,205 360,325 318,380" fill="none" stroke="#e8343a" stroke-width="10" stroke-linecap="round"/><path d="M332,156 C374,205 374,325 332,374" fill="none" stroke="#e8343a" stroke-width="10" stroke-linecap="round"/><path d="M346,162 C388,205 388,325 346,368" fill="none" stroke="#e8343a" stroke-width="10" stroke-linecap="round"/><path d="M360,168 C402,205 402,325 360,362" fill="none" stroke="#e8343a" stroke-width="10" stroke-linecap="round"/><path d="M374,174 C416,205 416,325 374,356" fill="none" stroke="#e8343a" stroke-width="10" stroke-linecap="round"/><path d="M388,180 C430,205 430,325 388,350" fill="none" stroke="#e8343a" stroke-width="10" stroke-linecap="round"/>'

BODY = {
    "ask": polar("ap", "plate", "示意照片")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q1">魚買回家</div><div class="q2">還<i>新不新鮮</i>？</div></div>""",
    "eye": polar("pe", "eye", "示意照片").replace('class="polar pop"', 'class="polar pop pp"')
    + """
<div class="card pop ck2" id="ce" data-in="c02:0.9"><div class="n">① 看眼睛</div><div class="big">清澈、<i>亮亮的</i></div></div>""",
    "gill": """
<div class="card pop" id="gd" data-in="c03:0">
 <svg viewBox="0 0 760 520" id="gsvg">
  <path d="M40,260 C120,90 330,60 520,90 L740,110 L740,410 L520,430 C330,460 120,430 40,260 Z" fill="#9fb3c2" stroke="#d8e4ec" stroke-width="5"/>
  <circle cx="190" cy="215" r="34" fill="#f4f7fa"/><circle cx="196" cy="215" r="17" fill="#0b1a26"/>
  <g id="fil">GILLS</g>
  <path id="oper" d="M330,110 C420,180 430,350 330,420 C390,330 390,200 330,110 Z" fill="#b9cbd8" stroke="#eef4f9" stroke-width="5"/>
 </svg>
 <div class="tag">示意圖</div>
</div>
<div class="card pop ck2" id="cg" data-in="c03:0.3"><div class="n">② 翻開魚鰓</div><div class="big">顏色<i style="color:#ef4a3e">鮮紅</i></div></div>""",
    "press": """
<div class="card pop" id="pr" data-in="c04:0">
 <div class="n">③ 用手指壓一下</div>
 <div id="finger"></div>
 <div id="flesh"></div>
 <div id="prt">肉結實、<i>會彈回來</i></div>
</div>""",
    "frozen": """
<div class="card pop" id="fz" data-in="c05:0"><div class="w">⚠ 不過</div><div class="t">曾冷凍過的魚<br>不一定有這些特徵</div></div>""",
    "smell": """
<div class="kraft pop" id="sk" data-in="c06:0">④ 聞一聞</div>
<div class="chip pop" id="sok" data-in="c06:1.2"><div class="ck">✓</div>清清淡淡</div>
<div class="chip no pop" id="sx1" data-in="c06:3.0"><div class="ck">✕</div>很重的魚腥味</div>
<div class="chip no pop" id="sx2" data-in="c06:3.9"><div class="ck">✕</div>酸味</div>
<div class="chip no pop" id="sx3" data-in="c06:4.6"><div class="ck">✕</div>阿摩尼亞味</div>""",
    "store": """
<div class="card pop" id="st" data-in="c07:0">
 <div class="srow" id="s1"><div class="t">買回來</div><div class="r">→ <i>趕快冰</i></div></div>
 <div class="srow pop" id="s2" data-in="c07:2.0"><div class="t">不會很快吃完</div><div class="r">→ <i>包緊冷凍</i></div></div>
</div>""",
    "end": polar("ep", "ice", "示意照片")
    + """
<div class="card pop" id="ew" data-in="c08:0.3"><div class="a">不對勁 → <i>別冒險吃</i></div><div class="b pop" data-in="c09:2.0">光靠看跟聞，不能保證一定安全</div></div>
<div class="abs" id="src">資料：U.S. FDA・衛生福利部食品藥物管理署・USDA FSIS<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}
BODY = {k: v.replace("GILLS", GILLS) for k, v in BODY.items()}

CUSTOM = [
    'tl.fromTo("#oper", {x:0, opacity:1}, {x:-70, opacity:0.25, duration:0.8, ease:"power2.inOut"}, {c03}+0.9);',
    'tl.fromTo("#fil", {opacity:0.35}, {opacity:1, duration:0.8}, {c03}+0.9);',
    'tl.fromTo("#finger", {y:0}, {y:150, duration:0.5, ease:"power2.in"}, {c04}+1.6);',
    'tl.fromTo("#flesh", {scaleY:1}, {scaleY:0.8, duration:0.5, ease:"power2.in"}, {c04}+1.6);',
    'tl.to("#finger", {y:-30, duration:0.4, ease:"power2.out"}, {c04}+2.4);',
    'tl.to("#flesh", {scaleY:1, duration:0.6, ease:"elastic.out(1.2,0.4)"}, {c04}+2.4);',
    'tl.fromTo("#prt", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c04}+2.8);',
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
        f'data-track-index="20"><span>{sub}</span></div>'
        for k, sub in lines.items()
    ]
    nl = "\n"
    page = f"""<!doctype html>
<html lang="zh-Hant" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>買回家的魚怎麼看新不新鮮</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home02" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["home02"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
