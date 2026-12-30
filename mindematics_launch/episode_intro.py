# python3 episode_intro.py   the sound of the 3 second episode intro (build/episode_intro.wav). Soft: a light clicks on, notes climb as the buildings land, one chord with the name.
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; END = 3.0; rng = np.random.default_rng(3); o = np.zeros((6 * SR, 2)); w = np.zeros_like(o)
tt = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def put(x, t, g, pan=0, rev=.4):
    i = int(t * SR); s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1)[:len(o) - i] * g; o[i:i + len(s)] += s; w[i:i + len(s)] += s * rev
def piano(m, d=3, k=1.2): t = tt(d); f = hz(m); return sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) / h ** 1.15 * np.exp(-t * (k + h * .8)) for h in range(1, 8)) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .2)
def bell(m, d=1.4): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 5)) * np.exp(-t * 3.5) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .1)
def tick(): t = tt(.03); return filt(rng.standard_normal(len(t)), [1400, 6000], 'band') * np.exp(-t * 160)
put(tick(), .12, .3); put(bell(86, 1.8), .14, .1, rev=.8); put(piano(62), .14, .12)  # the bulb
t = tt(.8); put(np.sin(2 * np.pi * np.cumsum(45 + 70 * np.exp(-t * 16)) / SR) * np.exp(-t * 5), .48, .25); put(piano(57), .48, .1)  # the globe
for i, (m, p) in enumerate(zip((62, 66, 69, 74, 76, 78, 81, 86), (-.3, -.5, .2, -.6, .4, .5, .6, .7))): t0 = .93 + i * .0626; put(piano(m, 1.4, 2), t0, .1, p * .6); put(bell(m + 12, .6), t0, .05, p, .7)  # one note a building
n = tt(.9); x = filt(rng.standard_normal(len(n)), [900, 4000], 'band') * np.sin(np.pi * n / .9) ** 2; put(x, 1.3, .06, .3)  # the plane
for i in range(11): put(tick(), 1.35 + i * .055, .12, rev=.1)
for k, m in enumerate((38, 50, 57, 62, 66, 69, 74)): put(piano(m, 3, .7), 1.98 + k * .015, .12 if k else .18, (k - 3) * .15, .7)  # the name
N = 2 * SR; ir = rng.standard_normal((N, 2)) * np.exp(-tt(2) * 3)[:, None]; ir = np.stack([filt(ir[:, c], 5000, 'low') for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
y = (o + .5 * np.stack([fftconvolve(w[:, c], ir[:, c])[:len(o)] for c in (0, 1)], 1))[:int(END * SR)]; f = int(.35 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
y *= .42 / np.abs(y).max(); wavfile.write(__file__.rsplit('/', 1)[0] + '/build/episode_intro.wav' if '/' in __file__ else 'build/episode_intro.wav', SR, (y * 32767).astype('int16'))
