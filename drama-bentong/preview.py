"""Preview animasi watak 0-28 s: python3 preview.py [--stills 2,5,...]"""
import math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import build, rig

W, H, FPS = 1920, 1080, 30
END = 28.0
ease = build.ease

@lru_cache(maxsize=1)
def plate():
    """Jalan kosong dicantum daripada jalur gambar babak yang tiada watak (tidak simetri)."""
    A = Image.open("assets/babak/Babak_01_Razak_Dan_Hakim.png").convert("RGB")
    B = Image.open("assets/babak/Babak_02_Hakim_Sakit_Pinggang.png").convert("RGB")
    bits = [A.crop((0, 0, 390, 941)), ImageOps.mirror(A.crop((0, 0, 390, 941))), B.crop((1560, 0, 1672, 941)),
            A.crop((1440, 0, 1672, 941))]
    c = Image.new("RGB", (sum(b.width for b in bits), 941)); x = 0
    for i, b in enumerate(bits):
        if i >= 2:                                   # sambungan lembut
            m = Image.linear_gradient("L").rotate(90).resize((40, 941)); full = Image.new("L", b.width and (b.width, 941), 255)
            full.paste(m, (0, 0)); ov = Image.new("RGB", (b.width, 941)); ov.paste(b)
            c.paste(ov, (x - 20, 0), full); x += b.width - 20
        else: c.paste(b, (x, 0)); x += b.width
    c = c.crop((0, 0, x, 941))
    ch = int(c.width * H / W)
    return c.crop((0, 880 - ch, c.width, 880)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2.2))

@lru_cache(maxsize=1)
def wallet():
    n = Image.new("RGBA", (78, 56)); d = ImageDraw.Draw(n)
    d.rounded_rectangle((0, 0, 77, 55), 9, fill=(92, 55, 36), outline=(45, 26, 18), width=4)
    d.line((8, 16, 70, 16), fill=(150, 105, 75), width=3); return n

@lru_cache(maxsize=1)
def note():
    n = Image.new("RGBA", (74, 44)); d = ImageDraw.Draw(n)
    d.rounded_rectangle((0, 0, 73, 43), 5, fill=(168, 130, 196), outline=(70, 45, 95), width=3)
    d.ellipse((24, 9, 50, 35), fill=(214, 190, 232)); return n

def kf(t, *pts):
    if t <= pts[0][0]: return pts[0][1]
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b: return x + (y - x) * ease((t - a) / (b - a))
    return pts[-1][1]

def blink(t, phase): return (t + phase) % 3.4 < 0.14

def talk(who, t):
    v = build.mouth_at(who, t); return round(v * 6) / 6

def put(scene, name, x, y, h, flip=False, **pose):
    """x, y = titik tapak di skrin; h = tinggi watak di skrin."""
    img, foot = rig.figure(name, **pose)
    k = h / (img.height - 2 * rig.PAD)
    img = img.resize((round(img.width * k), round(img.height * k)), Image.BILINEAR)
    if flip: img = ImageOps.mirror(img)
    sh = Image.new("L", (int(h * .45), 60), 0); ImageDraw.Draw(sh).ellipse((12, 14, sh.width - 12, 46), fill=115)
    scene.paste((40, 24, 20), (int(x - sh.width / 2), int(y - 34)), sh.filter(ImageFilter.GaussianBlur(8)))
    scene.paste(img, (int(x - img.width / 2), int(y - foot * k)), img)

def walk(t, rate=0.51, amp=1.0):
    ph = math.pi * t / rate; s = math.sin(ph)
    return dict(legL=2 * s * amp, legR=2 * s * amp, liftL=max(0, s) * amp, liftR=max(0, -s) * amp,
                armL=-9 * s * amp, armR=-9 * s * amp, foreL=(5 - 6 * s) * amp, foreR=(-5 - 6 * s) * amp,
                head=1.2 * math.sin(ph * 2) * amp, lean=1.3 * s * amp), abs(math.cos(ph)) * 11 * amp

def kerb(scene, x, y):
    """Anak tangga batu tempat Razak duduk."""
    d = ImageDraw.Draw(scene, "RGBA"); edge = (96, 80, 72, 255)
    d.rectangle((x - 210, y - 165, x + 210, y - 8), fill=(170, 154, 140, 255), outline=edge, width=4)
    d.rounded_rectangle((x - 222, y - 188, x + 222, y - 155), 8, fill=(214, 200, 184, 255), outline=edge, width=4)

def street(t):
    s = plate().copy()
    if t < 8:                      # Hakim berjalan dari jauh; Razak duduk di tepi jalan
        kerb(s, 520, 985)
        put(s, "razak_a", 520, 985, 600, sit=1.0, blink=blink(t, 1.1), head=kf(t, (3, 0), (4.2, -7), (8, -7)),
            sad=0.8, gaze=kf(t, (2.6, 0), (3.2, 1), (8, 1)))
        q = min(max((t - 0.4) / 6.8, 0), 1); h = 520 + 330 * q; moving = 0.4 < t < 7.2
        pose, bob = walk(t - 0.6, amp=1 if moving else 0)
        put(s, "hakim_a", 1560 - 300 * q, 830 + 215 * q - bob, h, blink=blink(t, 0), **pose)
    elif t < 19.2:                 # Razak berdiri dan bercakap
        u = ease((t - 8) / 0.9)
        kerb(s, 520, 985)
        put(s, "razak_a", 520 + 190 * u, 985 + 40 * u, 600, sit=1 - u, o=talk("RAZAK", t), blink=blink(t, 1.1),
            head=-4 + 2 * math.sin(t * 2.2) * talk("RAZAK", t), sad=0.9, gaze=1, brow=talk("RAZAK", t) * 2)
        put(s, "hakim_a", 1260, 1045, 850, o=talk("HAKIM", t), blink=blink(t, 0), head=5,
            lean=kf(t, (11, 0), (13, 5)), armL=1.5 * math.sin(t * 1.6), gaze=-1, sad=0.35 * ease((t - 10) / 2))
    elif t < 24.3:                 # Hakim: keluarkan dompet, ambil wang, membongkok, hulur ke tempurung
        lean = kf(t, (20.4, 0), (22.0, 23), (24.3, 23))
        armL = kf(t, (19.2, 0), (19.9, 10), (20.5, 10), (22.0, -48), (24.3, -52))
        foreL = kf(t, (19.2, 0), (19.9, 52), (20.5, 52), (22.0, -4), (24.3, -8))
        armR = kf(t, (19.2, 0), (19.9, -10), (21.0, -10), (22.0, -7))
        foreR = kf(t, (19.2, 0), (19.9, -50), (21.0, -50), (22.0, -20))
        put(s, "razak_b", 745, 1035, 610, blink=blink(t, 1.1), head=kf(t, (20, 0), (21.5, 6)), sad=kf(t, (22.6, .7), (23.4, 0)),
            gaze=1)
        put(s, "hakim_a", 1250, 1045, 850, o=talk("HAKIM", t), blink=blink(t, 0), lean=lean, armL=armL, foreL=foreL,
            armR=armR - lean * 0.3, foreR=foreR, head=-lean * 0.45, gaze=-1, wallet=wallet(),
            hold=note() if 20.2 < t < 22.6 else None)
        if t >= 22.6:              # wang kini dalam tempurung
            n = note().rotate(18, expand=True); s.paste(n, (868, 640), n)
    else:                          # sakit pinggang; Razak meluru membantu
        jolt = math.sin((t - 24.3) * 38) * 3.5 * max(0, 1 - (t - 24.3) / 0.8)
        lean = kf(t, (24.3, 20), (24.8, 15), (26.4, 13), (28, 11)) + jolt
        put(s, "hakim_b", 1240, 1045, 850, o=talk("HAKIM", t), brow=-5, sad=0.9, blink=24.5 < t < 25.3 or blink(t, 0),
            lean=lean, head=-lean * 0.55 + 2 * math.sin(t * 2), legL=jolt * 0.3)
        d = ImageDraw.Draw(s, "RGBA"); a = int(200 * abs(math.sin((t - 24.3) * 6)) * max(0, 1 - (t - 24.3) / 2.6))
        for ang in (-40, 0, 40):             # garis sakit di pinggang (grafik gerak)
            c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            d.line((1305 + 30 * c, 640 + 30 * sn, 1305 + 80 * c, 640 + 80 * sn), fill=(232, 70, 50, a), width=9)
        q = ease((t - 25.4) / 1.9); moving = 25.4 < t < 27.3
        pose, bob = walk(t - 25.4, 0.30, 1.0 if moving else 0)
        worry = ease((t - 24.5) / 0.5); pose["head"] = pose.get("head", 0) + 8 * worry
        put(s, "razak_b", 745 + 270 * q, 1035 - bob, 610, blink=blink(t, 1.1), brow=5 * worry, sad=worry, gaze=1,
            o=0.35 * worry * (t < 26), **pose)
    return s

@lru_cache(maxsize=8)
def bg(key):
    return build.soft_bg(*build_bg[key])
from shots import BG as build_bg, FACES

def closeup(t, who, key, x):
    sheet = build.load(f"work/{who}_head.png")
    mx, my, hw = FACES[who]["mouth"]; eyes = FACES_EYES[who]
    o = talk(who.upper(), t); b = blink(t, 0.4 if who == "hakim" else 1.5)
    face = cached_face(who, o, b)
    base = bg(key); fr = base.crop((60, 30, 60 + W, 30 + H))
    k = 1300 / face.height
    f = face.resize((round(face.width * k), round(face.height * k)), Image.LANCZOS)
    f = f.rotate(1.6 * math.sin(t * 1.7) * (0.4 + o), Image.BICUBIC, center=(f.width / 2, f.height * 0.62))
    fr.paste(f, (int(x * W - f.width / 2), int(60 + 4 * math.sin(t * 1.9))), f)
    return fr

FACES_EYES = {"hakim": [(262, 265, 34, 11), (424, 262, 30, 11)], "razak": [(321, 359, 37, 19), (499, 359, 37, 19)]}

BROWS = {"hakim": [(252, 225), (420, 218)], "razak": [(318, 305), (503, 305)]}

@lru_cache(maxsize=64)
def cached_face(who, o, b):
    mx, my, hw = FACES[who]["mouth"]
    return rig.warp(build.load(f"work/{who}_head.png"), (mx, my, hw, FACES[who]["curve"]), o * 0.75, FACES_EYES[who], b,
                    BROWS[who], 0, 0.7 if who == "razak" else 0.15, 0.0, rig.LIPS["cu_" + who])

def camera(fr, cx, cy, z):
    cw, ch = W / z, H / z
    x = min(max(cx - cw / 2, 0), W - cw); y = min(max(cy - ch / 2, 0), H - ch)
    return fr.resize((W, H), Image.BICUBIC, box=(x, y, x + cw, y + ch))

def frame(n):
    t = n / FPS
    if t < 8:        fr = street(t)
    elif t < 13.4:   fr = camera(street(t), 830, 660, 1.3)
    elif t < 16.4:   fr = closeup(t, "hakim", "jalan2", 0.45)
    elif t < 19.2:   fr = closeup(t, "razak", "jalan", 0.55)
    elif t < 24.3:   fr = camera(street(t), 1000, 630, 1.2)
    else:            fr = camera(street(t), 1020, 600, 1.22)
    if t < 8: build.title(fr, t)
    build.subtitle(fr, t)
    k = min(t / 0.5, (END - t) / 0.5, 1)
    if k < 1: fr = Image.blend(Image.new("RGB", (W, H)), fr, max(k, 0))
    return fr

def raw(n): return frame(n).tobytes()

if __name__ == "__main__":
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        sheet = Image.new("RGB", (640 * 3, 360 * ((len(ts) + 2) // 3)))
        for i, t in enumerate(ts):
            f = frame(int(t * FPS)).resize((640, 360)); ImageDraw.Draw(f).text((8, 8), f"{t}s", fill="yellow", font=build.font(20))
            sheet.paste(f, ((i % 3) * 640, (i // 3) * 360))
        sheet.save("work/stills.png"); sys.exit()
    out = "output/preview_animasi_pembukaan.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", "work/mix.wav", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-af", f"afade=t=out:st={END-0.6}:d=0.6", "-c:a", "aac", "-b:a", "192k", "-t", str(END),
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for b in pool.imap(raw, range(int(END * FPS)), chunksize=4): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; print(out)
