# Sumber animasi "Tatacara Pengambilan Gambar"

1. `python3 tts.py 1.15`: jana narasi (model facebook/mms-tts-zlm, CC-BY-NC 4.0)
2. `python3 audio_build.py`: garis masa + muzik + kesan bunyi + campuran (`audio.wav`, `timeline.json`)
3. Letak `jata.b64` (base64 bagi jata_negara_HD.png yang dikecilkan ke lebar 800px), kemudian `python3 mkhtml.py`
4. `node render_video.js`: render bingkai (Playwright) ke `video_only.mp4`
5. `ffmpeg -i video_only.mp4 -i audio.wav -c:v copy -c:a aac -b:a 192k -shortest out.mp4`

## Versi menegak 9:16 (TikTok / Reels)
`anim_v_src.html` sudah siap dipasang (bahagian dari `vparts.js` dan `vscenes.js`, bersama babak asas/pakaian/aksesori/rambut dari `anim_src.html`).
Bina `anim_v.html` dengan cara yang sama seperti `mkhtml.py`, kemudian jalankan `node render_video_v.js` dan gabungkan dengan `audio.wav` yang sama.
