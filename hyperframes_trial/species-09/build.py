"""海鮮冷知識：你吃的蝦蛄有個拳王親戚。版型沿用 species-08，場景內容在 parts.py。

旁白與字幕共用 lines.json：[key, 餵 TTS 的字, 字幕]。音檔在 audio/<key>.wav（不進公開 repo）。事實與禁區見 事實表.md。
"""

import json
import os
import re
import wave

import parts as P

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = 0.35
LEAD = 0.15
TAIL = 1.8

CSS = """
@font-face { font-family: "PingFang TC"; src: local("PingFang TC"); }
:root { --bg-top:#0a2236; --bg-bottom:#04101b; --card:rgba(14,38,56,.85); --ink:#eef4f9; --dim:#86a0b4; --line:#2f5c78;
  --gold:#e3b766; --teal:#7fd1c7; --coral:#ef8a5e; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:var(--bg-bottom); }
body { font-family:"PingFang TC",sans-serif; font-weight:600; color:var(--ink); -webkit-font-smoothing:antialiased; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; }
.clip { position:absolute; inset:0; }
#bg { background:linear-gradient(180deg, var(--bg-top) 0%, var(--bg-bottom) 100%); }
#bg .ray { position:absolute; top:-200px; width:180px; height:1500px; background:linear-gradient(180deg, rgba(127,209,199,.10), rgba(127,209,199,0));
  transform-origin:50% 0; filter:blur(6px); }
.abs { position:absolute; }
#head { position:absolute; left:0; right:0; top:96px; text-align:center; font-size:44px; color:var(--gold); letter-spacing:.08em; }
#foot { position:absolute; left:0; right:0; top:1836px; text-align:center; font-size:34px; color:var(--dim); letter-spacing:.14em; }
.sub { position:absolute; left:50px; right:50px; top:1450px; display:flex; justify-content:center; align-items:flex-start; }
.sub span { background:rgba(4,14,24,.85); border:1px solid var(--line); border-radius:14px; padding:16px 28px; font-size:46px; line-height:1.4;
  text-align:center; color:var(--ink); }
.vclip { position:absolute; left:60px; top:210px; width:960px; height:540px; object-fit:cover; border-radius:20px; }
.frame { position:absolute; left:56px; top:206px; width:968px; height:548px; border:4px solid rgba(127,209,199,.85); border-radius:24px;
  box-shadow:0 0 32px rgba(127,209,199,.3); }
.badge { position:absolute; left:84px; top:230px; font-size:30px; padding:4px 16px; border-radius:10px; background:rgba(4,14,24,.78); color:var(--teal); }
.big { position:absolute; left:0; right:0; text-align:center; font-size:76px; font-weight:900; white-space:nowrap; }
.big i { font-style:normal; color:var(--gold); }
.mid { position:absolute; left:0; right:0; text-align:center; font-size:52px; white-space:nowrap; }
.mid i { font-style:normal; color:var(--teal); }
.tag { position:absolute; font-size:36px; color:var(--ink); background:rgba(4,14,24,.8); border:2px solid var(--teal); border-radius:12px;
  padding:6px 18px; white-space:nowrap; }
.tag.gold { border-color:var(--gold); }
.lbl { position:absolute; font-size:40px; white-space:nowrap; }
#src { position:absolute; left:30px; right:30px; top:1690px; text-align:center; font-size:21px; color:var(--dim); font-weight:400; line-height:1.5; }

.study { position:absolute; inset:200px 48px auto; height:1150px; border:1px solid #31566c; border-radius:38px;
  background:radial-gradient(ellipse at 44% 42%,#194457 0%,#102c40 53%,#091c2d 100%); overflow:hidden; }
.study-title { position:absolute; inset:56px 44px auto; font-size:84px; line-height:1.12; letter-spacing:.03em; }
.study-note { position:absolute; inset:auto 44px 66px; font-size:58px; line-height:1.2; color:var(--teal); font-weight:800; }
.study-label { position:absolute; font-size:43px; font-weight:800; color:var(--gold); }
.study svg { display:block; position:absolute; width:100%; height:auto; overflow:visible; }
.study .current { left:8%; width:84%; }
.study .water { stroke-dasharray:24 15; }
.study .compare { position:absolute; left:44px; font-size:44px; font-weight:800; }
"""

def study_card(title, art, note=""):
    return f'<div class="study"><div class="study-title">{title}</div>{art}{note}</div>'


BODY = P.body(study_card)


def dur(key):
    with wave.open(os.path.join(HERE, "audio", f"{key}.wav")) as w:
        return w.getnframes() / w.getframerate()


def main():
    lines = {k: sub for k, _, sub in json.load(open(os.path.join(HERE, "lines.json")))}
    t, starts, ends, audio, scene_t = 0.0, {}, {}, [], []
    for _, keys in P.SCENES:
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

    html, tl, vids, n = [], [], [], 0
    for i, (sid, keys) in enumerate(P.SCENES):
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
        if sid in P.VIDEOS:
            f, off = P.VIDEOS[sid]
            vids.append(
                f'<video class="clip vclip" id="v-{sid}" src="assets/{f}.mp4" muted data-volume="0" '
                f'data-start="{s0:.2f}" data-duration="{s1 - s0:.2f}" data-track-index="{i + 12}"></video>'
            )
        if i < len(P.SCENES) - 1:
            tl.append(
                f'tl.to("#in-{sid}", {{opacity:0, duration:0.25, ease:"power1.in"}}, {s1 - 0.25:.2f});'
            )
            tl.append(f'tl.set("#in-{sid}", {{opacity:0}}, {s1:.2f});')

    for c in P.CUSTOM:
        tl.append(re.sub(r"\{(c\d\d)\}", lambda m: f"{starts[m.group(1)]:.2f}", c))

    subs = [
        f'<div class="sub clip" data-start="{starts[k]:.2f}" data-duration="{ends[k] - starts[k] + GAP:.2f}" '
        f'data-track-index="20"><span>{sub.replace("|", "<br>")}</span></div>'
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
<title>{P.TITLE}</title>
<script src="vendor/gsap.min.js"></script>
<style>{CSS}{P.EXTRA_CSS}</style>
</head>
<body>
<div id="root" data-composition-id="{P.COMP}" data-start="0" data-duration="{total}" data-fps="24" data-width="1080" data-height="1920">
<div id="bg" class="clip" data-start="0" data-duration="{total}" data-track-index="0">{rays}</div>
<div class="clip" data-start="0" data-duration="{total}" data-track-index="1"><div id="head">海鮮冷知識</div><div id="foot">連老闆 · 產地到餐桌</div></div>
{nl.join(vids)}
{nl.join(html)}
{nl.join(subs)}
{nl.join(audio)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{nl.join(tl)}
window.__timelines["{P.COMP}"] = tl;
</script>
</body>
</html>
"""
    open(os.path.join(HERE, "index.html"), "w").write(page)
    print(f"index.html  {total}s  {len(lines)} 句")


if __name__ == "__main__":
    main()
