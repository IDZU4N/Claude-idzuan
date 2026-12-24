"""Cantum VO ikut garis masa (-14 LUFS, AAC-ready 48 kHz), hasilkan cues.js dan .srt daripada masa aksara sebenar."""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "..", "..", "output", "bentong-langkah-pertama-v1")
cfg = json.load(open(f"{ROOT}/script/vo.json", encoding="utf-8"))
SLOW = ("plantar fasiaitis", 0.92)   # sebut lebih perlahan kali pertama
CUT = cfg["cut"]; SHIFT = CUT[1] - CUT[0]; DUR, SR = 180.0 - SHIFT, 48000
os.makedirs(OUT, exist_ok=True)
out_t = lambda t: t if t < CUT[0] else t - SHIFT          # papan cerita -> video
board_t = lambda t: t if t < CUT[0] else t + SHIFT        # video -> papan cerita

def run(*a): return subprocess.run(a, check=True, capture_output=True, text=True)
def probe(p): return float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p).stdout)

def scene_words(scene):   # perkataan + masa dalam rakaman babak (tanda [nada] dibuang)
    meta = json.load(open(f"{ROOT}/audio/vo/s{scene:02}.json", encoding="utf-8"))
    al = meta["alignment"]; chars = "".join(al["characters"])
    st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
    clean = re.sub(r"\[[^\]]*\]", lambda m: " "*len(m.group()), chars)
    return [(m.group(), st[m.start()], en[m.end()-1]) for m in re.finditer(r"\S+", clean)]

from gen_vo_common import spoken
lines, inputs, filters = [], [], []
cache, pos = {}, {}
cfg_lines = cfg["lines"]
for n, l in enumerate(cfg_lines):
    sc = l["scene"]
    if sc not in cache: cache[sc], pos[sc] = scene_words(sc), 0
    words_all = cache[sc]; i = pos[sc]; k = len(spoken(l["text"]).split()); pos[sc] = i + k
    seg = words_all[i:i+k]; assert len(seg) == k, l["id"]
    lo = (words_all[i-1][2] + seg[0][1]) / 2 if i else 0.0
    hi = (seg[-1][2] + words_all[i+k][1]) / 2 if i+k < len(words_all) else probe(f"{ROOT}/audio/vo/s{sc:02}.mp3")
    a, b = max(lo, seg[0][1]-0.12), min(hi, seg[-1][2]+0.28)
    wav = f"{ROOT}/audio/vo/{l['id']}.wav"
    fade = f"afade=t=in:d=0.015,afade=t=out:st={b-a-0.04:.3f}:d=0.04"
    run("ffmpeg","-y","-i",f"{ROOT}/audio/vo/s{sc:02}.mp3","-af",f"atrim={a}:{b},asetpts=N/SR/TB,{fade}","-ar",str(SR),"-ac","1",wav)
    rel = [(w, s-a, e-a) for w, s, e in seg]
    phrase, rate = SLOW; txt = " ".join(w for w, _, _ in rel)
    if l["id"] == "02b" and phrase in txt:
        first = txt[:txt.index(phrase)].count(" "); p0, p1 = rel[first][1], rel[first+1][2]
        tmp = wav + ".slow.wav"
        run("ffmpeg","-y","-i",wav,"-filter_complex",
            f"[0]asplit=3[x][y][z];[x]atrim=0:{p0},asetpts=N/SR/TB[p];[y]atrim={p0}:{p1},asetpts=N/SR/TB,atempo={rate}[q];"
            f"[z]atrim={p1},asetpts=N/SR/TB[r];[p][q][r]concat=n=3:v=0:a=1[o]","-map","[o]",tmp)
        os.replace(tmp, wav)
        extra = (p1-p0)/rate - (p1-p0)
        remap = lambda t: t if t <= p0 else (p0+(t-p0)/rate if t <= p1 else t+extra)
        rel = [(w, remap(s), remap(e)) for w, s, e in rel]
    d = probe(wav); start = out_t(l["start"])
    # jika baris sebelumnya masih bercakap, mula sejurus selepasnya
    if lines: start = max(start, out_t(lines[-1]["end"]) + 0.18)
    end = start + d; assert end <= DUR - 0.8, f"{l['id']} tamat lewat: {end:.2f}"
    words = [[w, board_t(start + s), board_t(start + e)] for w, (_, s, e) in zip(l["text"].split(), rel)]
    lines.append({"id": l["id"], "scene": sc, "start": board_t(start), "end": round(board_t(end), 3), "words": words})
    inputs += ["-i", wav]
    filters.append(f"[{n}]adelay={int(start*1000)}:all=1[a{n}]")

N = len(lines)
mix = ";".join(filters) + ";" + "".join(f"[a{i}]" for i in range(N)) + f"amix=inputs={N}:normalize=0:duration=longest,apad,atrim=0:{DUR}"
raw = f"{ROOT}/audio/vo_raw.wav"
run("ffmpeg","-y",*inputs,"-filter_complex",mix+",highpass=f=70,acompressor=threshold=-18dB:ratio=1.8:attack=12:release=220[o]","-map","[o]","-ar",str(SR),"-ac","1",raw)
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
    nxt = cues[i+1]["s"] if i+1 < len(cues) else 180.0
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
open(base + ".srt", "w", encoding="utf-8").write("".join(f"{i}\n{ts(out_t(c['s']))} --> {ts(out_t(c['e']))}\n" + "\n".join(c["lines"]) + "\n\n" for i, c in enumerate(cues, 1)))
open(base + "-skrip-vo.txt", "w", encoding="utf-8").write("\n\n".join(" ".join(l["text"] for l in cfg["lines"] if l["scene"] == s) for s in sorted({l["scene"] for l in cfg["lines"]})) + "\n")
open(f"{ROOT}/src/cues.js", "w", encoding="utf-8").write("window.CUES=" + json.dumps({"lines": {l["id"]: l for l in lines}, "subs": cues}, ensure_ascii=False) + ";\n")
for l in lines: print(l["id"], round(out_t(l["start"]),2), "->", round(out_t(l["end"]),2), "rancangan", out_t(next(x["start"] for x in cfg_lines if x["id"]==l["id"])))
print("subs", len(cues), "max line", max(len(x) for c in cues for x in c["lines"]))
