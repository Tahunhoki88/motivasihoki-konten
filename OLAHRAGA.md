# OLAHRAGA.md — strategi akun rangkuman olahraga (sejak 29 Nov 2026)

Akun (username saat ini @motivasihoki) berganti tema: rangkuman & highlight sepak bola dan basket, bahasa Indonesia.
Pilar motivasi lama (Bintang) & STRATEGI.md lama tidak dipakai lagi.

## Aturan inti
- Hak cipta: semua visual digambar sendiri (PIL + ffmpeg). Tanpa cuplikan, foto pemain, logo, grafis TV, musik berhak cipta.
  Tim = lingkaran warna netral + inisial. Musik = beat sintetis (tools/sport_reel.py).
- Isi: tanpa judi/odds/tips skor. Prediksi hanya ajakan diskusi. Netral ke semua tim.
- Akurasi: tiap angka dicek di >= 2 sumber; catat di quality.json. Waktu dalam WIB.

## Gaya visual
Latar (12,14,20) + garis lapangan samar; aksen hijau (0,230,118) bola / oranye (255,122,0) basket; Montserrat Black/ExtraBold putih;
teks sekunder (160,168,180); label kompetisi di atas; @username di bawah. Feed 1080x1350, story/Reel 1080x1920, zona aman y 200..1670.

## Alat
- tools/sport_common.py — warna, font, latar lapangan/ring, badge tim.
- tools/sport_reel.py — Reel animasi (hook/matchup/bars/stat/score/cta) + subtitle karaoke + beat. Lihat docstring.
- tools/sport_story.py — story jadwal laga.
- tools/voice.py (Piper, voice_style "komentator") & tools/voice_files.py (ElevenLabs per adegan).

## Pelajaran (bertanggal)
- 2026-11-29: Pemilik menilai suara Piper kaku -> jangan dipakai di Reel yang diposting. ElevenLabs masih tier FREE -> Reel tanpa narasi
  (beat + subtitle). Reel 12–22 dtk, hook tampil penuh sejak frame pertama ("instant": true), ganti adegan tiap 2–3 dtk.
- 2026-11-29: Sesi malam pertama = preview big match (Arsenal vs City). Pantau performa preview vs rekap hasil di sesi pagi.
