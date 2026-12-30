"""Bina draf drama: python3 build.py [--stills 3,10,...]
Data (suara, dialog, masa) dalam project.json; syot dalam shots.py. Fail audio/dialog/*.mp3
digunakan jika ada (lip sync + sari kata ikut audio); jika tiada, ia jadi animatik tanpa suara."""
import json, os, sys, subprocess, math, glob
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
import visemes
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H, FPS, DUR, SR = 1920, 1080, 30, 180, 48000
P = json.load(open("project.json", encoding="utf-8"))
from shots import SHOTS, FACES
FONT = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
ROYAL = (18, 43, 122)

def font(sz, w="SemiBold"): return ImageFont.truetype(FONT % w, sz)

def decode(path, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()

def timeline():
    out, prev = [], 0.0
    for cue, start, who, text in P["cues"]:
        f = f"audio/dialog/{cue}_{who}.mp3"
        audio = decode(f) if os.path.exists(f) else None
        dur = len(audio) / SR if audio is not None else 0.6 + len(text) / 15
        t = max(start, prev + 0.25)
        if t - start > 0.6: print(f"AMARAN: cue {cue} ditolak {t-start:.1f}s")
        prev = t + dur
        out.append(dict(cue=cue, who=who, text=text, t=t, dur=dur, audio=audio))
    assert prev < 171, f"dialog tamat {prev:.1f}s, melepasi kad penutup"
    return out

LINES = timeline()

def envelope(line):
    """Bukaan mulut 0..1 bagi setiap frame daripada kekuatan audio."""
    if line["audio"] is None: return None
    m = line["audio"].mean(1); hop = SR // FPS
    e = np.array([np.sqrt(np.mean(m[i:i+hop] ** 2)) for i in range(0, len(m), hop)])
    return np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)

ENV = [envelope(l) for l in LINES]

VIS = {i: visemes.track(l, e) for i, (l, e) in enumerate(zip(LINES, ENV))
       if l["who"] in ("HAKIM", "RAZAK") and e is not None}

def mouth_at(who, t):
    if who in ("HAKIM", "RAZAK"):
        for i, l in enumerate(LINES):
            if l["who"] == who and l["t"] <= t < l["t"] + l["dur"] and i in VIS:
                return VIS[i][min(int((t - l["t"]) * FPS), len(VIS[i]) - 1)]
        return visemes.Mouth(0)
    for l, e in zip(LINES, ENV):
        if l["who"] == who and l["t"] <= t < l["t"] + l["dur"] and e is not None:
            return float(e[min(int((t - l["t"]) * FPS), len(e) - 1)])
    return 0.0

# ---------- imej ----------
@lru_cache(maxsize=None)
def load(name):
    if name.startswith("work/"): return Image.open(name).convert("RGBA")
    return Image.open(f"assets/{name}.png").convert("RGB")

def ease(p): p = min(max(p, 0), 1); return p * p * (3 - 2 * p)

def camera(img, c0, c1, p):
    """c = (cx, cy, zum) dalam pecahan imej."""
    cx, cy, z = (a + (b - a) * ease(p) for a, b in zip(c0, c1))
    iw, ih = img.size
    cw = iw / z; ch = cw * H / W
    if ch > ih / z: ch = ih / z; cw = ch * W / H
    x = min(max(cx * iw - cw / 2, 0), iw - cw); y = min(max(cy * ih - ch / 2, 0), ih - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x, y, x + cw, y + ch))

@lru_cache(maxsize=32)
def soft_bg(name, box):
    img = load(name); iw, ih = img.size
    c = img.crop((int(box[0]*iw), int(box[1]*ih), int(box[2]*iw), int(box[3]*ih)))
    k = max(W * 1.08 / c.width, H * 1.08 / c.height)
    c = c.resize((int(c.width * k) + 1, int(c.height * k) + 1), Image.BICUBIC).filter(ImageFilter.GaussianBlur(9))
    return ImageEnhance.Brightness(c).enhance(0.88)

@lru_cache(maxsize=64)
def sized(name, h, flip=False):
    s = load(name); s = s.resize((round(s.width * h / s.height), h), Image.LANCZOS)
    return s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s

def paste(frame, spr, x, y): frame.paste(spr, (round(x), round(y)), spr)

# ---------- wajah: mulut & kelip ----------
@lru_cache(maxsize=256)
def face(who, opening):
    """Bukaan mulut halus ikut lengkung bibir. Kelip mata sengaja tiada: ia merosakkan wajah."""
    src = np.array(load(f"work/{who}_head.png")).astype(float)
    if not opening: return Image.fromarray(src.astype(np.uint8))
    mx, my, hw = FACES[who]["mouth"]; curve = FACES[who].get("curve", 10)
    amp = opening / 6 * 11; im = src.copy()
    ys = np.arange(my - 30, my + 75)
    for x in range(mx - hw, mx + hw):
        u = (x - mx) / hw; d = amp * max(0, 1 - u * u) ** 1.3
        if d < 0.3: continue
        top = my - curve * u * u
        rel = ys - top
        fall = np.clip(1 - (rel - 20) / 50, 0, 1)
        sy = np.where(rel > 0, ys - d * fall, ys)
        sy = np.clip(np.maximum(sy, np.where(rel > 0, top, sy)), 0, src.shape[0] - 1)
        lo = np.floor(sy).astype(int); f = (sy - lo)[:, None]
        col = src[lo, x] * (1 - f) + src[np.minimum(lo + 1, src.shape[0] - 1), x] * f
        cover = np.clip(np.minimum(rel + 0.5, d - rel + 0.5), 0, 1)[:, None] * 0.93
        col[:, :3] = col[:, :3] * (1 - cover) + np.array((92, 38, 40)) * cover
        im[ys, x] = col
    return Image.fromarray(im.astype(np.uint8))

# ---------- teks & grafik ----------
def wrap(text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def chunks():
    out = []
    f = font(44)
    for l in LINES:
        rows = wrap(l["text"], f, 1500)
        parts = [" \n".join(rows[i:i+2]) for i in range(0, len(rows), 2)]
        total = sum(map(len, parts)); t = l["t"]
        for p in parts:
            d = l["dur"] * len(p) / total
            out.append((t, t + d + 0.15, p.replace(" \n", "\n"))); t += d
    return out

SUBS = chunks()

def subtitle(frame, t):
    for a, b, s in SUBS:
        if a <= t < b:
            f = font(44); d = ImageDraw.Draw(frame, "RGBA"); rows = s.split("\n")
            bw = max(f.getlength(r) for r in rows) + 56; bh = 58 * len(rows) + 22; y = H - 54 - bh
            d.rounded_rectangle(((W - bw) / 2, y, (W + bw) / 2, y + bh), 14, fill=(8, 12, 28, 185))
            for i, r in enumerate(rows):
                d.text((W / 2, y + 40 + i * 58), r, font=f, fill="white", anchor="mm")
            return

def fade_layer(frame, layer, alpha):
    a = layer.getchannel("A").point(lambda v: int(v * alpha))
    frame.paste(layer, (0, 0), a)

def title(frame, t):
    a = min(ease((t - 0.8) / 1.0), ease((7.4 - t) / 0.8))
    if a <= 0: return
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    f = font(66, "Bold"); s = P["teks"]["tajuk"]; w = f.getlength(s)
    d.rounded_rectangle(((W-w)/2 - 44, 70, (W+w)/2 + 44, 190), 18, fill=ROYAL + (215,))
    d.text((W/2, 130), s, font=f, fill="white", anchor="mm")
    fade_layer(frame, L, a)

def therapy(frame, lt):
    d0 = [("Urut pasak", 0.8), ("Urutan sukan", 2.2), ("Bekam", 3.4), ("Gelombang kejutan", 4.4)]
    for i, (name, at) in enumerate(d0):
        a = ease((lt - at) / 0.5)
        if a <= 0: continue
        L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
        x = 700 + (i % 2) * 540; y = 130 + (i // 2) * 370 + int((1 - a) * 40)
        d.rounded_rectangle((x, y, x + 500, y + 320), 30, fill=(255, 255, 255, 240))
        cx, cy = x + 250, y + 130; c = ROYAL + (255,)
        d.ellipse((cx-90, cy-90, cx+90, cy+90), fill=(227, 236, 255, 255))
        if i == 0:
            d.line((cx-35, cy+45, cx+30, cy-35), fill=c, width=26); d.ellipse((cx+10, cy-58, cx+52, cy-16), fill=c)
        elif i == 1:
            d.ellipse((cx-4, cy-62, cx+28, cy-30), fill=c)
            for seg in [(cx+6, cy-24, cx-14, cy+14), (cx-14, cy+14, cx+20, cy+30), (cx+20, cy+30, cx+12, cy+64),
                        (cx-14, cy+14, cx-48, cy+56), (cx+2, cy-14, cx+44, cy), (cx+2, cy-14, cx-40, cy-18)]:
                d.line(seg, fill=c, width=13)
        elif i == 2:
            for dx in (-42, 42):
                d.pieslice((cx+dx-34, cy-40, cx+dx+34, cy+34), 180, 360, fill=c)
                d.rectangle((cx+dx-34, cy-3, cx+dx+34, cy+24), fill=c); d.rectangle((cx+dx-42, cy+24, cx+dx+42, cy+40), fill=c)
        else:
            d.ellipse((cx-58, cy-14, cx-30, cy+14), fill=c)
            for r in (32, 54, 76): d.arc((cx-44-r, cy-r, cx-44+r, cy+r), -45, 45, fill=c, width=11)
        d.text((cx, y + 268), name, font=font(40, "Bold"), fill=c, anchor="mm")
        fade_layer(frame, L, a)

def endcard(lt):
    fr = Image.new("RGB", (W, H), ROYAL); d = ImageDraw.Draw(fr)
    for r in range(900, 0, -30):
        k = 1 - r / 900
        d.ellipse((W/2 - r*1.5, 430 - r, W/2 + r*1.5, 430 + r), fill=(int(18+10*k), int(43+27*k), int(122+46*k)))
    logo = load("latar/Latar_Kaunter_Bentong").crop((650, 200, 970, 405)).resize((468, 300), Image.LANCZOS)
    m = Image.new("L", logo.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 467, 299), 24, fill=255)
    fr.paste(logo, (726, 100), m); d = ImageDraw.Draw(fr)
    d.text((W/2, 510), P["teks"]["nama"], font=font(86, "ExtraBold"), fill="white", anchor="mm")
    d.rounded_rectangle((760, 585, 1160, 591), 3, fill=(240, 196, 80))
    d.text((W/2, 670), P["teks"]["ajakan"], font=font(46), fill=(214, 226, 255), anchor="mm")
    d.text((W/2, 765), P["teks"]["telefon"], font=font(100, "ExtraBold"), fill=(255, 214, 102), anchor="mm")
    d.text((W/2, 970), P["teks"]["penafian"], font=font(34, "Medium"), fill=(220, 228, 250), anchor="mm")
    return fr

# ---------- syot ----------
def render_shot(i, t):
    s = SHOTS[i]; end = SHOTS[i+1]["t"] if i + 1 < len(SHOTS) else DUR
    lt = t - s["t"]; p = lt / (end - s["t"]); k = s["kind"]
    if k == "end": return endcard(lt)
    if k == "img":
        fr = camera(load(s["img"]), s["c0"], s["c1"], p)
        if s.get("memory"):
            fr = Image.blend(ImageEnhance.Color(fr).enhance(0.45), Image.new("RGB", (W, H), (255, 226, 170)), 0.22)
    elif k in ("cu", "cards"):
        bg = soft_bg(s["bg"], s["box"]); dx = (bg.width - W) * (0.2 + 0.6 * p); dy = (bg.height - H) / 2
        fr = bg.crop((int(dx), int(dy), int(dx) + W, int(dy) + H))
        if k == "cu":
            who = s["who"]
            o = round(mouth_at(who.upper(), t) * 6)
            spr = face(who, o)
            h = s.get("h", 1300); scale = h / spr.height * (1 + 0.025 * ease(p))
            spr = spr.resize((round(spr.width * scale), round(spr.height * scale)), Image.LANCZOS)
            talk = mouth_at(who.upper(), t)
            paste(fr, spr, s["x"] * W - spr.width / 2 + 3 * math.sin(t * 0.9),
                  60 + 4 * math.sin(t * 1.7) + 4 * talk)
    else:  # pentas: latar berlapis + watak penuh
        fr = camera(load(s["img"]), s["c0"], s["c1"], p)
    for c in s.get("cast", []):
        name, x0, x1, feet, h = c[:5]; walk = x0 != x1; flip = len(c) > 5 and c[5]
        q = min(lt / s.get("walk", end - s["t"]), 1)
        x = (x0 + (x1 - x0) * q) * W
        bob = abs(math.sin(lt * 6.2)) * 12 if walk and q < 1 else 0
        br = 1 if bob else 1 + 0.004 * math.sin(t * 2 + x0 * 9)
        spr = sized(f"work/{name}.png", h, flip)
        if br != 1: spr = spr.resize((spr.width, round(h * br)), Image.BILINEAR)
        sh = Image.new("L", (spr.width, 46), 0); ImageDraw.Draw(sh).ellipse((10, 8, spr.width - 10, 38), fill=110)
        fr.paste((20, 20, 30), (round(x - spr.width / 2), feet - 28), sh.filter(ImageFilter.GaussianBlur(6)))
        paste(fr, spr, x - spr.width / 2, feet - spr.height - bob)
    if k == "cards": therapy(fr, lt)
    return fr

def frame_at(n):
    t = n / FPS
    i = max(j for j, s in enumerate(SHOTS) if s["t"] <= t)
    fr = render_shot(i, t)
    d = SHOTS[i].get("fade", 0.3)
    if i and t - SHOTS[i]["t"] < d:
        fr = Image.blend(render_shot(i - 1, t), fr, ease((t - SHOTS[i]["t"]) / d))
    if t < 8: title(fr, t)
    if 75 <= t < 77.5:
        a = min(ease((t - 75) / 0.3), ease((77.5 - t) / 0.5)); L = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(L)
        dr.rounded_rectangle((60, 60, 480, 150), 16, fill=ROYAL + (225,))
        dr.text((270, 105), "Keesokan pagi", font=font(44, "Bold"), fill="white", anchor="mm"); fade_layer(fr, L, a)
    subtitle(fr, t)
    k = min(t / 0.6, (DUR - 1 / FPS - t) / 0.8, 1)
    if k < 1: fr = Image.blend(Image.new("RGB", (W, H)), fr, max(k, 0))
    return fr.convert("RGB")

def segment(a_b):
    a, b, out = a_b
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame_at(n).tobytes())
    p.stdin.close(); assert p.wait() == 0

if __name__ == "__main__":
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        sheet = Image.new("RGB", (480 * 4, 270 * ((len(ts) + 3) // 4)))
        for i, t in enumerate(ts):
            f = frame_at(int(t * FPS)).resize((480, 270)); ImageDraw.Draw(f).text((6, 6), f"{t}s", fill="yellow", font=font(18))
            sheet.paste(f, ((i % 4) * 480, (i // 4) * 270))
        sheet.save("work/stills.png"); sys.exit()
    import audio
    audio.mix(LINES, "work/mix.wav")
    N = DUR * FPS; step = 450
    jobs = [(a, min(a + step, N), f"work/seg{a:05d}.mp4") for a in range(0, N, step)]
    with Pool(os.cpu_count()) as pool: pool.map(segment, jobs, chunksize=1)
    open("work/list.txt", "w").write("".join(f"file '{os.path.basename(j[2])}'\n" for j in jobs))
    full = all(l["audio"] is not None for l in LINES)
    out = "output/drama_bentong_semakan_v01.mp4" if full else "output/drama_bentong_ANIMATIK_tanpa_suara.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "work/list.txt", "-i", "work/mix.wav",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-t", str(DUR), "-movflags", "+faststart", out], check=True)
    print(out)
