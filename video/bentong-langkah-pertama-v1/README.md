# Langkah Pertama Pagi Ini (Terapi Tok Wan Bentong) v1
9:16, 1080x1920, 30 fps, 180.00 s (5400 bingkai). Semua demonstrasi ialah ilustrasi.

## Fail yang boleh disunting
- `script/vo.json` - skrip VO, suara, masa mula setiap baris
- `src/scenes.js` - 11 babak (teks skrin, gerakan); `src/figures.js` - watak; `src/lib.js` - warna, sari kata, pemasa
- `assets/` - logo.jpg, signboard-bentong.jpg, fon Inter (ada dalam zip projek, bukan dalam git)

## Render semula
Perlu: Node 18+, Playwright + Chromium, FFmpeg, Python 3 (`requests` hanya untuk check_audio.py).

    npm i playwright && npx playwright install chromium   # sekali sahaja di komputer sendiri
    python3 scripts/gen_vo.py          # hanya baris yang belum ada audio (guna kredit ElevenLabs; set ELEVENLABS_API_KEY)
    python3 scripts/build_audio.py     # vo_master.wav, src/cues.js, .srt, skrip .txt
    node scripts/render.mjs stills 5,66,175   # pratonton
    node scripts/render.mjs video 4           # MP4 penuh

Di Windows guna `python` ganti `python3`. Untuk tukar satu ayat: ubah `script/vo.json`, kemudian `python3 scripts/gen_vo.py <id>`.
Pratonton langsung (tanpa suara): buka `src/index.html?t=60` dalam pelayar.
Hasil: `output/bentong-langkah-pertama-v1/`.
