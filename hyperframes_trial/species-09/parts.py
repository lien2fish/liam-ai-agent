"""species-09 的場景內容：蝦蛄有個拳王親戚。build.py 會把這些套進 species-08 的版型。"""

TITLE = "你吃的蝦蛄有個拳王親戚"
COMP = "species09"

SCENES = [
    ("ask", ["c01"]),
    ("peacock", ["c02"]),
    ("punch", ["c03"]),
    ("bubble", ["c04"]),
    ("shell", ["c05"]),
    ("ours", ["c06"]),
    ("spear", ["c07"]),
    ("end", ["c08"]),
]
VIDEOS = {"ask": ("rp_a", 0.0), "peacock": ("rp_b", 0.0)}

EXTRA_CSS = """
.photo { position:absolute; left:60px; top:210px; width:960px; height:640px; object-fit:cover; border-radius:20px; }
.pframe { position:absolute; left:56px; top:206px; width:968px; height:648px; border:4px solid rgba(127,209,199,.85); border-radius:24px; }
.study svg.stage { left:4%; width:92%; }
.slow { position:absolute; right:44px; top:70px; font-size:34px; padding:4px 16px; border-radius:10px; background:rgba(239,138,94,.18);
  border:2px solid var(--coral); color:var(--coral); }
"""

SMASHER = """
<svg id="{id}" class="stage" style="top:{top}px" viewBox="100 170 620 300">
 <g id="{id}-snail">
  <circle cx="196" cy="360" r="62" fill="#c9a77a" stroke="#f1dcb8" stroke-width="4"/>
  <path d="M196,360 m-40,0 a40,40 0 1,1 80,0 a28,28 0 1,1 -56,0 a16,16 0 1,1 32,0" fill="none" stroke="#7a5a36" stroke-width="6"/>
  <path class="crack" d="M242,330 L216,352 L230,366 L202,384 L212,402" fill="none" stroke="#1b1208" stroke-width="6" stroke-linecap="round" opacity="0"/>
  <path class="crack" d="M216,352 L186,330 L172,342" fill="none" stroke="#1b1208" stroke-width="5" stroke-linecap="round" opacity="0"/>
 </g>
 <g id="{id}-bub">
  <circle cx="262" cy="330" r="16" fill="rgba(220,245,255,.25)" stroke="#dff6ff" stroke-width="3" opacity="0"/>
  <circle cx="276" cy="380" r="11" fill="rgba(220,245,255,.25)" stroke="#dff6ff" stroke-width="3" opacity="0"/>
  <circle cx="250" cy="396" r="8" fill="rgba(220,245,255,.25)" stroke="#dff6ff" stroke-width="3" opacity="0"/>
  <circle cx="284" cy="312" r="7" fill="rgba(220,245,255,.25)" stroke="#dff6ff" stroke-width="3" opacity="0"/>
  <circle class="flash" cx="258" cy="360" r="34" fill="#fff3c4" opacity="0"/>
 </g>
 <path d="M460,300 C520,280 640,282 760,300 L770,330 C650,350 520,352 460,340 Z" fill="#3f8a4e" stroke="#9fe0a8" stroke-width="3"/>
 <path d="M520,288 L520,346 M570,284 L570,350 M620,284 L620,350 M670,288 L670,348 M720,294 L720,342" stroke="#2a6036" stroke-width="4"/>
 <path d="M760,300 L800,280 L796,318 L800,350 L770,330 Z" fill="#d9573e"/>
 <path d="M400,292 C420,270 460,268 470,296 L470,344 C440,356 410,346 400,330 Z" fill="#4f9a5c" stroke="#9fe0a8" stroke-width="3"/>
 <path d="M412,280 L392,214 M430,276 L420,206" stroke="#7fd1c7" stroke-width="6"/>
 <circle cx="392" cy="206" r="13" fill="#7fd1c7" stroke="#e8fff9" stroke-width="3"/>
 <circle cx="420" cy="198" r="13" fill="#7fd1c7" stroke="#e8fff9" stroke-width="3"/>
 <g class="arm">
  <polygon points="412,322 330,352 324,374 418,342" fill="#ef8a5e" stroke="#ffd0b6" stroke-width="3"/>
  <g class="club">
   <polygon points="334,350 270,350 268,372 330,376" fill="#ef8a5e" stroke="#ffd0b6" stroke-width="3"/>
   <ellipse cx="270" cy="362" rx="22" ry="18" fill="#e3b766" stroke="#fff0c8" stroke-width="3"/>
  </g>
 </g>
 <path class="trail" d="M300,250 Q250,290 252,350" fill="none" stroke="#e3b766" stroke-width="5" stroke-dasharray="10 10" opacity="0"/>
</svg>"""

SPEARER = """
<svg id="spearSvg" class="stage" style="top:300px" viewBox="60 200 640 240">
 <g id="prey">
  <path d="M120,300 C150,280 200,282 220,300 C200,318 150,320 120,300 Z" fill="#b9c9d4" stroke="#eef4f9" stroke-width="3"/>
  <path d="M120,300 L92,284 L96,316 Z" fill="#b9c9d4"/>
  <circle cx="206" cy="296" r="4" fill="#10202d"/>
 </g>
 <path d="M520,300 C580,284 680,286 780,300 L780,330 C680,346 580,346 520,334 Z" fill="#c9b79a" stroke="#efe3cc" stroke-width="3"/>
 <path d="M470,296 C490,276 520,276 528,300 L528,336 C500,346 476,340 470,326 Z" fill="#d4c4a6" stroke="#efe3cc" stroke-width="3"/>
 <g class="sarm">
  <polygon points="480,318 300,318 300,338 484,334" fill="#e8dcc4" stroke="#fff" stroke-width="3"/>
  <path d="M300,318 L304,306 L312,318 L320,306 L328,318 L336,306 L344,318 L352,306 L360,318" fill="#fff" stroke="#fff" stroke-width="2"/>
  <g class="dactyl">
   <polygon points="300,320 196,326 196,334 300,334" fill="#e3b766" stroke="#fff0c8" stroke-width="3"/>
   <path d="M210,334 L214,346 L222,334 L226,346 L234,334 L238,346 L246,334 L250,346 L258,334 L262,346 L270,334 L274,346 L282,334" fill="#fff0c8" stroke="#fff0c8" stroke-width="2"/>
  </g>
 </g>
</svg>"""

VFRAME = '<div class="frame"></div><div class="badge">實拍</div>'
PFRAME = '<div class="pframe"></div><div class="badge">照片</div>'
SLOW = '<div class="slow">示意・慢動作</div>'


def body(study_card):
    return {
        "ask": VFRAME
        + '<div class="big" style="top:880px" data-in="c01:0.3">你吃的<i>蝦蛄</i></div>'
        + '<div class="mid" style="top:1010px" data-in="c01:1.4">有個<i>超會打架</i>的親戚</div>',
        "peacock": VFRAME
        + '<div class="big" style="top:880px" data-in="c02:0.4"><i>雀尾螳螂蝦</i></div>'
        + '<div class="mid" style="top:1010px" data-in="c02:1.8">住在珊瑚礁</div>'
        + '<div class="mid" style="top:1100px" data-in="c02:3.6">前肢像<i>拳頭</i></div>',
        "punch": study_card(
            "出拳",
            SLOW + SMASHER.format(id="sP", top=300),
            '<div class="study-note" data-in="c03:1.6">最快每秒<br>超過 20 公尺</div>',
        ),
        "bubble": study_card(
            "水被打出氣泡",
            SLOW + SMASHER.format(id="sB", top=300),
            '<div class="study-note" data-in="c04:3.2">氣泡破掉，<br>又再撞一次</div>',
        ),
        "shell": study_card(
            "敲破螺殼",
            SMASHER.format(id="sS", top=300),
            '<div class="study-note" data-in="c05:1.4">這一拳敲破硬殼</div>',
        ),
        "ours": '<img class="photo" src="assets/sk.jpg">'
        + PFRAME
        + '<div class="big" style="top:950px" data-in="c06:0.3">我們吃的<i>蝦蛄</i></div>'
        + '<div class="mid" style="top:1080px" data-in="c06:2.2">大多是<i>刺擊型</i></div>',
        "spear": study_card(
            "刺擊型",
            SLOW + SPEARER,
            '<div class="study-note" data-in="c07:2.6">伸出去，<br>夾住、刺住</div>',
        ),
        "end": '<img class="photo" src="assets/sk2.jpg" style="object-position:50% 40%">'
        + PFRAME
        + '<div class="big" style="top:950px" data-in="c08:0.4">下次吃蝦蛄</div>'
        + '<div class="mid" style="top:1080px" data-in="c08:2.0">看看那對<i>帶刺的前肢</i></div>'
        + '<div id="src">實拍：jeff~（CC BY 2.0）；照片：Totti、Rakurakuda（CC BY-SA 4.0），Wikimedia Commons<br>'
        + "資料：Patek et al. 2004 Nature；deVries et al. 2012 J Exp Biol｜動畫為示意</div>",
    }


# 折起＝club 收在 merus 下；出拳＝club 甩向左邊的螺
CUSTOM = [
    'tl.set("#sP .club, #sB .club, #sS .club", {rotation:-150, svgOrigin:"330 362"}, 0);',
    'tl.set("#sP .arm, #sB .arm, #sS .arm", {rotation:12, svgOrigin:"414 330"}, 0);',
    # 出拳：慢動作甩出，畫出軌跡
    'tl.to("#sP .arm", {rotation:-6, svgOrigin:"414 330", duration:1.6, ease:"power2.in"}, {c03}+0.5);',
    'tl.to("#sP .club", {rotation:0, svgOrigin:"330 362", duration:1.6, ease:"power2.in"}, {c03}+0.5);',
    'tl.to("#sP .trail", {opacity:1, duration:0.2}, {c03}+1.2);',
    'tl.to("#sP .trail", {opacity:0, duration:0.6}, {c03}+2.4);',
    # 氣泡：撞擊瞬間冒出、膨脹再塌掉並閃一下
    'tl.to("#sB .arm", {rotation:-6, svgOrigin:"414 330", duration:0.6, ease:"power3.in"}, {c04}+0.3);',
    'tl.to("#sB .club", {rotation:0, svgOrigin:"330 362", duration:0.6, ease:"power3.in"}, {c04}+0.3);',
    'tl.fromTo("#sB-bub circle:not(.flash)", {opacity:0, scale:0.2, transformOrigin:"50% 50%"}, {opacity:1, scale:1.25, duration:0.9, stagger:0.12, ease:"power2.out"}, {c04}+0.95);',
    'tl.to("#sB-bub circle:not(.flash)", {scale:0, duration:0.35, stagger:0.06, ease:"power3.in"}, {c04}+3.0);',
    'tl.fromTo("#sB .flash", {opacity:0, scale:0.4, transformOrigin:"50% 50%"}, {opacity:0.9, scale:1.4, duration:0.18}, {c04}+3.35);',
    'tl.to("#sB .flash", {opacity:0, duration:0.4}, {c04}+3.55);',
    # 敲破螺殼
    'tl.to("#sS .arm", {rotation:-6, svgOrigin:"414 330", duration:0.45, ease:"power3.in"}, {c05}+0.5);',
    'tl.to("#sS .club", {rotation:0, svgOrigin:"330 362", duration:0.45, ease:"power3.in"}, {c05}+0.5);',
    'tl.to("#sS-snail", {x:-8, duration:0.06, yoyo:true, repeat:3}, {c05}+0.95);',
    'tl.to("#sS .crack", {opacity:1, duration:0.15, stagger:0.1}, {c05}+1.0);',
    # 刺擊型：前肢伸出，末節像折刀一樣合上夾住
    'tl.set("#spearSvg .dactyl", {rotation:-110, svgOrigin:"300 327"}, 0);',
    'tl.set("#prey", {y:27}, 0);',
    'tl.to("#prey", {x:95, duration:1.3, ease:"sine.inOut"}, {c07}+0.5);',
    'tl.to("#spearSvg .dactyl", {rotation:0, svgOrigin:"300 327", duration:0.35, ease:"power3.in"}, {c07}+1.9);',
    'tl.to("#spearSvg .sarm, #prey", {x:"+=40", duration:0.7, ease:"power2.out"}, {c07}+2.4);',
]
