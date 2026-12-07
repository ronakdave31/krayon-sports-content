"""Original background music for Krayon Medias reels (composed in code, so no licence issues).

Calm editorial lo-fi: warm pad chords, a soft plucked arpeggio, a light kick and hat pulse.
Usage: python3 agency_music.py <seconds> <out.wav> [seed]
The seed picks the key and chord progression, so each post can sound a little different.
"""
import sys, wave
import numpy as np

SR = 44100
BPM = 90
BEAT = 60 / BPM

PROGRESSIONS = [  # semitone offsets from the key root, 4 notes per chord
    [[0, 3, 7, 10], [-4, 0, 3, 7], [-9, -5, -2, 3], [-2, 2, 5, 9]],   # i7  VImaj7 IVm7-ish  VII
    [[0, 4, 7, 11], [-3, 0, 4, 7], [-7, -3, 0, 4], [-5, -1, 2, 5]],   # Imaj7 vi7 IV V
    [[0, 3, 7, 10], [-7, -4, 0, 3], [-4, 0, 3, 7], [-5, -2, 2, 5]],   # i7 iv7 VI v
]
ROOTS = [57, 55, 53, 60, 52]  # MIDI: A3 G3 F3 C4 E3


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, r):
    e = np.ones(n)
    a, r = int(a * SR), int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e


def pad(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * freq * d * t) for d in (0.997, 1.0, 1.003)) / 3
    s += 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    return s * env(len(t), 0.6, 0.8)


def pluck(freq, dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 12)
    return s * np.exp(-t * 4.5) * env(len(t), 0.005, 0.05)


def kick():
    t = np.arange(int(0.35 * SR)) / SR
    f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def hat(rng):
    t = np.arange(int(0.06 * SR)) / SR
    n = rng.standard_normal(len(t))
    n = np.diff(n, prepend=0)  # crude high-pass
    return n * np.exp(-t * 70)


def add(buf, x, start, gain):
    i = int(start * SR)
    if i >= len(buf): return
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += gain * x


def compose(seconds, seed=0):
    rng = np.random.default_rng(seed)
    root = ROOTS[seed % len(ROOTS)]
    prog = PROGRESSIONS[seed % len(PROGRESSIONS)]
    n = int(seconds * SR)
    pads, plk, drm = np.zeros(n), np.zeros(n), np.zeros(n)
    bar = 4 * BEAT
    t, i = 0.0, 0
    while t < seconds:
        chord = [root + o for o in prog[i % 4]]
        for m in chord:
            add(pads, pad(hz(m), bar + 0.6), t, 0.11)
        add(pads, pad(hz(chord[0] - 12), bar + 0.6), t, 0.10)  # bass
        pattern = [0, 2, 1, 3, 2, 1, 3, 2]
        for k, p in enumerate(pattern):
            if t > 2 * bar or k % 2 == 0:  # thinner arpeggio in the intro
                add(plk, pluck(hz(chord[p] + 12)), t + k * BEAT / 2, 0.09)
        if t >= bar:  # drums enter after the first bar
            for b in range(4):
                if b in (0, 2): add(drm, kick(), t + b * BEAT, 0.35)
                for h in (0, 0.5):
                    add(drm, hat(rng), t + (b + h) * BEAT, 0.035 if h else 0.05)
        t += bar
        i += 1
    # simple echo on the plucks for space
    d = int(BEAT * 0.75 * SR)
    echo = np.zeros(n); echo[d:] = plk[:-d] * 0.35
    mix = pads + plk + echo + drm
    mix = np.tanh(mix * 1.2)  # soft limit
    mix *= env(n, 1.5, 2.5)  # fade in and out
    mix /= max(1e-9, np.abs(mix).max())
    return mix * 0.6  # leave headroom; it's a background bed


def write_wav(path, mono):
    st = np.stack([mono, np.roll(mono, int(0.012 * SR))], axis=1)  # slight stereo width
    data = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(data.tobytes())


if __name__ == "__main__":
    secs, out = float(sys.argv[1]), sys.argv[2]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    write_wav(out, compose(secs, seed))
    print(out)
