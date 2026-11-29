# Strategi & Tren @motivasihoki

Catatan riset untuk tugas otomatis harian. **Baca file ini setiap sesi.** Perbarui bagian
"Log tren mingguan" setiap Senin sesi PAGI (riset web singkat) dan bagian "Pelajaran dari data"
setiap kali analisis performa menemukan pola baru. Riset awal: 28 November 2026.

## 1. Cara kerja algoritma Reels (2026)
- Urutan sinyal: **waktu tonton & penonton yang menonton sampai habis** → **dikirim lewat DM per jangkauan (sends per reach)** → like per jangkauan.
  Untuk menjangkau non-pengikut, **share/DM** adalah sinyal terkuat. Saves dan klik profil juga naik bobotnya.
- Konsekuensi untuk konten kita:
  - 3 detik pertama menentukan. Hook harus langsung emosional/penasaran, tanpa intro logo.
  - Durasi pas dengan isi; cerita bagus boleh 25–40 detik, tapi buang setiap detik yang tidak perlu.
  - Akhiri dengan alasan untuk **mengirim ke orang tertentu** ("kirim ke temanmu yang…"), bukan "like & comment".
  - Instagram memprioritaskan konten **orisinal** dan berkualitas tinggi (resolusi tajam, audio jelas). Jangan unggah ulang.
  - Akun dengan niche jelas lebih mudah direkomendasikan → tetap konsisten: motivasi + serial Bintang.
- **Hashtag maksimal 5** per postingan (aturan Instagram terbaru). Pilih yang paling relevan.
- Reels mendapat jangkauan jauh lebih tinggi daripada carousel; carousel unggul di engagement pengikut. Pertahankan Reels sebagai mesin pertumbuhan, carousel untuk memperkuat pengikut.
- **Trial Reels** (ditampilkan ke non-pengikut dulu) baru bisa dipakai setelah akun profesional punya ±200+ pengikut (sebagian sumber menyebut 1.000). Begitu pengikut ≥200, coba `trial_params: {graduation_strategy: "SS_PERFORMANCE"}` untuk menguji hook/format baru; jika API menolak, posting biasa.

## 2. Tren format & konten yang dipakai
- **Cerita bersambung / short drama** sedang naik di Indonesia → serial "Cerita Bintang" dengan episode bernomor, sesekali akhiri dengan "bersambung…" untuk memancing follow (maks 1 dari 3 episode, cerita lain tetap tuntas).
- **Relatable sehari-hari** paling mudah dibagikan: capek kerja/kuliah, gaji habis sebelum akhir bulan, dibandingkan orang lain, overthinking malam, teman yang menjauh, takut mulai, kangen rumah, burnout & butuh istirahat (tren "lawan lelah"/istirahat tanpa rasa bersalah).
- **Konten "untuk dikirim ke seseorang"**: episode yang ditujukan ke tipe orang tertentu ("buat kamu yang anak pertama", "buat temanmu yang lagi berjuang skripsi", "buat ibumu").
- **Rekap akhir tahun**: awal–pertengahan Desember ramai format rekap tahunan → "Rekap 2026 versi Bintang", "Hal kecil yang kamu menangkan tahun ini".
- **Resolusi & awal tahun**: akhir Desember–Januari → "Bintang menulis resolusi", "Kenapa resolusi gagal dan cara kecil supaya berhasil".
- Bahasa: santai, hangat, sedikit gaul yang umum (boleh "capek", "overthinking", "healing"), hindari slang yang cepat basi atau tidak jelas artinya.
- Hindari: politik, isu SARA, berita duka/bencana, olahraga/tokoh nyata, merek, lagu/tokoh milik orang lain.

## 2b. Pilar konten "Catatan Bintang" (ditambahkan 28 Nov 2026)
Terinspirasi Reels edukasi bisnis yang sangat ramai di Facebook (12,5 rb like, 1,2 rb share): masalah relatable
→ hitung-hitungan sederhana di kertas → angka penting dilingkari → subtitle karaoke tebal → narasi.
Kekuatannya: **nilai praktis yang bisa langsung dipakai** + angka konkret (orang menyimpan & mengirim ke teman).
- Dibuat dengan tools/explainer.py (tulisan tangan di buku bergaris, pena bergerak, lingkaran merah, Bintang di pojok).
- Topik: keuangan pribadi sederhana (aturan 50/30/20, dana darurat, tanggal tua, nabung kecil-kecilan, cicilan vs tabungan),
  produktivitas (aturan 2 menit, 1% lebih baik tiap hari = 37x setahun, jam tidur), kebiasaan (menghitung waktu scroll per tahun),
  usaha kecil (harga jual, margin, titik impas) — semuanya dikaitkan dengan "hoki = kesiapan".
- Angka harus benar dan dihitung ulang dengan Python sebelum dipakai. Sajikan sebagai panduan umum, bukan saran
  investasi; tidak menyebut produk keuangan, merek, saham, kripto, atau pinjaman.
- Hook berupa pertanyaan masalah ("Gaji 5 juta, kok selalu habis?"), penutup ajakan simpan/kirim.

## 2c. Suara narasi (diputuskan pemilik 28 Nov 2026)
- Semua narasi memakai suara ElevenLabs **"Reyy - Friendly, Calm Indonesian"** (voice_id `wMKUNhmaI6q0edIyjs4l`),
  model `eleven_v4`, lewat connector ElevenLabs (creative_generate_speech, generations_count 1, satu potongan per adegan).
- File diunduh dari URL hasil (domain elevenlabsusercontent.com), disimpan sebagai scene_N.mp3, lalu digabung dengan
  tools/voice_files.py. Jangan tulis tag arah gaya berbahasa Indonesia di dalam kurung siku (bisa ikut terbaca).
- Cadangan bila ElevenLabs gagal/kredit habis: tools/voice.py (Piper) — sebutkan di laporan.

## 3. Kalender momen Desember 2026 – Januari 2027
| Tanggal | Momen | Ide episode |
|---|---|---|
| awal Des | Musim rekap tahunan | "Rekap 2026 versi Bintang" (seri 2–3 episode) |
| sekitar 25 tiap bulan | Gajian / tanggal tua | "Bintang di tanggal tua" – syukur & sabar |
| 20 Des | Hari Kesetiakawanan Sosial Nasional | "Bintang menolong teman yang redup" |
| 22 Des | Hari Ibu | "Cahaya pertama Bintang" – tentang ibu; ajakan kirim ke ibu |
| 24–26 Des | Libur Natal & cuti bersama | Episode umum yang inklusif: pulang kampung, kumpul keluarga, istirahat |
| akhir Des | Libur sekolah/akhir tahun | Refleksi, istirahat tanpa rasa bersalah |
| 31 Des | Malam tahun baru | "Bintang menunggu tahun baru" – lepaskan yang berat |
| 1 Jan 2027 | Tahun baru | "Tahun hoki dimulai hari ini" |
| pertengahan Jan | Resolusi mulai goyah | "Bintang hampir menyerah di minggu ketiga" |

## 4. Log tren mingguan
- 2026-11-28: riset awal (lihat bagian 1–3). Belum ada data performa akun (akun baru, 18 pengikut).

## 5. Pelajaran dari data akun
- (diisi otomatis setelah ada data Reels: hook/topik/durasi terbaik, jam terbaik, rasio share)
- 2026-11-29: data awal sangat kecil (18 pengikut). Reel Cerita Bintang #1 (tayang 19.12 WIB): reach 9, tonton rata2 4,9 dtk, skip 75%; reel tipografi pagi: reach 3, skip 100%. Pelajaran sementara: 3 detik pertama belum menahan penonton → hook harus muncul sebagai teks besar di frame 1 + kalimat narasi pertama langsung ke masalah. Belum cukup data untuk membandingkan pilar.
- 2026-11-29 (dari sesi chat): pemilik merasa konten belum maksimal; skip rate 75% di kedua Reel. Perbaikan yang sudah diterapkan di tools: hook tampil penuh & besar sejak frame pertama (story.py & explainer.py), tulisan tangan lebih cepat. Aturan baru: Reel 12–22 detik (lebih pendek = tonton-sampai-habis lebih tinggi), adegan pertama ≤2 detik dan langsung menyebut masalah, ganti adegan tiap 2–3 detik, tidak ada adegan "pembuka" pelan. Pemilik menilai suara Piper kaku: jangan pakai Piper untuk Reel yang diposting — bila Reyy belum bisa dipakai, render TANPA narasi (musik + subtitle karaoke).

