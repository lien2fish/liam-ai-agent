"""海鮮冷知識：螃蟹煮熟為什麼變紅（紙感版）：依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。

事實出處：
- 活體藍灰＝蝦紅素被甲殼藍蛋白（crustacyanin）抓住；加熱蛋白質變性、鬆開蝦紅素→橘紅：
  Cianci et al., PNAS 99:9795 (2002)；Physics Today、Live Science、IYCr2014 科普轉述一致
- 十足目甲殼類殼色主要由蝦紅素＋crustacyanin 決定：甲殼類養殖類胡蘿蔔素文獻回顧
- 甲殼類無法從零合成類胡蘿蔔素、要靠食物：Development & Reproduction 2025（doi 10.12717/dr.2025.29.4.161）；
  Metabolites 2024（doi 10.3390/metabo14120676）。可由食物中的前驅物轉換，所以旁白只說「從頭做不出來、是吃進來的」
⛔ 有些蟹生的時候本來就偏紅（花蟹），旁白只說「很多蝦蟹」。不講產季、價格，不暗示自家貨。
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
    ("inside", ["c02"]),
    ("pigment", ["c03"]),
    ("clasp", ["c04", "c05"]),
    ("diet", ["c06"]),
    ("sum", ["c07"]),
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
#qc .q1 { font-size:56px; color:var(--dim); } #qc .q2 { font-size:92px; font-weight:900; margin-top:24px; white-space:nowrap; }
#qc .q2 i { font-style:normal; color:var(--red); }

/* 本來就在殼裡 */
#ic { left:80px; top:420px; width:920px; height:620px; padding:70px 40px; text-align:center; }
#ic .h1 { font-size:52px; color:var(--dim); }
#ic .big { font-size:110px; font-weight:900; line-height:1.25; margin-top:40px; }
#ic .big i { font-style:normal; color:var(--red); }

/* 蝦紅素 */
#pg { left:80px; top:300px; width:920px; height:960px; display:flex; flex-direction:column; align-items:center; padding-top:90px; }
#pdot { width:420px; height:420px; border-radius:50%; background:radial-gradient(circle at 38% 34%, #f6a26d 0%, var(--red) 55%, #a8361b 100%);
  box-shadow:0 18px 40px rgba(170,60,30,.35); display:flex; align-items:center; justify-content:center; color:#fff; font-size:72px; font-weight:900; letter-spacing:.06em; }
#pg .cap { font-size:60px; font-weight:900; margin-top:70px; white-space:nowrap; } #pg .cap i { font-style:normal; color:var(--red); }

/* 蛋白質抓住／鬆手 */
#cpA { left:290px; top:190px; } #cpA img { width:500px; height:375px; }
#cpB { left:290px; top:190px; } #cpB img { width:500px; height:375px; }
#mol { left:80px; top:720px; width:920px; height:620px; }
#dot, #tint { position:absolute; left:340px; top:150px; width:240px; height:240px; border-radius:50%; }
#dot { background:radial-gradient(circle at 38% 34%, #f6a26d 0%, var(--red) 55%, #a8361b 100%); }
#tint { background:radial-gradient(circle at 38% 34%, #8fb3b0 0%, #4f7f84 60%, #36585c 100%); }
#dotlb { position:absolute; left:340px; top:236px; width:240px; text-align:center; color:#fff; font-size:44px; font-weight:900; }
.half { position:absolute; top:110px; width:160px; height:320px; border:30px solid var(--teal); }
#hl { left:280px; border-right:none; border-radius:160px 0 0 160px; }
#hr { left:480px; border-left:none; border-radius:0 160px 160px 0; }
#prot { position:absolute; left:0; right:0; top:40px; text-align:center; font-size:40px; color:var(--teal); font-weight:800; }
#st1, #st2 { position:absolute; left:0; right:0; top:480px; text-align:center; font-size:58px; font-weight:900; white-space:nowrap; }
#st1 i { font-style:normal; color:var(--teal); } #st2 i { font-style:normal; color:var(--red); }
#fire { left:690px; top:250px; transform:rotate(6deg); font-size:64px; }

/* 靠吃 */
#dk { left:80px; top:200px; }
.step { left:140px; width:800px; padding:40px 40px; text-align:center; font-size:64px; font-weight:900; }
#d1 { top:380px; } #d2 { top:700px; } #d3 { top:1020px; }
#d1 { color:#8fd19b; } #d3 i { font-style:normal; color:var(--red); }
.arr { left:0; right:0; text-align:center; font-size:70px; color:var(--dim); }
#r1 { top:575px; } #r2 { top:895px; }

/* 總結 */
#sm1 { top:620px; } #sm2 { top:780px; }
#smt { left:0; right:0; top:420px; text-align:center; font-size:64px; font-weight:900; white-space:nowrap; }

/* 結尾 */
#ep { left:150px; top:190px; } #ep img { width:780px; height:585px; }
#ew { left:80px; top:960px; width:920px; padding:46px 40px; text-align:center; font-size:62px; font-weight:900; }
#ew i { font-style:normal; color:var(--teal); }
#src { left:30px; right:30px; top:1720px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }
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


# 每場的物件。data-in="key:秒"＝該句開始後幾秒出現；pop＝淡入上浮、stamp＝蓋章
BODY = {
    "ask": polar("ap", "steamed", "示意照片")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q1">螃蟹煮熟</div><div class="q2">為什麼會變<i>紅</i>？</div></div>""",
    "inside": """
<div class="card pop" id="ic" data-in="c02:0"><div class="h1">跟你講</div><div class="big">紅色<br><i>本來就在</i>殼裡</div></div>""",
    "pigment": """
<div class="card pop" id="pg" data-in="c03:0"><div id="pdot">蝦紅素</div><div class="cap">本身就是<i>橘紅色</i></div></div>""",
    "clasp": polar("cpA", "three_spot", "生・示意照片")
    + polar("cpB", "redcrab", "熟・示意照片", anim="custom")
    + """
<div class="card pop" id="mol" data-in="c04:0.6">
 <div id="dot"></div><div id="tint"></div><div id="dotlb">蝦紅素</div>
 <div class="half" id="hl"></div><div class="half" id="hr"></div>
 <div id="prot">蛋白質</div>
 <div id="st1">生：被抓住 → <i>偏青、偏灰</i></div>
 <div id="st2">一加熱 → 鬆手 → <i>橘紅</i></div>
 <div class="seal" id="fire">加熱</div>
</div>""",
    "diet": """
<div class="kraft pop" id="dk" data-in="c06:0">蝦蟹自己做不出來，要靠吃</div>
<div class="card step pop" id="d1" data-in="c06:3.6">海裡的藻類</div>
<div class="abs arr pop" id="r1" data-in="c06:4.2">↓</div>
<div class="card step pop" id="d2" data-in="c06:4.6">一路吃進肚子</div>
<div class="abs arr pop" id="r2" data-in="c06:5.2">↓</div>
<div class="card step pop" id="d3" data-in="c06:5.6">存進蝦蟹的<i>殼</i></div>""",
    "sum": """
<div class="abs pop" id="smt" data-in="c07:0">煮紅，其實是——</div>
<div class="chip no pop" id="sm1" data-in="c07:0.6"><span class="ck">✗</span><s>變出新顏色</s></div>
<div class="chip pop" id="sm2" data-in="c07:2.2"><span class="ck">✓</span>放出藏起來的顏色</div>""",
    "end": polar("ep", "swimmers", "示意照片")
    + """
<div class="card pop" id="ew" data-in="c08:2.0">殼轉紅＝<i>蛋白質鬆手了</i></div>
<div class="abs" id="src">資料：Cianci et al., PNAS 2002・Development &amp; Reproduction 2025・Metabolites 2024<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}

# 抓住／鬆手的動畫：抓住時兩片蛋白質合攏、蝦紅素蓋上青灰；加熱時打開、照片換成熟的
CUSTOM = [
    'tl.set("#cpB", {autoAlpha:0}, {c04});',
    'tl.set("#st1, #st2, #fire", {autoAlpha:0}, {c04});',
    'tl.fromTo("#hl", {x:-170, autoAlpha:0}, {x:0, autoAlpha:1, duration:0.8, ease:"power2.inOut"}, {c04}+1.6);',
    'tl.fromTo("#hr", {x:170, autoAlpha:0}, {x:0, autoAlpha:1, duration:0.8, ease:"power2.inOut"}, {c04}+1.6);',
    'tl.fromTo("#tint", {autoAlpha:0}, {autoAlpha:1, duration:0.8}, {c04}+1.9);',
    'tl.fromTo("#st1", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c04}+3.6);',
    'tl.fromTo("#fire", {autoAlpha:0, scale:1.7}, {autoAlpha:1, scale:1, duration:0.35, ease:"power3.in"}, {c05}+0.1);',
    'tl.to("#st1", {autoAlpha:0, duration:0.3}, {c05}+0.6);',
    'tl.to("#hl", {x:-200, autoAlpha:0.35, duration:0.9, ease:"power2.inOut"}, {c05}+1.4);',
    'tl.to("#hr", {x:200, autoAlpha:0.35, duration:0.9, ease:"power2.inOut"}, {c05}+1.4);',
    'tl.to("#tint", {autoAlpha:0, duration:0.9}, {c05}+1.6);',
    'tl.to("#cpA", {autoAlpha:0, duration:0.6}, {c05}+2.4);',
    'tl.to("#cpB", {autoAlpha:1, duration:0.6}, {c05}+2.4);',
    'tl.fromTo("#st2", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c05}+2.8);',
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
<title>螃蟹煮熟為什麼變紅</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species04" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species04"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
