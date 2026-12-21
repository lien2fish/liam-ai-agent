"""海鮮家庭日常知識：蝦頭變黑不一定是壞掉。依旁白長度排時間軸，產生 index.html。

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

/* 照片＋問句 */
#ap { left:150px; top:190px; } #ap img { width:780px; height:585px; }
#qc { left:80px; top:930px; width:920px; padding:56px 40px; text-align:center; }
#qc .q1 { font-size:56px; color:var(--dim); } #qc .q2 { font-size:92px; font-weight:900; margin-top:24px; white-space:nowrap; }
#qc .q2 i { font-style:normal; color:var(--gold); }

/* 黑變 */
#nm { left:80px; top:330px; width:920px; height:900px; text-align:center; }
#nm .who { position:absolute; left:0; right:0; top:90px; font-size:46px; color:var(--dim); }
#nseal { left:290px; top:250px; font-size:120px; }
#nm .ok { position:absolute; left:0; right:0; top:560px; font-size:76px; font-weight:900; }
#nm .ok i { font-style:normal; color:#8fd19b; }
#nm .ok2 { position:absolute; left:0; right:0; top:690px; font-size:50px; color:var(--dim); }

/* 示意蝦 */
.shr { position:absolute; left:80px; width:920px; height:560px; }
.shr svg { position:absolute; left:20px; top:40px; width:880px; height:490px; }
#s1 { top:260px; } #s2 { top:300px; }
.glab { position:absolute; right:40px; top:26px; font-size:34px; color:var(--gold); }
#eq { left:80px; top:900px; width:920px; padding:40px 30px; text-align:center; white-space:nowrap; }
.tok { display:inline-block; font-size:54px; font-weight:900; padding:10px 22px; border-radius:14px; background:rgba(122,190,226,.12); margin:0 6px; }
.op { display:inline-block; font-size:54px; color:var(--dim); margin:0 4px; }
#tk3 { background:#2a2420; color:#e9d3bd; border:2px solid #6b5444; }
#eqn { margin-top:26px; font-size:40px; color:var(--dim); }
.pin { position:absolute; font-size:42px; font-weight:900; color:var(--gold); background:rgba(4,14,24,.8); padding:6px 18px; border-radius:10px; white-space:nowrap; }
#p1 { left:220px; top:880px; } #p2 { left:430px; top:880px; } #p3 { left:720px; top:880px; }
#wn { left:0; right:0; top:1030px; text-align:center; font-size:46px; color:var(--dim); }

/* 不是壞掉 */
#wt { left:0; right:0; top:400px; text-align:center; font-size:64px; font-weight:900; white-space:nowrap; }
#w1 { top:600px; } #w2 { top:760px; } #w3 { top:920px; }
.chip.warn .ck { background:var(--gold); }

/* 怎麼看新鮮 */
#ck { left:80px; top:260px; width:920px; height:1080px; }
#ckt { position:absolute; left:0; right:0; top:50px; text-align:center; font-size:46px; color:var(--teal); }
#ckx { position:absolute; left:0; right:0; top:130px; text-align:center; font-size:72px; font-weight:900; white-space:nowrap; }
#ckx s { color:var(--dim); }
.row { position:absolute; left:40px; width:840px; height:220px; border-radius:18px; background:rgba(122,190,226,.08); padding:30px 36px; }
#ra { top:300px; } #rb { top:560px; } #rc { top:820px; background:rgba(239,106,62,.12); }
.row .t { font-size:44px; color:var(--dim); } .row .r { font-size:62px; font-weight:900; margin-top:20px; white-space:nowrap; }
#ra .r i, #rb .r i { font-style:normal; color:#8fd19b; } #rc .r i { font-style:normal; color:var(--red); }

/* 結尾 */
#ep { left:150px; top:190px; } #ep img { width:780px; height:585px; }
#ew { left:80px; top:930px; width:920px; padding:46px 40px; text-align:center; font-size:60px; font-weight:900; line-height:1.5; }
#ew i { font-style:normal; color:var(--gold); } #ew b { color:var(--teal); }
#src { left:30px; right:30px; top:1720px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }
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


# 側面示意蝦（沿用 home-01）：頭朝左、背向上拱。.blk 是黑變的深色層，預設透明，由 CUSTOM 漸漸顯出
BODYP = "M210,250 C360,120 600,130 690,330"


def shrimp(sid, label):
    return f"""
<div class="card pop shr" id="{sid}" data-in="{{first}}:0">
<svg viewBox="0 0 880 490">
 <path d="M150,230 C80,170 40,150 10,140" stroke="#c9967a" stroke-width="4" fill="none" />
 <path d="M150,240 C90,230 50,250 14,270" stroke="#c9967a" stroke-width="4" fill="none" />
 <g stroke="#c9967a" stroke-width="6" stroke-linecap="round">
  <line x1="260" y1="300" x2="240" y2="370" /><line x1="320" y1="270" x2="310" y2="345" />
  <line x1="390" y1="250" x2="390" y2="325" /><line x1="460" y1="245" x2="470" y2="320" /><line x1="530" y1="255" x2="550" y2="325" />
 </g>
 <g class="blk blk-leg" stroke="#2a1d16" stroke-width="7" stroke-linecap="round" opacity="0">
  <line x1="260" y1="300" x2="240" y2="370" /><line x1="320" y1="270" x2="310" y2="345" />
  <line x1="390" y1="250" x2="390" y2="325" /><line x1="460" y1="245" x2="470" y2="320" /><line x1="530" y1="255" x2="550" y2="325" />
 </g>
 <path d="{BODYP}" stroke="#e8bfa3" stroke-width="128" stroke-linecap="round" fill="none" />
 <path d="{BODYP}" stroke="#d9a383" stroke-width="128" stroke-dasharray="3 62" stroke-dashoffset="-90" fill="none" />
 <ellipse cx="200" cy="248" rx="135" ry="82" fill="#e8bfa3" transform="rotate(-20 200 248)" />
 <ellipse class="blk blk-head" cx="200" cy="248" rx="135" ry="82" fill="#2a1d16" opacity="0" transform="rotate(-20 200 248)" />
 <path d="M95,215 L18,168 L100,245 Z" fill="#d9a383" />
 <path d="M150,300 C200,270 260,250 310,200" stroke="#d9a383" stroke-width="4" fill="none" />
 <circle cx="118" cy="228" r="15" fill="#1d1d1d" />
 <g fill="#d9a383"><ellipse cx="672" cy="400" rx="24" ry="62" transform="rotate(30 672 400)" /><ellipse cx="712" cy="408" rx="24" ry="64" /><ellipse cx="752" cy="396" rx="24" ry="62" transform="rotate(-30 752 396)" /></g>
 <g class="blk blk-tail" fill="#2a1d16" opacity="0"><ellipse cx="672" cy="400" rx="24" ry="62" transform="rotate(30 672 400)" /><ellipse cx="712" cy="408" rx="24" ry="64" /><ellipse cx="752" cy="396" rx="24" ry="62" transform="rotate(-30 752 396)" /></g>
</svg>
<div class="note glab">{label}</div>
</div>"""


BODY = {
    "ask": polar("ap", "whole", "示意照片")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q1">買回來的蝦，頭黑黑的</div><div class="q2">還能<i>吃</i>嗎？</div></div>""",
    "name": """
<div class="card pop" id="nm" data-in="c02:0">
 <div class="who">農業部水產試驗所：</div>
 <div class="seal pop stamp" id="nseal" data-in="c02:1.9">黑變</div>
 <div class="ok pop" data-in="c02:2.8"><i>自然現象</i></div>
 <div class="ok2 pop" data-in="c02:2.8">可以吃</div>
</div>""",
    "why": shrimp("s1", "示意")
    + """
<div class="card pop" id="eq" data-in="c03:0.8">
 <span class="tok" id="tk1">蝦本身的酵素</span><span class="op">＋</span><span class="tok pop" id="tk2" data-in="c03:2.6">空氣</span>
 <div id="eqr" class="pop" data-in="c03:4.0"><span class="op">→</span><span class="tok" id="tk3">黑色素</span></div>
 <div id="eqn" class="pop" data-in="c03:4.6">蝦死掉以後，慢慢發生</div>
</div>""",
    "where": shrimp("s2", "示意")
    + """
<div class="pin pop" id="p1" data-in="c04:1.3">↑ 蝦頭</div>
<div class="pin pop" id="p2" data-in="c04:2.6">↑ 腳</div>
<div class="pin pop" id="p3" data-in="c04:2.0">↑ 蝦尾</div>
<div class="abs pop" id="wn" data-in="c04:0.4">最常先黑在這些地方</div>""",
    "harm": """
<div class="abs pop" id="wt" data-in="c05:0">變黑，跟壞掉是兩回事</div>
<div class="chip pop" id="w1" data-in="c05:0.6"><span class="ck">✓</span>不是細菌造成的</div>
<div class="chip pop" id="w2" data-in="c05:2.1"><span class="ck">✓</span>對人沒有害處</div>
<div class="chip warn pop" id="w3" data-in="c05:3.3"><span class="ck">!</span>只是賣相差一點</div>""",
    "check": """
<div class="card pop" id="ck" data-in="c06:0">
 <div id="ckt">那新不新鮮，看什麼？</div>
 <div id="ckx" class="pop" data-in="c06:3.0">光看<s>顏色</s>不準</div>
 <div class="row pop" id="ra" data-in="c07:0.2"><div class="t">聞</div><div class="r">新鮮的蝦，<i>幾乎沒味道</i></div></div>
 <div class="row pop" id="rb" data-in="c07:3.2"><div class="t">摸</div><div class="r">肉要<i>有彈性</i></div></div>
 <div class="row pop" id="rc" data-in="c08:0.2"><div class="t">酸味、刺鼻的怪味</div><div class="r">→ <i>不要吃</i></div></div>
</div>""",
    "end": polar("ep", "peeled", "示意照片")
    + """
<div class="card pop" id="ew" data-in="c09:1.2">蝦頭黑黑的，<i>先別丟</i><br><b>聞一下</b>再說</div>
<div class="abs" id="src">資料：農業部水產試驗所・LSU AgCenter／Louisiana Sea Grant・U.S. FDA｜蝦子動畫為示意<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}

SCENES = [
    ("ask", ["c01"]),
    ("name", ["c02"]),
    ("why", ["c03"]),
    ("where", ["c04"]),
    ("harm", ["c05"]),
    ("check", ["c06", "c07", "c08"]),
    ("end", ["c09"]),
]

CUSTOM = [
    # 酵素遇空氣：整隻蝦的頭慢慢轉深（示意，不是到全黑）
    'tl.to("#s1 .blk-head", {opacity:0.55, duration:2.4, ease:"sine.inOut"}, {c03}+3.6);',
    # 位置：頭→尾→腳依序變深
    'tl.to("#s2 .blk-head", {opacity:0.7, duration:1.0}, {c04}+1.1);',
    'tl.to("#s2 .blk-tail", {opacity:0.75, duration:1.0}, {c04}+1.8);',
    'tl.to("#s2 .blk-leg", {opacity:0.85, duration:1.0}, {c04}+2.4);',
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
<title>蝦頭變黑不一定壞</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home04" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["home04"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
