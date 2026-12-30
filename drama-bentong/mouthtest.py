"""Klip semakan babak Hakim-Razak (saat 8-38): python3 mouthtest.py"""
import subprocess
from multiprocessing import Pool
import full

if __name__ == "__main__":
    parts = [(a, a + 300, f"work/uji{a:05d}.mp4") for a in (240, 540, 840)]
    with Pool(3) as p: p.map(full.segment, parts)
    open("work/uji.txt", "w").write("".join(f"file '{f.split('/')[1]}'\n" for _, _, f in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "work/uji.txt", "-ss", "8", "-t", "30", "-i", "work/mix.wav",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", "30", "-movflags", "+faststart",
                    "output/ujian_hakim_razak_v03.mp4"], check=True)
