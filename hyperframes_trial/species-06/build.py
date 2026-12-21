"""海鮮冷知識：海魚的腥味從哪來：依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。

事實出處（雙來源，其一官方）：
- 海魚肌肉普遍含 TMAO（氧化三甲胺），淡水魚幾乎沒有：FAO FTP 348（Huss 1995）4.4＋美國營養學會 nutrition.org
  ⚠️ FAO 列例外：維多利亞湖的尼羅河鱸、吳郭魚含量高 → 旁白說「通常很少」，淡水魚示意圖用鯉魚不用吳郭魚
- 魚死後細菌把 TMAO 還原成 TMA（三甲胺），TMA 有典型魚腥味：FAO 8.2、5.1＋nutrition.org
- 新鮮魚氣味清淡、不該有魚腥／酸味／阿摩尼亞味：FDA「Selecting and Serving Fresh and Frozen Seafood Safely」＋nutrition.org
- 低溫延長保存期限：FAO 6.1
⛔ 不講溫度、天數；不講檸檬／沖水去腥（只有單一來源）；不說 TMAO 本身無味（FAO 沒寫）。
⛔ TMA 不是早期變質指標、只對部分魚種可靠（FAO 8.2）→ c08 必須保留「不腥也不代表一定安全」（Codex 審查 2026-11-17）。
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
    ("tmao", ["c02"]),
    ("convert", ["c03", "c04"]),
    ("time", ["c05"]),
    ("fresh", ["c06"]),
    ("fda", ["c07"]),
    ("end", ["c08"]),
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
#qc .q1 { font-size:56px; color:var(--dim); } #qc .q2 { font-size:88px; font-weight:900; margin-top:24px; white-space:nowrap; }
#qc .q2 i { font-style:normal; color:var(--gold); }

/* TMAO */
#tp { left:150px; top:190px; } #tp img { width:780px; height:585px; }
#tc { left:80px; top:930px; width:920px; height:380px; padding:50px 40px; text-align:center; }
#tc .h1 { font-size:52px; color:var(--dim); }
#tc .big { font-size:100px; font-weight:900; margin-top:22px; white-space:nowrap; color:var(--teal); }
#tc .en { font-size:40px; color:var(--dim); margin-top:10px; letter-spacing:.1em; }

/* 轉換 */
#cv { left:80px; top:220px; width:920px; height:1100px; }
.mol { position:absolute; left:160px; width:600px; padding:34px 20px; border-radius:20px; text-align:center; font-size:68px; font-weight:900; white-space:nowrap; }
#m1 { top:90px; background:rgba(122,190,226,.14); border:3px solid var(--teal); color:var(--teal); }
#m2 { top:560px; background:rgba(239,106,62,.14); border:3px solid var(--red); color:var(--red); }
.mol small { display:block; font-size:34px; font-weight:600; color:var(--dim); margin-top:6px; letter-spacing:.1em; }
#bug { position:absolute; left:0; right:0; top:330px; text-align:center; font-size:52px; color:var(--gold); }
#bug b { display:block; font-size:90px; color:var(--dim); line-height:1; }
.wave { position:absolute; left:440px; top:600px; width:40px; height:150px; border-left:8px solid var(--red); border-radius:50%; opacity:0; }
#w1 { left:775px; } #w2 { left:815px; } #w3 { left:855px; }
#ft { position:absolute; left:0; right:0; top:900px; text-align:center; font-size:60px; font-weight:900; white-space:nowrap; }
#ft i { font-style:normal; color:var(--red); }

/* 放久 */
#tm { left:80px; top:260px; width:920px; height:1000px; }
#tm .cap { position:absolute; left:0; right:0; top:70px; text-align:center; font-size:56px; font-weight:900; }
#tm .cap i { font-style:normal; color:var(--gold); }
#meter { position:absolute; left:380px; top:200px; width:160px; height:560px; border:4px solid var(--line); border-radius:80px; overflow:hidden; background:rgba(4,14,24,.6); }
#fill { position:absolute; left:0; right:0; bottom:0; height:100%; background:linear-gradient(0deg, var(--red), var(--gold)); transform-origin:50% 100%; }
#ml { position:absolute; left:0; right:0; top:790px; text-align:center; font-size:48px; color:var(--dim); }
#mt { position:absolute; left:0; right:0; top:870px; text-align:center; font-size:58px; font-weight:900; color:var(--red); white-space:nowrap; }

/* 海魚 vs 淡水魚 */
.fc { position:absolute; top:220px; width:450px; height:1080px; padding:30px 25px; text-align:center; }
#fs { left:60px; } #fw { left:570px; }
.fc .ph { width:400px; height:300px; border-radius:16px; overflow:hidden; border:3px solid rgba(122,190,226,.7); }
.fc .ph img { width:400px; height:300px; object-fit:cover; display:block; }
.fc .nm { font-size:64px; font-weight:900; margin-top:28px; }
.fc .cr { font-size:18px; color:var(--dim); font-weight:400; margin-top:8px; white-space:nowrap; overflow:hidden; }
.fc .bw { position:relative; margin:40px auto 0; width:140px; height:380px; border-bottom:4px solid var(--line); }
.fc .bar { position:absolute; left:0; right:0; bottom:0; background:var(--teal); border-radius:12px 12px 0 0; transform-origin:50% 100%; }
#bs { height:360px; } #bw2 { height:30px; background:#4d6475; }
.fc .bl { font-size:42px; margin-top:22px; color:var(--dim); white-space:nowrap; }
.fc .bl i { font-style:normal; color:var(--teal); }
#fhd { left:80px; top:140px; }

/* FDA */
#dp { left:150px; top:190px; } #dp img { width:780px; height:585px; }
#dk { left:80px; top:830px; }
#ok { top:920px; } #x1 { top:1040px; } #x2 { top:1160px; } #x3 { top:1280px; }
.chip.no .ck { background:var(--seal); color:var(--ink); }

/* 結尾 */
#ep { left:150px; top:190px; } #ep img { width:780px; height:585px; }
#ew { left:80px; top:900px; width:920px; padding:40px 40px; text-align:center; }
#ew .a { font-size:62px; font-weight:900; white-space:nowrap; } #ew .a i { font-style:normal; color:var(--red); }
#ew .b { font-size:54px; font-weight:900; margin-top:26px; white-space:nowrap; color:var(--gold); }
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


BODY = {
    "ask": polar("ap", "ice", "示意照片")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q1">很新鮮的海魚</div><div class="q2">其實沒什麼<i>腥味</i>？</div></div>""",
    "tmao": polar("tp", "sardine", "海魚・示意")
    + """
<div class="card pop" id="tc" data-in="c02:1.0"><div class="h1">海魚的肉裡本來就有</div><div class="big">氧化三甲胺</div><div class="en">TMAO</div></div>""",
    "convert": """
<div class="card pop" id="cv" data-in="c03:0">
 <div class="mol" id="m1">氧化三甲胺<small>TMAO</small></div>
 <div id="bug"><b>↓</b>魚死後，細菌把它轉換</div>
 <div class="mol" id="m2">三甲胺<small>TMA</small></div>
 <div class="wave" id="w1"></div><div class="wave" id="w2"></div><div class="wave" id="w3"></div>
 <div id="ft">三甲胺＝典型的<i>魚腥味</i>來源</div>
</div>""",
    "time": """
<div class="card pop" id="tm" data-in="c05:0">
 <div class="cap">放久了・<i>沒冰好</i></div>
 <div id="meter"><div id="fill"></div></div>
 <div id="ml">腥味</div>
 <div id="mt">可能變得更重</div>
</div>""",
    "fresh": """
<div class="card pop fc" id="fs" data-in="c06:0"><div class="ph"><img src="assets/sardine.jpg" alt="" /></div><div class="nm">海魚</div><div class="cr">CRS</div>
 <div class="bw"><div class="bar" id="bs"></div></div><div class="bl">氧化三甲胺 <i>多</i></div></div>
<div class="card pop fc" id="fw" data-in="c06:0.6"><div class="ph"><img src="assets/carp.jpg" alt="" /></div><div class="nm">淡水魚</div><div class="cr">CRC</div>
 <div class="bw"><div class="bar" id="bw2"></div></div><div class="bl">通常<i>很少</i></div></div>""",
    "fda": polar("dp", "counter", "示意照片")
    + """
<div class="kraft pop" id="dk" data-in="c07:0">美國 FDA 挑魚建議・聞起來</div>
<div class="chip pop" id="ok" data-in="c07:2.2"><div class="ck">✓</div>清淡、溫和</div>
<div class="chip no pop" id="x1" data-in="c07:3.6"><div class="ck">✕</div>魚腥味</div>
<div class="chip no pop" id="x2" data-in="c07:4.4"><div class="ck">✕</div>酸味</div>
<div class="chip no pop" id="x3" data-in="c07:5.2"><div class="ck">✕</div>阿摩尼亞味</div>""",
    "end": polar("ep", "market", "示意照片")
    + """
<div class="card pop" id="ew" data-in="c08:0.4"><div class="a">很腥 → <i>不夠新鮮的警訊</i></div><div class="b pop" data-in="c08:3.6">不腥 ≠ 一定安全</div></div>
<div class="abs" id="src">資料：FAO Fisheries Technical Paper 348・U.S. FDA・American Society for Nutrition<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}
BODY = {k: v.replace("CRS", credit("sardine")).replace("CRC", credit("carp")) for k, v in BODY.items()}

CUSTOM = [
    'tl.set("#m2, #ft, .wave", {autoAlpha:0}, {c03});',
    'tl.fromTo("#bug", {autoAlpha:0, y:-20}, {autoAlpha:1, y:0, duration:0.5}, {c03}+1.6);',
    'tl.fromTo("#m2", {autoAlpha:0, scale:0.8}, {autoAlpha:1, scale:1, duration:0.5, ease:"back.out(2)"}, {c03}+3.6);',
    'tl.to("#m1", {opacity:0.45, duration:0.5}, {c03}+3.6);',
    'tl.fromTo(".wave", {autoAlpha:0, x:-20}, {autoAlpha:1, x:20, duration:0.8, stagger:0.2, repeat:3, yoyo:true}, {c04}+0.2);',
    'tl.fromTo("#ft", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c04}+1.4);',
    'tl.set("#mt", {autoAlpha:0}, {c05});',
    'tl.fromTo("#fill", {scaleY:0.12}, {scaleY:0.85, duration:2.6, ease:"power1.in"}, {c05}+0.6);',
    'tl.fromTo("#mt", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c05}+2.6);',
    'tl.fromTo("#bs, #bw2", {scaleY:0}, {scaleY:1, duration:0.9, ease:"power2.out"}, {c06}+2.4);',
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
<title>海魚的腥味從哪來</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species06" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species06"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
