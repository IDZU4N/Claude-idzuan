"""Letak gambar kucing pada skrin telefon Ana sahaja (piksel hijau-biru skrin; jari & takuk kekal)."""
import numpy as np
from PIL import Image, ImageFilter
SRC = "assets/babak/Babak_04_Rumah_Hakim_Ana.png"
OUT = "assets/babak/Babak_04_Rumah_Hakim_Ana_telefon.png"
QUAD = [(1289, 320), (1346, 325), (1318, 453), (1261, 445)]      # kiri-atas, kanan-atas, kanan-bawah, kiri-bawah

base = Image.open(SRC).convert("RGB")
cat = Image.open("assets/kucing_telefon.webp").convert("RGB")
cw, ch = 880, 1960                                               # nisbah skrin; muka kucing penuh
canvas = Image.new("RGB", (cw, ch), cat.getpixel((5, 5)))
canvas.paste(cat, ((cw - cat.width) // 2, ch - cat.height))

def coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]; b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float))

S = 4                                                            # supersampel supaya tepi licin
big = [(x * S, y * S) for x, y in QUAD]
warped = canvas.transform((base.width * S, base.height * S), Image.PERSPECTIVE,
                          coeffs(big, [(0, 0), (cw, 0), (cw, ch), (0, ch)]), Image.BICUBIC).resize(base.size, Image.LANCZOS)
a = np.array(base).astype(int)
screen = (a[..., 1] - a[..., 0] > 35) & (a[..., 2] - a[..., 0] > 35)
box = np.zeros_like(screen); box[310:462, 1255:1355] = True
mask = Image.fromarray(((screen & box) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
Image.composite(warped, base, mask).save(OUT)
changed = np.nonzero((np.array(Image.open(OUT)).astype(int) != a).any(2))
print("kawasan berubah x", changed[1].min(), changed[1].max(), "y", changed[0].min(), changed[0].max())
