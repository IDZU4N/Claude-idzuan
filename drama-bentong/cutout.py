"""Potong watak daripada lembaran (latar biru muda rata) -> work/<nama>_{a,b,head}.png"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
NAMES = {"hakim":"Hakim","ana":"Ana","razak":"Razak","perawat":"Perawat_Bentong","pembantu":"Terapis_Wanita"}
for key, f in NAMES.items():
    im = Image.open(f"assets/watak/Watak_{f}.png").convert("RGB")
    a = np.asarray(im).astype(int)
    bg = np.median(a[:15, :15].reshape(-1, 3), axis=0)
    near = (np.abs(a - bg).sum(2) < (11 if key == "perawat" else 26))   # baju putih
    m = Image.fromarray((near * 255).astype(np.uint8), "L").copy()
    w, h = m.size
    for x in range(0, w, 8):
        for y in (0, h - 1):
            if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
    for y in range(0, h, 8):
        for x in (0, w - 1):
            if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
    alpha = Image.fromarray(np.where(np.asarray(m) == 128, 0, 255).astype(np.uint8), "L")
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    # lubang latar yang terkurung (celah kaki/lengan) dan bayang lantai
    hole = Image.fromarray(((np.abs(a - bg).sum(2) < 9) & (np.asarray(alpha) > 0)).astype(np.uint8) * 255, "L").copy()
    al = np.array(alpha)
    while True:
        ys, xs = np.nonzero(np.asarray(hole) == 255)
        if len(xs) == 0: break
        ImageDraw.floodfill(hole, (int(xs[0]), int(ys[0])), 100)
        arr = np.asarray(hole); comp = arr == 100
        if comp.sum() > (2500 if key == "perawat" else 700): al[comp] = 0
        hole = Image.fromarray(np.where(comp, 0, arr).astype(np.uint8), "L").copy()
    yy = np.arange(a.shape[0])[:, None] > a.shape[0] * 0.90
    shadow = yy & (a[:, :, 2] > 190) & (a[:, :, 2] - a[:, :, 0] > 14) & (a[:, :, 0] > 160)
    al[shadow] = 0
    alpha = Image.fromarray(al, "L")
    rgba = im.convert("RGBA"); rgba.putalpha(alpha)
    # tiga komponen bersambung terbesar = berdiri, gaya tangan, kepala dekat
    lab = Image.fromarray((np.asarray(alpha) > 40).astype(np.uint8) * 255, "L").copy()
    parts = []
    while True:
        ys, xs = np.nonzero(np.asarray(lab) == 255)
        if len(xs) == 0: break
        ImageDraw.floodfill(lab, (int(xs[0]), int(ys[0])), 100)
        arr = np.asarray(lab); comp = arr == 100
        if comp.sum() > 20000: parts.append(comp)
        lab = Image.fromarray(np.where(comp, 0, arr).astype(np.uint8), "L").copy()
    parts.sort(key=lambda c: np.nonzero(c)[1].mean())
    assert len(parts) == 3, (key, len(parts))
    for n, comp in zip(("a", "b", "head"), parts):
        keep = Image.fromarray((comp * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
        c = rgba.copy()
        c.putalpha(Image.fromarray(np.minimum(np.asarray(alpha), np.asarray(keep))))
        c.crop(c.getchannel("A").getbbox()).save(f"work/{key}_{n}.png")
