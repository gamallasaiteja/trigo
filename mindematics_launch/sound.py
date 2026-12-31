"""Music for the launch video: the score of the first season trailer (mindematics_trailer/trailer.py on the claude/relaxed-hypatia-e8ljtu branch),
same instruments and notes, with its moments moved to this video's times (C in launch.js). Generated, no samples, nothing to license."""
import sys, os, wave, numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
from scipy.ndimage import minimum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); BUILD = HERE + '/build'; os.makedirs(BUILD, exist_ok=True)
SR = 48000; TOTAL = 57.5; VIG0 = 21.0; VIGD = 3.0
def lerp(a, b, k): return a + (b - a) * k
def ph(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))

def score():
    n = int(TOTAL * SR) + SR; out = np.zeros(n, np.float32); rng = np.random.default_rng(7)
    T = np.arange(n) / SR
    def put(sig, t0, g=1.0, at=None):  # the score was written for a 4.5 s opening; the opening is now 9.5 s, so its middle part plays 5 s later and its end 2 s later
        t0 = at if at is not None else t0 + 5 if 4.05 <= t0 < 42.9 else t0 + 2 if t0 >= 42.9 else t0
        s = int(t0 * SR); e = min(n, s + len(sig))
        if e > s: out[s:e] += sig[:e - s] * g
    def env(L, a, dcy): tt = np.arange(L) / SR; return np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt * dcy)
    def lp(x, k):  # one-pole low-pass, k in (0,1]
        y = np.empty_like(x); acc = 0.0
        # vectorised via lfilter
        from scipy.signal import lfilter
        return lfilter([k], [1, k - 1], x).astype(np.float32)
    def braam(t0, f=55.0, g=0.9, dur=4.5):
        L = int(dur * SR); tt = np.arange(L) / SR; s = np.zeros(L, np.float32)
        for fr in (f, f * 1.5, f * 2):
            for det in (-0.4, 0.0, 0.5):
                for h in range(1, 26):
                    dec = 0.5 + h * 0.18
                    s += (np.sin(2 * np.pi * (fr + det) * h * tt) / h ** 1.05 * np.exp(-tt * dec)).astype(np.float32)
        s *= np.minimum(1, tt / SOFT['swell']) ** 1.5
        put(lp((s / np.abs(s).max()).astype(np.float32), SOFT['dark']), t0, g * SOFT['braam'])
    def impact(t0, g=1.0):
        L = int(3.0 * SR); tt = np.arange(L) / SR
        fr = 30 + 60 * np.exp(-tt * 8); ph_ = 2 * np.pi * np.cumsum(fr) / SR
        sub = np.sin(ph_) * np.exp(-tt * 1.6)
        nz = lp(rng.standard_normal(L).astype(np.float32), 0.08) * np.exp(-tt * 9) * 2.5
        put((sub * np.minimum(1, tt / .02) + nz * .4).astype(np.float32), t0, g * SOFT['impact'])
    def riser(t0, t1, g=0.5):
        L = int((t1 - t0) * SR); tt = np.arange(L) / SR; u = tt / tt[-1]
        nz = rng.standard_normal(L).astype(np.float32)
        bright = nz - lp(nz, 0.02 + 0.3 * float(1))  # high-passed
        tone = np.sin(2 * np.pi * np.cumsum(180 + 900 * u ** 2) / SR)
        s = (bright * 0.5 + tone * 0.25) * u ** 2.2
        put(s.astype(np.float32), t0, g * SOFT['riser'])
    def whoosh(t0, g=0.35):
        L = int(0.8 * SR); tt = np.arange(L) / SR; nz = rng.standard_normal(L).astype(np.float32)
        s = lp(nz, 0.15) * np.sin(np.pi * tt / tt[-1]) ** 2
        put(s, t0 - 0.4, g * SOFT['whoosh'])
    def tick(t0, g=0.25, at=None):
        L = int(0.05 * SR); nz = rng.standard_normal(L).astype(np.float32); s = (nz - lp(nz, 0.3)) * np.exp(-np.arange(L) / SR * 90)
        s += np.sin(2 * np.pi * 2400 * np.arange(L) / SR) * np.exp(-np.arange(L) / SR * 120) * 0.6
        put(s.astype(np.float32), t0, g * SOFT['tick'], at=at)
    def piano(t0, f, g=0.22, dur=3.5):
        L = int(dur * SR); tt = np.arange(L) / SR
        s = sum(np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (1.2 + h * 0.9)) / h for h in range(1, 7))
        s *= np.minimum(1, tt / 0.004)
        put(s.astype(np.float32), t0, g)
    def drone(t0, t1, fs, g=0.18):
        L = int((t1 - t0) * SR); tt = np.arange(L) / SR; s = np.zeros(L, np.float32)
        for f in fs:
            for det in (-0.3, 0.3):
                for h in range(1, 9): s += (np.sin(2 * np.pi * (f + det) * h * tt + rng.uniform(0, 6)) / h ** 1.6).astype(np.float32)
        s = lp(s, 0.05)
        w = np.minimum(1, np.minimum(tt / 2.5, (tt[-1] - tt) / 1.5)); s *= w * (0.8 + 0.2 * np.sin(2 * np.pi * 0.15 * tt))
        put(s / max(1e-6, np.abs(s).max()), t0, g)
    A1 = 55.0
    # the thought, the exchange, the growing world: drone and accelerating clock
    drone(0.0, 23.2, [A1, A1 * 1.5], 0.22)
    tt_ = 4.5; iv = 0.9
    while tt_ < 17.9:
        tick(tt_, 0.12 + 0.18 * ph(tt_, 4.5, 18)); iv = lerp(0.9, 0.16, ph(tt_, 4.5, 17.5)); tt_ += iv
    impact(4.0, 0.35); piano(4.0, 220.0, 0.12); piano(6.75, 261.6, 0.10)
    for t0, k in zip((9.3, 11.0, 12.6, 14.0, 15.8), (1, 1.189, 1.335, 1.498, 1.782)): impact(t0, 0.35); piano(t0, 220.0 * k, 0.12)  # WORDS in launch.js
    riser(15.0, 18.0, 0.35)
    # the opening: a note as the globe appears and one for each building
    def note(t0, f, g):
        L = int(2.2 * SR); tt = np.arange(L) / SR; put((sum(np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (1.6 + h * .9)) / h for h in range(1, 6)) * np.minimum(1, tt / .005)).astype(np.float32), 0, g, at=t0)
    # the M flickers on: small clicks with a buzz, then a soft bell as it stays lit
    for t0 in (.4, .55, .63):
        tick(0, .22, at=t0); L = int(.07 * SR); tt = np.arange(L) / SR; put((np.sin(2 * np.pi * 100 * tt) * np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt * 45)).astype(np.float32), 0, .07, at=t0)
    note(.78, 587.3, .1); note(.8, 1174.7, .05); note(.8, 146.8, .1)
    note(4.55, 110, .16)
    for j, f in enumerate((220, 261.6, 329.6, 392, 440, 523.3, 659.3, 784)): note(5.46 + j * .125, f, .09)
    for j in range(11): tick(0, .05, at=6.08 + j * .063)  # the name
    for j in range(23): tick(0, .035, at=7.6 + j * .036)  # its line
    for j, f in enumerate((220, 277.2, 329.6, 440)): note(8.4 + j * .03, f, .1)
    for j, f in enumerate((110, 220, 277.2, 329.6, 440)): note(6.8 + j * .015, f, .1)
    braam(18.0, A1, 1.0); impact(18.0, 0.9)
    # D: pulse + piano arpeggios over 7 episodes
    drone(VIG0, 42.5, [A1 * 0.75, A1 * 1.12], 0.14)
    chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]
    bt = 0.375
    for k in range(7):
        t0 = VIG0 + k * VIGD; ch = chords[k % 4]
        if k: whoosh(t0, 0.3)
        for j in range(8):
            piano(t0 + j * bt, ch[j % 3] * (2 if j % 4 == 3 else 1), 0.14 + 0.03 * (j == 0))
        for j in range(0, 8, 2):
            L = int(0.25 * SR); tt = np.arange(L) / SR
            put((np.sin(2 * np.pi * ch[0] / 4 * tt) * np.exp(-tt * 10)).astype(np.float32), t0 + j * bt, 0.35)
    # the globe and the name: questions pulse, then riser
    riser(39.5, 42.0, 0.35); impact(42.0, 0.9); braam(42.0, A1 * 0.75, 0.8)
    drone(42.0, 45.1, [A1, A1 * 1.19], 0.18)
    tt_ = 45.5
    while tt_ < 47.9: tick(tt_, 0.15); tt_ += lerp(0.5, 0.12, ph(tt_, 43.5, 48))
    for j in range(1, 8): piano(44.8 + j * 0.4, [261.6, 329.6, 392, 523.3][j % 4], 0.12)
    riser(45.4, 48.0, 0.55)
    # let's get to business, and the date
    drone(46.0, TOTAL, [A1 * 1.12, A1 * 1.68], 0.16)
    braam(48.0, A1, 1.0); impact(48.0, 1.0)
    piano(49.8, 440, 0.15, 3.5); piano(49.8, 220, 0.12, 3.5)
    # the last line: a chord with the name
    for j, f in enumerate((220, 277.2, 329.6, 440)): piano(51.7 + j * .03, f, 0.2, 2.2)
    # typing, very quiet
    for t0, cnt, key in ((1.65, 27, .05), (45.75, 11, .08), (48.0, 21, .04), (51.6, 27, .03)):
        for i in range(cnt): tick(t0 + i * key, 0.035)
    # reverb
    from scipy.signal import fftconvolve
    L = int(2.4 * SR); ir = (rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 2.6)).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(out, ir)[:n].astype(np.float32)
    mixd = out + wet * 0.35
    mixd /= np.abs(mixd).max()
    # louder than the first trailer, for phones: raise everything and hold back only the peaks
    x = mixd * GAIN; w = int(.012 * SR); g = uniform_filter1d(minimum_filter1d(np.minimum(1, .7 / np.maximum(np.abs(x), 1e-9)), 2 * w + 1), w); e = int(TOTAL * SR); x = np.clip(x * g, -.8, .8)[:e]
    x[e - SR:] *= np.linspace(1, 0, SR)
    for f, t0, d0, dip in ([] if 'novoice' in sys.argv else VOICE):  # the voice on top, the music dips under it
        if not os.path.exists(f'{HERE}/voice/{f}.wav'): print('no voice file:', f); continue
        v = wavfile.read(f'{HERE}/voice/{f}.wav')[1] / 32768; i = int(t0 * SR); T_ = np.arange(e) / SR; end = t0 + len(v) / SR
        x *= 1 - (1 - dip) * np.clip(np.minimum((T_ - d0) / .12, (end + .25 - T_) / .4), 0, 1); room = np.zeros(e); room[i:i + len(v)] = v * VOL
        x += room + fftconvolve(room, ir)[:e] * .07
    x = np.tanh(x / .82) * .82 if np.abs(x).max() > .82 else x
    with wave.open(BUILD + '/sound.wav', 'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.stack([x, x], 1) * 32767).astype(np.int16).tobytes())

# the same score, softer: how much is left of each loud part. 'dark' takes the edge off the big horns, 'swell' is how slowly they come in (s)
SOFT = dict(braam=.4, impact=.4, riser=.3, tick=.4, whoosh=.6, dark=.12, swell=.35)
GAIN = .62; VOL = 1.35
VOICE = [('thought', 1.55, 1.45, .7), ('business', 50.2, 50.1, .38)]  # file in voice/, start, when the dip starts, how far the music dips
score()
