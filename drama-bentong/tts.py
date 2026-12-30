"""Jana satu fail dialog bagi setiap cue (ElevenLabs, guna kredit). Langkau cue yang sudah ada.
Padam audio/dialog/<cue>_*.mp3 untuk jana semula satu baris."""
import json, base64, os, sys, requests
H = {"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")}
B = "https://api.elevenlabs.io"
P = json.load(open("project.json", encoding="utf-8"))
for cue, start, who, text in P["cues"]:
    base = f"audio/dialog/{cue}_{who}"
    if os.path.exists(base + ".mp3"):
        continue
    r = requests.post(f"{B}/v1/text-to-speech/{P['voices'][who]}/with-timestamps", headers=H, timeout=180,
                      params={"output_format": "mp3_44100_128"},
                      json={"text": text, "model_id": "eleven_multilingual_v2"})
    if r.status_code != 200:
        sys.exit(f"{cue} {who}: HTTP {r.status_code} {r.text[:300]}")  # tiada cubaan semula automatik
    j = r.json()
    open(base + ".mp3", "wb").write(base64.b64decode(j["audio_base64"]))
    json.dump(j["alignment"], open(base + ".json", "w"))
    print(cue, who, j["alignment"]["character_end_times_seconds"][-1])
