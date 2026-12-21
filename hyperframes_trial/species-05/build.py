"""海鮮冷知識：透抽的皮膚會開關顏色：依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。

事實出處：
- 色素胞＝彈性色素囊＋周圍一圈肌肉；肌肉收縮把囊拉大、放鬆時囊縮回：
  Stanford Gilly Lab「Chromatophores」；KQED Science（Stanford Hopkins Marine Station, Hannah Rosen）；
  Invertebrate Biology 132(2) 2013「Chromatophore radial muscle fibers anchor in flexible squid skin」
- 肌肉受中樞神經控制（腦經神經支配）：Gilly Lab；Invertebrate Biology 2013
- 研究物種：2013 論文為 Doryteuthis pealeii，KQED 實驗為 D. opalescens（皆為槍鎖管科，與透抽同科）。
  旁白只講共同機制，實驗句明說「魷魚」，不把實驗結果講成透抽實測（Codex 審查 2026-11-13）
- 切斷一側神經，該側色素胞立刻放鬆縮成小點：KQED Science（Rosen 實驗）
- 變色時機（偽裝為主、其次溝通／求偶／警示）：Messenger 2001 Biological Reviews＋MBL Hanlon Lab＋UT Marine Science Institute（2026-11-18 Lien 要求加入）
⛔ 不講變色速度的具體數字（研究物種不是透抽）；不說「顏色可以判斷新鮮度」；不講產季、價格。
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
    ("what", ["c02"]),
    ("muscle", ["c03", "c04", "c05"]),
    ("nerve", ["c06"]),
    ("cut", ["c07"]),
    ("when", ["c08", "c09"]),
    ("end", ["c10"]),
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

/* 色素袋 */
#wp { left:150px; top:190px; } #wp img { width:780px; height:585px; }
#wc { left:80px; top:930px; width:920px; height:360px; padding:60px 40px; text-align:center; }
#wc .h1 { font-size:52px; color:var(--dim); } #wc .h1 s { color:var(--dim); }
#wc .big { font-size:96px; font-weight:900; margin-top:30px; white-space:nowrap; } #wc .big i { font-style:normal; color:var(--gold); }

/* 肌肉拉開／放鬆 */
#mus { left:80px; top:260px; width:920px; height:1060px; }
#mus .cap { position:absolute; left:0; right:0; top:50px; text-align:center; font-size:46px; color:var(--dim); }
#sac { position:absolute; left:400px; top:380px; width:120px; height:120px; border-radius:50%;
  background:radial-gradient(circle at 40% 36%, #c47a3a 0%, #8a4a1c 55%, #4a2410 100%); box-shadow:0 0 30px rgba(214,168,92,.35); }
.arm { position:absolute; left:460px; top:440px; width:0; height:0; }
.arm .m { position:absolute; left:60px; top:-8px; width:220px; height:16px; border-radius:8px; background:var(--teal); transform-origin:100% 50%; }
#lbsac { position:absolute; left:0; right:0; top:760px; text-align:center; font-size:44px; color:var(--gold); }
#lbm { position:absolute; left:0; right:0; top:812px; text-align:center; font-size:44px; color:var(--teal); }
#mt1, #mt2 { position:absolute; left:0; right:0; top:900px; text-align:center; font-size:60px; font-weight:900; white-space:nowrap; }
#mt1 i { font-style:normal; color:var(--gold); } #mt2 i { font-style:normal; color:var(--teal); }

/* 神經指揮 */
#nk { left:80px; top:200px; }
.step { left:140px; width:800px; padding:40px 40px; text-align:center; font-size:64px; font-weight:900; }
#n1 { top:380px; } #n2 { top:700px; } #n3 { top:1020px; }
#n3 i { font-style:normal; color:var(--teal); }
.arr { left:0; right:0; text-align:center; font-size:70px; color:var(--dim); }
#r1 { top:575px; } #r2 { top:895px; }

/* 切斷神經 */
#cut { left:80px; top:240px; width:920px; height:1000px; }
.side { position:absolute; top:150px; width:400px; height:640px; display:grid; grid-template-columns:repeat(5, 80px); grid-auto-rows:80px;
  justify-items:center; align-items:center; background:rgba(214,168,92,.08); border-radius:18px; }
#sl { left:40px; } #sr { left:480px; }
.dt { width:58px; height:58px; border-radius:50%; background:radial-gradient(circle at 40% 36%, #c47a3a 0%, #8a4a1c 60%, #4a2410 100%); }
.slb { position:absolute; top:60px; width:400px; text-align:center; font-size:44px; }
#ll { left:40px; color:var(--teal); } #lr { left:480px; color:var(--seal); }
#csl { left:385px; top:420px; font-size:56px; padding:4px 16px; transform:rotate(-8deg); }
#ct { position:absolute; left:0; right:0; top:860px; text-align:center; font-size:56px; font-weight:900; white-space:nowrap; }
#ct i { font-style:normal; color:var(--seal); }

/* 什麼時候變色 */
#wk2 { left:80px; top:330px; }
#wa { top:450px; } #wb { top:600px; } #wc2 { top:750px; } #wd { top:900px; }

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


ARMS = "".join(
    f'<div class="arm" style="transform:rotate({a}deg)"><div class="m"></div></div>'
    for a in range(0, 360, 45)
)
DOTS = '<div class="dt"></div>' * 35

BODY = {
    "ask": polar("ap", "live", "示意照片")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q1">透抽、魷魚身上的斑點</div><div class="q2">會<i>忽大忽小</i>？</div></div>""",
    "what": polar("wp", "spots", "皮膚特寫・示意")
    + """
<div class="card pop" id="wc" data-in="c02:0.4"><div class="h1">這些斑點</div><div class="big">是一顆顆<i>色素袋</i></div></div>""",
    "muscle": """
<div class="card pop" id="mus" data-in="c03:0">
 <div class="cap">一顆色素袋（放大示意）</div>
 ARMS
 <div id="sac"></div>
 <div id="lbsac">● 色素袋</div><div id="lbm">━ 小肌肉</div>
 <div id="mt1">肌肉一拉 → 袋子<i>撐開</i>，顏色出來</div>
 <div id="mt2">肌肉一放 → <i>彈回</i>小點</div>
</div>""",
    "nerve": """
<div class="kraft pop" id="nk" data-in="c06:0">斑點能一下撐開、一下縮回——</div>
<div class="card step pop" id="n1" data-in="c06:1.4">腦</div>
<div class="abs arr pop" id="r1" data-in="c06:2.0">↓</div>
<div class="card step pop" id="n2" data-in="c06:2.4">透過神經控制</div>
<div class="abs arr pop" id="r2" data-in="c06:3.0">↓</div>
<div class="card step pop" id="n3" data-in="c06:3.4">色素袋旁的<i>肌肉</i></div>""",
    "cut": """
<div class="card pop" id="cut" data-in="c07:0">
 <div class="slb" id="ll">神經正常</div><div class="slb" id="lr">神經切斷</div>
 <div class="side" id="sl">DOTS</div><div class="side" id="sr">DOTS</div>
 <div class="seal" id="csl">切斷</div>
 <div id="ct">切斷那一邊 → 斑點<i>馬上縮小</i></div>
</div>""",
    "when": """
<div class="kraft pop" id="wk2" data-in="c08:0">什麼時候會變色？</div>
<div class="chip pop" id="wa" data-in="c08:2.6"><div class="ck">1</div>躲藏偽裝，融進環境</div>
<div class="chip pop" id="wb" data-in="c09:0.4"><div class="ck">2</div>遇到危險</div>
<div class="chip pop" id="wc2" data-in="c09:1.3"><div class="ck">3</div>跟同伴溝通</div>
<div class="chip pop" id="wd" data-in="c09:2.4"><div class="ck">4</div>求偶</div>""",
    "end": polar("ep", "bigfin", "示意照片")
    + """
<div class="card pop" id="ew" data-in="c10:2.0">變色＝<i>小肌肉在拉色素袋</i></div>
<div class="abs" id="src">資料：Stanford Gilly Lab・KQED Science・Invertebrate Biology 2013・Biological Reviews 2001・MBL Hanlon Lab<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}
BODY = {k: v.replace("ARMS", ARMS).replace("DOTS", DOTS) for k, v in BODY.items()}

# 袋子半徑 60→180，肌肉外端固定（原點在右端），內端跟著袋緣往外：長度 220→100
CUSTOM = [
    'tl.set("#mt1, #mt2", {autoAlpha:0}, {c03});',
    'tl.to("#sac", {scale:3, duration:0.9, ease:"power2.out"}, {c04}+0.5);',
    'tl.to("#mus .m", {scaleX:100/220, duration:0.9, ease:"power2.out"}, {c04}+0.5);',
    'tl.fromTo("#mt1", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c04}+1.2);',
    'tl.to("#mt1", {autoAlpha:0, duration:0.3}, {c05});',
    'tl.to("#sac", {scale:1, duration:0.7, ease:"back.out(2)"}, {c05}+0.8);',
    'tl.to("#mus .m", {scaleX:1, duration:0.7, ease:"back.out(2)"}, {c05}+0.8);',
    'tl.fromTo("#mt2", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c05}+1.2);',
    'tl.set("#csl, #ct", {autoAlpha:0}, {c07});',
    'tl.to("#sl .dt", {scale:0.55, duration:0.45, yoyo:true, repeat:9, ease:"sine.inOut", stagger:{each:0.05, grid:[7,5], from:"center"}}, {c07}+0.6);',
    'tl.to("#sr .dt", {scale:0.55, duration:0.45, yoyo:true, repeat:3, ease:"sine.inOut", stagger:{each:0.05, grid:[7,5], from:"center"}}, {c07}+0.6);',
    'tl.fromTo("#csl", {autoAlpha:0, scale:1.7}, {autoAlpha:1, scale:1, duration:0.35, ease:"power3.in"}, {c07}+3.2);',
    'tl.to("#sr .dt", {scale:0.18, duration:0.4, ease:"power2.in"}, {c07}+3.6);',
    'tl.fromTo("#ct", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c07}+4.0);',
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
<title>透抽的皮膚會開關顏色</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species05" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["species05"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
