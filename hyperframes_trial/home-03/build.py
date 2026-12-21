"""海鮮家庭日常知識：阿嬤的魔法冰箱，冷凍永遠不會壞嗎：依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。
發音替代：c07 保險→寶險；c08 阿嬤→阿媽（TTS 唸成「安溜」）。

事實出處（雙來源，其一官方）：
- 持續維持 0°F（約 −18°C）安全、只有品質變差、存放時間表只代表品質：USDA FSIS「Freezing and Food Safety」＋WFLO 冷凍水產倉儲手冊（cold-chain.md）
- 台灣冷凍食品應維持 −18°C 以下：衛福部／消保會（cold-chain.md）
- 冷凍讓微生物失活、解凍後可能再活動：USDA FSIS＋健康媒體（冰箱不具殺菌功能）
- 凍燒＝空氣接觸、灰褐乾斑、不影響安全：USDA FSIS＋Wikipedia（cold-chain.md）
- 放太久可能出現油耗味、應丟棄：USDA FSIS＋魚油極易氧化（cold-chain.md）
- 常開門溫度可能回升、冷凍格只適合短期：USDA FSIS＋聯合報健康版
⛔ 不給「可放幾個月」的數字；結尾必須保留「保存狀況不清楚或有怪味就別冒險吃」（Codex 審查 2026-11-18）。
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
    ("ask", ["c01", "c02"]),
    ("usda", ["c03"]),
    ("sleep", ["c04"]),
    ("quality", ["c05"]),
    ("door", ["c06"]),
    ("tip", ["c07"]),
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
#qc .q1 { font-size:58px; color:var(--gold); } #qc .q2 { font-size:88px; font-weight:900; margin-top:24px; white-space:nowrap; }
#qc .q2 i { font-style:normal; color:var(--teal); }

/* USDA */
#us { left:80px; top:240px; width:920px; height:1080px; text-align:center; }
#us .src { font-size:44px; color:var(--dim); margin-top:60px; }
#us .k { font-size:52px; margin-top:40px; } #us .t { font-size:150px; font-weight:900; color:var(--teal); line-height:1.1; margin-top:10px; }
.qrow { position:absolute; left:60px; width:800px; height:150px; border-radius:18px; background:rgba(122,190,226,.08); font-size:66px; font-weight:900; line-height:150px; }
#q1 { top:600px; } #q2 { top:790px; }
#q1 i { font-style:normal; color:#8fd19b; } #q2 i { font-style:normal; color:var(--seal); }

/* 細菌睡著 */
#sl { left:80px; top:240px; width:920px; height:1080px; }
#sl .cap { position:absolute; left:0; right:0; top:60px; text-align:center; font-size:60px; font-weight:900; white-space:nowrap; }
#sl .cap i { font-style:normal; color:var(--teal); }
#box { position:absolute; left:160px; top:200px; width:600px; height:440px; border-radius:24px; border:4px solid var(--teal); background:rgba(122,190,226,.10); }
.bug { position:absolute; width:56px; height:56px; border-radius:50%; background:radial-gradient(circle at 40% 36%,#b6e07a,#5f9a2c); }
#zz { position:absolute; left:640px; top:150px; font-size:64px; color:var(--dim); font-weight:900; }
#wk { position:absolute; left:0; right:0; top:760px; text-align:center; font-size:62px; font-weight:900; white-space:nowrap; }
#wk i { font-style:normal; color:var(--seal); }

/* 品質 */
#qp { left:150px; top:190px; } #qp img { width:780px; height:585px; }
#qa { top:880px; } #qb { top:1010px; } #qd { top:1140px; }
.chip.no .ck { background:var(--seal); color:var(--ink); }

/* 開門 */
#dr { left:80px; top:240px; width:920px; height:1080px; }
#dr .cap { position:absolute; left:0; right:0; top:60px; text-align:center; font-size:58px; font-weight:900; }
#door { position:absolute; left:140px; top:190px; width:300px; height:520px; border-radius:18px; border:4px solid var(--line); background:rgba(122,190,226,.12); transform-origin:0% 50%; }
#door b { position:absolute; right:22px; top:220px; width:16px; height:90px; border-radius:8px; background:var(--dim); }
#therm { position:absolute; left:600px; top:190px; width:110px; height:520px; border-radius:55px; border:4px solid var(--line); overflow:hidden; background:rgba(4,14,24,.6); }
#tf { position:absolute; left:0; right:0; bottom:0; height:100%; background:linear-gradient(0deg,var(--teal),var(--seal)); transform-origin:50% 100%; }
#tl1 { position:absolute; left:740px; top:640px; font-size:40px; color:var(--teal); white-space:nowrap; }
#drt { position:absolute; left:0; right:0; top:780px; text-align:center; font-size:58px; font-weight:900; white-space:nowrap; }
#drt i { font-style:normal; color:var(--seal); }

/* 建議 */
#tp { left:80px; top:400px; width:920px; padding:56px 40px; text-align:center; }
#tp .h { font-size:76px; font-weight:900; white-space:nowrap; } #tp .h i { font-style:normal; color:var(--gold); }
#ta { top:760px; } #tb { top:900px; }

/* 結尾 */
#ep { left:150px; top:190px; } #ep img { width:780px; height:585px; }
#ew { left:80px; top:900px; width:920px; padding:40px 40px; text-align:center; }
#ew .a { font-size:52px; color:var(--ink); line-height:1.5; } #ew .b { font-size:84px; font-weight:900; margin-top:20px; white-space:nowrap; color:var(--seal); }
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


BUGS = "".join(
    f'<div class="bug" style="left:{x}px; top:{y}px"></div>'
    for x, y in [(70, 80), (220, 140), (390, 70), (480, 230), (120, 300), (300, 330), (450, 340)]
)

BODY = {
    "ask": polar("ap", "freezer", "示意照片")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q1">阿嬤的魔法冰箱</div><div class="q2 pop" data-in="c02:0">冷凍<i>永遠不會壞</i>？</div></div>""",
    "usda": """
<div class="card pop" id="us" data-in="c03:0">
 <div class="src">美國農業部（USDA）</div>
 <div class="k">一直維持在</div><div class="t">−18°C 以下</div>
 <div class="qrow pop" id="q1" data-in="c03:4.6">安全 → <i>沒問題</i></div>
 <div class="qrow pop" id="q2" data-in="c03:5.8">品質 → <i>會變差</i></div>
</div>""",
    "sleep": """
<div class="card pop" id="sl" data-in="c04:0">
 <div class="cap">冷凍＝讓細菌<i>休眠</i>，不是殺光</div>
 <div id="box">BUGS</div><div id="zz">Zzz</div>
 <div id="wk">一解凍 → <i>可能又開始活動</i></div>
</div>""",
    "quality": polar("qp", "burn", "凍燒示意（肉品）")
    + """
<div class="chip no pop" id="qa" data-in="c05:2.0"><div class="ck">!</div>表面凍燒、乾掉</div>
<div class="chip no pop" id="qb" data-in="c05:4.0"><div class="ck">!</div>油脂多的魚：油耗味</div>
<div class="chip no pop" id="qd" data-in="c05:6.2"><div class="ck">✕</div>有異味就丟掉</div>""",
    "door": """
<div class="card pop" id="dr" data-in="c06:0">
 <div class="cap">家裡冰箱常常開門</div>
 <div id="door"><b></b></div>
 <div id="therm"><div id="tf"></div></div><div id="tl1">−18°C</div>
 <div id="drt">溫度<i>可能回升</i></div>
</div>""",
    "tip": """
<div class="card pop" id="tp" data-in="c07:0"><div class="h">冷凍不是<i>保險箱</i></div></div>
<div class="chip pop" id="ta" data-in="c07:2.2"><div class="ck">✓</div>趁新鮮就凍</div>
<div class="chip pop" id="tb" data-in="c07:3.6"><div class="ck">✓</div>早點吃完最好吃</div>""",
    "end": polar("ep", "freezer", "示意照片")
    + """
<div class="card pop" id="ew" data-in="c08:0.3"><div class="a">冰很久、保存狀況不清楚、有怪味</div><div class="b pop" data-in="c08:3.4">→ 別冒險吃</div></div>
<div class="abs" id="src">資料：USDA FSIS・衛生福利部（冷凍食品 −18°C 以下）<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}
BODY = {k: v.replace("BUGS", BUGS) for k, v in BODY.items()}

CUSTOM = [
    'tl.set("#wk", {autoAlpha:0}, {c04});',
    'tl.fromTo("#zz", {autoAlpha:0, y:20}, {autoAlpha:1, y:-10, duration:0.8, repeat:2, yoyo:true}, {c04}+0.8);',
    'tl.to("#box", {borderColor:"#ef6a3e", backgroundColor:"rgba(239,106,62,.10)", duration:0.4}, {c04}+3.8);',
    'tl.to("#zz", {autoAlpha:0, duration:0.2}, {c04}+3.8);',
    'tl.to(".bug", {x:(i)=>[34,-28,22,-38,30,-18,26][i], y:(i)=>[-20,24,-26,16,-12,28,-22][i], duration:0.35, repeat:5, yoyo:true, ease:"sine.inOut", stagger:0.05}, {c04}+4.0);',
    'tl.fromTo("#wk", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c04}+4.0);',
    'tl.set("#drt", {autoAlpha:0}, {c06});',
    'tl.fromTo("#door", {rotationY:0}, {rotationY:-55, duration:0.5, repeat:3, yoyo:true, ease:"power1.inOut"}, {c06}+1.0);',
    'tl.fromTo("#tf", {scaleY:0.15}, {scaleY:0.6, duration:2.2, ease:"power1.in"}, {c06}+1.2);',
    'tl.fromTo("#drt", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c06}+2.6);',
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
<title>阿嬤的魔法冰箱</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home03" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["home03"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
