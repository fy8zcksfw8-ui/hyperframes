"""Estimate per-word timings from narration WAVs (silence gaps + syllable weights).
Usage: python3 tools/words.py  -> writes assets/captions.json"""
import json, re, subprocess, wave

LINES = {
 "s1": "Essa cidade tem um nome que é, literalmente, um ERRO. E a história dela é muito mais louca do que você imagina.",
 "s2": "Em janeiro de 1502, navegadores portugueses chegaram aqui e acharam que essa baía enorme era a foz de um rio. Então batizaram de... Rio de Janeiro. Só que não tem rio nenhum.",
 "s3": "Antes de virar cidade, o Rio quase foi FRANCÊS. Eles se instalaram aqui em 1555, e os portugueses precisaram de anos de batalha pra expulsar.",
 "s4": "Em 1º de março de 1565, Estácio de Sá fundou oficialmente a cidade, aos pés do Pão de Açúcar.",
 "s5": "Em 1808, fugindo de Napoleão, a família real portuguesa inteira se mudou pra cá. E o Rio virou a ÚNICA cidade da história a ser capital de um império europeu fora da Europa.",
 "s6": "Depois o Rio foi capital do Império do Brasil... e da República, proclamada aqui em 1889.",
 "s7": "Em 1931, nascia o símbolo mais famoso do Brasil: o Cristo Redentor, de braços abertos pra cidade.",
 "s8": "Até que em 1960... o Rio perdeu o título de capital pra Brasília. Mas nunca perdeu a coroa de Cidade Maravilhosa.",
 "s9": "Mas existe um segredo que a maioria dos cariocas não conhece... algo escondido no fundo dessa baía há mais de 400 anos...",
}
# Scene voice offsets in the master timeline (seconds)
OFFSET = {"s1": 0.25, "s2": 6.4, "s3": 16.5, "s4": 26.0, "s5": 33.3, "s6": 43.9, "s7": 50.2, "s8": 57.1, "s9": 64.6}
KEY = {"erro","louca","1502","rio","janeiro.","nenhum","francês","1555","batalha","1565","estácio","sá,","pão","açúcar","1808","napoleão","única","império","europa","república","1889","1931","cristo","redentor","1960","brasília","cidade","maravilhosa","segredo","400","anos","escondido"}
KEY_ONLY = {"s1": {"erro","louca"}, "s2": {"1502","rio","janeiro","nenhum"}, "s3": {"francês","1555","batalha"},
  "s4": {"1565","estácio","sá","pão","açúcar"}, "s5": {"1808","napoleão","única","império","europa"},
  "s6": {"império","república","1889"}, "s7": {"1931","cristo","redentor"}, "s8": {"1960","brasília","maravilhosa","cidade"},
  "s9": {"segredo","escondido","400","anos"}}
NUM_W = {"1º": 3, "1502": 6, "1555": 8, "1565": 8, "1808": 5, "1889": 9, "1931": 9, "1960": 6, "400": 4}

def syl(w):
    c = re.sub(r"[^\wà-ú]", "", w.lower())
    if c in NUM_W: return NUM_W[c]
    return max(1, len(re.findall(r"[aeiouáéíóúâêôãõày]+", c)))

def dur(p):
    with wave.open(p) as f: return f.getnframes() / f.getframerate()

def silences(p):
    out = subprocess.run(["ffmpeg","-hide_banner","-i",p,"-af","silencedetect=n=-38dB:d=0.12","-f","null","-"],capture_output=True,text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    e = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    return list(zip(s, e))

groups_out, wid = [], 0
for k, text in LINES.items():
    p = f"assets/voice/{k}.wav"; D = dur(p); sil = [g for g in silences(p) if g[1] < D - 0.05]
    # speech segments
    segs, t = [], 0.0
    for a, b in sil:
        if a > t: segs.append((t, a))
        t = b
    if t < D: segs.append((t, D))
    words = text.split()
    # split words into phrases at punctuation; assign phrases to segments greedily by weight
    weights = [syl(w) + (0.0) for w in words]
    total_speech = sum(b - a for a, b in segs)
    # map cumulative weight -> speech time -> real time
    tw = sum(weights); cum = 0.0; res = []
    def real(st):
        acc = 0.0
        for a, b in segs:
            if st <= acc + (b - a) + 1e-9: return a + (st - acc)
            acc += b - a
        return segs[-1][1]
    for w, wt in zip(words, weights):
        s0 = cum / tw * total_speech; cum += wt; s1 = cum / tw * total_speech
        st, en = real(s0 + 1e-4), real(s1 - 1e-4)
        clean = re.sub(r"[^\wÀ-ú]", "", w.lower())
        res.append({"id": f"w{wid}", "text": w, "start": round(OFFSET[k] + st, 3), "end": round(OFFSET[k] + en, 3),
                    "key": clean in KEY_ONLY[k]}); wid += 1
    # group: 2-3 words, break at punctuation
    g = []
    for i, w in enumerate(res):
        g.append(w)
        brk = re.search(r"[.:!?…]$", w["text"]) or (w["text"].endswith(",") and len(g) >= 2) or len(g) >= 3
        if brk or i == len(res) - 1:
            groups_out.append({"scene": k, "words": g}); g = []
json.dump(groups_out, open("assets/captions.json", "w"), ensure_ascii=False, indent=1)
print(len(groups_out), "groups; last end", groups_out[-1]["words"][-1]["end"])
