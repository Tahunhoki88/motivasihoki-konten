"""Narasi suara Bahasa Indonesia untuk Reels @motivasihoki (Piper TTS, offline).

Pemakaian:  python3 -I tools/voice.py spec.json spec_bersuara.json narasi.wav
- Membaca setiap adegan di spec.json. Teks yang diucapkan = field "say" jika ada,
  kalau tidak gabungan "lines" (+ "Nomor N." bila ada "num").
- Mengatur ulang "dur" tiap adegan supaya cukup untuk narasinya (+ jeda),
  menulis spec_bersuara.json dan narasi.wav yang sinkron dengan adegan.
spec.json boleh berisi "voice_style": "komentator" (olahraga, lebih cepat & energik).
Lalu:  python3 -I tools/reel.py spec_bersuara.json reel.mp4 narasi.wav

Persiapan sekali per sesi (otomatis jika belum ada):
  pip install --break-system-packages piper-tts
  model suara diunduh dari rilis GitHub k2-fsa/sherpa-onnx (vits-piper-id_ID-news_tts-medium).
"""
import json, os, subprocess, sys, tarfile, tempfile, urllib.request, wave
import numpy as np

VOICE_DIR = os.path.expanduser("~/.cache/motivasihoki-voice")
MODEL = os.path.join(VOICE_DIR, "vits-piper-id_ID-news_tts-medium", "id_ID-news_tts-medium.onnx")
URL = ("https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/"
       "vits-piper-id_ID-news_tts-medium.tar.bz2")
SR = 22050
LEAD = 0.25   # jeda sebelum suara mulai di tiap adegan
TAIL = 0.35   # jeda setelah suara selesai


def ensure_model():
    if os.path.exists(MODEL):
        return
    os.makedirs(VOICE_DIR, exist_ok=True)
    tmp = os.path.join(VOICE_DIR, "voice.tar.bz2")
    subprocess.run(["curl", "-sSL", "-o", tmp, URL], check=True)
    with tarfile.open(tmp) as t:
        t.extractall(VOICE_DIR)
    os.remove(tmp)


def say(text, out, style="pencerita"):
    raw = out + ".raw.wav"
    ls = "0.8" if style == "komentator" else "0.95"
    subprocess.run([sys.executable, "-m", "piper", "-m", MODEL, "-f", raw,
                    "--length-scale", ls, "--noise-scale", "0.8", "--noise-w-scale", "0.95",
                    "--sentence-silence", "0.12" if style == "komentator" else "0.22"],
                   input=text.encode(), check=True, capture_output=True)
    # gaya "pencerita": nada sedikit lebih rendah & hangat, gema ruang tipis
    # gaya "komentator" (olahraga): tempo lebih cepat, nada asli, lebih terang & padat
    af = ("asetrate=22050*0.94,aresample=22050,atempo=1.0638,"
          "bass=g=4:f=160,equalizer=f=3000:t=q:w=1:g=2,treble=g=-3:f=8000,"
          "aecho=0.8:0.6:35|60:0.10|0.06,acompressor=threshold=0.1:ratio=3")
    if style == "komentator":
        af = ("bass=g=2:f=150,equalizer=f=2800:t=q:w=1:g=3,"
              "acompressor=threshold=0.08:ratio=4:attack=5:release=80")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af,
                    "-ar", "22050", "-ac", "1", out], check=True)
    with wave.open(out) as w:
        sr = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    # buang hening di ujung
    thr = 300
    nz = np.where(np.abs(data) > thr)[0]
    if len(nz):
        data = data[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.08 * sr)]
    return sr, data


def main(spec_in, spec_out, wav_out):
    ensure_model()
    spec = json.load(open(spec_in))
    tmpd = tempfile.mkdtemp()
    pieces = []
    for i, sc in enumerate(spec["scenes"]):
        text = sc.get("say") or sc.get("text")
        if not text:
            text = " ".join(sc["lines"])
            if sc.get("num"):
                text = f"Nomor {sc['num']}. " + text
        sr, data = say(text, os.path.join(tmpd, f"{i}.wav"), spec.get("voice_style", "pencerita"))
        need = LEAD + len(data) / sr + TAIL
        sc["speech"] = [LEAD, round(len(data) / sr, 3)]   # awal & lama suara (untuk subtitle karaoke)
        sc["dur"] = round(max(sc.get("dur", 0), need), 2)
        pieces.append((sr, data))
    sr = pieces[0][0]
    total = sum(sc["dur"] for sc in spec["scenes"])
    out = np.zeros(int(total * sr) + sr, dtype=np.float32)
    t = 0.0
    for sc, (_, data) in zip(spec["scenes"], pieces):
        s = int((t + LEAD) * sr)
        out[s:s + len(data)] += data
        t += sc["dur"]
    out = out[:int(total * sr)]
    out = out / (np.abs(out).max() + 1e-9) * 0.95 * 32767
    with wave.open(wav_out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(out.astype(np.int16).tobytes())
    json.dump(spec, open(spec_out, "w"), ensure_ascii=False, indent=1)
    print("ok", wav_out, f"{total:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
