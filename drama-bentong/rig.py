"""Rig 2D berlapis: kepala, badan, lengan dan kaki dipotong daripada lembaran watak asal."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from visemes import Mouth

PAD = 260
RIG = {
 "hakim_a": dict(
    head=[(105,0),(272,0),(272,155),(235,175),(222,197),(158,197),(140,172),(105,150)], neck=(190,182),
    armL=[(72,200),(92,228),(84,380),(76,515),(84,602),(25,608),(0,515),(28,290)], shL=(88,225),
    armR=[(300,200),(283,232),(290,380),(294,515),(280,608),(334,608),(357,512),(338,290)], shR=(288,222),
    legL=[(72,520),(183,520),(179,660),(170,980),(45,980),(72,660)], hipL=(130,545),
    legR=[(183,520),(288,520),(283,660),(312,980),(192,980),(187,660)], hipR=(238,545), waist=565, knee=765, elbL=(58,398), elbR=(318,398),
    mouth=(158,129,19,6), eyes=[(143,88,11,5),(187,84,11,5)], brows=[(143,74),(186,70)]),
 "hakim_b": dict(
    head=[(180,0),(345,0),(345,150),(295,170),(270,188),(222,178),(190,150)], neck=(258,170),
    legL=[(92,500),(205,510),(215,600),(175,700),(135,975),(20,975),(60,760)], hipL=(165,540),
    legR=[(205,510),(312,540),(290,700),(292,975),(150,975),(170,740),(215,600)], hipR=(250,545), waist=548, knee=750,
    mouth=(215,121,19,4), eyes=[(208,80,10,6),(246,86,10,6)], brows=[(209,66),(248,72)]),
 "razak_a": dict(
    head=[(75,0),(248,0),(245,160),(208,200),(190,208),(125,208),(92,180),(80,150)], neck=(158,195),
    legL=[(45,535),(157,535),(157,720),(140,963),(25,963),(38,720)], hipL=(100,555),
    legR=[(157,535),(270,535),(275,720),(292,963),(170,963),(157,720)], hipR=(215,555), waist=545, knee=752,
    mouth=(158,167,19,3), eyes=[(128,115,12,7),(185,115,12,7)], brows=[(127,97),(188,97)]),
 "razak_b": dict(
    head=[(35,0),(205,0),(208,185),(172,205),(120,210),(72,190),(38,150)], neck=(128,195),
    legL=[(5,525),(112,540),(122,790),(150,975),(0,975),(0,700)], hipL=(75,550),
    legR=[(112,540),(218,535),(215,720),(190,800),(260,975),(122,930),(122,790)], hipR=(165,550), waist=545, knee=765,
    mouth=(161,171,18,3), eyes=[(126,122,11,7),(181,117,11,7)], brows=[(126,104),(183,99)]),
 "ana_a": dict(clean=False,
    head=[(82,0),(221,0),(216,110),(189,157),(141,157),(90,110)], neck=(165,150),
    armL=[(46,237),(64,335),(56,475),(55,592),(5,592),(0,505),(13,312)], shL=(50,248), elbL=(28,408),
    armR=[(243,237),(276,312),(298,510),(288,592),(240,592),(240,515),(252,344)], shR=(247,248), elbR=(272,408),
    legL=[(55,932),(150,932),(150,978),(55,978)], hipL=(100,932),
    legR=[(150,932),(230,932),(230,978),(150,978)], hipR=(190,932), waist=932, knee=945,
    mouth=(161,112,17,5), eyes=[(147,66,9,5),(185,69,9,5)], brows=[(147,54),(186,56)]),
 "perawat_a": dict(clean=False,
    head=[(109,0),(226,0),(226,120),(194,155),(146,155),(109,120)], neck=(170,150),
    legL=[(50,540),(170,540),(170,600),(136,972),(37,972),(55,707)], hipL=(110,560),
    legR=[(170,540),(283,540),(285,707),(292,972),(194,972),(170,600)], hipR=(230,560), waist=565, knee=728,
    mouth=(169,127,18,4), eyes=[(145,85,9,5),(190,85,9,5)], brows=[(145,73),(190,73)]),
 "perawat_b": dict(clean=False,
    head=[(93,0),(216,0),(214,120),(189,155),(136,155),(104,120)], neck=(165,152),
    armR=[(250,272),(300,300),(375,216),(468,224),(462,282),(378,308),(266,372)], shR=(268,315), elbR=(280,348),
    legL=[(23,432),(140,432),(140,972),(0,972)], hipL=(90,440),
    legR=[(140,432),(280,432),(280,972),(140,972)], hipR=(215,440), waist=432, knee=720,
    mouth=(180,123,17,4), eyes=[(155,79,9,5),(194,75,9,5)], brows=[(155,66),(194,63)]),
 "pembantu_a": dict(clean=False,
    head=[(77,0),(194,0),(203,160),(157,162),(141,152),(125,152),(88,162)], neck=(135,152),
    legL=[(45,554),(144,554),(144,972),(70,972)], hipL=(105,556),
    legR=[(144,554),(232,554),(210,972),(144,972)], hipR=(178,556), waist=556, knee=727,
    mouth=(132,125,17,8), eyes=[(107,84,10,5),(149,80,10,5)], brows=[(106,71),(150,66)]),
}

# garis bukaan mulut yang dijejak dari sudut ke sudut (koordinat imej asal)
LIPS = {
 "cu_hakim": [(304,416),(315,424),(330,428),(348,427),(366,422),(387,418),(409,410)],
 "cu_razak": [(330,522),(349,524),(367,525),(385,527),(397,529),(409,527),(427,527),(445,529),(466,527)],
 "hakim_a": [(143,128.2),(147.2,131.4),(154.4,132.6),(162.8,131.6),(171.2,129.8),(179.6,126.8)],
 "hakim_b": [(199.2,123.8),(204.2,128.4),(211.4,130.2),(221,131),(232.4,129.4)],
 "razak_a": [(132.8,164.6),(140,163.8),(149.6,164.6),(155.6,165),(162.8,164.6),(171.2,164.3),(177.8,164.6)],
 "razak_b": [(140,174.6),(149,172.4),(157.4,171.8),(165.8,170.6),(174.2,169.4),(182,167.8)],
 "Babak_03_hakim": [(1088,302),(1095,303),(1101,300),(1108,294.5),(1115,290),(1124,280)],
 "Babak_03_razak": [(472.3,385.8),(477.3,383),(483,379.6),(488.8,377.2),(493.6,374)],
 "Babak_04_hakim": [(614.4,253),(624,251.4),(633.6,248.8),(643.2,245.4),(650.4,242)],
 "Babak_06_hakim": [(945,434.5),(950,434.8),(956,434.5),(961,433),(965.5,430.5)],
}

def open_lips(img, pts, o, depth=0.085):
    """Turunkan bibir bawah & dagu sedikit mengikut garis bibir; bentuk kanta, tirus di sudut."""
    px = np.array([p[0] for p in pts], float); py = np.array([p[1] for p in pts], float)
    wd = px[-1] - px[0]
    x0, x1 = max(int(px[0] - 4), 0), min(int(px[-1] + 5), img.width)
    y0, y1 = max(int(py.min() - 4), 0), min(int(py.max() + wd * 0.75), img.height)
    S = 4; box = img.crop((x0, y0, x1, y1))
    src = np.array(box.resize((box.width * S, box.height * S), Image.BICUBIC)).astype(np.float32)
    H, W = src.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X = x0 + (xx + .5) / S; Y = y0 + (yy + .5) / S
    top = np.interp(X, px, py)
    u = np.clip(((X - px[0]) / wd * 2 - 1) / getattr(o, "span", 1.0), -1, 1)
    d = float(o) * depth * wd * (1 - u * u)
    rel = Y - top
    fall = np.clip((wd * 0.62 - rel) / (wd * 0.34), 0, 1); fall = fall * fall * (3 - 2 * fall)
    back = np.where(rel > 0, np.minimum(d * fall, rel), 0) * S
    sy = np.clip(yy - back, 0, H - 1); lo = sy.astype(int); f = (sy - lo)[..., None]
    xi = xx.astype(int)
    out = src[lo, xi] * (1 - f) + src[np.minimum(lo + 1, H - 1), xi] * f
    edge = 1.0 / S + wd * 0.006
    cover = np.clip(rel / edge, 0, 1) * np.clip((d - rel) / edge, 0, 1)
    depth_in = np.clip(rel / np.maximum(d, 1e-3), 0, 1)[..., None]     # atas lebih gelap, bawah lidah
    inner = np.array((62, 24, 24), np.float32) * (1 - depth_in) + np.array((128, 60, 58), np.float32) * depth_in
    out[..., :3] = out[..., :3] * (1 - cover[..., None]) + inner * cover[..., None]
    patch = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode).resize(box.size, Image.LANCZOS)
    res = img.copy(); res.paste(patch, (x0, y0)); return res

def warp(img, mouth=None, o=0.0, eyes=(), blink=False, brows=(), brow=0.0, sad=0.0, gaze=0.0, lips=None):
    """Ubah piksel wajah sedia ada (tiada lukisan wajah baharu): mulut, kelopak mata, kening."""
    src = np.array(img).astype(np.float32); H, W = src.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); sy = yy.copy(); shade = np.zeros((H, W), np.float32)
    for bx, by in brows:                      # brow > 0 naik (terkejut), < 0 turun (sakit)
        s = max(W, 1); r = (mouth[2] if mouth else 20) * 0.9
        sy += brow * np.exp(-(((xx - bx) / r) ** 2 + ((yy - by) / (r * 0.45)) ** 2))
    sx = xx.copy()
    if sad and brows and mouth:               # hujung dalam kening naik, sudut bibir turun
        cxm = np.mean([b[0] for b in brows]); r = mouth[2] * 0.55
        for bx, by in brows:
            ix = bx + (r * 0.55 if bx < cxm else -r * 0.55)
            sy += sad * mouth[2] * 0.3 * np.exp(-(((xx - ix) / r) ** 2 + ((yy - by) / (r * 0.7)) ** 2))
    if gaze:                                  # anak mata bergerak kiri/kanan
        for ex, ey, rx, ry in eyes:
            sx -= gaze * rx * 0.33 * np.exp(-(((xx - ex) / (rx * 0.55)) ** 4 + ((yy - ey) / (ry * 0.8)) ** 4))
    if o > 0 and mouth and not lips:
        mx, my, hw, curve = mouth; amp = o * hw * 0.34
        u = (xx - mx) / hw; d = amp * np.clip(1 - u * u, 0, 1) ** 1.3
        rel = yy - (my - curve * u * u)
        m = (rel > 0) & (d > 0.2) & (rel < hw * 1.4)
        fall = np.clip(1 - (rel - hw * 0.4) / (hw * 0.9), 0, 1)
        sy = np.where(m, np.maximum(yy - d * fall, yy - rel), sy)
        shade = np.where(m, np.clip(np.minimum(rel + .5, d - rel + .5), 0, 1) * 0.92, 0)
    if blink:
        for ex, ey, rx, ry in eyes:          # kelopak atas diregang menutup mata
            u = (xx - ex) / (rx * 1.25); top = ey - ry * 2.1; bot = ey + ry * 0.55
            cover = np.clip(1 - u ** 4, 0, 1)
            m = (np.abs(u) < 1) & (yy > top) & (yy <= bot + ry)
            k = (yy - top) / (bot - top)
            closed = np.where(yy <= bot, top + np.clip(k, 0, 1) * ry * 1.0, yy)
            sy = np.where(m, sy * (1 - cover) + closed * cover, sy)
            lash = bot - ry * 0.5 * np.clip(u * u, 0, 1)
            line = np.clip(1.6 - np.abs(yy - lash) / max(ry * 0.16, 1), 0, 1) * (np.abs(u) < 0.82)
            shade = np.maximum(shade, line * 0.8)
    sy = np.clip(sy, 0, H - 1); lo = np.floor(sy).astype(int); f = (sy - lo)[..., None]
    xi = np.clip(np.round(sx), 0, W - 1).astype(int)
    out = src[lo, xi] * (1 - f) + src[np.minimum(lo + 1, H - 1), xi] * f
    out[..., :3] = out[..., :3] * (1 - shade[..., None]) + np.array((70, 32, 30), np.float32) * shade[..., None]
    res = Image.fromarray(out.astype(np.uint8), "RGBA")
    return open_lips(res, lips, o) if lips and o > 0 else res

def _mask(size, poly):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).polygon(poly, fill=255); return m

@lru_cache(maxsize=None)
def parts(name):
    im = Image.open(f"work/{name}.png").convert("RGBA"); r = RIG[name]
    W, H = im.width + 2 * PAD, im.height + 2 * PAD
    base = Image.new("RGBA", (W, H)); base.paste(im, (PAD, PAD))
    alpha = np.array(base.getchannel("A").filter(ImageFilter.MinFilter(5)))
    c = np.array(base).astype(int)            # buang cebisan latar biru muda di celah lengan/kaki
    if not r.get("clean", True):              # pakaian biru/putih: jangan kikis mengikut warna
        alpha_keep = alpha.copy()
    alpha[(c[..., 2] > 225) & (c[..., 1] > 215) & (c[..., 2] - c[..., 0] > 9) & (c[..., 0] > 180)
          & (np.arange(H)[:, None] > PAD + r["neck"][1])] = 0
    # semua cebisan latar biru pucat di bawah leher (baju/seluar tiada warna ini; butang putih neutral)
    pale = (c[..., :3].min(2) > 112) & (c[..., 2] - c[..., 0] >= 6) & (np.arange(H)[:, None] > PAD + r["neck"][1])
    alpha[pale] = 0
    grey = (c[..., :3].min(2) > 150) & (c[..., 2] >= c[..., 0]) & (np.arange(H)[:, None] > PAD + r["neck"][1])
    for _ in range(6):
        clear = alpha < 40
        near = clear.copy()
        near[1:] |= clear[:-1]; near[:-1] |= clear[1:]; near[:, 1:] |= clear[:, :-1]; near[:, :-1] |= clear[:, 1:]
        alpha[near & grey] = 0
    if not r.get("clean", True):
        alpha = alpha_keep
    taken = np.zeros_like(alpha, bool); out = {}
    def layer(mask):
        l = base.copy(); l.putalpha(Image.fromarray(np.where(mask, alpha, 0).astype(np.uint8))); return l
    shift = lambda poly: [(x + PAD, y + PAD) for x, y in poly]
    for k in ("head", "armL", "armR"):
        if k in r:
            m = np.array(_mask((W, H), shift(r[k]))) > 0; out[k] = layer(m); taken |= m
    below = np.zeros_like(taken); below[PAD + r["waist"]:] = True
    for k in ("legL", "legR"):
        m = np.array(_mask((W, H), shift(r[k]))) > 0; out[k] = layer(m & ~taken)
        taken |= m & below
    out["torso"] = layer(~taken)
    return out

def _rot(l, deg, pivot):
    return l if abs(deg) < 0.05 else l.rotate(deg, Image.BICUBIC, center=(pivot[0] + PAD, pivot[1] + PAD))

def _band(l, y0, y1):
    out = Image.new("RGBA", l.size); y0, y1 = max(int(y0), 0), min(int(y1), l.height)
    out.paste(l.crop((0, y0, l.width, y1)), (0, y0)); return out

def _bend(l, joint, deg, soft=55):
    """Putar bahagian bawah sendi dengan peralihan licin supaya lengan tidak patah."""
    if abs(deg) < 0.05: return l
    box = l.getbbox()
    if not box: return l
    jx, jy = joint[0] + PAD, joint[1] + PAD; R = int(np.hypot(box[3] - jy, box[2] - box[0])) + soft
    x0, y0 = max(min(box[0], jx - R), 0), max(min(box[1], jy - R), 0)
    x1, y1 = min(max(box[2], jx + R), l.width), min(max(box[3], jy + R), l.height)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); sx, sy = xx, yy
    for _ in range(6):
        w = np.clip((sy - jy + soft) / (2 * soft), 0, 1); w = w * w * (3 - 2 * w)
        a = np.radians(deg) * w; ca, sa = np.cos(a), np.sin(a)
        nx = jx + ca * (xx - jx) - sa * (yy - jy); ny = jy + sa * (xx - jx) + ca * (yy - jy)
        sx, sy = (sx + nx) / 2, (sy + ny) / 2
    src = np.array(l); out = np.zeros_like(src)
    xi = np.clip(np.round(sx).astype(int), 0, l.width - 1); yi = np.clip(np.round(sy).astype(int), 0, l.height - 1)
    out[y0:y1, x0:x1] = src[yi, xi]
    return Image.fromarray(out, "RGBA")

def _fold(l, joint, deg, soft=115):
    """Bongkok: bahagian atas berputar di pinggang, peralihan licin supaya kain tidak terbelah."""
    if abs(deg) < 0.05: return l
    box = l.getbbox()
    jx, jy = joint[0] + PAD, joint[1] + PAD
    x0, y0 = max(box[0] - PAD, 0), max(box[1] - PAD, 0)
    x1, y1 = min(box[2] + PAD, l.width), min(box[3], l.height)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); sx, sy = xx, yy
    for _ in range(10):
        w = np.clip((jy + soft - sy) / (2 * soft), 0, 1); w = w * w * (3 - 2 * w)
        a = np.radians(deg) * w; ca, sa = np.cos(a), np.sin(a)
        nx = jx + ca * (xx - jx) - sa * (yy - jy); ny = jy + sa * (xx - jx) + ca * (yy - jy)
        sx, sy = (sx + nx) / 2, (sy + ny) / 2
    src = np.array(l).astype(np.float32); src[..., :3] *= src[..., 3:] / 255          # alpha pra-darab
    sx = np.clip(sx, 0, l.width - 1.001); sy = np.clip(sy, 0, l.height - 1.001)
    xi, yi = sx.astype(int), sy.astype(int); fx, fy = (sx - xi)[..., None], (sy - yi)[..., None]
    v = ((src[yi, xi] * (1 - fx) + src[yi, xi + 1] * fx) * (1 - fy)
         + (src[yi + 1, xi] * (1 - fx) + src[yi + 1, xi + 1] * fx) * fy)
    v[..., :3] *= 255 / np.maximum(v[..., 3:], 1)
    out = np.array(l); out[y0:y1, x0:x1] = np.clip(v + .5, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

def _trim(l, side):
    """Buang jalur baju/seluar badan yang terbawa bersama lengan (nampak sebagai garis gelap bila berputar)."""
    a = np.array(l); y, x = np.ogrid[:l.height, :l.width]; y, x = y - PAD, x - PAD
    if side == "L":
        edge = np.interp(y, [300, 342, 417, 472, 520, 545, 575, 610], [96, 90, 81, 68, 66, 73, 75, 70])
        cut = (y > 300) & (x > edge)
    else:
        cut = (y > 572) & (x < 286)
    a[..., 3][cut] = 0
    return Image.fromarray(a, "RGBA")

def _pose_arm(l, S, E0, G0, E, G, rad=30):
    """Lengan atas (S→E) dan lengan bawah (E→G) sebagai dua kepingan bertindih bulat di siku.
    Panjang dipendekkan sepanjang paksi sahaja (kesan lengan menghala ke kamera), tebal kekal."""
    S, E0, G0, E, G = (np.array(p, float) + PAD for p in (S, E0, G0, E, G))
    u = (E0 - S) / np.linalg.norm(E0 - S)
    yy, xx = np.ogrid[:l.height, :l.width]
    along = (xx - E0[0]) * u[0] + (yy - E0[1]) * u[1]; disc = np.hypot(xx - E0[0], yy - E0[1]) <= rad
    a = np.array(l)
    def piece(m, p0, q0, p1, q1):
        p = a.copy(); p[..., 3] = np.where(m, p[..., 3], 0)
        v0, v1 = q0 - p0, q1 - p1
        axis = lambda v: np.column_stack((v / np.linalg.norm(v), np.array((-v[1], v[0])) / np.linalg.norm(v)))
        k = np.linalg.norm(v1) / np.linalg.norm(v0)
        A = axis(v0) @ np.diag((1 / k, 1)) @ axis(v1).T; t = p0 - A @ p1
        return Image.fromarray(p, "RGBA").transform(l.size, Image.AFFINE, (A[0, 0], A[0, 1], t[0], A[1, 0], A[1, 1], t[1]), Image.BICUBIC)
    out = piece((along <= 0) | disc, S, E0, S, E)
    out.alpha_composite(piece((along > 0) | disc, E0, G0, E, G))
    return out

def _lift(l, hip, k, widen=1.0):
    """Pendekkan kaki dari pinggul (angkat tapak / duduk)."""
    if k > 0.999 and widen == 1.0: return l
    px, py = hip[0] + PAD, hip[1] + PAD
    return l.transform(l.size, Image.AFFINE, (1 / widen, 0, px - px / widen, 0, 1 / k, py - py / k), Image.BICUBIC)

def figure(name, o=0.0, blink=False, brow=0.0, head=0.0, lean=0.0, armL=0.0, armR=0.0,
           legL=0.0, legR=0.0, liftL=0.0, liftR=0.0, sit=0.0, hold=None, foreL=0.0, foreR=0.0,
           wallet=None, sad=0.0, gaze=0.0, props=None, reach=None):
    """Sudut dalam darjah (+ = lawan jam). lift 0..1 angkat kaki. Pulangkan (imej, y tapak)."""
    r = RIG[name]; p = parts(name); size = p["torso"].size
    canvas = Image.new("RGBA", size)
    knee = r.get("knee", 0); thigh = 1 - 0.72 * sit
    drop = sit * 0.72 * max(knee - r["waist"], 0)
    for k, ang, lf in (("legL", legL, liftL), ("legR", legR, liftR)):
        hip = r["hip" + k[-1]]
        l = p[k]
        if lf > 0.001:           # melangkah: paha dipendekkan, betis & tapak naik, lutut bengkok
            knee = r["knee"]; W_, H_ = size; cut = PAD + knee
            shank = _band(l, cut - 14, H_); thigh_l = _band(l, 0, cut + 14)
            up = (knee - hip[1]) * 0.11 * lf
            kx = hip[0]
            shank = _lift(shank, (kx, knee), 1 - 0.07 * lf, 1 + 0.07 * lf)
            shank = _shift(_rot(shank, (-7 if k == "legL" else 7) * lf, (kx, knee)), (-4 if k == "legL" else 4) * lf, -up - 8 * lf)
            thigh_l = _rot(_lift(thigh_l, hip, 1 - 0.11 * lf, 1 + 0.05 * lf), (5 if k == "legL" else -5) * lf, hip)
            l = shank; l.alpha_composite(thigh_l)
        if sit > 0.001:          # duduk: paha dipendekkan (pandangan depan), betis kekal
            cut = PAD + knee; top = PAD + r["waist"] - 40
            up = l.crop((0, top, size[0], cut)); w2 = int(size[0] * (1 + 0.16 * sit))
            up = up.resize((w2, max(1, int(up.height * thigh))), Image.BICUBIC)
            seat = Image.new("RGBA", size)
            seat.paste(l.crop((0, cut, size[0], size[1])), (0, cut))
            cx = hip[0] + PAD; scale = w2 / size[0]
            seat.alpha_composite(up.crop((int(cx * (scale - 1)), 0, int(cx * (scale - 1)) + size[0], up.height)), (0, cut - up.height))
            l = seat
        canvas.alpha_composite(_rot(l, ang, hip))
    pivot = ((r["hipL"][0] + r["hipR"][0]) / 2, r["waist"])
    canvas.alpha_composite(_shift(p["torso"], 0, drop))
    canvas = _fold(canvas, (pivot[0], pivot[1] + drop), lean)      # badan & kaki satu kain, tiada sambungan
    upper = Image.new("RGBA", size)                                 # kepala & lengan ikut bahagian atas
    hd = p["head"]
    if o > 0 or blink or brow or sad or gaze:
        box = hd.getbbox(); crop = hd.crop(box); ox, oy = box[0] - PAD, box[1] - PAD
        mx, my, hw, curve = r["mouth"]
        crop = warp(crop, (mx - ox, my - oy, hw, curve), o, [(x - ox, y - oy, a, b) for x, y, a, b in r["eyes"]],
                    blink, [(x - ox, y - oy) for x, y in r["brows"]], brow, sad, gaze,
                    [(x - ox, y - oy) for x, y in LIPS[name]] if name in LIPS else None)
        hd = hd.copy(); hd.paste(crop, box[:2])
    upper.alpha_composite(_rot(hd, head, r["neck"]))
    hand = None
    for k, ang, fore, sh in (("armL", armL, foreL, "shL"), ("armR", armR, foreR, "shR")):
        if k not in p: continue
        elbow = r["elb" + k[-1]]; arm = p[k]
        arm = arm.copy()
        if k == "armL" and hold is not None:           # wang di tangan
            arm.alpha_composite(hold, (PAD + 14, PAD + 574))
        if k == "armR" and wallet is not None:
            arm.alpha_composite(wallet, (PAD + 292, PAD + 560))
        if reach:                # sasaran siku & hujung jari diberi terus (aksi dompet)
            E, G, G0 = reach[k[-1]]
            if np.hypot(*np.subtract(E, elbow)) > 40:            # tampalan bahu
                upper.alpha_composite(_band(arm, 0, PAD + r[sh][1] + 40))
            upper.alpha_composite(_pose_arm(_trim(arm, k), r[sh], elbow, G0, E, G))
            continue
        top = _bend(arm, elbow, fore)
        upper.alpha_composite(_rot(top, ang, r[sh]))
    if props: props(upper)
    canvas.alpha_composite(_shift(_rot(upper, lean, pivot), 0, drop))
    foot = size[1] - PAD - 8
    return canvas, foot

def _shift(l, dx, dy):
    if not dx and not dy: return l
    return l.transform(l.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC)
