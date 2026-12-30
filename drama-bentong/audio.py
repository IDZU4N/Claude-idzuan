"""Campuran audio: dialog + petikan lagu (ducking) + SFX ringkas yang dijana dengan kod."""
import glob, subprocess, json, os, re, wave
import numpy as np
SR, DUR = 48000, 180
SONG_START = 116.8   # 180s terakhir lagu, jadi penghujungnya ialah penghujung asal
rng = np.random.default_rng(7)

def db(x): return 10 ** (x / 20)

def lowpass(x, n): return np.convolve(x, np.ones(n) / n, "same")

def add(mix, at, sig, gain):
    i = int(at * SR); j = min(i + len(sig), len(mix))
    if sig.ndim == 1: sig = sig[:, None]
    mix[i:j] += sig[:j - i] * gain

def step_sound():
    n = int(0.09 * SR); t = np.arange(n) / SR
    return lowpass(rng.standard_normal(n), 30) * np.exp(-t * 55) * 4

def click():
    n = int(0.25 * SR); t = np.arange(n) / SR
    return (np.sin(2*np.pi*180*t) + lowpass(rng.standard_normal(n), 12) * 2) * np.exp(-t * 28)

def chirp():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return np.sin(2*np.pi*(3200*t + 4000*t*t)) * np.sin(np.pi * t / 0.12)

def sfx():
    m = np.zeros((DUR * SR, 2), np.float32)
    for a, b, g in [(0, 40, -38), (40, 75, -52), (75, 160, -50), (160, 171, -44)]:  # suasana
        n = int((b - a) * SR); amb = lowpass(rng.standard_normal(n), 40) * 3
        f = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (SR * 0.8))
        add(m, a, amb * f, db(g))
    for t in (2.1, 3.0, 6.4, 14.9, 26.0, 33.0, 38.6): add(m, t, chirp(), db(-34)); add(m, t + 0.17, chirp(), db(-37))
    for a, b in [(0.6, 7.0), (75.2, 77.0), (91.2, 94.5), (160.2, 163.0), (168.2, 171.0)]:  # langkah
        for t in np.arange(a, b, 0.51): add(m, t, step_sound(), db(-24))
    for t in (75.0, 100.0, 160.0): add(m, t, click(), db(-22))  # pintu
    return m

def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def lufs(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr.split("Summary:")[1]
    return float(re.search(r"I:\s+(-?[\d.]+)", e).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+)", e).group(1))

def save(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def mix(lines, out):
    song = decode(glob.glob("assets/audio/*.mp3")[0])[int(SONG_START * SR):][:DUR * SR]
    music = np.zeros((DUR * SR, 2), np.float32); music[:len(song)] = song
    rms = np.sqrt(np.mean(music ** 2))
    voice = np.zeros_like(music); duck = np.zeros(DUR * SR)
    for l in lines:
        a, b = int((l["t"] - 0.35) * SR), int((l["t"] + l["dur"] + 0.45) * SR); duck[a:b] = 1
        if l["audio"] is not None:
            v = l["audio"]; loud = np.sqrt(np.mean(v[np.abs(v).max(1) > 0.01] ** 2))
            add(voice, l["t"], v, db(-19) / loud)
    k = int(0.35 * SR); c = np.cumsum(np.concatenate([np.zeros(k//2), duck, np.zeros(k - k//2)])); duck = (c[k:] - c[:-k]) / k
    t = np.arange(DUR * SR) / SR
    # tanpa dialog -25 dB (≈18 dB bawah suara -19 dB semasa bercakap: -37 dB)
    g = db(-25) + (db(-37) - db(-25)) * duck
    g = np.where(t > 171, db(-21), g)                       # kad penutup: naik sedikit
    g = g * np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1) / rms
    bed = music * g[:, None].astype(np.float32)
    fx = sfx()
    total = voice + bed + fx
    save(out, total)
    if all(l["audio"] is not None for l in lines):   # sasaran -16 LUFS, puncak <= -1 dBTP
        i, _ = lufs(out); total = total * db(-16 - i)
        save(out, total * db(-6))   # ruang kepala sebelum pengehad puncak sebenar
        tmp = out + ".lim.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-af",
                        "volume=6dB,aresample=192000,alimiter=limit=0.708:level=false:attack=2:release=60,aresample=48000",
                        "-c:a", "pcm_s16le", tmp], check=True)
        os.replace(tmp, out)
        # trek berasingan (aras campuran, sebelum pengehad) untuk disunting
        for name, x in (("dialog", voice), ("muzik", bed), ("sfx", fx)):
            save(f"output/trek_{name}.wav", x * db(-16 - i))
    print("audio LUFS, puncak dBTP:", lufs(out))
