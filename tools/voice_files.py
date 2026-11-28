"""Gabungkan potongan narasi per adegan (mis. hasil ElevenLabs, suara "Reyy") menjadi satu narasi.wav
yang sinkron dengan adegan, sekaligus menyesuaikan "dur" tiap adegan.

Pemakaian:
  python3 -I tools/voice_files.py spec.json folder_audio spec_bersuara.json narasi.wav
folder_audio berisi scene_0.mp3, scene_1.mp3, ... (satu file per adegan, urut sesuai spec["scenes"]).
Format apa pun yang bisa dibaca ffmpeg diterima (mp3/wav/m4a).
Lalu render seperti biasa, mis.:  python3 tools/story.py spec_bersuara.json reel.mp4 narasi.wav
"""
import glob, json, os, subprocess, sys, tempfile, wave
import numpy as np

SR = 44100
LEAD = 0.2   # jeda sebelum suara mulai di tiap adegan
TAIL = 0.4   # jeda setelah suara selesai


def load(path):
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), tmp], check=True)
    with wave.open(tmp) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    os.remove(tmp)
    thr = 400
    nz = np.where(np.abs(data) > thr)[0]
    if len(nz):
        data = data[max(0, nz[0] - int(0.02 * SR)): nz[-1] + int(0.1 * SR)]
    return data


def main(spec_in, folder, spec_out, wav_out):
    spec = json.load(open(spec_in))
    pieces = []
    for i, sc in enumerate(spec["scenes"]):
        cands = sorted(glob.glob(os.path.join(folder, f"scene_{i}.*")))
        if not cands:
            raise SystemExit(f"audio untuk adegan {i} tidak ditemukan (scene_{i}.mp3)")
        data = load(cands[0])
        sc["dur"] = round(max(sc.get("min_dur", 0), LEAD + len(data) / SR + TAIL), 2)
        pieces.append(data)
    total = sum(sc["dur"] for sc in spec["scenes"])
    out = np.zeros(int(total * SR) + SR, dtype=np.float32)
    t = 0.0
    for sc, data in zip(spec["scenes"], pieces):
        s = int((t + LEAD) * SR)
        out[s:s + len(data)] += data
        t += sc["dur"]
    out = out[:int(total * SR)]
    out = out / (np.abs(out).max() + 1e-9) * 0.95 * 32767
    with wave.open(wav_out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(out.astype(np.int16).tobytes())
    json.dump(spec, open(spec_out, "w"), ensure_ascii=False, indent=1)
    print("ok", wav_out, f"{total:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:5])
