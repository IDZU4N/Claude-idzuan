"""Aksi dompet Hakim (19.2-24.3 s): seluk, buka, kepit, tarik, hulur, lepas ke tempurung.
Semua titik dalam koordinat rig hakim_a; wang mengikut jari melalui kinematik lengan yang sama."""
import numpy as np
from PIL import Image, ImageDraw
import rig

SC = 850 / 980                                       # skala Hakim pada skrin (lihat preview.put)
HX, HY = 1250, 1045
RX = 800                                             # kedudukan Razak
RZK = 610 / 975
BOWL = (RX + (337 - 198.5) * RZK, 1035 + (318 - 967) * RZK)     # pusat mulut tempurung di skrin
R = rig.RIG["hakim_a"]
CENTRE, FOOT = 357 / 2, 980 - 8
PIVOT = np.array(((R["hipL"][0] + R["hipR"][0]) / 2, R["waist"]), float)
GRIP = {"L": np.array((42., 590.)), "R": np.array((318., 578.))}
W0 = np.array((228., 446.))                           # pusat dompet di depan perut
OFF = np.array((-23., 5.))                            # pusat wang relatif kepada hujung jari

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def kf(t, pts):
    if t <= pts[0][0]: return np.asarray(pts[0][1], float)
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b: return np.asarray(x, float) + (np.asarray(y, float) - x) * ease((t - a) / (b - a))
    return np.asarray(pts[-1][1], float)

def rot(v, deg):                                     # sama arah dengan Image.rotate (koordinat imej)
    a = np.radians(deg); return np.array((np.cos(a) * v[0] + np.sin(a) * v[1], -np.sin(a) * v[0] + np.cos(a) * v[1]))

def lean_at(t): return float(kf(t, [(22.0, 0), (23.35, 23)]))

def body(sx, sy):                                    # skrin -> rig (badan tegak)
    return np.array(((sx - HX) / SC + CENTRE, (sy - HY) / SC + FOOT))

def screen(p): return (HX + (p[0] - CENTRE) * SC, HY + (p[1] - FOOT) * SC)
def unlean(p, lean): return PIVOT + rot(p - PIVOT, -lean)

REST = {k: np.array((R["elb" + k], GRIP[k]), float) for k in "LR"}

def ik(side, target):
    """Pulangkan [siku, hujung jari] supaya jari tiba di target (siku ke bawah & ke luar)."""
    S, E, G = np.array(R["sh" + side], float), *REST[side]
    l1, l2 = np.linalg.norm(E - S), np.linalg.norm(G - E)
    d = target - S; n = np.linalg.norm(d); n2 = min(max(n, abs(l1 - l2) + 1), l1 + l2 - 1); u = d / n
    a = (l1 * l1 - l2 * l2 + n2 * n2) / (2 * n2); h = np.sqrt(max(l1 * l1 - a * a, 0))
    mid = S + u * a; perp = np.array((-u[1], u[0]))
    c = [mid + perp * h, mid - perp * h]
    E2 = max(c, key=lambda p: p[1] + (0.3 * p[0] if side == "R" else -0.3 * p[0]))
    return np.array((E2, S + u * n2))

# titik sasaran wang di atas tempurung (dalam rangka badan selepas condong penuh)
_drop = unlean(body(BOWL[0] + 6, BOWL[1] - 30), 23)
_L = [(19.9, REST["L"]), (20.9, ik("L", W0 + (30, -40))), (21.25, ik("L", W0 + (26, -8))), (21.4, ik("L", W0 + (26, -8))),
      (22.2, ik("L", W0 + (-18, -76))), (22.75, np.array(((62., 398.), (-80., 322.)))), (23.35, ik("L", _drop - OFF)), (23.75, ik("L", _drop - OFF)),
      (24.3, ik("L", _drop - OFF + (46, -18)))]
_R = [(19.2, REST["R"]), (19.7, ik("R", np.array((286., 566.)))), (20.4, ik("R", W0 + (30, 14)))]
PINCH, FREE = 21.33, 23.7

def arms(t):
    l, r = kf(t, _L), kf(t, _R)
    return dict(reach={"L": (l[0], l[1], GRIP["L"]), "R": (r[0], r[1], GRIP["R"])}, lean=lean_at(t))

def wallet_pos(t): return kf(t, _R)[1] - (30, 14)

def note_img():
    n = Image.new("RGBA", (64, 34)); d = ImageDraw.Draw(n)
    d.rounded_rectangle((0, 0, 63, 33), 3, fill=(168, 130, 196), outline=(62, 38, 88), width=3)
    d.rectangle((6, 6, 57, 27), outline=(122, 86, 156), width=1); d.ellipse((22, 7, 42, 27), fill=(214, 190, 232))
    return n

def _paste(canvas, img, centre, angle=0.0):
    im = img.rotate(angle, Image.BICUBIC, expand=True) if angle else img
    canvas.alpha_composite(im, (int(round(centre[0] + rig.PAD - im.width / 2)), int(round(centre[1] + rig.PAD - im.height / 2))))

def thumb(canvas, at, angle):
    t = Image.new("RGBA", (104, 64)); d = ImageDraw.Draw(t)
    d.ellipse((8, 14, 96, 50), fill=(214, 146, 110), outline=(96, 50, 36), width=7)
    d.ellipse((16, 24, 36, 40), fill=(232, 178, 148))
    _paste(canvas, t.resize((26, 16), Image.LANCZOS), at, angle)

def wallet(canvas, c, opening):
    """Dompet terbuka ke atas; panel depan menutup wang & jari yang berada di dalamnya."""
    S = 3; w = Image.new("RGBA", (96 * S, 96 * S)); d = ImageDraw.Draw(w)
    box = lambda *v: [x * S for x in v]
    d.rounded_rectangle(box(6, 28, 90, 78), 9 * S, fill=(96, 58, 38), outline=(42, 24, 16), width=3 * S)
    d.line(box(12, 36, 84, 36), fill=(158, 110, 78), width=2 * S)
    if opening > 0.02:                                                    # mulut ruang wang
        d.rounded_rectangle(box(10, 28, 86, 28 + 9 * opening), 3 * S, fill=(40, 22, 14))
    _paste(canvas, w.resize((96, 96), Image.LANCZOS), (c[0], c[1] - 4))

def flap(canvas, c, opening):
    if opening <= 0.02: return
    S = 3; f = Image.new("RGBA", (96 * S, 48 * S)); d = ImageDraw.Draw(f); h = 26 * opening
    d.polygon([(12 * S, 44 * S), (84 * S, 44 * S), (80 * S, (44 - h) * S), (16 * S, (44 - h) * S)],
              fill=(116, 74, 50), outline=(42, 24, 16))
    _paste(canvas, f.resize((96, 48), Image.LANCZOS), (c[0], c[1] - 24 - 20 + 2))

def props(t):
    """Lapisan tambahan dalam rangka badan atas: penutup dompet, wang, dompet, ibu jari."""
    def draw(upper):
        if t < 19.7: return
        c = wallet_pos(t); opening = float(ease((t - 20.35) / 0.45))
        if t < 20.4:                                                      # dompet keluar dari poket
            layer = Image.new("RGBA", upper.size); wallet(layer, c, 0)
            cut = int(rig.PAD + 540 + 60 * ease((t - 19.9) / 0.4)); layer.paste((0, 0, 0, 0), (0, cut, upper.width, upper.height))
            upper.alpha_composite(layer); thumb(upper, c + (30, 12), 35); return
        tip = kf(t, _L)[1]
        flap(upper, c, opening)
        inside = c + (-4, -2)
        note_at = inside if t < PINCH else tip + OFF
        if t < FREE: _paste(upper, note_img(), note_at, 0 if t < PINCH else 14 * ease((t - PINCH) / 0.9))
        # panel depan dompet dilukis selepas wang & jari, jadi hanya bahagian yang ditarik keluar kelihatan
        front = Image.new("RGBA", upper.size); wallet(front, c, opening)
        if t >= 22.0:                                                     # jari sudah di luar: jangan tutup tangan
            a = np.array(front); keep = np.array(upper.getchannel("A")) > 0
            y, x = np.ogrid[:upper.height, :upper.width]
            away = np.hypot(x - tip[0] - rig.PAD, y - tip[1] - rig.PAD) < 34
            a[away & keep] = 0; front = Image.fromarray(a, "RGBA")
        upper.alpha_composite(front)
        thumb(upper, c + (32, 12), 35)
        if PINCH <= t < FREE: thumb(upper, tip + (-7, 4), -20)
    return draw

def falling_note(scene, t, dx=0, dy=0):
    """Wang selepas dilepaskan: jatuh ke dalam tempurung; separuh bawah terlindung oleh bibirnya."""
    if t < FREE: return
    at_rel = np.array(screen(PIVOT + rot(_drop - PIVOT, 23)))
    u = ease((t - FREE) / 0.35)
    cx, cy = at_rel + (np.array((BOWL[0] + 4, BOWL[1] - 7)) - at_rel) * u
    n = note_img().resize((int(64 * SC), int(34 * SC)), Image.LANCZOS).rotate(30 + 12 * u, Image.BICUBIC, expand=True)
    layer = Image.new("RGBA", scene.size)
    layer.paste(n, (int(cx + dx - n.width / 2), int(cy + dy - n.height / 2)), n)
    if u > 0.6: layer.paste((0, 0, 0, 0), (0, int(BOWL[1] + 3 + dy), scene.width, scene.height))
    scene.paste(layer, (0, 0), layer)
