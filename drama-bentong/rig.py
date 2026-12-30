"""Rig 2D berlapis: kepala, badan, lengan dan kaki dipotong daripada lembaran watak asal."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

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
}

def warp(img, mouth=None, o=0.0, eyes=(), blink=False, brows=(), brow=0.0, sad=0.0, gaze=0.0):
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
        mx, my, hw, curve = mouth
        for ex in (mx - hw, mx + hw):
            sy -= sad * mouth[2] * 0.3 * np.exp(-(((xx - ex) / r) ** 2 + ((yy - my + curve) / (r * 0.8)) ** 2))
    if gaze:                                  # anak mata bergerak kiri/kanan
        for ex, ey, rx, ry in eyes:
            sx -= gaze * rx * 0.33 * np.exp(-(((xx - ex) / (rx * 0.55)) ** 4 + ((yy - ey) / (ry * 0.8)) ** 4))
    if o > 0 and mouth:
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
    return Image.fromarray(out.astype(np.uint8), "RGBA")

def _mask(size, poly):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).polygon(poly, fill=255); return m

@lru_cache(maxsize=None)
def parts(name):
    im = Image.open(f"work/{name}.png").convert("RGBA"); r = RIG[name]
    W, H = im.width + 2 * PAD, im.height + 2 * PAD
    base = Image.new("RGBA", (W, H)); base.paste(im, (PAD, PAD))
    alpha = np.array(base.getchannel("A").filter(ImageFilter.MinFilter(5)))
    c = np.array(base).astype(int)            # buang cebisan latar biru muda di celah lengan/kaki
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

def _lift(l, hip, k, widen=1.0):
    """Pendekkan kaki dari pinggul (angkat tapak / duduk)."""
    if k > 0.999 and widen == 1.0: return l
    px, py = hip[0] + PAD, hip[1] + PAD
    return l.transform(l.size, Image.AFFINE, (1 / widen, 0, px - px / widen, 0, 1 / k, py - py / k), Image.BICUBIC)

def figure(name, o=0.0, blink=False, brow=0.0, head=0.0, lean=0.0, armL=0.0, armR=0.0,
           legL=0.0, legR=0.0, liftL=0.0, liftR=0.0, sit=0.0, hold=None, foreL=0.0, foreR=0.0,
           wallet=None, sad=0.0, gaze=0.0):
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
    upper = Image.new("RGBA", size)
    upper.alpha_composite(p["torso"])
    hd = p["head"]
    if o > 0 or blink or brow or sad or gaze:
        box = hd.getbbox(); crop = hd.crop(box); ox, oy = box[0] - PAD, box[1] - PAD
        mx, my, hw, curve = r["mouth"]
        crop = warp(crop, (mx - ox, my - oy, hw, curve), o, [(x - ox, y - oy, a, b) for x, y, a, b in r["eyes"]],
                    blink, [(x - ox, y - oy) for x, y in r["brows"]], brow, sad, gaze)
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
        top = _bend(arm, elbow, fore)
        upper.alpha_composite(_rot(top, ang, r[sh]))
    pivot = ((r["hipL"][0] + r["hipR"][0]) / 2, r["waist"])
    canvas.alpha_composite(_shift(_rot(upper, lean, pivot), 0, drop))
    foot = size[1] - PAD - 8
    return canvas, foot

def _shift(l, dx, dy):
    if not dx and not dy: return l
    return l.transform(l.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC)
