"""Builds the whole film from tools/script.json + scenes/*.html + the voice files.

Usage: python3 tools/build.py

- Word times come from assets/voice/<id>.words.json (HeyGen) when present,
  otherwise they are estimated from syllables (for layout before the voice exists).
- Each scene template scenes/<id>.html gets the shared helpers and its word
  times injected (const D, V0, W, WE) and is written to compositions/<id>.html.
- Writes index.html, compositions/{captions,titles,fx}.html and assets/timing.json.
"""
import json, re, html, os, subprocess, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
S = json.load(open("tools/script.json"))
LINES = S["lines"]
SHARED = open("tools/shared.js").read()
END_CARD = 2.6
LEAD = 0.2      # silence before the voice inside each scene
TAIL = 0.45     # air after the voice
LAST_TAIL = 0.9


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9/]", "", w)


def syl(w):
    c = norm(w)
    return max(1, len(re.findall(r"[aeiouy]+", c)))


def wav_dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return float(out.strip())


def words_for(line):
    wj = f"assets/voice/{line['id']}.words.json"
    wav = f"assets/voice/{line['id']}.wav"
    if os.path.exists(wj) and os.path.exists(wav):
        ws = json.load(open(wj))
        ws = [w for w in ws if w.get("text", "").strip() and not w["text"].startswith("<")]
        return [{"text": w["text"], "start": float(w["start"]), "end": float(w["end"])} for w in ws], wav_dur(wav), True
    toks = line["text"].split()
    t, out = 0.0, []
    for tk in toks:
        d = syl(tk) * 0.165
        out.append({"text": tk, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + (0.28 if re.search(r"(\.\.\.|[.!?:])$", tk) else 0.12 if tk.endswith(",") else 0.02)
    return out, round(t, 3), False


# ---------------------------------------------------------------- timing
scenes, t = [], 0.0
for i, ln in enumerate(LINES):
    ws, vd, real = words_for(ln)
    tail = LAST_TAIL if i == len(LINES) - 1 else TAIL
    dur = round(LEAD + vd + tail, 3)
    scenes.append({"id": ln["id"], "start": round(t, 3), "dur": dur, "v0": LEAD, "vdur": vd, "words": ws, "real": real})
    t = round(t + dur, 3)
END_START = t
TOTAL = round(t + END_CARD, 3)
json.dump({"scenes": [{k: v for k, v in s.items() if k != "words"} for s in scenes], "end_card": END_START, "total": TOTAL}, open("assets/timing.json", "w"), indent=1)

# ---------------------------------------------------------------- scenes
for sc in scenes:
    W, WE = {}, {}
    for w in sc["words"]:
        k = norm(w["text"]) or "x"
        key, n = k, 2
        while key in W:
            key, n = f"{k}_{n}", n + 1
        W[key] = round(sc["v0"] + w["start"], 3)
        WE[key] = round(sc["v0"] + w["end"], 3)
    # joined keys for tokens a voice engine may split ("fast-foods" -> "fast" + "foods")
    ws_ = sc["words"]
    for j in range(len(ws_) - 1):
        k2 = norm(ws_[j]["text"]) + norm(ws_[j + 1]["text"])
        if k2 and k2 not in W:
            W[k2] = round(sc["v0"] + ws_[j]["start"], 3); WE[k2] = round(sc["v0"] + ws_[j + 1]["end"], 3)
    inject = f"const D = {sc['dur']}; const V0 = {sc['v0']}; const VEND = {round(sc['v0'] + sc['vdur'], 3)};\n    const W = {json.dumps(W)};\n    const WE = {json.dumps(WE)};"
    src = f"scenes/{sc['id']}.html"
    if os.path.exists(src):
        tpl = open(src).read()
        missing = sorted({m for m in re.findall(r"\bWE?\.([a-z0-9_]+)", tpl) if m not in W})
        if missing:
            print(f"!! {sc['id']}: missing word keys {missing}")
        s = tpl.replace("/*@@SHARED@@*/", SHARED).replace("/*@@WORDS@@*/", inject)
        open(f"compositions/{sc['id']}.html", "w").write(s)
if os.path.exists("scenes/end.html"):
    open("compositions/end.html", "w").write(open("scenes/end.html").read().replace("/*@@SHARED@@*/", SHARED))

# ---------------------------------------------------------------- captions
STROKE = "paint-order: stroke fill; -webkit-text-stroke: 14px #000; text-shadow: 0 8px 0 rgba(0,0,0,.55), 0 14px 28px rgba(0,0,0,.45);"
groups, wid = [], 0
for sc, ln in zip(scenes, LINES):
    toks = [dict(w) for w in sc["words"]]
    # display merges: spoken words -> on-screen digits
    for src_phrase, disp in ln.get("display", []):
        sp = [norm(x) for x in src_phrase.split()]
        i = 0
        while i <= len(toks) - len(sp):
            if [norm(x["text"]) for x in toks[i:i + len(sp)]] == sp:
                toks[i:i + len(sp)] = [{"text": disp, "start": toks[i]["start"], "end": toks[i + len(sp) - 1]["end"]}]
                break
            i += 1
    keys = {norm(k) for k in ln.get("keys", [])}
    g = []
    for i, w in enumerate(toks):
        w["id"] = f"w{wid}"; wid += 1
        w["abs"] = round(sc["start"] + sc["v0"] + w["start"], 3)
        w["absEnd"] = round(sc["start"] + sc["v0"] + w["end"], 3)
        w["key"] = norm(w["text"]) in keys
        g.append(w)
        brk = re.search(r"(\.\.\.|[.:!?])$", w["text"]) or (w["text"].endswith(",") and len(g) >= 2) or len(g) >= 3
        if brk or i == len(toks) - 1:
            groups.append(g); g = []
rows, js = [], []
for i, g in enumerate(groups):
    st = round(g[0]["abs"] - 0.06, 3)
    nxt = groups[i + 1][0]["abs"] - 0.08 if i + 1 < len(groups) else TOTAL
    en = round(min(g[-1]["absEnd"] + 0.25, nxt, END_START - 0.02), 3)
    if en - st < 0.3: en = round(st + 0.3, 3)
    spans = " ".join(f'<span id="cw-{w["id"]}" class="w{" k" if w["key"] else ""}">{html.escape(w["text"])}</span>' for w in g)
    rows.append(f'    <div id="cg-{i:02d}" class="cg clip" data-start="{st}" data-duration="{round(en - st, 3)}" data-track-index="0"><div id="cgi-{i:02d}" class="cgi">{spans}</div></div>')
    for w in g:
        sc_ = 1.18 if w["key"] else 1.0
        js.append(f'  tl.fromTo("#cw-{w["id"]}", {{opacity:0, scale:{0.45 * sc_:.2f}, y:24}}, {{opacity:1, scale:{sc_}, y:0, duration:0.16, ease:"back.out(2.6)"}}, {max(w["abs"] - 0.03, st):.3f});')
    js.append(f'  tl.to("#cgi-{i:02d}", {{opacity:0, duration:0.08, ease:"power2.in"}}, {en - 0.08:.3f});')
open("compositions/captions.html", "w").write(f'''<template>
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
''')

# ---------------------------------------------------------------- titles
kinds = ["punch", "drop", "slide"]
T = []
for i, (sc, ln) in enumerate(zip(scenes, LINES)):
    st = 0.0 if i == 0 else round(sc["start"] + 0.25, 3)
    en = round(sc["start"] + sc["dur"] - 0.12, 3)
    if i == len(LINES) - 1:
        mid = round(en - 3.4, 3)
        T.append((f"t{i + 1}", st, round(mid - st, 3), ln["title"], kinds[i % 3]))
        T.append((f"t{i + 1}b", mid, round(en - mid, 3), "PARTE 2<br><b>EM BREVE</b> 🔥", "punch"))
    else:
        T.append((f"t{i + 1}", st, round(en - st, 3), ln["title"], kinds[i % 3]))
rows, js = [], []
for tid, st, d, txt, kind in T:
    rows.append(f'    <div id="{tid}" class="tt clip" data-start="{st}" data-duration="{d}" data-track-index="0"><div id="{tid}-in" class="tti">{txt}</div></div>')
    if kind == "punch":
        frm = "{opacity:0, scale:1.9, filter:'blur(14px)'}" if st > 0 else "{opacity:1, scale:1.25, filter:'blur(0px)'}"
        js.append(f'  tl.fromTo("#{tid}-in", {frm}, {{opacity:1, scale:1, filter:"blur(0px)", duration:0.32, ease:"expo.out"}}, {st});')
    elif kind == "drop":
        js.append(f'  tl.fromTo("#{tid}-in", {{opacity:0, y:-160, rotation:-6}}, {{opacity:1, y:0, rotation:0, duration:0.5, ease:"back.out(2.2)"}}, {st});')
    else:
        js.append(f'  tl.fromTo("#{tid}-in", {{opacity:0, x:-420, filter:"blur(10px)"}}, {{opacity:1, x:0, filter:"blur(0px)", duration:0.42, ease:"expo.out"}}, {st});')
    js.append(f'  tl.to("#{tid}-in", {{opacity:0, scale:0.9, filter:"blur(10px)", duration:0.18, ease:"power3.in"}}, {st + d - 0.2:.3f});')
open("compositions/titles.html", "w").write(f'''<template>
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
''')

# ---------------------------------------------------------------- seam flashes
seams = [sc["start"] for sc in scenes[1:]]
rows, js = [], []
for i, s in enumerate(seams):
    rows.append(f'    <div id="fx-{i}" class="fl clip" data-start="{s - 0.3:.3f}" data-duration="0.75" data-track-index="0"><div id="fx-{i}-g" class="flg"></div><div id="fx-{i}-r" class="flr"></div></div>')
    js.append(f'  tl.fromTo("#fx-{i}-g", {{opacity:0, scale:0.2}}, {{opacity:1, scale:1.6, duration:0.3, ease:"power3.in"}}, {s - 0.3:.3f});')
    js.append(f'  tl.to("#fx-{i}-g", {{opacity:0, scale:2.4, duration:0.4, ease:"power2.out"}}, {s:.3f});')
    js.append(f'  tl.fromTo("#fx-{i}-r", {{opacity:0, scale:0.1, rotation:0}}, {{opacity:1, scale:1.5, rotation:120, duration:0.3, ease:"power2.in"}}, {s - 0.3:.3f});')
    js.append(f'  tl.to("#fx-{i}-r", {{opacity:0, scale:3, rotation:200, duration:0.38, ease:"power2.out"}}, {s:.3f});')
rays = ", ".join(f"rgba(255,255,255,0) {a}deg, rgba(255,240,200,.9) {a + 8}deg, rgba(255,255,255,0) {a + 16}deg" for a in range(0, 360, 45))
open("compositions/fx.html", "w").write(f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .fl {{ position: absolute; inset: 0; overflow: hidden; }}
    .flg {{ position: absolute; left: -460px; top: -40px; width: 2000px; height: 2000px; border-radius: 50%;
      background: radial-gradient(circle, rgba(255,255,255,1) 0%, rgba(255,236,190,.95) 22%, rgba(255,170,90,.55) 45%, rgba(255,120,60,0) 70%); }}
    .flr {{ position: absolute; left: 40px; top: 460px; width: 1000px; height: 1000px; border-radius: 50%; mix-blend-mode: screen;
      background: conic-gradient(from 0deg, {rays}); }}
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
''')

# ---------------------------------------------------------------- index
hosts = [f'      <div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" data-start="{sc["start"]}" data-duration="{sc["dur"]}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sc in scenes]
hosts.append(f'      <div id="end" data-composition-id="end" data-composition-src="compositions/end.html" data-start="{END_START}" data-duration="{END_CARD}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')
audio = []
for sc in scenes:
    if sc["real"]:
        audio.append(f'      <audio id="vo-{sc["id"]}" class="clip" src="assets/voice/{sc["id"]}.wav" data-start="{round(sc["start"] + sc["v0"], 3)}" data-duration="{sc["vdur"]}" data-track-index="10" data-volume="1"></audio>')
plan = json.load(open("tools/audio_plan.json")) if os.path.exists("tools/audio_plan.json") else {}
mus = plan.get("music")
if mus and os.path.exists(mus["file"]):
    audio.append(f'      <audio id="music" class="clip" src="{mus["file"]}" data-start="0" data-duration="{TOTAL}" data-media-start="{mus.get("offset", 0)}" data-track-index="11" data-volume="{mus["volume"]}" data-fade-in="0.3" data-fade-out="1.5"></audio>')
lanes = []
by_id = {sc["id"]: sc for sc in scenes}
for i, fx in enumerate(plan.get("sfx", [])):
    if not os.path.exists(fx["file"]):
        continue
    if fx.get("scene") == "end":
        at = END_START + fx.get("plus", 0)
    else:
        sc = by_id[fx["scene"]]
        if isinstance(fx["at"], str):
            W = {}
            for w in sc["words"]:
                k = norm(w["text"]); key, n = k, 2
                while key in W: key, n = f"{k}_{n}", n + 1
                W[key] = sc["v0"] + w["start"]
            at = sc["start"] + W.get(fx["at"], 0) + fx.get("plus", 0)
        else:
            at = sc["start"] + fx["at"]
    at = round(max(0.0, at), 3)
    d = round(min(wav_dur(fx["file"]), fx.get("max", 99), TOTAL - at), 3)
    lane = next((k for k, e in enumerate(lanes) if e <= at), None)
    if lane is None: lanes.append(0); lane = len(lanes) - 1
    lanes[lane] = at + d
    name = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(fx["file"]))[0].lower())
    audio.append(f'      <audio id="sfx-{i:02d}-{name}" class="clip" src="{fx["file"]}" data-start="{at}" data-duration="{d}" data-track-index="{20 + lane}" data-volume="{fx["vol"]}"></audio>')
open("index.html", "w").write(f'''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #1a0f0a; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #1a0f0a; font-family: "Archivo Black", sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{chr(10).join(hosts)}
      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <div id="titles" data-composition-id="titles" data-composition-src="compositions/titles.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-track-kind="captions" data-width="1080" data-height="1920"></div>
{chr(10).join(audio)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
''')
print(f"total {TOTAL}s · voice {'real' if all(s['real'] for s in scenes) else 'ESTIMATED'} · " + " ".join(f"{s['id']}@{s['start']}+{s['dur']}" for s in scenes))
