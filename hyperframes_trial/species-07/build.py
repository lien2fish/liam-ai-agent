"""海鮮冷知識：比目魚的眼睛會搬家（Claude 版）：依旁白長度排時間軸，產生 index.html。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。
呈現：一條比目魚的成長紀錄。全程 SVG 動畫、不用照片（2026-11-20 與 Codex 比較賽條件）。
事實與禁區見 事實表.md：⛔ 不畫眼睛越過頭頂的路徑、不寫天數體長、不寫左鮃右鰈。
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
    ("baby", ["c02", "c03"]),
    ("move", ["c04", "c05"]),
    ("hormone", ["c06", "c07"]),
    ("settle", ["c08", "c09"]),
    ("side", ["c10"]),
    ("end", ["c11"]),
]

CSS = """
@font-face { font-family: "PingFang TC"; src: local("PingFang TC"); }
:root { --bg-top:#0b2233; --bg-bottom:#05121d; --card:rgba(14,38,56,.85); --ink:#eef4f9; --dim:#86a0b4; --line:#2f5c78;
  --gold:#e3b766; --coral:#ef8a5e; --teal:#7fd1c7; --sand:#c9a46b; --red:#e8604a; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:var(--bg-bottom); }
body { font-family:"PingFang TC",sans-serif; font-weight:600; color:var(--ink); -webkit-font-smoothing:antialiased; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; }
.clip { position:absolute; inset:0; }
#bg { background:linear-gradient(180deg, var(--bg-top) 0%, var(--bg-bottom) 100%); }
#bg .ray { position:absolute; top:-200px; width:180px; height:1500px; background:linear-gradient(180deg, rgba(127,209,199,.10), rgba(127,209,199,0));
  transform-origin:50% 0; filter:blur(6px); }
.abs { position:absolute; }
.card { position:absolute; background:var(--card); border:2px solid var(--line); border-radius:24px; box-shadow:0 18px 40px rgba(0,0,0,.45); }
#head { position:absolute; left:0; right:0; top:96px; text-align:center; font-size:44px; color:var(--gold); letter-spacing:.08em; }
#foot { position:absolute; left:0; right:0; top:1836px; text-align:center; font-size:34px; color:var(--dim); letter-spacing:.14em; }
.sub { position:absolute; left:50px; right:50px; top:1450px; display:flex; justify-content:center; align-items:flex-start; }
.sub span { background:rgba(4,14,24,.85); border:1px solid var(--line); border-radius:14px; padding:16px 28px; font-size:46px; line-height:1.4;
  text-align:center; color:var(--ink); }

/* 成長進度軸 */
#axis { position:absolute; left:110px; top:196px; width:860px; height:90px; }
#axis .rail { position:absolute; left:30px; right:30px; top:28px; height:6px; border-radius:3px; background:#24465c; }
#axis .fill { position:absolute; left:30px; top:28px; height:6px; width:0; border-radius:3px; background:var(--teal); }
#axis .st { position:absolute; top:16px; width:30px; height:30px; margin-left:-15px; border-radius:50%; background:#24465c; border:4px solid #0b2233; }
#axis .lb { position:absolute; top:58px; width:220px; margin-left:-110px; text-align:center; font-size:30px; color:var(--dim); }
#axis .lb.on { color:var(--teal); }
#axis .knob { position:absolute; top:10px; width:42px; height:42px; margin-left:-21px; border-radius:50%; background:var(--teal);
  box-shadow:0 0 22px rgba(127,209,199,.8); }

.big { position:absolute; left:0; right:0; text-align:center; font-size:76px; font-weight:900; white-space:nowrap; }
.big i { font-style:normal; color:var(--gold); }
.mid { position:absolute; left:0; right:0; text-align:center; font-size:50px; white-space:nowrap; }
.mid i { font-style:normal; color:var(--teal); }
.tag { position:absolute; font-size:34px; color:var(--ink); background:rgba(4,14,24,.8); border:2px solid var(--teal); border-radius:12px;
  padding:6px 18px; white-space:nowrap; }
.tag.coral { border-color:var(--coral); }
.ring { position:absolute; border:5px solid var(--gold); border-radius:50%; }

/* 正面小框 */
#front { left:640px; top:340px; width:340px; height:400px; }
#front .ft { position:absolute; left:0; right:0; top:22px; text-align:center; font-size:30px; color:var(--dim); }
#front .cnt { position:absolute; left:0; right:0; bottom:22px; text-align:center; font-size:40px; }
#front .cnt b { color:var(--gold); }

/* 搬家進度 */
#prog, #prog2 { left:110px; top:1080px; width:860px; height:190px; }
#prog .pt, #prog2 .pt { position:absolute; left:40px; top:28px; font-size:38px; color:var(--dim); }
#prog .pv, #prog2 .pv { position:absolute; right:40px; top:28px; font-size:38px; color:var(--teal); }
#prog .bar, #prog2 .bar { position:absolute; left:40px; right:40px; top:110px; height:34px; border-radius:17px; background:#1b3a4e; overflow:hidden; }
#prog .bf, #prog2 .bf { position:absolute; left:0; top:0; bottom:0; width:0; border-radius:17px; background:linear-gradient(90deg, #4fb3a8, var(--teal)); }
#prog .stop, #prog2 .stop { position:absolute; left:50%; top:96px; width:8px; height:62px; margin-left:-4px; background:var(--red); border-radius:4px; }

/* 激素開關 */
#sw { left:110px; top:330px; width:860px; height:220px; }
#sw .nm { position:absolute; left:50px; top:40px; font-size:46px; }
#sw .nm small { display:block; font-size:30px; color:var(--dim); margin-top:10px; font-weight:400; }
#sw .tg { position:absolute; right:60px; top:62px; width:200px; height:96px; border-radius:48px; background:#33515f; }
#sw .kn { position:absolute; left:8px; top:8px; width:80px; height:80px; border-radius:50%; background:#d8e3ea; }
#sw .st2 { position:absolute; right:60px; top:166px; width:200px; text-align:center; font-size:30px; color:var(--dim); }
.pt2 { position:absolute; width:22px; height:22px; border-radius:50%; background:var(--gold); box-shadow:0 0 14px rgba(227,183,102,.9); }

/* 水底 */
#seabed { position:absolute; left:0; right:0; top:1000px; height:420px; background:linear-gradient(180deg, #8a7048 0%, #5d4a2f 100%); }
#seabed::before { content:""; position:absolute; left:0; right:0; top:-14px; height:28px; border-radius:50%;
  background:repeating-radial-gradient(circle at 20px 14px, #9b7f55 0 10px, #8a7048 10px 22px); opacity:.8; }
.flip { position:absolute; top:520px; width:440px; height:560px; }
#fA { left:60px; } #fB { left:580px; }
.flip .ft2 { position:absolute; left:0; right:0; bottom:26px; text-align:center; font-size:40px; }
#src { position:absolute; left:30px; right:30px; top:1730px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }
"""


def eye(cx, cy, r=20, cls="", eid=""):
    i = f' id="{eid}"' if eid else ""
    return (
        f'<g class="{cls}"{i}><circle cx="{cx}" cy="{cy}" r="{r}" fill="#f6f1e6" stroke="#1b2a35" stroke-width="4"/>'
        f'<circle cx="{cx - r * 0.2:.1f}" cy="{cy:.1f}" r="{r * 0.5:.1f}" fill="#16222b"/></g>'
    )


def fish_side(fid, w=700):
    """側面小魚（頭朝左）。近側眼實線；另一側的眼睛先用虛線表示，搬家後移到近側變實線。"""
    return f"""
<svg id="{fid}" class="abs" width="{w}" height="{w * 0.5:.0f}" viewBox="0 0 600 300" style="overflow:visible">
 <g class="body">
  <path d="M70,150 C120,70 350,58 470,138 L556,84 L536,150 L556,216 L470,162 C350,242 120,230 70,150 Z" fill="#9fc6d6" fill-opacity=".85" stroke="#d9eef5" stroke-width="4"/>
  <path d="M200,92 C260,40 360,48 420,100" fill="none" stroke="#d9eef5" stroke-width="4" opacity=".7"/>
  <path d="M200,208 C260,256 360,250 420,198" fill="none" stroke="#d9eef5" stroke-width="4" opacity=".7"/>
 </g>
 {eye(140, 140, 20, "near")}
 <g class="far">
  <circle cx="150" cy="168" r="20" fill="none" stroke="#f6f1e6" stroke-width="4" stroke-dasharray="7 6"/>
  <g class="farsolid" opacity="0">{eye(150, 168, 20)}</g>
 </g>
</svg>"""


def fish_top(fid, x, y, w=620, flip=False, eyes=True, light=False, label=""):
    """成魚俯視（躺在水底）。eyes=False 為底面。"""
    body = "#efe6d6" if light else "#8d6c43"
    fringe = "#e2d6c0" if light else "#a6855a"
    spots = (
        ""
        if light
        else "".join(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#5e4528" opacity=".7"/>'
            for cx, cy, r in [
                (250, 150, 14),
                (320, 230, 18),
                (390, 160, 12),
                (300, 300, 13),
                (420, 250, 16),
                (220, 250, 11),
                (360, 110, 10),
                (460, 190, 9),
                (270, 200, 9),
            ]
        )
    )
    eyes_svg = (eye(150, 160, 19) + eye(178, 122, 19)) if eyes else ""
    tf = ' transform="translate(600,0) scale(-1,1)"' if flip else ""
    return f"""
<svg id="{fid}" class="abs" style="left:{x}px; top:{y}px; overflow:visible" width="{w}" height="{w * 0.62:.0f}" viewBox="0 0 600 372">
 <g{tf}>
  <path d="M500,186 L590,120 L575,186 L590,252 Z" fill="{fringe}"/>
  <ellipse cx="300" cy="186" rx="250" ry="160" fill="{fringe}"/>
  <ellipse cx="300" cy="186" rx="222" ry="134" fill="{body}"/>
  {spots}{eyes_svg}
 </g>
</svg>"""


AXIS_POS = [0.0, 0.5, 1.0]
AXIS = (
    '<div id="axis"><div class="rail"></div><div class="fill"></div>'
    + "".join(
        f'<div class="st" style="left:{30 + p * 800:.0f}px"></div>' for p in AXIS_POS
    )
    + "".join(
        f'<div class="lb" id="al{i}" style="left:{30 + p * 800:.0f}px">{t}</div>'
        for i, (p, t) in enumerate(zip(AXIS_POS, ["剛孵出來", "頭部改造", "水底生活"]))
    )
    + '<div class="knob"></div></div>'
)

PARTICLES = "".join(
    f'<div class="pt2" id="p{i}" style="left:{780 - i * 30}px; top:{480 + (i % 3) * 18}px; opacity:0"></div>'
    for i in range(7)
)

BODY = {
    "ask": fish_top("fAsk", 230, 470, 620)
    + """
<div class="ring" id="rA" style="left:290px; top:520px; width:150px; height:150px;"></div>
<div class="big" id="askT" style="top:1060px;">兩隻眼睛<i>都在同一邊</i>？</div>""",
    "baby": fish_side("fBaby", 640).replace(
        'class="abs"', 'class="abs" style="left:40px; top:470px;"'
    )
    + """
<div class="card" id="front" data-in="c03:0.3">
 <div class="ft">從正面看</div>
 <svg class="abs" style="left:70px; top:90px" width="200" height="200" viewBox="0 0 200 200">
  <ellipse cx="100" cy="100" rx="62" ry="86" fill="#9fc6d6" fill-opacity=".85" stroke="#d9eef5" stroke-width="4"/>
  <circle id="feL" cx="38" cy="86" r="18" fill="#f6f1e6" stroke="#1b2a35" stroke-width="4"/>
  <circle id="feR" cx="162" cy="86" r="18" fill="#f6f1e6" stroke="#1b2a35" stroke-width="4"/>
 </svg>
 <div class="cnt">左 <b id="nL">1</b>　右 <b id="nR">1</b></div>
</div>
<div class="tag" id="tFar" style="left:110px; top:860px;" data-in="c03:1.2">虛線＝另一側的眼睛</div>
<div class="mid" id="babyT" style="top:1120px;" data-in="c03:2.4">跟一般的魚一樣，<i>左右各一隻</i></div>""",
    "move": fish_side("fMove", 640).replace(
        'class="abs"', 'class="abs" style="left:40px; top:430px;"'
    )
    + """
<div class="tag coral" id="tMove" style="left:110px; top:350px;" data-in="c04:0.3">頭部改造中</div>
<div class="card" id="prog" data-in="c05:0">
 <div class="pt">眼睛搬家進度</div><div class="pv" id="pv">0%</div>
 <div class="bar"><div class="bf"></div></div>
</div>""",
    "hormone": """
<div class="card" id="sw" data-in="c06:0">
 <div class="nm">甲狀腺激素<small>帶動這場改造</small></div>
 <div class="tg"><div class="kn"></div></div>
 <div class="st2" id="swS">開</div>
</div>"""
    + PARTICLES
    + fish_side("fHor", 560).replace(
        'class="abs"', 'class="abs" style="left:260px; top:640px;"'
    )
    + """
<div class="card" id="prog2" data-in="c06:1.0" style="top:1110px;">
 <div class="pt">眼睛搬家進度</div><div class="pv" id="pv2">0%</div>
 <div class="bar"><div class="bf" id="bf2"></div></div>
 <div class="stop" id="stopM" style="opacity:0"></div>
</div>
<div class="tag coral" id="tStop" style="left:330px; top:1000px; opacity:0">抑制激素 → 沒辦法搬完整</div>""",
    "settle": """
<div id="seabed"></div>"""
    + fish_top("fSet", 230, 380, 620)
    + """
<div class="tag" id="tDown" style="left:300px; top:1080px;" data-in="c08:2.6">沒有眼睛的那一面 ↓ 貼著水底</div>
<div class="card flip" id="fA" data-in="c09:0"><div class="ft2">有眼睛的那面：<b style="color:var(--gold)">較深</b></div>FA</div>
<div class="card flip" id="fB" data-in="c09:2.6"><div class="ft2">底下那面：<b style="color:var(--teal)">較淡</b></div>FB</div>""",
    "side": fish_top("fL", 60, 520, 440)
    + fish_top("fR", 580, 520, 440, flip=True)
    + """
<div class="mid" style="top:860px;"><span style="display:inline-block; width:440px;">眼睛在左邊</span><span style="display:inline-block; width:80px;"></span><span style="display:inline-block; width:440px;">眼睛在右邊</span></div>
<div class="big" id="sideT" style="top:1060px; font-size:66px;" data-in="c10:2.2">通常跟<i>種類</i>有關</div>""",
    "end": fish_top("fEnd", 230, 440, 620)
    + """
<div class="big" id="endT" style="top:1010px;" data-in="c11:2.4">小時候<i>搬過家</i></div>
<div id="src">資料：NOAA SWFSC 1984・Communications Biology 2024・Scientific Reports 2018・Nature Genetics 2017・Britannica<br>全片為示意動畫</div>""",
}
BODY["settle"] = (
    BODY["settle"]
    .replace(
        "FA",
        fish_top("fa", 30, 60, 380).replace('class="abs"', 'class="abs"'),
    )
    .replace("FB", fish_top("fb", 30, 60, 380, flip=True, eyes=False, light=True))
)

CUSTOM = [
    # 成長軸：剛孵出來 → 頭部改造 → 水底生活
    'tl.set("#axis .knob", {left:30}, 0); tl.set("#axis .fill", {width:0}, 0);',
    'tl.fromTo("#axis", {autoAlpha:0}, {autoAlpha:1, duration:0.4}, {c02});',
    'tl.to("#al0", {color:"#7fd1c7", duration:0.3}, {c02}+0.3);',
    'tl.to("#axis .knob", {left:430, duration:1.0, ease:"power2.inOut"}, {c04});',
    'tl.to("#axis .fill", {width:400, duration:1.0, ease:"power2.inOut"}, {c04});',
    'tl.to("#al1", {color:"#7fd1c7", duration:0.3}, {c04}+0.8);',
    'tl.to("#axis .knob", {left:830, duration:1.0, ease:"power2.inOut"}, {c08});',
    'tl.to("#axis .fill", {width:800, duration:1.0, ease:"power2.inOut"}, {c08});',
    'tl.to("#al2", {color:"#7fd1c7", duration:0.3}, {c08}+0.8);',
    'tl.to("#axis", {autoAlpha:0, duration:0.3}, {c10}-0.3);',
    # 開場：圈出兩隻眼睛
    'tl.fromTo("#rA", {scale:0.6, autoAlpha:0}, {scale:1, autoAlpha:1, duration:0.5, ease:"back.out(2)"}, {c01}+0.8);',
    'tl.to("#rA", {scale:1.12, duration:0.5, yoyo:true, repeat:3, ease:"sine.inOut"}, {c01}+1.4);',
    'tl.fromTo("#askT", {autoAlpha:0, y:30}, {autoAlpha:1, y:0, duration:0.5}, {c01}+1.6);',
    'tl.fromTo("#fAsk", {y:0}, {y:-10, duration:2, yoyo:true, repeat:1, ease:"sine.inOut"}, {c01});',
    # 小魚游動
    'tl.fromTo("#fBaby", {x:120, autoAlpha:0}, {x:0, autoAlpha:1, duration:1.0, ease:"power2.out"}, {c02});',
    'tl.to("#fBaby", {y:-16, duration:1.2, yoyo:true, repeat:5, ease:"sine.inOut"}, {c02}+1.0);',
    'tl.fromTo("#fBaby .far", {autoAlpha:0}, {autoAlpha:1, duration:0.5}, {c03}+1.0);',
    # 搬家：另一側的眼睛從虛線位置移到近側上方，變實線；身體變高變扁
    'tl.to("#fMove .body", {scaleY:1.28, transformOrigin:"50% 50%", duration:2.2, ease:"sine.inOut"}, {c04}+0.4);',
    'tl.to("#fMove .far", {x:32, y:-76, duration:2.6, ease:"power1.inOut"}, {c05}+0.4);',
    'tl.to("#fMove .far circle", {strokeDasharray:"0 0", duration:0.1}, {c05}+2.9);',
    'tl.to("#fMove .farsolid", {opacity:1, duration:0.5}, {c05}+2.6);',
    'tl.to("#prog .bf", {width:"100%", duration:2.8, ease:"power1.inOut"}, {c05}+0.3);',
    'tl.to({v:0}, {v:100, duration:2.8, ease:"power1.inOut", onUpdate:function(){var e=document.getElementById("pv"); if(e) e.textContent=Math.round(this.targets()[0].v)+"%";}}, {c05}+0.3);',
    # 激素：開 → 粒子流入、進度跑；c07 關 → 進度停在一半
    'tl.set("#sw .tg", {background:"#2f8f84"}, {c06}); tl.set("#sw .kn", {x:104}, {c06});',
    'tl.fromTo(".pt2", {autoAlpha:0, x:0, y:0}, {autoAlpha:1, x:-260, y:280, duration:1.4, ease:"power1.in", stagger:0.18, repeat:1}, {c06}+0.4);',
    'tl.to("#fHor .far", {x:16, y:-38, duration:1.4, ease:"power1.inOut"}, {c06}+1.6);',
    'tl.to("#bf2", {width:"40%", duration:1.4, ease:"power1.inOut"}, {c06}+1.6);',
    'tl.to({v:0}, {v:40, duration:1.4, ease:"power1.inOut", onUpdate:function(){var e=document.getElementById("pv2"); if(e) e.textContent=Math.round(this.targets()[0].v)+"%";}}, {c06}+1.6);',
    'tl.to("#sw .kn", {x:0, duration:0.35}, {c07}+0.6); tl.to("#sw .tg", {background:"#5a3a36", duration:0.35}, {c07}+0.6);',
    'tl.call(function(){var e=document.getElementById("swS"); if(e) e.textContent="抑制";}, null, {c07}+0.6);',
    'tl.to("#bf2", {width:"50%", duration:1.0, ease:"power2.out"}, {c07}+1.0);',
    'tl.to({v:40}, {v:50, duration:1.0, ease:"power2.out", onUpdate:function(){var e=document.getElementById("pv2"); if(e) e.textContent=Math.round(this.targets()[0].v)+"%";}}, {c07}+1.0);',
    'tl.to("#fHor .far", {x:22, y:-50, duration:1.0, ease:"power2.out"}, {c07}+1.0);',
    'tl.fromTo("#stopM", {opacity:0, scaleY:0.2}, {opacity:1, scaleY:1, duration:0.3}, {c07}+2.2);',
    'tl.fromTo("#tStop", {opacity:0, y:20}, {opacity:1, y:0, duration:0.4}, {c07}+2.4);',
    # 水底：魚沉下來
    'tl.fromTo("#fSet", {y:-220, rotation:-8}, {y:0, rotation:0, duration:1.6, ease:"power2.out"}, {c08}+0.3);',
    'tl.to("#fSet, #tDown", {autoAlpha:0, duration:0.35}, {c09}-0.1);',
    # 兩種方向
    'tl.fromTo("#fL", {x:-60, autoAlpha:0}, {x:0, autoAlpha:1, duration:0.6}, {c10}+0.2);',
    'tl.fromTo("#fR", {x:60, autoAlpha:0}, {x:0, autoAlpha:1, duration:0.6}, {c10}+0.5);',
    # 結尾
    'tl.fromTo("#fEnd", {scale:0.9, autoAlpha:0}, {scale:1, autoAlpha:1, duration:0.6}, {c11});',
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
        body = BODY[sid]

        def tag(m):
            nonlocal n
            n += 1
            k, off = m.group(2).split(":")
            at = starts[k] + float(off)
            sel = f'[data-anim=\\"{n}\\"]'
            tl.append(
                f'tl.fromTo("{sel}", {{autoAlpha:0, y:30}}, {{autoAlpha:1, y:0, duration:0.5, ease:"power2.out"}}, {at:.2f});'
            )
            return f'{m.group(1)}data-anim="{n}"'

        body = re.sub(r'(<\w+[^>]*?)data-in="([^"]+)"', tag, body)
        html.append(
            f'<section id="sc-{sid}" class="clip" data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" data-track-index="{i + 3}">'
            f'<div class="clip" id="in-{sid}">{body}</div></section>'
        )
        if i < len(SCENES) - 1:
            tl.append(
                f'tl.to("#in-{sid}", {{opacity:0, duration:0.25, ease:"power1.in"}}, {s1 - 0.25:.2f});'
            )
            tl.append(f'tl.set("#in-{sid}", {{opacity:0}}, {s1:.2f});')

    for c in CUSTOM:
        tl.append(re.sub(r"\{(c\d\d)\}", lambda m: f"{starts[m.group(1)]:.2f}", c))

    subs = [
        f'<div class="sub clip" data-start="{starts[k]:.2f}" data-duration="{ends[k] - starts[k] + GAP:.2f}" '
        f'data-track-index="20"><span>{sub}</span></div>'
        for k, sub in lines.items()
    ]
    rays = "".join(
        f'<div class="ray" style="left:{x}px; transform:rotate({r}deg)"></div>'
        for x, r in [(120, 12), (420, 4), (760, -8)]
    )
    nl = "\n"
    page = f"""<!doctype html>
<html lang="zh-Hant" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>比目魚的眼睛會搬家</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="species07" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0">{rays}</div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="1"><div id="head">海鮮冷知識</div><div id="foot">連老闆 · 產地到餐桌</div></div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="2">{AXIS}</div>
{nl.join(html)}
{nl.join(subs)}
{nl.join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{nl.join(tl)}
window.__timelines["species07"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
