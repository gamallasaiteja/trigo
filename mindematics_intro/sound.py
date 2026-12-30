"""Sound for the intro, made from scratch (no samples, nothing to license). Times match T in intro.js."""
import re, os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
here = os.path.dirname(os.path.abspath(__file__)); SR = 48000
T = {k: float(v) for k, v in re.findall(r'(\w+):([\d.]+)', re.search(r'const T=\{(.*?)\}', open(here + '/intro.js').read()).group(1))}
L = int((T['end']) * SR); out = np.zeros((L + SR * 4, 2)); wet = np.zeros_like(out); rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d * SR)) / SR
def put(x, t, g=1.0, pan=0.0, rev=0.3):
    i = int(t * SR); s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * g; s = s[:len(out) - i]
    out[i:i + len(s)] += s; wet[i:i + len(s)] += s * rev
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def bell(m, d=1.6, soft=6): t = tt(d); f = hz(m); return (np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t*4) + .12*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*9)) * np.exp(-t*soft/d) * np.minimum(1, t/.004)
def pluck(m, d=.5):  # a rounded chip note, for the pixel look
    t = tt(d); f = hz(m); return sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*(7+3*k)) for k in (1, 3, 5)) * np.minimum(1, t/.003)
def pad(ms, d):
    t = tt(d); e = np.minimum(1, t/.9) * np.minimum(1, (d-t)/1.2); return sum(np.sin(2*np.pi*hz(m)*t + .6*np.sin(2*np.pi*.23*t+m)) + .3*np.sin(2*np.pi*hz(m)*2.003*t) for m in ms) * e / len(ms)
# a warm bed: D, G, then home to D
put(pad([50, 57, 62], 4.2), .3, .12); put(pad([43, 50, 59, 62], 4.0), 3.1, .13); put(pad([45, 52, 57, 61], 2.8), 6.4, .13); put(pad([38, 50, 57, 62, 66], T['end'] - 8.6 + 1.2), 8.6, .17)
put(bell(86, 1.2), T['spark'], .10, rev=.6)
n = tt(T['headEnd'] - T['head']); x = n / n[-1]; put(band(rng.standard_normal(len(n)), 900, 5200) * np.sin(np.pi * x ** 1.6) ** 2, T['head'], .10)  # pixels gather
put(bell(74), T['fire'], .20, rev=.5); d = tt(T['world'] - T['fire'] + .1); put(np.sin(2*np.pi*np.cumsum(300 + 900*(d/d[-1])**2)/SR) * np.sin(np.pi*d/d[-1]), T['fire'], .06)
d = tt(1.2); put(np.sin(2*np.pi*np.cumsum(48 + 60*np.exp(-d*22))/SR) * np.exp(-d*4.5), T['world'], .42, rev=.1)  # the Earth opens
for m in (62, 69, 74, 78): put(bell(m, 2.2), T['world'] + .04, .07, rev=.6)
scale = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86]  # each thing lands one step higher
for i, m in enumerate(scale):
    a = T['first'] + T['gap'] * i; land = a + T['climb'] + T['round']; pan = .5 * np.sin(i * 4 / 11 * 2 * np.pi)
    d = tt(T['climb'] + T['round']); put(band(rng.standard_normal(len(d)), 1500, 4000) * np.sin(np.pi*d/d[-1]) ** 2, a, .022, pan)
    put(pluck(m), land, .20, pan); put(bell(m + 12, 1.0), land, .05, -pan, .6)
for i in range(11): put(band(rng.standard_normal(int(.03*SR)), 1400, 6000) * np.exp(-tt(.03) * 160), T['type'] + i * T['key'] + rng.uniform(0, .008), .26, rev=.08)
for k, m in enumerate((62, 69, 74, 78, 81)): put(bell(m, 2.6, 5), T['sub'] + k * .045, .13, (k - 2) * .15, .7)
d = tt(T['end'] - T['out']); put(band(rng.standard_normal(len(d)), 400, 3000) * np.sin(np.pi*d/d[-1]) ** 2, T['out'], .07)
# a small room
N = int(1.6 * SR); ir = rng.standard_normal((N, 2)) * np.exp(-tt(1.6) * 4.2)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); F = len(out) + N
rv = np.fft.irfft(np.fft.rfft(wet, F, axis=0) * np.fft.rfft(ir, F, axis=0), F, axis=0)[:len(out)]
y = (out + rv * .8)[:L]; y[-int(.35*SR):] *= np.linspace(1, 0, int(.35*SR))[:, None] ** 1.5
y = np.tanh(y / np.abs(y).max() * 1.1) ; y *= .7 / np.abs(y).max()
os.makedirs(here + '/out', exist_ok=True); wavfile.write(here + '/out/sound.wav', SR, (y * 32767).astype('int16')); print(L / SR, 's, peak', np.abs(y).max(), 'rms', np.sqrt((y**2).mean()))
