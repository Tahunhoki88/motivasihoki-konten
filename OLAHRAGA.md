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
- tools/sport_anim.py — REPLAY ANIMASI 2D gol (figur pemain & kiper digambar sendiri, bola, jaring bergetar, GOL!, konfeti, penonton,
  narasi Piper + efek suara). Demo: olahraga/demo-replay/. Hanya pakai gerakan yang tertulis di sumber (posisi tembakan, pojok, menit).
- tools/sport_card.py — slide carousel 1080x1350 (cover/match/list/fact). Lihat docstring.
- tools/voice.py (Piper, voice_style "komentator") & tools/voice_files.py (ElevenLabs per adegan).

## Pelajaran (bertanggal)
- 2026-11-29: Pemilik menilai suara Piper kaku -> jangan dipakai di Reel yang diposting. ElevenLabs masih tier FREE -> Reel tanpa narasi
  (beat + subtitle). Reel 12–22 dtk, hook tampil penuh sejak frame pertama ("instant": true), ganti adegan tiap 2–3 dtk.
- 2026-11-29: Sesi malam pertama = preview big match (Arsenal vs City). Pantau performa preview vs rekap hasil di sesi pagi.
- 2026-11-30 (data 30 hari): Reel olahraga pertama (preview Arsenal-City) reach 65 / views 69 vs konten motivasi lama 0–9 -> tema olahraga
  jalan, lanjutkan. Rata-rata tonton 3,6 dtk dari 19 dtk -> hook harus berupa SKOR/angka besar di frame 1, adegan pertama <=1,5 dtk,
  Reel 12–18 dtk. Pengikut 18. Belum ada komentar. Carousel pagi pertama (Hasil Semalam, 6 slide) diposting 07.39 WIB; bandingkan besok.
- 2026-11-30: Angka yang beda antar sumber (mis. menit gol Timber 83'/86') ditulis tanpa menit ("Akhir"), bukan ditebak.
- 2026-11-30 (malam): Rekap hasil mengejutkan yang terlewat di carousel pagi (Como 3-0 Juve) dipakai sbg Reel malam + CTA laga dini hari. Klon bisa detached HEAD -> push dengan `git push origin HEAD:refs/heads/main`; raw URL baru bisa 404 ~1 menit, tunggu sampai 200.
- 2026-12-01 (data 30 hari): Reel NBA Wembanyama reach 100 / views 115 / 1 save (terbaik), preview Arsenal-City 78, Reel Como-Juve 8 (baru ~13 jam).
  Carousel pagi 30 Nov reach 0 (carousel 28 Nov reach 1) -> carousel hampir tidak didistribusikan; Reel jauh lebih kuat. Basket >= sepak bola sejauh ini.
  Terapkan: sesi siang tetap NBA tiap ada laga besar; pertimbangkan mengganti carousel pagi jadi Reel pendek "Hasil Semalam" (12-15 dtk) jika carousel 1 Des juga reach < 10.
  Pengikut 18 (tetap). Belum ada komentar. Hari tenang (hanya Serie A) -> carousel = hasil + jadwal EPL pekan 13 (WIB) + fakta klasemen.
- 2026-12-01 (siang): Reel NBA "Tanpa Wemby, Spurs tumbang" (Bucks 132-125) = sambungan cerita dari Reel Wemby kemarin (serial naratif). Sumber: ESPN/AP + Yahoo/AFP
  (landofbasketball diblokir robots; CBS/ESPN boxscore sering tak bisa diambil -> cukup 2 recap teks). Angka 1 sumber (skor per kuarter, tripoin tim) dibuang.
  Subtitle karaoke: kalimat "say" <= 5 kata agar tidak terpotong; CTA size 110 + sub pendek agar tidak menabrak tombol FOLLOW.
- 2026-12-01 (malam): Malam piala (tanpa liga top) -> Reel preview "Hertha 13 laga belum kalah tantang Bayern" (DFB-Pokal 16 besar, 02.45 WIB), angle David vs Goliath.
  Inter-Genoa (Coppa Italia) dibuang: tanggal beda antar sumber Indonesia vs Eropa -> selalu cek jam kick-off di sumber resmi/UTC. Tabel 2. Bundesliga: bundesliga.com + sky.de cocok.
  Adegan "stat" berangka skor pakai "instant": true agar tidak tampil 0-0 saat animasi. Besok malam: preview Brentford vs Arsenal (Kamis 03.15 WIB). Pengikut 18.
- 2026-12-02 (data 30 hari): Carousel pagi 1 Des reach 0 lagi (3x berturut-turut 0) -> carousel PAGI DIHENTIKAN, ganti Reel pendek "Hasil Semalam" 12-15 dtk.
  Reel NBA tetap terkuat: Wemby 100 reach, Bucks-Spurs 59 (tonton 4,8 dtk); preview Bayern-Hertha baru 3 reach (tonton 1,6 dtk) -> preview piala/Jerman kurang menarik,
  preview malam sebaiknya laga Liga Inggris/tim besar yang ramai di Indonesia. Hook angka/skor di frame 1 dipertahankan. Pengikut 18 (stagnan), belum ada komentar.
  Pagi ini: Reel Bayern 6-1 Hertha (serial lanjutan preview semalam), hook "6-1" frame 1. Malam ini: preview Brentford vs Arsenal (Kamis 03.15 WIB) + EPL tengah pekan.
- 2026-12-02 (siang): Reel NBA "Siakam 38 poin, Haliburton kembali" (Pacers 124-107 Cavs) + Bulls balik dari -17 (123-117 Knicks). Hook nama+angka besar frame 1.
  Sumber yang bisa diambil: Reuters (gmanetwork.com), AP (journalgazette.net / wral.com / thescore.com), Yahoo Sports. ESPN/CBS/nba.com gamecast tidak memuat skor (JS) -> cari headline AP lewat WebSearch "extended" lalu fetch sindikasinya.
  Rockets-Raptors dibuang (skor tak terverifikasi). Pengikut 18, belum ada komentar. TikTok belum tersambung di Windsor.
- 2026-12-02 (malam): Reel preview "Arsenal 3x seri" -> Brentford vs Arsenal (Kamis 03.15 WIB) + story jadwal dini hari (6 laga EPL/La Liga, 2 disorot).
  Sumber cocok: bola.net + liputan6 + jawapos + starting11 (kick-off), ebnewsdaily (klasemen). footballwebpages/flashscore/merahputih gagal diambil.
  Persib vs The Cong-Viettel (ACL Two, 17.00 WIB) saat riset baru babak 1 (Persib 1-0, Uilliam Barros) -> PAGI 3 Des: verifikasi skor akhir Persib
  + hasil EPL dini hari (Brentford-Arsenal, Newcastle-MU dll.) + Barca-Atletico -> Reel "Hasil Semalam". Pengikut 18, belum ada komentar.
- 2026-12-03 (data 30 hari): Preview EPL tim besar (Brentford-Arsenal) reach 60 / tonton 3,7 dtk vs preview Bayern-Hertha 7 -> pelajaran "preview malam = EPL/tim besar" TERBUKTI.
  Reel NBA Pacers 64, Reel pagi Bayern 6-1 reach 19 (carousel pagi sebelumnya 0) -> Reel pagi lebih baik dari carousel, tapi pagi tetap slot terlemah.
  Tonton rata-rata masih 3–5 dtk -> pertahankan Reel <=15 dtk & hook angka frame 1. Pengikut 18 (stagnan), belum ada komentar sama sekali.
  Coba: CTA dengan pertanyaan pilihan sederhana (A atau B) agar memancing komentar pertama.
- 2026-12-03 (pagi): Reel 15 dtk "Hasil Semalam": hook Persib "6/6" (ACL Two, juara Grup E, 18 poin) + Brentford 1-1 Arsenal (Ouattara 88') + Arsenal 4 seri + Newcastle 2-1 MU.
  Sumber: ESPN (tabel grup), afu.id, okezone (Persib); AP/ABC + ESPN + CNN Indonesia + bola.net (EPL). Kompas diblokir robots. Hati-hati: artikel Persib lama (14 Okt, laga kandang vs Viettel) muncul di pencarian -> selalu cek tanggal.
  Event skor: tulis tim pencetak dalam kurung (mis. "Eze (Arsenal)") agar jelas.
- 2026-12-03 (siang): Reel NBA "Luka 45-12-11" (Lakers 129-123 Pelicans, balik dari 92-98 di Q4) + Spurs 120-109 Raptors (Wemby 34, Harper 31). 15 dtk, tanpa narasi (ElevenLabs FREE).
  Baru: adegan "quarters" (papan skor per kuarter animasi, kolom disorot) di tools/sport_reel.py. CTA pilihan "A: Luka atau B: Wemby".
  Sumber: ESPN recap (skor per kuarter) + NerdSports + Sporting Tribune; AP via cfjctoday + thesportsleader. legionreport diblokir robots.
  Pencarian "NBA recap" umum sering memunculkan artikel tanggal lain -> cari per laga ("Tim A Tim B <tanggal>") dan cek tanggal terbit. Pengikut 18, belum ada komentar.
- 2026-12-03 (malam): Reel 17,5 dtk "3 gol di menit 90+" (Chelsea 2-1 Palace comeback Colwill 90+4'/Estevao; Liverpool 2-1 Sunderland Barcola 90+5') + klasemen atas + adegan matchup Spurs-Fulham 03.00 WIB; story jadwal malam ini.
  Angle = hasil dramatis yang terlewat di Reel pagi (pola "rekap kedua" seperti Como-Juve 30 Nov) — lebih kuat dari preview laga tim papan tengah. Menit Estevao beda (90+6 Sky vs 90+7 liputan6) -> ditulis "90+".
  Flashscore news memuat versi laga yang salah (3-1, kartu merah) -> JANGAN pakai flashscore.com/news sebagai sumber. liga.id klasemen bisa basi (Arsenal 29 padahal sudah 30) -> cek jumlah laga.
  Badge tim warna terang (putih) membuat inisial tak terbaca -> pakai warna gelap/sedang. Juve-Sassuolo dibuang (tanggal beda antar sumber). Pengikut 18, belum ada komentar.
- 2026-12-04 (data 30 hari): Reel pagi 3 Des (Persib 6/6 + Arsenal) reach 60 / views 79 = pagi TERBAIK sejauh ini (Bayern 6-1 cuma 19) -> konten Indonesia (Persib/Timnas)
  di frame 1 mengangkat slot pagi; prioritaskan bila ada. Preview Brentford-Arsenal naik ke 93, Pacers 70. Luka 20 & "gol 90+" 11 (masih <26 jam).
  Tonton rata-rata tetap 3–5 dtk. Pengikut 18 (stagnan 6 hari), belum ada komentar. TikTok belum tersambung.
- 2026-12-04 (pagi): Malam sepi (hanya Spurs 1-1 Fulham) -> Reel 15 dtk hook "2 gol dianulir" + 1 tembakan tepat sasaran + klasemen atas + teaser derby Spurs-Arsenal Minggu.
  Sumber: CNN Indonesia + thesportsencounter + berita11 (tabel lengkap); jadwal derby: TSE + eventmasters (jam kick-off 1 sumber -> tidak ditulis).
  Adegan "bars" maks 3 item (5 item menabrak subtitle & username) + "instant": true. Sindonews/wartagarut/arsenal.com/spurs-web gagal diambil.
  Malam ini kandidat: Super League Bali United vs PSM (big match Jumat) / Persija tandang + Coppa Italia Juventus; Sabtu-Minggu: Chelsea-Liverpool & derby London Utara.
- 2026-12-04 (siang): Malam NBA kecil (3 laga) -> Reel 14,8 dtk angle MILESTONE "Klay No. 3 tripoin sepanjang masa" (lewati Ray Allen 2.973) + Heat 125-121 Wizards (balik dari -16). Pantau: milestone/rekor vs rekap laga biasa.
  Sumber: ESPN (AP) + hoopsnightly + Yahoo/AFP + CBS Miami. Hati-hati angka karier "saat momen" vs "akhir laga" (Klay 2.974 saat lewati Allen, lalu +1 tripoin) -> tulis angka rekor yang dilewati, bukan total yg ambigu.
  Bar "bars" tanpa pemisah ribuan (4291) — bisa diperbaiki di renderer. Windsor get_data ter-cache (force_refresh tak tersedia di plan TRIAL) -> postingan hari ini belum muncul; andalkan log repo untuk cek duplikat. Pengikut 18, belum ada komentar.
- 2026-12-04 (malam): Reel 30,7 dtk (format v2 + Piper) "Jose Enrique 4 gol" Persik 4-2 Isenmulang + Bali United 1-1 PSM + matchup Chelsea-Liverpool (Sab 19.30 WIB) + CTA A/B;
  story "Big Match Akhir Pekan" (Chelsea-Liverpool Sab 19.30, Tottenham-Arsenal Min 23.30 WIB). Super League sore (15.30 WIB) = bahan segar untuk sesi malam; berita terbit 17.30-18.05 WIB.
  Sumber: bola.net + JawaPos + IDN Times + Antara (Antara typo menit). Jam kick-off EPL: starting11 + footballpredictions (+ ticker liverpoolfc.com). bola.com jadwal pekan = 1 sumber, jangan dipakai sendirian.
  liverpoolfc.com/id/news/* mengembalikan beranda (tak terbaca). mediaindonesia gagal. ESPN gameId Persebaya-Persib = laga lama (Mar 2026) -> cek tanggal.
  BESOK MALAM (5 Des): preview penuh Chelsea vs Liverpool 19.30 WIB (sesi 18.30 pas 1 jam sebelum kick-off). Pengikut 18, belum ada komentar.
- 2026-12-05 (data 30 hari): Reel pagi Persib (3 Des) 76 reach, preview Brentford-Arsenal 93, Persik 4 gol (Reel bernarasi v2 pertama) 45 reach & tonton 6,2 dtk
  (tertinggi kedua; Spurs-Fulham 7,7 dtk) -> narasi + tempo pelan menaikkan waktu tonton. Klay milestone 10 reach -> milestone NBA tanpa bintang top lemah.
  Pengikut 18 (stagnan 7 hari), belum ada komentar sama sekali.
- 2026-12-05 (pagi): Reel 29,4 dtk "Hasil Semalam" hook "ARHAN KARTU MERAH" (Bhayangkara 0-0 Persija, Persija puncak 26) + Bologna 1-0 Roma (kalah pertama) + PSG 10 beruntun/Bayern 1-0.
  Narasi Piper: 7 kalimat <= 10 kata -> 29 dtk (kalimat 12-15 kata = 40 dtk, kepanjangan). Piper harus di-install ulang tiap sesi (pip install piper-tts).
  Sumber: tvOnenews/IDN/Antara Sumbar (Persija; menit kartu merah beda 84-86 -> "Akhir"), football-italia + sportsdunia (Roma), beIN + particle (PSG), Yahoo/GOAL (Bayern).
  sportinglife fixtures tidak memuat skor (JS); aroundprague/archysport/mediaindonesia gagal diambil. Malam ini: preview/rekap Chelsea-Liverpool 19.30 WIB.

## ATURAN BARU dari pemilik (4 Des 2026, siang) — berlaku untuk SEMUA sesi berikutnya
Pemilik: "konten harian kurang menarik — tidak ada suara, slide terlalu cepat, harusnya pakai animasi untuk memikat."
1. SETIAP Reel WAJIB bernarasi. Urutan: (a) ElevenLabs Reyy (creative_create_flow + 1 generate_speech per adegan, generations_count 1),
   lalu unduh content_url dengan curl ke audio/scene_N.mp3 -> tools/voice_files.py. (b) Jika unduhan gagal (4 Des: elevenlabsusercontent.com
   diblokir proxy cloud, HTTP 403; WebFetch juga ditolak robots) -> JANGAN generate ElevenLabs (buang kredit), langsung Piper:
   spec "voice_style":"komentator" -> tools/voice.py -> tools/sport_reel.py ... narasi.wav. Reel TANPA suara tidak boleh diposting lagi.
   (Pelajaran 29 Nov "Piper kaku, jangan dipakai" DIGANTIKAN aturan ini: suara Piper > tanpa suara.)
   4 Des: pemilik MENYETUJUI demo olahraga/2026-12-04-siang/v2/reel_piper.mp4 (animasi v2 + dub Piper komentator) sebagai standar Reel.
2. Tempo lebih pelan: 5-7 adegan, tiap adegan 1 kalimat narasi 8-14 kata (~4-5 dtk), total 25-35 dtk. Jangan lagi Reel 12-15 dtk.
3. Animasi: tools/sport_reel.py v2 (lapisan gerak aktif default). Cek frame transisi (t = awal adegan + 0,2 dtk) saat QA.
4. Konten: pilih angle yang paling dekat dengan penonton Indonesia (Timnas/Persib/Persija/Super League, pemain diaspora Indonesia di Eropa,
   tim besar EPL/La Liga, bintang NBA paling terkenal). Malam NBA kecil -> boleh ganti Reel sepak bola.
- 2026-12-05 (siang): Reel 26,6 dtk (Piper) "Wemby 40 poin" Spurs 129-122 Mavericks (Piala NBA perempat final) + Fox triple-double + Flagg 38; CTA "Spurs juara? A/B".
  Kembali ke Wemby (Reel terkuat akun). Sumber: AP (infonews.ca) + Yahoo + NBA.com live blog; ESPN recap Hawks-76ers. legionreport diblokir robots.
  Angka beda antar sumber dibuang (poin Fox 16 vs 19, rekor Spurs 19-6 vs 18-5 pra-laga). Pencarian "Spurs Mavericks" memunculkan laga lama -> sertakan skor/kata "NBA Cup quarterfinal".
  ElevenLabs masih FREE (sisa ~8.400 karakter) tapi unduhan diblokir proxy -> Piper. Belum ada komentar. Pengikut 18. Semifinal Spurs Selasa (AS) = bahan sesi siang Rabu.
- 2026-12-05 (malam): Reel 35,8 dtk (Piper) preview "90+4' vs 90+5'" Chelsea vs Liverpool (19.30 WIB, diposting ~18.45 WIB, <1 jam sebelum kick-off) + story jadwal EPL pekan 14 (19.30 & 22.00 WIB).
  Fakta kuat: Liverpool belum menang di Stamford Bridge (PL) sejak Sep 2020 (Al Jazeera + Yahoo). Sumber preview: Al Jazeera, Hard Tackle, Livescore, LWOS, Yahoo (Liverpool Offside/Anfield Index).
  legz.com.au fixtures = jam UK (cocok dgn jam yg sudah terverifikasi); footballwebpages basi (semua "3pm"). Kalimat "say" 7 adegan -> 35,8 dtk: batas atas, pangkas 1 adegan bila perlu.
  Media id Reel 18111388916205538, story 18138156133785528. Pengikut 18, belum ada komentar. PAGI 6 Des: verifikasi skor Chelsea-Liverpool + laga 22.00 WIB -> Reel "Hasil Semalam"; malam 6 Des: derby Tottenham-Arsenal 23.30 WIB.
- 2026-12-06 (data 30 hari): Reel pagi Arhan kartu merah (5 Des, 29 dtk, Piper) reach 115 / views 137 / tonton 11,0 dtk = WAKTU TONTON TERTINGGI sejauh ini;
  Persik 4 gol (30 dtk, Piper) 104 / 7,8 dtk. Klay milestone 120 reach tapi tonton 1,4 dtk. Preview Chelsea-Liverpool 95 / 3,0 dtk, Wemby 40 poin 32 (baru).
  -> Reel bernarasi 25-35 dtk dengan konten Indonesia/kartu merah/drama menaikkan waktu tonton 2-3x; pertahankan format v2 + Piper. Pengikut 18 (stagnan 8 hari), belum ada komentar.
- 2026-12-06 (pagi): Reel 33,5 dtk "Chelsea 3-0 Liverpool" (Barcola merah 60', Caicedo 17'/Emegha 82'/Estevao 87', Alonso menang pertama atas Liverpool) + MU 3-1 Coventry
  (Cunha 8'/10', Fernandes 30', pen. Rudoni; tertunda ~90 mnt protes suporter; perdana Pochettino) + matchup derby Tottenham-Arsenal 23.30 WIB. Serial preview -> hasil.
  Sumber: Al Jazeera, Sky (report 559577), detikSport, ESPN live blog, liverpoolfc.com; bola.net + Antara Jabar (MU). premierleague.com news/4430600 & skysports report 531193 = laga Okt 2025 (jangan tertipu judul).
  premierleague.com matchweek/fixtures & footballwebpages tidak memuat skor. cakaplah/bolaskor gagal diambil. MU "15 vs 16 laga tanpa menang" beda -> dibuang.
  MALAM 6 Des: Persebaya vs Persib (Min 15.30 WIB, Radar Solo; verifikasi skor) + derby Tottenham vs Arsenal 23.30 WIB -> kandidat Reel "Persebaya-Persib" + preview derby + story jadwal.
- 2026-12-06 (siang): Reel 35,6 dtk (Piper) "Ja Morant 26 poin, disingkirkan mantan timnya" (Grizzlies 102-88 Blazers, Piala NBA perempat final) + Celtics 117-103 Pistons
  (Tatum 27, kuarter 3 38-23) + semifinal (Spurs-Grizzlies, Celtics-Hawks, Rabu pagi WIB). Angle drama "lawan mantan tim" -> pantau vs Wemby/Luka.
  Sumber: AP (KSL/Yahoo) + NBA.com live blog + Boston.com. NBA.com game/box score & ESPN recap tidak memuat isi (JS); talkbasket gagal diambil.
  Angka 1 sumber dibuang (Pritchard 23, triple-double Ausar, jam pasti semifinal). Media id 18111002575958636. Pengikut 18, belum ada komentar. TikTok belum tersambung.
- 2026-12-06 (malam): Reel 32,7 dtk (Piper) "Persib comeback 3-1" (Persebaya 1-3 Persib: Rivera pen VAR, Mutombo, Sekulic, Menalo; Persib peringkat 5, 22 poin)
  + matchup derby Tottenham-Arsenal 23.30 WIB + fakta "Arsenal menang 4 kunjungan terakhir, tapi seri 4 beruntun" + CTA A/B; story "Big Match Malam Ini".
  Menit gol beda 1 menit (Detik vs Antara/tvOne) -> event skor ditulis sebagai skor berjalan ("1-0","1-1"...) tanpa menit; label "Bbk 2" terlalu lebar (menabrak nama).
  Inisial tim Indonesia: SBY (Persebaya), BDG (Persib). Berita Super League sore terbit 17.20-17.55 WIB. Sumber: detikSport, Antara Jabar, tvOnenews; derby: VAVEL, Khel Now, Sports Mole.
  WebFetch langsung tak tersedia -> pakai agent web-fetch. Media id Reel 17946228045387401, story 18121886836801807. Pengikut 18, belum ada komentar.
  PAGI 7 Des: verifikasi skor derby Tottenham-Arsenal -> Reel "Hasil Semalam" (serial preview -> hasil).
- 2026-12-07 (data 30 hari): Reel pagi Chelsea 3-0 Liverpool (6 Des) reach 112 / tonton 9,9 dtk / 1 share pertama; Morant (siang 6 Des) 99 / 8,7 dtk;
  Arhan kartu merah 115 / 11,0 dtk. -> Reel bernarasi 26-35 dtk konsisten 100+ reach & 8-11 dtk tonton; serial preview -> hasil big match bekerja. Persib comeback (malam) 19 (baru ~20 jam).
  Pengikut 18 (stagnan 9 hari), belum ada komentar. Perlu pemicu follow: CTA follow di adegan akhir sudah ada; coba sebut "serial besok" (alasan follow) di narasi CTA.
- 2026-12-07 (pagi): Reel 26 dtk (Piper) "Spurs 1-1 Arsenal" (Kudus 37' assist Robertson, Gabriel 74' sundulan dari FK Rice) + "4 seri beruntun di PL" + klasemen 31/27/20 + Robertson 64 assist samai rekor bek + CTA A/B.
  Sumber: Al Jazeera live blog, ESPN/PA report 401879209 (klasemen lengkap), ANTARA Sumbar, Opta Analyst (theanalyst.com: fakta & rekor, bagus). Pencarian standar memunculkan derby LAMA (Feb 2026, Apr 2024)
  -> untuk hasil semalam pakai WebSearch "extended" + bulan/tahun. Kompas robots, kickoff.com/rri/bolaskor gagal diambil. Serie A Minggu tidak terverifikasi -> dibuang. Media id 18035889176752567. Pengikut 18.
  MALAM 7 Des: cek laga Senin (EPL MNF / Super League sore) + NBA siang.
- 2026-12-07 (siang): Reel 35,6 dtk (Piper) "Lakers balas" Lakers 117-113 Thunder (pertemuan pertama sejak disapu 0-4 di semifinal Barat, 11 Mei) — Luka 27-10, Reaves 26,
  Caruso bola keluar 10 dtk tersisa, Lakers 18-5. Angle REVANS/lawan lama -> pantau vs Morant "mantan tim". Sumber: CBS LA (AP) + Bleacher Report; legionreport judul saja.
  ESPN recap & VAVEL tersimpan versi PRA-LAGA (cache) -> tidak bisa dipakai pagi WIB; CBS News (AP) + Bleacher Report bisa. Wizards-Knicks skor akhir tak terverifikasi -> dibuang.
  Media id 18342402331276200. Pengikut 18, belum ada komentar. ElevenLabs FREE (sisa ~8.400 karakter) -> Piper.
- 2026-12-07 (malam): Senin tanpa EPL (hanya ACL Elite, Serie A Venezia-Sassuolo/Fiorentina-Cagliari, La Liga Sevilla-Malaga) -> Reel 33,3 dtk (Piper) rekap kejutan
  Super League "No. 17 jegal No. 2" (PSS 3-2 Persita: Persita unggul 2-1 babak 1, Fornazari 51'/Tocantins 55') + klasemen + fakta "0 tim 4 besar menang" + teaser Sevilla-Malaga 03.00 WIB;
  story jadwal 3 laga dini hari. Pola: malam sepi -> rekap kejutan Super League pekan berjalan yang belum dibahas. Hook 2 baris lebar ("JEGAL NO. 2") pecah jadi 4 baris -> pakai 3 baris pendek.
  Sumber: aktualtangerang + IDN Times + lintasbalikpapan (genpi/rbtv.disway gagal); jam kick-off: footballpredictions + starting11 + fantacalcio + sport-flash + surabayainside.
  Insiden pemukulan pasca Persebaya-Persib dihindari (kekerasan). Media id Reel 18110727932366778, story 18102523817558306. Belum ada komentar. Pengikut 18.
- 2026-12-08 (data 30 hari): PSS 3-2 Persita (malam 7 Des, rekap kejutan Super League) reach 110 / tonton 8,6 dtk / 1 share; Spurs 1-1 Arsenal 103 / 6,9 dtk;
  Lakers-Thunder (siang 7 Des) baru 25 (NBA siang mulai melemah vs bola: Morant 99, Luka 35, Lakers 25). Persib comeback naik ke 61.
  -> Reel bola bernarasi 26-35 dtk stabil ~100+ reach; konten Indonesia tetap terkuat. Pengikut 18 (stagnan 10 hari), belum ada komentar. TikTok belum tersambung.
- 2026-12-08 (pagi): Reel 28,8 dtk (Piper) hook "JAY IDZES / 10 ORANG / SEJAK 18'" (Venezia 2-1 Sassuolo: Bowie 11' lalu merah 18' VAR, Adorante 48'/73', Idzes 90 mnt)
  + Sevilla 6-1 Malaga (serial dari teaser semalam) + "Malaga 15 laga tanpa menang" + CTA A/B. Pertama kali angle PEMAIN DIASPORA/TIMNAS DI EROPA -> pantau vs Persib/Persija.
  Sumber: football-italia + liga.id + hasanah.id (Idzes); La Nacion + VAVEL + Costa del Sol + The Library (Sevilla). rri.co.id, demokratis, scotsman gagal diambil.
  Adegan "score" maks 5 event (7 event menabrak subtitle) -> gabung gol akhir ("68'+", "Vargas, Peque, Romero"). Hook 3 baris: baris ke-3 <= 9 karakter.
  Rating pemain (SofaScore/FotMob via liga.id) biasanya 1 sumber -> jangan ditulis. Media id 17949166611083551.
- 2026-12-08 (siang): Reel 30,6 dtk (Piper) "Curry kembali 47 poin" (Warriors 120-119 Pelicans: absen 9 laga, 9/12 tripoin, 7 pertama masuk, Zion 29-9, layup Bassey penentu,
  rekor 156 laga 7+ tripoin vs Klay 57). Kembali ke bintang NBA paling terkenal setelah Lakers-Thunder melemah -> pantau Curry vs Wemby/Morant.
  Sumber: AP (WHIO + ESPN story) + Bleacher Report + ClutchPoints; ESPN story AP & WHIO bisa diambil pagi WIB. Draf pertama 7 adegan = 39 dtk -> buang 1 adegan & kalimat <= 12 kata -> 30,6 dtk.
  Dibuang (1 sumber): Warriors 12-10, klub 47 poin usia 38+ (LeBron/Jordan/Crawford). Media id 18116093015271953. Pengikut 18, belum ada komentar.
  Besok siang (9 Des): semifinal Piala NBA (Spurs-Grizzlies, Celtics-Hawks) -> serial lanjutan Reel Morant/Wemby.
