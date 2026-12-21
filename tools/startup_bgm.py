"""創業紀錄系列專用 BGM（自合成，無版權問題），跟甜點頻道的 happy／light／lively 刻意不同。

uke ：烏克麗麗刷扣＋口哨旋律＋沙鈴，104bpm，C-G-Am-F
lofi：電鋼琴七和弦＋鐘聲旋律＋刷鼓，84bpm，Fmaj7-Em7-Dm7-Cmaj7

用法：python3 tools/startup_bgm.py <uke|lofi> <秒數> <輸出.wav>
"""

import sys, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def hz(n):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    return 440 * 2 ** ((names[n[0]] + 12 * (int(n[-1]) + 1) - 69) / 12)


def add(buf, sig, t):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]


def env(n, a=0.005, decay=1.5):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t * decay)


def pluck(f, dur=1.2, bright=0.5):
    """Karplus-Strong 撥弦。"""
    n = int(dur * SR)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * (bright * buf[i % p] + (1 - bright) * buf[(i + 1) % p])
    return out * env(n, 0.002, 1.2)


def whistle(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.25)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    e = np.minimum(1, t / 0.04) * np.minimum(1, (dur - t) / 0.08).clip(0)
    breath = rng.normal(0, 0.02, n)
    return (np.sin(ph) + 0.08 * np.sin(2 * ph) + breath) * e


def epiano(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(
        -t * 6
    )
    trem = 1 + 0.15 * np.sin(2 * np.pi * 4.5 * t)
    return s * trem * env(n, 0.004, 1.1)


def bell(f, dur=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (
        np.sin(2 * np.pi * f * t)
        + 0.3 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 8)
    ) * env(n, 0.002, 3.5)


def noise_hit(dur, hp, decay):
    n = int(dur * SR)
    x = rng.normal(0, 1, n)
    x = np.diff(np.concatenate([[0], x])) if hp else x
    return x * env(n, 0.001, decay)


def soft_kick(dur=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 90 * np.exp(-t * 18) + 48
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 12)


def gap_env(duration, gaps, min_len, ramp=0.25):
    """旁白空檔＝1、說話中＝0，邊緣用 ramp 秒淡進淡出。"""
    e = np.zeros(int((duration + 3) * SR))
    for a, b in gaps:
        if b - a < min_len:
            continue
        i, j = int(a * SR), int(b * SR)
        e[i:j] = 1
    k = int(ramp * SR)
    return np.convolve(e, np.ones(k) / k, mode="same")


def uke(duration, gaps=()):
    bpm, beat = 104, 60 / 104
    chords = [
        ["G4", "C4", "E4", "C5"],
        ["G4", "D4", "G4", "B4"],
        ["A4", "C4", "E4", "A4"],
        ["A4", "C4", "F4", "A4"],
    ]
    strum = [(0, 1), (1, 1), (1.5, -1), (2.5, -1), (3, 1), (3.5, -1)]
    melody = [  # (拍, 音, 長度) 每四小節一輪
        (0, "E5", 1),
        (1, "G5", 1),
        (2, "E5", 0.5),
        (2.5, "D5", 1.5),
        (4, "D5", 1),
        (5, "B4", 1),
        (6, "D5", 2),
        (8, "C5", 1),
        (9, "E5", 1),
        (10, "A5", 0.5),
        (10.5, "G5", 1.5),
        (12, "F5", 1),
        (13, "E5", 0.5),
        (13.5, "D5", 0.5),
        (14, "C5", 2),
    ]
    buf = np.zeros(int((duration + 3) * SR))
    mel = np.zeros_like(buf)
    bar = 4 * beat
    k = 0
    while k * bar < duration:
        ch = chords[k % 4]
        for b, d in strum:
            for s, note in enumerate(ch if d > 0 else ch[::-1]):
                add(
                    buf,
                    0.22 * pluck(hz(note), 1.0, 0.55),
                    k * bar + b * beat + s * 0.012,
                )
        for b in range(8):
            add(buf, 0.05 * noise_hit(0.08, True, 60), k * bar + b * beat / 2)
        add(buf, 0.35 * soft_kick(), k * bar)
        add(buf, 0.25 * soft_kick(), k * bar + 2 * beat)
        k += 1
    loop = 16 * beat
    m = 0
    while m * loop < duration:
        for b, note, ln in melody:
            add(mel, 0.18 * whistle(hz(note), ln * beat * 0.95), m * loop + b * beat)
        m += 1
    # 口哨只在 1.5 秒以上的旁白空檔出現；0.6 秒以上的空檔整體拉高 5dB
    lift = 1 + 0.78 * gap_env(duration, gaps, 0.6)
    return buf * lift + mel * gap_env(duration, gaps, 1.5, 0.4) * 1.4


def lofi(duration):
    bpm, beat = 84, 60 / 84
    chords = [
        ["F3", "A3", "C4", "E4"],
        ["E3", "G3", "B3", "D4"],
        ["D3", "F3", "A3", "C4"],
        ["C3", "E3", "G3", "B3"],
    ]
    bells = ["C5", "A4", "G4", "E4", "D5", "C5", "A4", "G4"]
    buf = np.zeros(int((duration + 3) * SR))
    bar = 4 * beat
    k = 0
    while k * bar < duration:
        ch = chords[k % 4]
        for b in (0, 2.5):
            for s, note in enumerate(ch):
                add(buf, 0.12 * epiano(hz(note), 2.2), k * bar + b * beat + s * 0.02)
        add(buf, 0.18 * epiano(hz(ch[0]) / 2, 2.5), k * bar)
        for b in range(8):
            add(
                buf,
                (0.04 if b % 2 else 0.025) * noise_hit(0.12, True, 30),
                k * bar + b * beat / 2 + (0.03 if b % 2 else 0),
            )
        add(buf, 0.3 * soft_kick(), k * bar)
        add(buf, 0.22 * soft_kick(), k * bar + 2.5 * beat)
        add(buf, 0.06 * noise_hit(0.25, False, 14), k * bar + beat)
        add(buf, 0.06 * noise_hit(0.25, False, 14), k * bar + 3 * beat)
        if k % 2 == 1:
            for j in range(4):
                add(
                    buf,
                    0.09 * bell(hz(bells[(k * 2 + j) % 8]), 1.2),
                    k * bar + j * beat,
                )
        k += 1
    return buf


def gen(style, duration, out, gaps=()):
    x = uke(duration, gaps) if style == "uke" else lofi(duration)
    x = x[: int(duration * SR)]
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.8
    st = np.stack([x, x], axis=1)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    return out


if __name__ == "__main__":
    gen(sys.argv[1], float(sys.argv[2]), sys.argv[3])
    print(sys.argv[3])
