"""Dublagem local com Piper TTS (pt_BR) + ffmpeg (rubberband) para dar timbre a cada personagem.
Uso: python3 voices.py <pasta_com_modelos_piper>
Gera vozes/<cena>_<n>.wav e vozes/index.json (duração de cada fala, usada no lip-flap e na mixagem)."""
import json, os, re, subprocess, sys, wave
from ep01 import SCENES

MODELS = sys.argv[1] if len(sys.argv) > 1 else "voices"
OUT = "vozes"
os.makedirs(OUT, exist_ok=True)

# voz base, pitch (razão), velocidade (length_scale: >1 = mais lento), filtro extra
CAST = {
    "ed":    ("faber-medium",  1.00, 0.92, ""),
    "nar":   ("edresson-low",  0.78, 1.10, ",aecho=0.8:0.7:60:0.25,bass=g=6"),
    "em":    ("jeff-medium",   1.48, 0.90, ""),
    "li":    ("cadu-medium",   1.38, 1.00, ",treble=g=2"),
    "att":   ("faber-medium",  1.55, 0.88, ""),
    "sen":   ("jeff-medium",   1.40, 1.12, ",vibrato=f=6:d=0.15"),
    "phone": ("cadu-medium",   1.05, 0.85, ",highpass=f=500,lowpass=f=3200,acrusher=bits=10:mix=0.3"),
}


def clean(text):
    t = text.lower()
    t = t.replace("elon musk", "Ílon Mâsk").replace("elon", "Ílon").replace("google maps", "gugou méps")
    t = re.sub(r"\s+", " ", t).strip()
    return t[0].upper() + t[1:]


def dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


index = {}
for si, S in enumerate(SCENES):
    for bi, b in enumerate(S["balloons"]):
        if not re.search(r"[A-Za-zÀ-ú]", b["text"]):
            continue  # "..." não tem fala
        model, pitch, speed, extra = CAST[b["who"]]
        key = f"{si:02d}_{bi:02d}"
        raw, out = f"{OUT}/{key}_raw.wav", f"{OUT}/{key}.wav"
        subprocess.run([sys.executable, "-m", "piper", "-m", f"{MODELS}/pt_BR-{model}.onnx", "-f", raw,
                        "--length-scale", str(speed), "--sentence-silence", "0.12"],
                       input=clean(b["text"]).encode(), check=True, capture_output=True)
        slot = b["t1"] - b["t0"] - 0.2
        d0 = dur(raw)
        tempo = min(1.45, max(1.0, d0 / slot))  # acelera se não couber no balão
        af = f"rubberband=pitch={pitch}:tempo={tempo}:formant=shifted{extra},loudnorm=I=-16:TP=-1.5"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", "44100", "-ac", "1", out], check=True)
        os.remove(raw)
        index[f"{si}:{bi}"] = dict(file=out, dur=round(dur(out), 3))
        print(key, b["who"], f"{dur(out):.2f}s / slot {slot:.2f}s", clean(b["text"]))

json.dump(index, open(f"{OUT}/index.json", "w"), indent=1, ensure_ascii=False)
