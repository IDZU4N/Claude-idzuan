"""Video penuh 180 s dengan watak beranimasi: python3 full.py [--stills 3,45,...]"""
import math, os, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import build, rig, preview
from shots import SHOTS, FACES

W, H, FPS, DUR = 1920, 1080, 30, 180
ease = build.ease
preview.END = 1e9                      # pembukaan 28 s: tiada fade keluar
BASE_SHOT = build.render_shot
WHO = {"hakim": "HAKIM", "ana": "ANA", "razak": "RAZAK", "perawat": "PERAWAT", "pembantu": "PEMBANTU"}

def talk(who, t):
    v = build.mouth_at(WHO[who], t)
    return v if isinstance(v, rig.Mouth) else round(v * 6) / 6
def blink(t, who): return (t + {"hakim": 0, "ana": 1.3, "razak": 2.1, "perawat": .7, "pembantu": 2.8}[who]) % 3.6 < 0.14
def speaking(t): return next((l["who"] for l in build.LINES if l["t"] - .2 <= t < l["t"] + l["dur"]), None)

# ---------- wajah di dalam gambar babak (puppet warp) ----------
def F(c, r, neck, mouth, curve, eyes): return dict(c=c, r=r, neck=neck, mouth=mouth, curve=curve, eyes=eyes)
SCENE = {
 "Babak_03": {"hakim": F((1095,215),140,(1140,335),(1100,292,26),5,[(1048,246,13,7),(1088,218,13,7)]),
              "razak": F((440,340),105,(450,420),(484,380,14),2,[(438,330,9,7),(478,314,8,7)])},
 "Babak_04": {"hakim": F((550,200),140,(535,305),(630,252,22),2,[(597,189,12,6),(637,171,9,6)]),
              "ana":   F((1085,225),140,(1090,340),(1072,286,26),6,[(1064,204,14,8),(1120,224,14,8)])},
 "Babak_05": {"pembantu": F((958,405),70,(955,455),(956,430,15),5,[(945,406,7,4),(970,408,7,4)])},
 "Babak_06": {"hakim": F((940,400),85,(935,470),(957,434,18),4,[(933,408,8,4),(956,396,8,4)]),
              "perawat": F((1048,340),75,(1050,380),(1048,331,13),3,[(1038,339,7,4),(1059,338,7,4)])},
}

def puppet(name, t):
    img = build.load(name).copy()
    faces = SCENE.get(name.split("/")[1][:8], {})
    spk = speaking(t)
    for who, f in faces.items():
        cx, cy = f["c"]; R = int(f["r"] * 1.7); x0, y0 = max(cx - R, 0), max(cy - R, 0)
        crop = img.crop((x0, y0, min(cx + R, img.width), min(cy + R, img.height))).convert("RGBA")
        o = talk(who, t)
        mx, my, hw = f["mouth"]
        crop = rig.warp(crop, (mx - x0, my - y0, hw, f["curve"]), o * 0.8,
                        [], False, lips=[(x - x0, y - y0) for x, y in rig.LIPS[key]] if (key := f"{name.split('/')[1][:8]}_{who}") in rig.LIPS else None)      # tiada kelipan pada gambar rata: ia merosakkan mata (kelip di syot dekat & rig)
        # kepala: angguk/senget; pendengar mengangguk ringan
        if spk == WHO[who]: ang = 2.2 * math.sin(t * 3.1) * (0.4 + o)
        else: ang = 1.6 * max(0, math.sin(t * 2.3 + cx)) if spk else 0.6 * math.sin(t * 1.1 + cx)
        crop = head_turn(crop, (f["neck"][0] - x0, f["neck"][1] - y0), (cx - x0, cy - y0), f["r"], ang)
        img.paste(crop.convert("RGB"), (x0, y0))
    return img

def head_turn(img, neck, c, r, deg):
    if abs(deg) < 0.05: return img
    src = np.array(img); h, w = src.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - c[0]) ** 2 + (yy - c[1]) ** 2)
    wt = np.clip((r * 1.55 - d) / (r * 0.7), 0, 1); wt = wt * wt * (3 - 2 * wt)
    a = np.radians(deg) * wt; ca, sa = np.cos(a), np.sin(a)
    sx = neck[0] + ca * (xx - neck[0]) - sa * (yy - neck[1]); sy = neck[1] + sa * (xx - neck[0]) + ca * (yy - neck[1])
    sx = np.clip(sx, 0, w - 1.001); sy = np.clip(sy, 0, h - 1.001)
    x, y = sx.astype(int), sy.astype(int); fx, fy = (sx - x)[..., None], (sy - y)[..., None]
    out = (src[y, x] * (1 - fx) * (1 - fy) + src[y, x + 1] * fx * (1 - fy)
           + src[y + 1, x] * (1 - fx) * fy + src[y + 1, x + 1] * fx * fy)
    return Image.fromarray(out.astype(np.uint8), img.mode)

# ---------- syot dekat ----------
CU_EYES = {"hakim": preview.FACES_EYES["hakim"], "razak": preview.FACES_EYES["razak"],
           "ana": [(449, 233, 32, 14), (587, 248, 32, 14)], "perawat": [(394, 312, 34, 14), (549, 309, 34, 14)],
           "pembantu": [(365, 315, 36, 18), (512, 283, 36, 18)]}

@lru_cache(maxsize=128)
def cu_face(who, o, b):
    mx, my, hw = FACES[who]["mouth"]
    return rig.warp(build.load(f"work/{who}_head.png"), (mx, my, hw, FACES[who]["curve"]), o * 0.75, CU_EYES[who], b, lips=rig.LIPS.get("cu_" + who))

def closeup(s, t, p):
    who = s["who"]; bg = build.soft_bg(s["bg"], s["box"])
    dx = int((bg.width - W) * (0.2 + 0.6 * p)); dy = (bg.height - H) // 2
    fr = bg.crop((dx, dy, dx + W, dy + H))
    o = talk(who, t); f = cu_face(who, o, blink(t, who))
    k = 1300 / f.height * (1 + 0.02 * ease(p))
    f = f.resize((round(f.width * k), round(f.height * k)), Image.LANCZOS)
    listening = speaking(t) not in (None, WHO[who])
    ang = 1.8 * math.sin(t * 2.9) * o + (1.2 * max(0, math.sin(t * 2.4)) if listening else 0.4 * math.sin(t * 1.3))
    f = f.rotate(ang, Image.BICUBIC, center=(f.width / 2, f.height * 0.62))
    fr.paste(f, (int(s["x"] * W - f.width / 2), int(60 + 4 * math.sin(t * 1.8) + 5 * o)), f)
    return fr

# ---------- pentas: rig penuh ----------
def actor(scene, c, t, lt, s):
    name, x0, x1, feet, h = c[:5]; flip = len(c) > 5 and c[5]
    who = name.split("_")[0]
    dur = s.get("walk", 3.0); q = min(lt / dur, 1); walking = x0 != x1 and q < 1
    x = (x0 + (x1 - x0) * q) * W
    r = rig.RIG[name]; o = talk(who, t); me = speaking(t) == WHO[who]
    pose = dict(o=o, blink=blink(t, who))
    bob = 0
    if walking:
        w, bob = preview.walk(lt + (0.51 if who == "ana" else 0), 0.51, 1.0)
        if who == "ana": w.update(lean=w["lean"] * 0.5, head=w["head"] * 0.5)
        pose.update(w)
    else:
        listening = speaking(t) is not None and not me
        pose.update(head=(2.2 * math.sin(t * 2.6) * (0.3 + o)) if me else (2.0 * max(0, math.sin(t * 2.2 + x0 * 7)) if listening else 0.7 * math.sin(t + x0 * 9)),
                    lean=0.7 * math.sin(t * 1.2 + x0 * 5), brow=2.0 * o)
        if me and "armR" in r:          # gerak tangan semasa bercakap
            pose.update(armR=5 * math.sin(t * 2.1) + (0 if name == "perawat_b" else 8),
                        foreR=9 * math.sin(t * 2.7) if name == "perawat_b" else 14 + 10 * math.sin(t * 2.7))
        if me and "armL" in r: pose.update(armL=-4 - 4 * math.sin(t * 1.9))
    if "eyes" not in r: pose.pop("blink")
    preview.put(scene, name, x, feet - bob, h, flip=flip, **pose)

def stage(s, t, lt, p):
    fr = build.camera(build.load(s["img"]), s["c0"], s["c1"], p)
    for c in s["cast"]: actor(fr, c, t, lt, s)
    return fr

def render_shot(i, t):
    if t < 28: return preview.frame(int(round(t * FPS)))
    s = SHOTS[i]; end = SHOTS[i + 1]["t"] if i + 1 < len(SHOTS) else DUR
    lt = t - s["t"]; p = lt / (end - s["t"]); k = s["kind"]
    if k == "cu": return closeup(s, t, p)
    if k == "stage": return stage(s, t, lt, p)
    if k == "img":
        fr = build.camera(puppet(s["img"], t), s["c0"], s["c1"], p)
        if s.get("memory"):
            fr = Image.blend(ImageEnhance.Color(fr).enhance(0.45), Image.new("RGB", (W, H), (255, 226, 170)), 0.22)
        return fr
    if k == "cards":
        bg = build.soft_bg(s["bg"], s["box"]); dx = int((bg.width - W) * (0.2 + 0.6 * p)); dy = (bg.height - H) // 2
        fr = bg.crop((dx, dy, dx + W, dy + H))
        for c in s["cast"]: actor(fr, c, t, lt, s)
        build.therapy(fr, lt)
        return fr
    return BASE_SHOT(i, t)

build.render_shot = render_shot

def frame(n):
    t = n / FPS
    if t < 28:                                   # pembukaan yang telah diluluskan
        fr = preview.frame(n)
        k = min(t / 0.5, 1)
        return fr if k >= 1 else Image.blend(Image.new("RGB", (W, H)), fr, k)
    return build.frame_at(n)

def segment(job):
    a, b, out = job
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(a, b): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); assert p.wait() == 0

if __name__ == "__main__":
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        sheet = Image.new("RGB", (480 * 4, 270 * ((len(ts) + 3) // 4)))
        for i, t in enumerate(ts):
            f = frame(int(t * FPS)).resize((480, 270)); ImageDraw.Draw(f).text((6, 6), f"{t}s", fill="yellow", font=build.font(18))
            sheet.paste(f, ((i % 4) * 480, (i // 4) * 270))
        sheet.save("work/stills.png"); sys.exit()
    import audio
    audio.mix(build.LINES, "work/mix.wav")
    N, step = DUR * FPS, 300
    jobs = [(a, min(a + step, N), f"work/full{a:05d}.mp4") for a in range(0, N, step)]
    with Pool(os.cpu_count()) as pool: pool.map(segment, jobs, chunksize=1)
    open("work/full.txt", "w").write("".join(f"file '{os.path.basename(j[2])}'\n" for j in jobs))
    out = "output/drama_bentong_animasi_v03.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "work/full.txt", "-i", "work/mix.wav",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(DUR), "-movflags", "+faststart", out], check=True)
    print(out)
