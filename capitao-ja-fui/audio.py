"""Trilha, efeitos e 'vozes' de HQ (balbucio sintetizado) — tudo gerado por código."""
import numpy as np, random, wave
from ep01 import SCENES, TOTAL

SR = 44100
N = int(TOTAL * SR) + SR
mix = np.zeros(N)
rng = np.random.default_rng(1)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(x, a=0.005, r=0.1):
    n = len(x)
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr and nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return x * e


def add(t0, x, g=1.0):
    i = int(t0 * SR)
    if i >= N: return
    x = x[: N - i]
    mix[i:i + len(x)] += x * g


def saw(f, d, h=8):
    t = tt(d)
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, h + 1)) * 0.5


def sine(f, d):
    return np.sin(2 * np.pi * f * tt(d))


def noise(d):
    return rng.uniform(-1, 1, int(d * SR))


def lp(x, k=8):
    return np.convolve(x, np.ones(k) / k, mode="same")


def decay(x, rate):
    return x * np.exp(-tt(len(x) / SR) * rate)


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


# ------------------------------------------------ efeitos
def kick():
    t = tt(0.25); f = 50 + 120 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)


def snare():
    return decay(lp(noise(0.18), 3), 22) * 0.7 + decay(sine(190, 0.18), 30) * 0.4


def hat():
    x = noise(0.05); return decay(x - lp(x, 4), 60) * 0.35


def S(name):
    if name == "puf":
        t = tt(0.55)
        zap = np.sign(np.sin(2 * np.pi * (1800 - 1500 * t / 0.55) * t)) * np.exp(-t * 18) * 0.3
        boom = lp(noise(0.55), 30) * np.exp(-t * 7) * 2.5
        return zap + boom + np.pad(kick(), (0, len(t) - len(kick())))
    if name == "fizzle":
        return decay(noise(0.25) * (rng.random(int(0.25 * SR)) > 0.85), 14) * 0.6
    if name == "ring":
        out = np.zeros(int(3.2 * SR))
        for k in range(3):
            b = (sine(1300, 0.5) + sine(1650, 0.5)) * (np.sin(2 * np.pi * 22 * tt(0.5)) > 0) * 0.25
            i = int(k * 1.05 * SR); out[i:i + len(b)] += b
        return out
    if name == "scratch":
        t = tt(0.45); f = 300 + 900 * np.abs(np.sin(t * 14))
        return lp(noise(0.45), 4) * 0.5 * np.exp(-t * 3) + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15
    if name == "hit":
        return kick() * 1.2 + np.pad(decay(saw(note(38), 0.25), 8), (0, 0))[: len(kick())] * 0.3
    if name in ("fanfare", "epic_start"):
        out = np.zeros(int(1.8 * SR))
        seq = [(0, 60, .2), (.18, 64, .2), (.36, 67, .2), (.54, 72, 1.2)] if name == "fanfare" else [(0, 48, 2), (0, 55, 2), (0, 60, 2)]
        for t0, m, d in seq:
            x = env(lp(saw(note(m), d), 3), 0.02, 0.3) * 0.25; i = int(t0 * SR); out[i:i + len(x)] += x[: len(out) - i]
        return out
    if name == "charge":
        t = tt(0.9); return np.sin(2 * np.pi * np.cumsum(200 + 1200 * t) / SR) * 0.15 * t
    if name == "lock":
        return decay(noise(0.06), 50) * 0.6 + decay(sine(900, 0.06), 50) * 0.3
    if name in ("bankfail", "trombone"):
        out = np.zeros(int(2.6 * SR))
        for k, m in enumerate([55, 54, 53, 52] if name == "trombone" else [64, 60]):
            d = 0.45 if k < 3 else 1.0
            if name == "bankfail": d = 0.35
            t = tt(d); vib = 1 + 0.01 * np.sin(2 * np.pi * 6 * t)
            x = env(lp(np.sin(2 * np.pi * np.cumsum(note(m) * vib) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(note(m) * vib) / SR), 4), 0.02, 0.1) * 0.35
            i = int(k * 0.45 * SR); out[i:i + len(x)] += x
        return out
    if name == "violin":
        t = tt(3.0); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t)
        return env(lp(np.sin(2 * np.pi * np.cumsum(note(69) * vib * (1 - 0.06 * t / 3)) / SR) * 0.25 + saw(note(57), 3.0, 5) * 0.08, 3), 0.4, 0.8)
    if name == "door":
        return decay(lp(noise(0.3), 20), 15) * 2
    if name == "whoosh":
        t = tt(0.5); return lp(noise(0.5), 6) * np.sin(np.pi * t / 0.5) * 0.5
    if name == "zoom":
        t = tt(1.0); return lp(noise(1.0), 10) * t * 0.6
    if name == "cricket":
        out = np.zeros(int(1.2 * SR))
        for k in range(3):
            b = sine(4200, 0.12) * (np.sin(2 * np.pi * 50 * tt(0.12)) > 0) * 0.12
            i = int(k * 0.4 * SR); out[i:i + len(b)] += b
        return out
    if name == "rimshot":
        out = np.zeros(int(0.8 * SR)); a = snare(); out[:len(a)] += a; i = int(0.25 * SR); out[i:i + len(a)] += a; i = int(0.5 * SR); c = decay(noise(0.3), 8) * 0.4; out[i:i + len(c)] += c
        return out
    if name == "bulb":
        return decay(sine(2093, 0.6) + sine(3136, 0.6) * 0.5, 6) * 0.35
    if name in ("cash", "pix", "bankding", "ping"):
        if name == "cash":
            return decay(sine(2637, 0.6) + sine(3951, 0.6), 7) * 0.25 + np.pad(decay(noise(0.1), 40) * 0.3, (0, int(0.5 * SR)))
        f = {"pix": 1568, "bankding": 1318, "ping": 1760}[name]
        a = decay(sine(f, 0.35), 10) * 0.3; b = decay(sine(f * 1.5, 0.5), 8) * 0.3
        return np.concatenate([a[: int(0.12 * SR)], b])
    if name == "thud":
        return kick() * 1.4
    if name == "levelup":
        out = np.zeros(int(1.4 * SR))
        for k, m in enumerate([72, 76, 79, 84, 88]):
            x = env(np.sign(sine(note(m), 0.14)), 0.002, 0.03) * 0.12; i = int(k * 0.1 * SR); out[i:i + len(x)] += x
        x = env(np.sign(sine(note(91), 0.6)), 0.002, 0.3) * 0.12; i = int(0.5 * SR); out[i:i + len(x)] += x
        return out
    if name in ("novela", "sting"):
        d = 2.2 if name == "novela" else 0.9
        t = tt(d); trem = 0.6 + 0.4 * np.sin(2 * np.pi * 11 * t)
        x = sum(saw(note(m), d, 6) for m in (57, 60, 64, 69)) * 0.06 * trem
        return env(lp(x, 4), 0.01, 0.4) + np.pad(kick() * 1.2, (0, len(t) - len(kick())))
    if name == "heartbeat":
        out = np.zeros(int(1.6 * SR))
        for k in (0, 0.25, 0.8, 1.05):
            a = kick() * 0.9; i = int(k * SR); out[i:i + len(a)] += a[: len(out) - i]
        return out
    if name == "siren":
        t = tt(3.5); f = 700 + 300 * np.sin(2 * np.pi * 1.3 * t)
        return env(np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15, 0.1, 0.5)
    raise KeyError(name)


# ------------------------------------------------ trilhas
def music(kind, d):
    n = int(d * SR); out = np.zeros(n)
    if kind == "epic":
        for k, ch in enumerate([(48, 55, 60, 64), (53, 57, 60, 65), (55, 59, 62, 67), (48, 55, 60, 64)]):
            seg = min(1.7, d - k * 1.7)
            if seg <= 0: break
            x = sum(lp(saw(note(m), seg, 6), 4) for m in ch) * 0.05
            x = env(x, 0.05, 0.2); i = int(k * 1.7 * SR); out[i:i + len(x)] += x
            tm = decay(sine(note(36), 0.5), 5) * 0.4; out[i:i + len(tm)] += tm
        out[int(6.8 * SR):int(10 * SR)] = 0
    elif kind in ("funk", "bus"):
        bpm = 130; st = 60 / bpm / 4
        kp = {0, 3, 6, 10}; sp = {4, 12}; i = 0; step = 0
        bass = [36, 36, 39, 41]
        while True:
            t0 = step * st
            if t0 >= d - 0.3: break
            s = step % 16
            if s in kp: x = kick() * 0.5; j = int(t0 * SR); out[j:j + len(x)] += x[: n - j]
            if s in sp: x = snare() * 0.35; j = int(t0 * SR); out[j:j + len(x)] += x[: n - j]
            if s % 2 == 0: x = hat() * 0.6; j = int(t0 * SR); out[j:j + len(x)] += x[: n - j]
            if s in (0, 6, 10):
                m = bass[(step // 16) % 4]; x = env(sine(note(m), st * 2.5) * 0.25, 0.005, 0.05); j = int(t0 * SR); out[j:j + len(x)] += x[: n - j]
            step += 1
        out *= 0.55
        if kind == "bus":
            out = out * 0.3 + lp(noise(d), 60) * 0.25 * (1 + 0.2 * np.sin(2 * np.pi * 0.7 * tt(d)))[:n]
    elif kind == "sad":
        for k, m in enumerate([57, 53, 48, 52, 57, 53]):
            seg = 2.0; x = env(sum(sine(note(mm), seg) for mm in (m, m + 3, m + 7)) * 0.04, 0.3, 0.6)
            j = int(k * 2.0 * SR)
            if j >= n: break
            out[j:j + len(x)] += x[: n - j]
    elif kind == "novela":
        t = tt(d); trem = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)
        out += lp(sum(saw(note(m), d, 4) for m in (45, 52, 57)), 6) * 0.025 * trem * np.minimum(1, t / 3)
    return out


# montar
for S_ in SCENES:
    st = S_["start"]
    if S_["music"] != "none":
        m = music(S_["music"], S_["dur"])
        if S_["music"] in ("funk",) and S_ is SCENES[5]:  # cena 6: fantasia mais brilhante
            for k in range(30):
                x = decay(sine(note([72, 76, 79, 84][k % 4]), 0.3), 8) * 0.12; j = int((3.2 + k * 0.2) * SR); m[j:j + len(x)] += x[: len(m) - j]
        if S_ is SCENES[8]:  # cena 9: música para no aviso do banco
            m[int(5.4 * SR):] = 0
        add(st, m)
    for (t0, name, g) in S_["sfx"]:
        add(st + t0, S(name), g)
    # balbucio de vozes (estilo HQ animada)
    pitch = {"ed": 135, "em": 235, "li": 195, "att": 250, "sen": 260, "phone": 170, "nar": 85}
    for b in S_["balloons"]:
        who = b["who"]; f0 = pitch.get(who, 180)
        n_syl = max(1, int(len(b["text"]) / 3.2))
        dur = min(b["t1"] - b["t0"] - 0.2, 0.25 + len(b["text"]) * 0.045)
        rr = random.Random(hash(b["text"]) & 0xffff)
        for k in range(n_syl):
            t0 = b["t0"] + 0.1 + k * dur / n_syl
            sd = dur / n_syl * 0.85
            f = f0 * (1 + rr.uniform(-0.12, 0.18))
            t = tt(sd)
            form = rr.choice([(700, 1200), (400, 2000), (300, 900), (500, 1700)])
            x = sum(np.sin(2 * np.pi * f * h * t) * (1.0 / h) * (1.5 if abs(f * h - form[0]) < 200 or abs(f * h - form[1]) < 300 else 0.4) for h in range(1, 12))
            x = env(x, 0.01, 0.03) * (0.06 if who != "nar" else 0.08)
            if who == "phone": x = np.clip(x * 3, -0.08, 0.08)
            add(st + t0, x)

mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
pcm = (mix * 32767).astype(np.int16)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("audio ok", TOTAL)
