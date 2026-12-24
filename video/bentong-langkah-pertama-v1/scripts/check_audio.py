"""Transkrip semula audio akhir (ElevenLabs Scribe, guna sedikit kredit) untuk semak sebutan."""
import os, sys, requests
r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")},
    files={"file": open(sys.argv[1], "rb")}, data={"model_id": "scribe_v1", "language_code": "msa"}, timeout=600)
print(r.status_code); j = r.json(); print(j.get("text", j))
