"""Cantum VO ikut garis masa (-14 LUFS, AAC-ready 48 kHz), hasilkan cues.js dan .srt daripada masa aksara sebenar."""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "..", "..", "output", "bentong-langkah-pertama-v1")
cfg = json.load(open(f"{ROOT}/script/vo.json", encoding="utf-8"))
SLOW = {"02b": ("plantar fasiaitis", 0.84)}   # sebut lebih perlahan kali pertama
DUR, SR = 180.0, 48000
os.makedirs(OUT, exist_ok=True)

def run(*a): return subprocess.run(a, check=True, capture_output=True, text=True)
def probe(p): return float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p).stdout)

lines, inputs, filters = [], [], []
for n, l in enumerate(cfg["lines"]):
    meta = json.load(open(f"{ROOT}/audio/vo/{l['id']}.json", encoding="utf-8"))
    al = meta["alignment"]; chars = "".join(al["characters"])
    st, en = al["character_start_times_seconds"][:], al["character_end_times_seconds"][:]
    src, wav = f"{ROOT}/audio/vo/{l['id']}.mp3", f"{ROOT}/audio/vo/{l['id']}.wav"
    if l["id"] in SLOW:
        phrase, rate = SLOW[l["id"]]
        i = chars.index(phrase); a, b = st[i], en[i+len(phrase)-1]
        run("ffmpeg","-y","-i",src,"-filter_complex",
            f"[0]asplit=3[x][y][z];[x]atrim=0:{a},asetpts=N/SR/TB[p];[y]atrim={a}:{b},asetpts=N/SR/TB,atempo={rate}[q];"
            f"[z]atrim={b},asetpts=N/SR/TB[r];[p][q][r]concat=n=3:v=0:a=1[o]","-map","[o]","-ar",str(SR),"-ac","1",wav)
        extra = (b-a)/rate - (b-a)
        remap = lambda t: t if t <= a else (a+(t-a)/rate if t <= b else t+extra)
        st, en = [remap(t) for t in st], [remap(t) for t in en]
    else:
        k = l.get("tempo", 1.0)
        run("ffmpeg","-y","-i",src,"-af",f"atempo={k}","-ar",str(SR),"-ac","1",wav)
        st, en = [t/k for t in st], [t/k for t in en]
    d = probe(wav); end = l["start"] + d
    nxt = cfg["lines"][n+1]["start"] if n+1 < len(cfg["lines"]) else DUR - 1
    assert end <= nxt + 0.02, f"{l['id']} bertindih: tamat {end:.2f} > {nxt}"
    # perkataan dengan masa; ejaan TTS dipetakan semula ke ejaan asal
    spoken = [(m.group(), st[m.start()]+l["start"], en[m.end()-1]+l["start"]) for m in re.finditer(r"\S+", chars)]
    disp = l.get("sub", l["text"]).split()
    if len(disp) == len(spoken):
        words = [[w, s, e] for w, (_, s, e) in zip(disp, spoken)]
    else:  # "sembilan sembilan sembilan" -> "999"
        k = len(spoken) - len(disp); i = disp.index("999.")
        merged = spoken[:i] + [("999.", spoken[i][1], spoken[i+k][2])] + spoken[i+k+1:]
        words = [[w, s, e] for w, (_, s, e) in zip(disp, merged)]
    lines.append({"id": l["id"], "scene": l["scene"], "start": l["start"], "end": round(end, 3), "words": words})
    inputs += ["-i", wav]
    filters.append(f"[{n}]adelay={int(l['start']*1000)}:all=1[a{n}]")

N = len(lines)
mix = ";".join(filters) + ";" + "".join(f"[a{i}]" for i in range(N)) + f"amix=inputs={N}:normalize=0:duration=longest,apad,atrim=0:{DUR}"
raw = f"{ROOT}/audio/vo_raw.wav"
run("ffmpeg","-y",*inputs,"-filter_complex",mix+",highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150:makeup=1[o]","-map","[o]","-ar",str(SR),"-ac","1",raw)
# gandaan + had puncak (oversample 4x untuk true peak), diulang sehingga -14 LUFS
gain = 0.0
for _ in range(6):
    run("ffmpeg","-y","-i",raw,"-af",f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=3:release=60:level=false,aresample={SR},apad,atrim=0:{DUR}",
        "-ar",str(SR),"-ac","2",f"{ROOT}/audio/vo_master.wav")
    err = run("ffmpeg","-i",f"{ROOT}/audio/vo_master.wav","-af","ebur128","-f","null","-").stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    if abs(lufs + 14) <= 0.3: break
    gain += -14 - lufs
print("LUFS", lufs)

# sari kata: maksimum 2 baris x ~30 aksara, pecah pada tanda baca
cues = []
import math, itertools
def chunks(W):   # satu ayat demi satu; ayat panjang dibahagi seimbang (utamakan pada koma)
    sents, cur = [], []
    for w in W:
        cur.append(w)
        if re.search(r"[.!?…][”\"]?$", w[0]) and len(" ".join(x[0] for x in cur)) >= 14: sents.append(cur); cur = []
    if cur: sents.append(cur)
    for s in sents:
        ln = lambda p: len(" ".join(x[0] for x in p))
        n = math.ceil(ln(s) / 50)
        while True:
            best = None
            for cut in itertools.combinations(range(1, len(s)), n-1):
                parts = [s[a:b] for a, b in zip((0,)+cut, cut+(len(s),))]
                if max(map(ln, parts)) > 54: continue
                score = sum(ln(p)**2 for p in parts) - sum(260 for p in parts[:-1] if p[-1][0][-1] in ",.!?…")
                if best is None or score < best[0]: best = (score, parts)
            if best: break
            n += 1
        yield from best[1]
for L in lines:
    for p in chunks(L["words"]):
        cues.append({"s": p[0][1], "e": p[-1][2], "text": " ".join(w[0] for w in p), "scene": L["scene"]})
for i, c in enumerate(cues):
    nxt = cues[i+1]["s"] if i+1 < len(cues) else DUR
    c["s"] = round(max(0, c["s"] - 0.06), 3); c["e"] = round(min(nxt - 0.07, c["e"] + 0.35), 3)

def ts(t):
    ms = round(t*1000); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
def two(t):
    w = t.split()
    if len(t) <= 27: return [t]
    best = min(range(1, len(w)), key=lambda i: max(len(" ".join(w[:i])), len(" ".join(w[i:]))))
    return [" ".join(w[:best]), " ".join(w[best:])]
for c in cues: c["lines"] = two(c["text"])
base = f"{OUT}/terapi-tok-wan-bentong-langkah-pertama"
open(base + ".srt", "w", encoding="utf-8").write("".join(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n" + "\n".join(c["lines"]) + "\n\n" for i, c in enumerate(cues, 1)))
open(base + "-skrip-vo.txt", "w", encoding="utf-8").write("\n\n".join(" ".join(l["text"] for l in cfg["lines"] if l["scene"] == s) for s in range(1, 12)) + "\n")
open(f"{ROOT}/src/cues.js", "w", encoding="utf-8").write("window.CUES=" + json.dumps({"lines": {l["id"]: l for l in lines}, "subs": cues}, ensure_ascii=False) + ";\n")
for l in lines: print(l["id"], l["start"], "->", l["end"])
print("subs", len(cues), "max line", max(len(x) for c in cues for x in c["lines"]))
