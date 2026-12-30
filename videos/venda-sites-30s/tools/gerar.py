"""Gera a narração, os tempos das palavras, as legendas e o index.html.

Uso (dentro de videos/venda-sites-30s):
  pip install kokoro-onnx soundfile faster-whisper numpy
  python3 tools/gerar.py <kokoro-v1.0.onnx> <voices-v1.0.bin> [voz]

Mesmo método do vídeo do Rio (Kokoro pm_alex, pt-br, 1,15x, legendas de 2-3 palavras),
com uma diferença: os tempos das palavras são medidos com Whisper em vez de estimados.
"""
import difflib, html, json, re, subprocess, sys
import kokoro_onnx, numpy as np, soundfile as sf
from faster_whisper import WhisperModel

LINES = [
    "Seu cliente procura no Google antes de comprar. E o que ele encontra da sua empresa?",
    "Se não encontra nada, ele chama o concorrente.",
    "A gente cria o site da sua empresa: bonito, rápido e fácil de usar no celular.",
    "Com seus serviços, seu endereço e um botão que leva direto pro seu WhatsApp.",
    "Você cuida do seu negócio. Do site, cuidamos nós.",
    "Mande uma mensagem e peça uma proposta, sem compromisso.",
]
KEY = {"google", "nada", "concorrente", "site", "bonito", "rápido", "fácil", "celular",
       "whatsapp", "negócio", "nós", "mensagem", "proposta"}
LEAD, GAP, TAIL = 0.25, 0.4, 0.9  # segundos: início, entre frases, final
SPEED = 1.15

def norm(w): return re.sub(r"[^\wà-ú]", "", w.lower())

# palavras que não devem ficar soltas no fim de uma legenda
WEAK = {"o", "a", "e", "que", "da", "do", "de", "no", "um", "uma", "pro", "sem", "seu", "sua"}

def tidy(x):
    """Apara o silêncio com folga. Junto com o "… " antes da frase, evita perder a primeira
    consoante ("Mande" saía como "Ande")."""
    loud = np.flatnonzero(np.abs(x) > 0.004)
    a, b = max(0, loud[0] - 1200), min(len(x), loud[-1] + 2400)
    x = x[a:b].copy()
    x[:120] *= np.linspace(0, 1, 120); x[-480:] *= np.linspace(1, 0, 480)
    return x

# ---------- voz
model, voices = sys.argv[1:3]
voice = sys.argv[3] if len(sys.argv) > 3 else "pm_alex"
tts = kokoro_onnx.Kokoro(model, voices)
clips, track, at = [], [], LEAD
track.append(np.zeros(int(LEAD * 24000)))
for i, text in enumerate(LINES, 1):
    x, sr = tts.create("… " + text, voice=voice, speed=SPEED, lang="pt-br", trim=False)
    x = tidy(x)
    assert sr == 24000
    sf.write(f"assets/voice/f{i}.wav", x, sr)
    clips.append({"id": f"f{i}", "start": round(at, 3), "duration": round(len(x) / sr, 3)})
    pause = GAP if i < len(LINES) else TAIL
    track += [x, np.zeros(int(pause * sr))]
    at += len(x) / sr + pause
TOTAL = round(at, 2)
full = np.concatenate(track).astype(np.float32)
sf.write("assets/narracao.wav", full, 24000)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "assets/narracao.wav", "-b:a", "128k", "assets/narracao.mp3"], check=True)

# ---------- tempos medidos: Whisper ouve a faixa inteira e é alinhado ao roteiro
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "assets/narracao.wav", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(
    np.frombuffer(pcm, np.float32), language="pt", word_timestamps=True)
heard = [w for s in segs for w in s.words]
words = [{"text": t, "line": i} for i, l in enumerate(LINES) for t in l.split()]
sm = difflib.SequenceMatcher(None, [norm(w["text"]) for w in words], [norm(h.word) for h in heard], autojunk=False)
matched = 0
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op == "equal":
        matched += a1 - a0
        for k in range(a1 - a0):
            words[a0 + k].update(start=heard[b0 + k].start, end=heard[b0 + k].end)
    elif a1 > a0:  # grafia diferente (ex.: "pro" ouvido como "para o"): divide o trecho ouvido
        if b1 == b0: sys.exit(f"Whisper não ouviu: {[w['text'] for w in words[a0:a1]]}")
        s, e = heard[b0].start, heard[b1 - 1].end
        n = a1 - a0
        for k in range(n):
            words[a0 + k].update(start=s + (e - s) * k / n, end=s + (e - s) * (k + 1) / n)
        print("diferença:", [w["text"] for w in words[a0:a1]], "ouvido como", [h.word for h in heard[b0:b1]])
print(f"{matched}/{len(words)} palavras do roteiro reconhecidas na narração")
for i, w in enumerate(words):
    c = clips[w["line"]]  # nenhuma palavra começa antes da frase nem termina depois dela
    w["start"] = round(float(max(w["start"], c["start"])), 3)
    w["end"] = round(float(min(w["end"], c["start"] + c["duration"])), 3)
    w["id"], w["key"] = f"w{i}", norm(w["text"]) in KEY

# ---------- grupos de 2-3 palavras, quebrando na pontuação e na frase
groups, g = [], []
for i, w in enumerate(words):
    g.append(w)
    last = i == len(words) - 1 or words[i + 1]["line"] != w["line"]
    if last or re.search(r"[.:!?]$", w["text"]) or (w["text"].endswith(",") and len(g) >= 2) or len(g) >= 3:
        carry = [g.pop()] if not last and len(g) >= 3 and norm(w["text"]) in WEAK else []
        groups.append(g); g = carry
spans = []
for i, g in enumerate(groups):
    nxt = groups[i + 1][0]["start"] - 0.08 if i + 1 < len(groups) else TOTAL
    spans.append((round(g[0]["start"] - 0.06, 3), round(min(g[-1]["end"] + 0.25, nxt), 3)))
json.dump([{"start": s, "end": e, "words": [{k: w[k] for k in ("id", "text", "start", "end", "key")} for w in g]}
           for g, (s, e) in zip(groups, spans)], open("assets/captions.json", "w"), ensure_ascii=False, indent=1)
def ts(t):
    ms = round(t * 1000); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
open("assets/legendas.srt", "w", encoding="utf-8").write("\n".join(
    f"{i}\n{ts(s)} --> {ts(e)}\n{' '.join(w['text'] for w in g)}\n" for i, (g, (s, e)) in enumerate(zip(groups, spans), 1)))

# ---------- composição das legendas (mesmo estilo do Rio)
rows, js = [], []
for i, (g, (st, en)) in enumerate(zip(groups, spans)):
    inner = " ".join(f'<span id="cw-{w["id"]}" class="w{" k" if w["key"] else ""}">{html.escape(w["text"])}</span>' for w in g)
    rows.append(f'    <div id="cg-{i:02d}" class="cg clip" data-start="{st}" data-duration="{round(en-st,3)}" data-track-index="0"><div id="cgi-{i:02d}" class="cgi">{inner}</div></div>')
    for w in g:
        sc = 1.12 if w["key"] else 1.0
        js.append(f'  tl.fromTo("#cw-{w["id"]}", {{opacity:0, scale:{0.45*sc:.2f}, y:24}}, {{opacity:1, scale:{sc}, y:0, duration:0.16, ease:"back.out(2.6)"}}, {max(w["start"]-0.03, st):.3f});')
    js.append(f'  tl.to("#cgi-{i:02d}", {{opacity:0, duration:0.08, ease:"power2.in"}}, {en-0.08:.3f});')
nl = "\n"
open("compositions/captions.html", "w").write(f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cg {{ position: absolute; left: 0; right: 0; top: 830px; height: 260px; display: flex; align-items: center; justify-content: center; overflow: visible; }}
    .cgi {{ width: 780px; text-align: center; font-family: "Archivo Black", sans-serif; font-size: 82px; line-height: 1.12; color: #fff; text-transform: uppercase; letter-spacing: 0.01em; }}
    .w {{ display: inline-block; margin: 0 8px; }}
    .w.k {{ color: #ffd400; margin: 0 16px; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overflow>
{nl.join(rows)}
  </div>
  <script>
  const tl = gsap.timeline({{ paused: true }});
{nl.join(js)}
  window.__timelines["captions"] = tl;
  </script>
</template>
''')

# ---------- prévia: fundo liso + narração + legendas
audio = nl.join(f'      <audio id="vo-{c["id"]}" class="clip" src="assets/voice/{c["id"]}.wav" data-start="{c["start"]}" data-duration="{c["duration"]}" data-track-index="10" data-volume="1"></audio>' for c in clips)
open("index.html", "w").write(f'''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #10213a; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #10213a; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-track-kind="captions" data-width="1080" data-height="1920"></div>
{audio}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
''')
print(f"{len(groups)} legendas, {TOTAL} s")
