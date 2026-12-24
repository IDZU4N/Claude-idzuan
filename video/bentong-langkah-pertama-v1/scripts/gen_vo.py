"""Jana suara latar baris demi baris (ElevenLabs, GUNA KREDIT). Baris yang sudah ada dilangkau.
Guna:  python3 scripts/gen_vo.py            (jana baris yang belum ada)
       python3 scripts/gen_vo.py 02b 07c    (jana semula baris tertentu)
Kunci API: env ELEVENLABS_API_KEY (tidak pernah dipaparkan)."""
import base64, json, os, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(f"{ROOT}/script/vo.json", encoding="utf-8"))
# Ejaan khas untuk sebutan TTS sahaja; teks skrin/sari kata kekal ejaan asal.
SPOKEN = {"plantar fasciitis": "plantar fasiaitis", "Sport Massage": "sport massage", "WhatsApp": "Wassap"}
def spoken(t):
    for a, b in SPOKEN.items(): t = t.replace(a, b)
    return t
want = sys.argv[1:]
lines = cfg["lines"]
for i, l in enumerate(lines):
    mp3, meta = f"{ROOT}/audio/vo/{l['id']}.mp3", f"{ROOT}/audio/vo/{l['id']}.json"
    if (want and l["id"] not in want) or (not want and os.path.exists(mp3)): continue
    body = {"text": spoken(l["text"]), "model_id": cfg["model"],
            "voice_settings": {"stability": 0.65, "similarity_boost": 0.8, "style": 0.0, "speed": l.get("speed", 1.0)}}
    if i and lines[i-1]["scene"] == l["scene"]: body["previous_text"] = spoken(lines[i-1]["text"])
    if i+1 < len(lines) and lines[i+1]["scene"] == l["scene"]: body["next_text"] = spoken(lines[i+1]["text"])
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{cfg['voice_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected"), "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    open(mp3, "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump({"spoken": body["text"], "alignment": r["alignment"]}, open(meta, "w"), ensure_ascii=False)
    e = r["alignment"]["character_end_times_seconds"][-1]
    print(l["id"], f"{e:.2f}s", "slot", round(l["limit"]-l["start"], 2), "OVER" if e > l["limit"]-l["start"] else "")
