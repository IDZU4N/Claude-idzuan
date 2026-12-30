"""Pose mulut Hakim & Razak mengikut huruf Melayu, bermasa daripada alignment ElevenLabs."""
import json
import numpy as np

class Mouth(float):
    """Nilai = bukaan 0..1; span = bahagian lebar mulut yang terbuka (O/U lebih bulat)."""
    def __new__(cls, depth, span=1.0):
        m = super().__new__(cls, depth); m.span = span; return m
    def __hash__(self): return hash((float(self), self.span))
    def __eq__(self, o): return float(self) == o and self.span == getattr(o, "span", self.span)
    def __mul__(self, k): return Mouth(float(self) * k, self.span) if np.isscalar(k) else float(self) * k
    __rmul__ = __mul__

#        bukaan, span
POSE = {"tutup": (0.0, 1.0), "sedikit": (0.3, 0.95), "a": (1.0, 0.92), "e": (0.65, 1.0),
        "i": (0.45, 1.0), "o": (0.85, 0.7), "u": (0.55, 0.6)}

def pose(ch):
    ch = ch.lower()
    if ch in "aeiou": return ch
    if ch == "y": return "i"
    if ch == "w": return "u"
    if ch in "mbp" or not ch.isalpha(): return "tutup"
    return "sedikit"

def track(line, env, fps=30):
    """Senarai Mouth bagi setiap frame satu baris dialog."""
    A = json.load(open(f"audio/dialog/{line['cue']}_{line['who']}.json"))
    n = len(env); depth = np.zeros(n); span = np.ones(n); shut = np.zeros(n, bool)
    for ch, a, b in zip(A["characters"], A["character_start_times_seconds"], A["character_end_times_seconds"]):
        i, j = int(round(a * fps)), int(round(b * fps))
        d, s = POSE[pose(ch)]
        depth[i:j] = d; span[i:j] = s
        if ch.lower() in "mbp": shut[i:max(j, i + 1)] = True
    depth[env < 0.08] = 0                                  # senyap = tertutup
    k = np.array([.25, .5, .25])                           # peralihan licin, tiada lompatan
    depth = np.convolve(depth, k, "same"); span = np.convolve(np.pad(span, 1, mode="edge"), k, "valid")
    depth[shut] *= 0.15
    return [Mouth(round(float(d) * 20) / 20, round(float(s) * 20) / 20) for d, s in zip(depth, span)]
