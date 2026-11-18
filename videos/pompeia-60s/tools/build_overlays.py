"""Writes compositions/captions.html and compositions/titles.html.
Usage: python3 tools/build_overlays.py"""
import json, html
G = json.load(open("assets/captions.json"))
STROKE = """paint-order: stroke fill; -webkit-text-stroke: 14px #000; text-shadow: 0 8px 0 rgba(0,0,0,.55), 0 14px 28px rgba(0,0,0,.45);"""
# ---------- captions
rows, js = [], []
for i, g in enumerate(G):
    ws = g["words"]; st = round(ws[0]["start"] - 0.06, 3)
    nxt = G[i + 1]["words"][0]["start"] - 0.08 if i + 1 < len(G) else 75
    en = round(min(ws[-1]["end"] + 0.25, nxt), 3)
    if en - st < 0.3: en = round(st + 0.3, 3)
    en = min(en, 72.38)
    spans = " ".join(f'<span id="cw-{w["id"]}" class="w{" k" if w["key"] else ""}">{html.escape(w["text"])}</span>' for w in ws)
    rows.append(f'    <div id="cg-{i:02d}" class="cg clip" data-start="{st}" data-duration="{round(en-st,3)}" data-track-index="0"><div id="cgi-{i:02d}" class="cgi">{spans}</div></div>')
    for w in ws:
        sc = 1.18 if w["key"] else 1.0
        js.append(f'  tl.fromTo("#cw-{w["id"]}", {{opacity:0, scale:{0.45*sc:.2f}, y:24}}, {{opacity:1, scale:{sc}, y:0, duration:0.16, ease:"back.out(2.6)"}}, {max(w["start"]-0.03, st):.3f});')
    js.append(f'  tl.to("#cgi-{i:02d}", {{opacity:0, duration:0.08, ease:"power2.in"}}, {en-0.08:.3f});')
cap = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cg {{ position: absolute; left: 0; right: 0; top: 1060px; height: 260px; display: flex; align-items: center; justify-content: center; overflow: visible; }}
    .cgi {{ width: 880px; text-align: center; font-family: "Archivo Black", sans-serif; font-size: 82px; line-height: 1.08; color: #fff; text-transform: uppercase; letter-spacing: 0.01em; }}
    .w {{ display: inline-block; {STROKE} margin: 0 8px; }}
    .w.k {{ color: #ffd400; margin: 0 24px; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overflow>
{chr(10).join(rows)}
  </div>
  <script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
  window.__timelines["captions"] = tl;
  </script>
</template>
'''
open("compositions/captions.html", "w").write(cap)

# ---------- titles (on-screen text per scene)
T = [
 ("t1", 0.0, 6.25, "O NOME DO RIO<br>É UM <b>ERRO</b>?! 😱", "punch"),
 ("t2", 6.7, 9.55, "<b>1502</b> –<br>Não era um rio 🤦", "drop"),
 ("t3", 16.8, 9.0, "Quase falamos<br><b>francês</b> 🇫🇷", "slide"),
 ("t4", 26.25, 6.85, "<b>1565</b> –<br>Nasce o Rio 🏝️", "punch"),
 ("t5", 33.6, 10.1, "Capital de<br><b>PORTUGAL</b> 👑", "drop"),
 ("t6", 44.1, 5.9, "Império ➡️<br><b>República</b> 🇧🇷", "slide"),
 ("t7", 50.45, 6.45, "<b>1931</b> –<br>Cristo Redentor ✝️", "punch"),
 ("t8", 57.35, 7.05, "<b>1960</b> –<br>Adeus, capital 💔", "drop"),
 ("t9", 68.7, 3.65, "PARTE 2<br><b>EM BREVE</b> 👀🔥", "punch"),
]
rows, js = [], []
for tid, st, d, txt, kind in T:
    rows.append(f'    <div id="{tid}" class="tt clip" data-start="{st}" data-duration="{d}" data-track-index="0"><div id="{tid}-in" class="tti">{txt}</div></div>')
    a = st + (0.0 if st == 0 else 0.0)
    if kind == "punch":
        frm = "{opacity:0, scale:1.9, filter:'blur(14px)'}" if st > 0 else "{opacity:1, scale:1.25, filter:'blur(0px)'}"
        js.append(f'  tl.fromTo("#{tid}-in", {frm}, {{opacity:1, scale:1, filter:"blur(0px)", duration:0.32, ease:"expo.out"}}, {a});')
    elif kind == "drop":
        js.append(f'  tl.fromTo("#{tid}-in", {{opacity:0, y:-160, rotation:-6}}, {{opacity:1, y:0, rotation:0, duration:0.5, ease:"back.out(2.2)"}}, {a});')
    else:
        js.append(f'  tl.fromTo("#{tid}-in", {{opacity:0, x:-420, filter:"blur(10px)"}}, {{opacity:1, x:0, filter:"blur(0px)", duration:0.42, ease:"expo.out"}}, {a});')
    js.append(f'  tl.to("#{tid}-in", {{opacity:0, scale:0.9, filter:"blur(10px)", duration:0.18, ease:"power3.in"}}, {st+d-0.2:.2f});')
tit = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .tt {{ position: absolute; left: 0; right: 0; top: 262px; height: 240px; display: flex; align-items: center; justify-content: center; overflow: visible; }}
    .tti {{ width: 940px; text-align: center; font-family: "Archivo Black", sans-serif; font-size: 70px; line-height: 1.12; color: #fff; text-transform: uppercase; {STROKE} }}
    .tti b {{ color: #ffd400; font-weight: 400; }}
  </style>
  <div id="root" data-composition-id="titles" data-width="1080" data-height="1920" data-layout-allow-overflow>
{chr(10).join(rows)}
  </div>
  <script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
  window.__timelines["titles"] = tl;
  </script>
</template>
'''
open("compositions/titles.html", "w").write(tit)

# ---------- fx: magic flash at every seam
seams = [6.4, 16.5, 26.0, 33.3, 43.9, 50.2, 57.1, 64.6]
rows, js = [], []
for i, s in enumerate(seams):
    rows.append(f'    <div id="fx-{i}" class="fl clip" data-start="{s-0.3:.2f}" data-duration="0.75" data-track-index="0"><div id="fx-{i}-g" class="flg"></div><div id="fx-{i}-r" class="flr"></div></div>')
    js.append(f'  tl.fromTo("#fx-{i}-g", {{opacity:0, scale:0.2}}, {{opacity:1, scale:1.6, duration:0.3, ease:"power3.in"}}, {s-0.3:.2f});')
    js.append(f'  tl.to("#fx-{i}-g", {{opacity:0, scale:2.4, duration:0.4, ease:"power2.out"}}, {s:.2f});')
    js.append(f'  tl.fromTo("#fx-{i}-r", {{opacity:0.0, scale:0.1, rotation:0}}, {{opacity:1, scale:1.5, rotation:120, duration:0.3, ease:"power2.in"}}, {s-0.3:.2f});')
    js.append(f'  tl.to("#fx-{i}-r", {{opacity:0, scale:3, rotation:200, duration:0.38, ease:"power2.out"}}, {s:.2f});')
fx = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .fl {{ position: absolute; inset: 0; overflow: hidden; }}
    .flg {{ position: absolute; left: -460px; top: -40px; width: 2000px; height: 2000px; border-radius: 50%;
      background: radial-gradient(circle, rgba(255,255,255,1) 0%, rgba(255,240,190,.95) 22%, rgba(255,190,90,.55) 45%, rgba(255,150,60,0) 70%); }}
    .flr {{ position: absolute; left: 40px; top: 460px; width: 1000px; height: 1000px;
      background: conic-gradient(from 0deg, rgba(255,255,255,0) 0deg, rgba(255,250,210,.9) 8deg, rgba(255,255,255,0) 16deg, rgba(255,255,255,0) 45deg, rgba(255,250,210,.9) 53deg, rgba(255,255,255,0) 61deg, rgba(255,255,255,0) 90deg, rgba(255,250,210,.9) 98deg, rgba(255,255,255,0) 106deg, rgba(255,255,255,0) 135deg, rgba(255,250,210,.9) 143deg, rgba(255,255,255,0) 151deg, rgba(255,255,255,0) 180deg, rgba(255,250,210,.9) 188deg, rgba(255,255,255,0) 196deg, rgba(255,255,255,0) 225deg, rgba(255,250,210,.9) 233deg, rgba(255,255,255,0) 241deg, rgba(255,255,255,0) 270deg, rgba(255,250,210,.9) 278deg, rgba(255,255,255,0) 286deg, rgba(255,255,255,0) 315deg, rgba(255,250,210,.9) 323deg, rgba(255,255,255,0) 331deg);
      border-radius: 50%; mix-blend-mode: screen; }}
  </style>
  <div id="root" data-composition-id="fx" data-width="1080" data-height="1920" data-layout-allow-overflow>
{chr(10).join(rows)}
  </div>
  <script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
  window.__timelines["fx"] = tl;
  </script>
</template>
'''
open("compositions/fx.html", "w").write(fx)
print("ok")
