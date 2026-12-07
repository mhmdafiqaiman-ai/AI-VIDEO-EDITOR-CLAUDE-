"""
Procedural sound design for the highlight video.

Every sound is synthesised here (no samples, no music, no voice) and placed
exactly on the animation events listed by build.py, so the only audio in the
final video is the motion-graphics sound design. The original camera audio is
muted by never being mapped into the output.
"""
import wave

import numpy as np

SR = 48000
RNG = np.random.default_rng(7)


def _noise_band(dur, f_lo, f_hi, env, centre=None, width=0.35):
    """Shaped noise via STFT synthesis. centre(t)->Hz gives a moving band."""
    n = int(dur * SR)
    nfft, hop = 1024, 256
    frames = max(1, (n - nfft) // hop + 2)
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    out = np.zeros(frames * hop + nfft)
    win = np.hanning(nfft)
    for i in range(frames):
        tt = i * hop / SR
        fc = centre(tt / dur) if centre else (f_lo * f_hi) ** 0.5
        # log-gaussian band around fc
        with np.errstate(divide="ignore"):
            lf = np.log2(np.maximum(freqs, 1) / fc)
        mag = np.exp(-0.5 * (lf / width) ** 2)
        mag[(freqs < f_lo) | (freqs > f_hi)] *= 0.15
        ph = RNG.uniform(0, 2 * np.pi, len(freqs))
        spec = mag * np.exp(1j * ph)
        fr = np.fft.irfft(spec, nfft) * win
        out[i * hop:i * hop + nfft] += fr
    out = out[:n]
    tt = np.linspace(0, 1, n)
    out *= env(tt)
    return out / (np.max(np.abs(out)) + 1e-9)


def whoosh(dur=0.75, low=False):
    peak = 0.62

    def env(x):
        a = np.clip(x / peak, 0, 1) ** 2.2
        b = np.clip((1 - x) / (1 - peak), 0, 1) ** 1.6
        return np.where(x < peak, a, b)

    if low:
        centre = lambda x: 180 + 900 * np.sin(np.pi * min(x, 1)) ** 1.5
        sig = _noise_band(dur, 60, 3500, env, centre, width=0.55)
    else:
        centre = lambda x: 350 + 2600 * np.sin(np.pi * min(x, 1)) ** 1.5
        sig = _noise_band(dur, 120, 9000, env, centre, width=0.5)
    return sig * 0.55


def swish(dur=0.38):
    env = lambda x: np.sin(np.pi * np.clip(x, 0, 1)) ** 2 * (1 - x) ** 0.5
    centre = lambda x: 2400 + 3000 * x
    return _noise_band(dur, 900, 12000, env, centre, width=0.45) * 0.35


def reveal(dur=0.6):
    """Soft airy typography reveal: rising swish + faint low body."""
    env = lambda x: (np.clip(x / 0.35, 0, 1) ** 1.5) * np.clip((1 - x) / 0.65, 0, 1) ** 1.3
    centre = lambda x: 900 + 3800 * x
    air = _noise_band(dur, 400, 11000, env, centre, width=0.5) * 0.38
    n = len(air)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 150 * t) * np.exp(-t * 9) * np.clip(t / 0.02, 0, 1) * 0.10
    return air + body


def click(freq=2600, dur=0.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t * 160)
    s += np.sin(2 * np.pi * freq * 1.9 * t) * np.exp(-t * 260) * 0.35
    s += RNG.normal(0, 1, n) * np.exp(-t * 900) * 0.15
    return s * 0.42


def tick():
    return click(freq=4200, dur=0.03) * 0.55


def impact(dur=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 46 + 44 * np.exp(-t * 7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 3.2) * np.clip(t / 0.006, 0, 1)
    env = lambda x: np.exp(-x * 14)
    thump = _noise_band(dur, 40, 1500, env, lambda x: 220, width=0.7) * 0.35
    air = _noise_band(dur, 1500, 12000, lambda x: np.exp(-x * 9) * np.clip(x / 0.01, 0, 1),
                      lambda x: 5000, width=0.6) * 0.06
    return (body * 0.75 + thump + air) * 0.9


def chime(dur=3.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f, a, dec in ((523.25, 1.0, 2.2), (783.99, 0.55, 2.8), (1046.5, 0.35, 3.4), (1567.98, 0.16, 4.5)):
        s += a * np.sin(2 * np.pi * f * t) * np.exp(-t * dec)
    s *= np.clip(t / 0.03, 0, 1)
    shimmer = _noise_band(dur, 3000, 14000, lambda x: np.exp(-x * 6) * np.clip(x / 0.05, 0, 1),
                          lambda x: 7000, width=0.5) * 0.05
    return (s / np.max(np.abs(s)) * 0.42 + shimmer)


def _reverb(x, mix=0.18):
    out = x.copy()
    for d, g in ((0.029, 0.42), (0.041, 0.36), (0.057, 0.3), (0.073, 0.25), (0.097, 0.18), (0.131, 0.12)):
        k = int(d * SR)
        y = np.zeros_like(x)
        y[k:] = x[:-k] * g
        out += y * mix * 3
    return out


GEN = {
    "whoosh": lambda e: whoosh(e.get("dur", 0.75), e.get("low", False)),
    "swish": lambda e: swish(e.get("dur", 0.38)),
    "reveal": lambda e: reveal(),
    "click": lambda e: click(),
    "tick": lambda e: tick(),
    "impact": lambda e: impact(),
    "chime": lambda e: chime(),
}


def render(events, total, path):
    n = int(total * SR) + SR
    L = np.zeros(n)
    R = np.zeros(n)
    for e in events:
        sig = GEN[e["kind"]](e)
        g = 10 ** (e.get("db", 0) / 20)
        i0 = int(e["t"] * SR)
        if i0 < 0:
            sig = sig[-i0:]
            i0 = 0
        m = min(len(sig), n - i0)
        sig = sig[:m] * g
        p0, p1 = e.get("pan", (0, 0))
        pan = np.linspace(p0, p1, m)
        L[i0:i0 + m] += sig * np.cos((pan + 1) * np.pi / 4) * 1.414
        R[i0:i0 + m] += sig * np.sin((pan + 1) * np.pi / 4) * 1.414
    L, R = _reverb(L), _reverb(R)
    st = np.stack([L, R], 1)[: int(total * SR)]
    # gentle limiter + peak normalise to -3 dBFS
    peak = np.max(np.abs(st)) + 1e-9
    st = st / peak
    st = np.tanh(st * 1.3) / np.tanh(1.3)
    st *= 10 ** (-3 / 20)
    # 6 ms fades at both ends
    f = int(0.006 * SR)
    st[:f] *= np.linspace(0, 1, f)[:, None]
    st[-f:] *= np.linspace(1, 0, f)[:, None]
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path
