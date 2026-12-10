"""Synthesised UI sounds -> <pack>/assets/tffa/sounds/ui/*.ogg + sounds.json"""
import json, os, subprocess, sys, wave
import numpy as np

SR = 44100


def t(sec):
    return np.arange(int(SR * sec)) / SR


def note(f):
    return 440.0 * 2 ** ((f - 69) / 12)


def bell(freq, dur, amp=0.5, decay=6.0):
    x = t(dur)
    env = np.exp(-decay * x) * np.minimum(1, x * 400)
    s = (np.sin(2 * np.pi * freq * x) + 0.45 * np.sin(2 * np.pi * freq * 2.76 * x) * np.exp(-3 * x)
         + 0.25 * np.sin(2 * np.pi * freq * 5.4 * x) * np.exp(-8 * x))
    return amp * env * s


def brass(freq, dur, amp=0.4):
    x = t(dur)
    env = np.minimum(1, x * 30) * np.exp(-1.2 * x)
    s = np.zeros_like(x)
    for h in range(1, 9):
        s += np.sin(2 * np.pi * freq * h * x) / h ** 1.3
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * x)
    return amp * env * s * vib


def mix(parts, total):
    out = np.zeros(int(SR * total))
    for start, sig in parts:
        i = int(start * SR)
        n = min(len(sig), len(out) - i)
        out[i:i + n] += sig[:n]
    return out


def save(path, sig):
    sig = sig / max(1e-6, np.max(np.abs(sig))) * 0.85
    fade = min(len(sig), int(0.03 * SR))
    sig[-fade:] *= np.linspace(1, 0, fade)
    pcm = (sig * 32767).astype(np.int16)
    wav = path[:-4] + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", path], check=True)
    os.remove(wav)


def sparkles(n, start, span, base=84, seed=1):
    rng = np.random.default_rng(seed)
    return [(start + rng.random() * span, bell(note(base + rng.integers(0, 12)), 0.25, 0.12, 14)) for _ in range(n)]


def build(pack):
    d = os.path.join(pack, "assets/tffa/sounds/ui")
    os.makedirs(d, exist_ok=True)
    S = {}
    # reward: bright arpeggio C E G C + sparkle tail
    S["reward"] = mix([(i * 0.085, bell(note(72 + n), 0.9, 0.5)) for i, n in enumerate([0, 4, 7, 12, 16])]
                      + sparkles(10, 0.35, 0.5), 1.4)
    # lucky: rising shimmer glissando + chimes
    x = t(1.0)
    f = 600 * 2 ** (x * 2.2)
    gl = 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x * 8) * np.exp(-1.5 * x)
    S["lucky"] = mix([(0, gl)] + [(0.1 + i * 0.07, bell(note(79 + n), 0.6, 0.35, 7)) for i, n in enumerate([0, 5, 7, 12, 17, 19])]
                     + sparkles(16, 0.2, 0.9, 88, 3), 1.5)
    # event: fanfare G4 G4 C5 (long) + chord
    S["event"] = mix([(0.0, brass(note(67), 0.16)), (0.18, brass(note(67), 0.16)), (0.36, brass(note(72), 0.9)),
                      (0.36, brass(note(76), 0.9, 0.3)), (0.36, brass(note(79), 0.9, 0.25))] + sparkles(8, 0.5, 0.6, 86, 5), 1.5)
    # unlock: ta-da chord with bell shimmer
    S["unlock"] = mix([(0.0, brass(note(60), 0.12, 0.35)), (0.13, brass(note(64), 0.12, 0.35)),
                       (0.26, brass(note(67), 1.1, 0.4)), (0.26, brass(note(72), 1.1, 0.3)), (0.26, bell(note(84), 1.2, 0.4, 3))]
                      + sparkles(14, 0.3, 0.9, 84, 7), 1.7)
    # coin: classic two-tone ding
    S["coin"] = mix([(0, bell(note(83), 0.12, 0.5, 20)), (0.07, bell(note(88), 0.6, 0.55, 6))], 0.7)
    sounds = {}
    for k, sig in S.items():
        save(os.path.join(d, k + ".ogg"), sig)
        sounds["ui." + k] = {"sounds": [{"name": "tffa:ui/" + k}], "subtitle": "TFFA " + k}
    with open(os.path.join(pack, "assets/tffa/sounds.json"), "w") as fh:
        json.dump(sounds, fh, indent=1)
    print("sounds", list(S))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/tffa-resourcepack/pack")
