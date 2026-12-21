"""海鮮家庭日常知識：蝦背黑線要不要挑（2026-11-18 加「為什麼有些蝦線很淡」：Sea Grant Lively＋Connection Science 2023 消化道比例估飽滿度＋NOAA；Codex 審改「很乾淨→很淡」「看不到→可能不明顯」）：依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。

事實出處：
- 蝦背黑線＝消化道，不是血管：NC State Extension（引 N.C. Sea Grant）；ASC「Can you eat the veins in shrimp」；
  聯合報健康版（背筋是消化腸道）
- 可能有沙沙口感、影響外觀；挑除是外觀／口感選擇，不是食安必要：ASC；NC State Extension
- 充分加熱可控制消化道微生物（NC Food Code：中心 145°F 至少 15 秒）：NC State Extension
- 冷藏、生熟分開、煮到結實不透明、酸味／怪味不吃：U.S. FDA「Selecting and Serving Fresh and Frozen Seafood Safely」
- Codex 審查 2026-11-13：原「只要煮熟就安全」過度保證，改成冰好＋生熟分開＋煮熟；刪掉只有轉引來源的「大隻蝦比較吃得出來」
- 挑法：沿背部外弧淺劃一刀、用尖端挑出：ASC；Eat or Toss 整理
⛔ 腹側那條線是什麼各家說法不一，不講。不給溫度數字（口語旁白只說煮熟）。不講產季、價格、魚種來源。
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
    ("gut", ["c02"]),
    ("sand", ["c03"]),
    ("clean", ["c09", "c10"]),
    ("why", ["c04"]),
    ("safe", ["c05", "c06"]),
    ("how", ["c07"]),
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
#qc .q2 i { font-style:normal; color:var(--gold); }

/* 示意蝦 */
.shr { position:absolute; left:80px; width:920px; height:560px; }
.shr svg { position:absolute; left:20px; top:40px; width:880px; height:490px; }
#gs { top:300px; }
.glab { position:absolute; right:40px; top:26px; font-size:38px; color:var(--gold); } #hs { top:300px; }
#gt { left:80px; top:960px; width:920px; padding:46px 40px; text-align:center; }
#gt .no { font-size:52px; color:var(--dim); } #gt .no s { color:var(--dim); }
#gt .yes { font-size:92px; font-weight:900; margin-top:18px; } #gt .yes i { font-style:normal; color:var(--gold); }

/* 帶沙 */
#sp { left:150px; top:190px; } #sp img { width:780px; height:585px; }
#sk { left:80px; top:930px; width:920px; padding:46px 40px; text-align:center; font-size:58px; font-weight:900; line-height:1.45; }
#sk i { font-style:normal; color:var(--gold); }

/* 蝦線很淡 */
#cq { left:0; right:0; top:330px; text-align:center; font-size:62px; font-weight:900; white-space:nowrap; }
#cl { left:80px; top:470px; width:920px; height:820px; }
.crow { position:absolute; left:40px; width:840px; height:300px; border-radius:18px; background:rgba(122,190,226,.08); padding:40px 36px; text-align:center; }
#cr1 { top:70px; } #cr2 { top:430px; }
.crow .t { font-size:50px; color:var(--dim); white-space:nowrap; }
.crow .line { margin:34px auto 0; border-radius:14px; background:#3a2a1e; }
#ln1 { width:620px; height:26px; } #ln2 { width:620px; height:7px; background:rgba(120,95,70,.45); }
.crow .r { font-size:46px; font-weight:900; margin-top:30px; white-space:nowrap; } .crow .r i { font-style:normal; color:var(--gold); }

/* 為什麼挑 */
#wt { left:0; right:0; top:420px; text-align:center; font-size:64px; font-weight:900; white-space:nowrap; }
#w1 { top:620px; } #w2 { top:780px; } #w3 { top:940px; }
#wn { left:0; right:0; top:1140px; text-align:center; font-size:46px; color:var(--dim); }

/* 安全靠煮熟 */
#sf { left:80px; top:300px; width:920px; height:1040px; }
.row { position:absolute; left:40px; width:840px; height:260px; border-radius:18px; background:rgba(122,190,226,.08); padding:34px 36px; }
#ra { top:150px; } #rb { top:520px; }
.row .t { font-size:46px; color:var(--dim); } .row .r { font-size:68px; font-weight:900; margin-top:26px; white-space:nowrap; }
#ra .r i { font-style:normal; color:#8fd19b; } #rb .r i { font-style:normal; color:var(--teal); }
#rc { position:absolute; left:0; right:0; top:830px; text-align:center; font-size:42px; color:var(--ink); white-space:nowrap; }
#sfl { position:absolute; left:0; right:0; top:50px; text-align:center; font-size:46px; color:var(--teal); }
#cook { left:640px; top:440px; transform:rotate(6deg); font-size:72px; }

/* 挑法 */
#ht { left:80px; top:960px; width:920px; padding:40px 40px; text-align:center; }
.hs { font-size:54px; font-weight:900; margin:14px 0; white-space:nowrap; } .hs i { font-style:normal; color:var(--gold); }

/* 結尾 */
#ep { left:150px; top:190px; } #ep img { width:780px; height:585px; }
#ew { left:80px; top:930px; width:920px; padding:46px 40px; text-align:center; font-size:60px; font-weight:900; line-height:1.5; }
#ew i { font-style:normal; color:var(--gold); } #ew b { color:var(--teal); }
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


# 側面示意蝦：頭朝左、背向上拱。BODYP＝身體中線，GUTP＝背側消化道
BODYP = "M210,250 C360,120 600,130 690,330"
GUTP = "M222,206 C370,82 630,92 734,318"


def shrimp(sid, cut=False):
    knife = (
        f'<path class="knife" d="{GUTP}" fill="none" stroke="#eef4f9" stroke-width="5" stroke-dasharray="14 12" />'
        if cut
        else ""
    )
    return f"""
<div class="card pop shr" id="{sid}" data-in="{{first}}:0">
<svg viewBox="0 0 880 490">
 <path d="M150,230 C80,170 40,150 10,140" stroke="#c9967a" stroke-width="4" fill="none" />
 <path d="M150,240 C90,230 50,250 14,270" stroke="#c9967a" stroke-width="4" fill="none" />
 <g stroke="#c9967a" stroke-width="6" stroke-linecap="round">
  <line x1="260" y1="300" x2="240" y2="370" /><line x1="320" y1="270" x2="310" y2="345" />
  <line x1="390" y1="250" x2="390" y2="325" /><line x1="460" y1="245" x2="470" y2="320" /><line x1="530" y1="255" x2="550" y2="325" />
 </g>
 <path d="{BODYP}" stroke="#e8bfa3" stroke-width="128" stroke-linecap="round" fill="none" />
 <path d="{BODYP}" stroke="#d9a383" stroke-width="128" stroke-dasharray="3 62" stroke-dashoffset="-90" fill="none" />
 <ellipse cx="200" cy="248" rx="135" ry="82" fill="#e8bfa3" transform="rotate(-20 200 248)" />
 <path d="M95,215 L18,168 L100,245 Z" fill="#d9a383" />
 <path d="M150,300 C200,270 260,250 310,200" stroke="#d9a383" stroke-width="4" fill="none" />
 <circle cx="118" cy="228" r="15" fill="#1d1d1d" />
 <g fill="#d9a383"><ellipse cx="672" cy="400" rx="24" ry="62" transform="rotate(30 672 400)" /><ellipse cx="712" cy="408" rx="24" ry="64" /><ellipse cx="752" cy="396" rx="24" ry="62" transform="rotate(-30 752 396)" /></g>
 <path class="gut" d="{GUTP}" stroke="#3b2a20" stroke-width="12" stroke-linecap="round" fill="none" />
 {knife}
</svg>
<div class="note glab">← 背上這條</div>
</div>"""


BODY = {
    "ask": polar("ap", "peeled", "示意照片")
    + """
<div class="card pop" id="qc" data-in="c01:0"><div class="q1">剝蝦時背上那條黑線</div><div class="q2">要不要<i>挑</i>？</div></div>""",
    "gut": shrimp("gs")
    + """
<div class="card pop" id="gt" data-in="c02:1.0"><div class="no">不是<s>血管</s></div><div class="yes">是蝦的<i>腸子</i></div></div>""",
    "sand": polar("sp", "sand", "示意照片")
    + """
<div class="card pop" id="sk" data-in="c03:0.6">裡面可能有<i>還沒排掉的東西</i><br>吃起來會沙沙的</div>""",
    "clean": """
<div class="abs pop" id="cq" data-in="c09:0">為什麼有些蝦線很淡？</div>
<div class="card pop" id="cl" data-in="c10:0">
 <div class="crow" id="cr1"><div class="t">腸子裡裝得多</div><div class="line" id="ln1"></div><div class="r">蝦線<i>明顯</i></div></div>
 <div class="crow pop" id="cr2" data-in="c10:3.4"><div class="t">裡面比較空</div><div class="line" id="ln2"></div><div class="r">可能<i>比較淡、不明顯</i></div></div>
</div>""",
    "why": """
<div class="abs pop" id="wt" data-in="c04:0">挑掉，主要是為了——</div>
<div class="chip pop" id="w1" data-in="c04:0.9"><span class="ck">✓</span>口感（不會沙沙的）</div>
<div class="chip pop" id="w2" data-in="c04:2.0"><span class="ck">✓</span>好看</div>
<div class="abs pop" id="wn" data-in="c04:3.6">線明顯、或在意口感，就挑掉</div>""",
    "safe": """
<div class="card pop" id="sf" data-in="c05:0">
 <div id="sfl">安全看的是——</div>
 <div class="row" id="ra"><div class="t">沒挑到蝦線</div><div class="r">→ <i>通常不用緊張</i></div></div>
 <div class="row" id="rb"><div class="t">真正要顧的是</div><div class="r"><i>冰好・生熟分開・煮熟</i></div></div>
 <div id="rc">煮到蝦肉結實、不透明｜聞到怪味就別吃</div>
 <div class="seal" id="cook">煮熟</div>
</div>""",
    "how": shrimp("hs", cut=True)
    + """
<div class="card pop" id="ht" data-in="c07:0.4">
 <div class="hs">① 剝好殼</div><div class="hs">② 沿著背<i>淺淺劃一刀</i></div><div class="hs">③ 刀尖一挑</div>
</div>""",
    "end": polar("ep", "whole", "示意照片")
    + """
<div class="card pop" id="ew" data-in="c08:1.2">挑黑線，是為了<i>口感</i><br>安全，靠<b>冰好、煮熟</b></div>
<div class="abs" id="src">資料：NC State Extension／N.C. Sea Grant・Aquaculture Stewardship Council・U.S. FDA<br>照片：Wikimedia Commons，非實際販售商品</div>""",
}

CUSTOM = [
    'tl.fromTo("#gs .gut", {strokeDasharray:"0 900"}, {strokeDasharray:"900 0", duration:1.2, ease:"power1.inOut"}, {c02}+0.2);',
    'tl.set("#ra, #rb, #rc, #cook", {autoAlpha:0}, {c05});',
    'tl.fromTo("#ra", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c05}+1.6);',
    'tl.fromTo("#rb", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c06}+0.4);',
    'tl.fromTo("#cook", {autoAlpha:0, scale:1.7}, {autoAlpha:1, scale:1, duration:0.35, ease:"power3.in"}, {c06}+3.0);',
    'tl.fromTo("#rc", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c06}+4.0);',
    'tl.fromTo("#hs .knife", {strokeDashoffset:600, autoAlpha:0}, {strokeDashoffset:0, autoAlpha:1, duration:1.2, ease:"none"}, {c07}+1.6);',
    'tl.to("#hs .gut", {y:-70, autoAlpha:0, duration:0.8, ease:"power2.in"}, {c07}+3.4);',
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
<title>蝦背黑線要不要挑</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="home01" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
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
window.__timelines["home01"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
