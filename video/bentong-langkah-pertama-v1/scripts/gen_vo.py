"""Jana suara latar satu babak satu permintaan (ElevenLabs v3, GUNA KREDIT) supaya intonasi bersambung.
Guna:  python3 scripts/gen_vo.py          (babak yang belum ada audio)
       python3 scripts/gen_vo.py 5 9      (jana semula babak tertentu)
Kunci API: env ELEVENLABS_API_KEY (tidak pernah dipaparkan)."""
import base64, json, os, sys, urllib.request
from gen_vo_common import spoken
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(f"{ROOT}/script/vo.json", encoding="utf-8"))
os.makedirs(f"{ROOT}/audio/vo", exist_ok=True)
want = [int(a) for a in sys.argv[1:]]
for sc in sorted({l["scene"] for l in cfg["lines"]}):
    mp3, meta = f"{ROOT}/audio/vo/s{sc:02}.mp3", f"{ROOT}/audio/vo/s{sc:02}.json"
    if (want and sc not in want) or (not want and os.path.exists(mp3)): continue
    text = cfg["tone"][str(sc)] + " " + "\n\n".join(spoken(l["text"]) for l in cfg["lines"] if l["scene"] == sc)
    body = {"text": text, "model_id": cfg["model"], "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{cfg['voice_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected"), "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=300))
    open(mp3, "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump({"spoken": text, "alignment": r["alignment"]}, open(meta, "w"), ensure_ascii=False)
    print(f"babak {sc}: {r['alignment']['character_end_times_seconds'][-1]:.2f}s")
