# Projek drama motion graphics (boleh edit)

Aset, dialog (`project.json`), audio dan video tidak disimpan dalam git.

1. `python3 cutout.py`  – potong watak daripada lembaran watak
2. `python3 tts.py`     – jana dialog ElevenLabs (guna kredit; baris yang sudah ada dilangkau)
3. `python3 build.py`   – render 180 s, 1920x1080, 30 fps ke `output/`
   `python3 build.py --stills 10,45` – pratonton bingkai ke `work/stills.png`

`python3 full.py` – render penuh beranimasi (versi semasa); `preview.py` pembukaan 28 s, `rig.py` sendi watak, `phone.py` gambar pada telefon.

Edit: dialog, masa, suara dan teks kad dalam `project.json`; syot, kamera dan kedudukan mulut
dalam `shots.py`; muzik dan bunyi dalam `audio.py` (`SONG_START`).
Keperluan: Python (numpy, Pillow, requests), ffmpeg, fon Inter.

`visemes.py` pose mulut Hakim/Razak; `money.py` aksi dompet; `python3 mouthtest.py` klip semakan saat 8-38.
