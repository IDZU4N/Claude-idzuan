"""Senarai syot (boleh edit). t = masa mula (s). Kamera c = (cx, cy, zum)."""
# mulut = (x tengah, y garis bibir, separuh lebar); curve = tinggi sudut bibir
FACES = {
 "hakim":    {"mouth": (343, 440, 48), "curve": 16},
 "ana":      {"mouth": (503, 389, 46), "curve": 9},
 "razak":    {"mouth": (403, 527, 50), "curve": 7},
 "perawat":  {"mouth": (473, 485, 56), "curve": 6},
 "pembantu": {"mouth": (484, 458, 45), "curve": 24},
}
ST1, ST4 = "babak/Babak_01_Razak_Dan_Hakim", "babak/Babak_04_Rumah_Hakim_Ana_telefon"
KAUNTER, TUNGGU = "latar/Latar_Kaunter_Bentong", "latar/Latar_Ruang_Menunggu_Bentong"
BILIK = "latar/Latar_Bilik_Rawatan_3_Bentong"
BG = {"jalan": (ST1, (0.0, 0.0, 0.27, 0.7)), "jalan2": (ST1, (0.72, 0.05, 1.0, 0.75)),
      "rumah": (ST4, (0.79, 0.0, 1.0, 0.68)), "rumah2": (ST4, (0.0, 0.0, 0.17, 0.6)),
      "kaunter": (KAUNTER, (0.25, 0.1, 0.75, 0.75)), "bilik": (BILIK, (0.35, 0.05, 0.85, 0.75))}

def img(t, name, c0, c1, **k): return dict(t=t, kind="img", img=name, c0=c0, c1=c1, **k)
def cu(t, who, bg, x, **k): return dict(t=t, kind="cu", who=who, bg=BG[bg][0], box=BG[bg][1], x=x, **k)
def stage(t, name, cast, c0=(0.5, 0.5, 1.0), c1=(0.5, 0.5, 1.05), **k):
    return dict(t=t, kind="stage", img=name, cast=cast, c0=c0, c1=c1, **k)

B2, B3 = "babak/Babak_02_Hakim_Sakit_Pinggang", "babak/Babak_03_Razak_Membantu"
B5, B6 = "babak/Babak_05_Pendaftaran", "babak/Babak_06_Konsultasi"

SHOTS = [
 img(0, ST1, (0.0, 0.3, 1.3), (0.55, 0.45, 1.04)),
 cu(8, "razak", "jalan", 0.55),
 cu(13.4, "hakim", "jalan2", 0.42),
 cu(16.4, "razak", "jalan", 0.55),
 img(19.2, ST1, (0.55, 0.4, 1.05), (0.5, 0.36, 1.25)),
 img(24.2, B2, (0.62, 0.45, 1.25), (0.62, 0.42, 1.4)),
 img(28.6, B3, (0.5, 0.5, 1.0), (0.55, 0.5, 1.12)),
 cu(34.2, "hakim", "jalan2", 0.45),
 img(38.0, B3, (0.28, 0.55, 1.7), (0.28, 0.55, 1.9)),
 img(40, ST4, (0.5, 0.5, 1.0), (0.48, 0.5, 1.1), fade=0.9),
 cu(41.8, "ana", "rumah2", 0.56),
 img(46.9, ST4, (0.35, 0.45, 1.3), (0.33, 0.45, 1.45)),
 cu(54.3, "ana", "rumah2", 0.56),
 img(59.2, ST4, (0.6, 0.45, 1.2), (0.66, 0.42, 1.45)),
 cu(64.2, "ana", "rumah2", 0.56),
 cu(69.9, "hakim", "rumah", 0.44),
 stage(75, KAUNTER, [("pembantu_a", 0.70, 0.70, 990, 700), ("hakim_a", -0.08, 0.28, 1040, 780),
                     ("ana_a", -0.2, 0.15, 1040, 740)], walk=2.0, fade=0.8),
 cu(77.0, "pembantu", "kaunter", 0.55),
 cu(83.0, "hakim", "kaunter", 0.45),
 img(86.6, B5, (0.5, 0.5, 1.0), (0.45, 0.48, 1.18)),
 stage(91, TUNGGU, [("hakim_a", -0.08, 0.50, 1040, 780), ("ana_a", -0.22, 0.34, 1040, 740)], walk=3.5),
 img(100, B6, (0.5, 0.5, 1.0), (0.5, 0.5, 1.06), fade=0.6),
 cu(101.6, "perawat", "bilik", 0.58),
 img(105.6, B6, (0.52, 0.5, 1.5), (0.52, 0.48, 1.75)),
 cu(114.8, "perawat", "bilik", 0.58),
 stage(121.5, BILIK, [("hakim_a", 0.36, 0.36, 1420, 1250), ("perawat_b", 0.70, 0.70, 1420, 1270, True)],
       c0=(0.55, 0.45, 1.05), c1=(0.6, 0.42, 1.15)),
 dict(t=128.8, kind="cards", bg=BILIK, box=(0.0, 0.0, 1.0, 1.0), cast=[("perawat_b", 0.18, 0.18, 1060, 850)]),
 img(145.4, B6, (0.5, 0.45, 1.15), (0.55, 0.45, 1.25)),
 cu(146.2, "pembantu", "bilik", 0.55),
 cu(150.4, "hakim", "bilik", 0.42),
 cu(155.4, "perawat", "bilik", 0.58),
 stage(160, KAUNTER, [("hakim_a", 0.25, 0.62, 1040, 780), ("ana_a", 0.11, 0.48, 1040, 740)], walk=3.0, fade=0.6),
 img(163.0, B3, (0.4, 0.45, 1.25), (0.33, 0.45, 1.45), memory=True, fade=0.6),
 stage(166.2, TUNGGU, [("hakim_a", 0.56, 0.56, 1040, 800), ("ana_a", 0.39, 0.39, 1040, 760)],
       c0=(0.5, 0.5, 1.12), c1=(0.5, 0.5, 1.02), fade=0.6),
 dict(t=171, kind="end", fade=0.9),
]
