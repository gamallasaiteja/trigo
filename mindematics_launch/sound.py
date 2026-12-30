"""Music and effects for the launch video, made from scratch (no samples, nothing to license). 80 beats a minute, a bar is 3 s. Times match C in launch.js."""
import re, os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
here = os.path.dirname(os.path.abspath(__file__)); SR = 48000; B = .75; END = 54.0
out = np.zeros((int((END + 5) * SR), 2)); wet = np.zeros_like(out); duck = np.ones(len(out)); music = np.zeros_like(out); rng = np.random.default_rng(5)
def tt(d): return np.arange(int(d * SR)) / SR
def put(x, t, g=1.0, pan=0.0, rev=.25, bed=False):
    i = int(t * SR); s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1)[:len(out) - i] * g
    (music if bed else out)[i:i + len(s)] += s; wet[i:i + len(s)] += s * rev
def filt(x, f, kind): return sosfilt(butter(2, f, kind, fs=SR, output='sos'), x)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def bell(m, d=1.6, k=5): t = tt(d); f = hz(m); return (np.sin(2*np.pi*f*t) + .35*np.sin(4*np.pi*f*t)*np.exp(-t*4) + .12*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*9)) * np.exp(-t*k/d) * np.minimum(1, t/.004) * np.minimum(1, (d-t)/.05)
def pluck(m, d=.5, k=7): t = tt(d); f = hz(m); return sum(np.sin(2*np.pi*f*n*t)/n*np.exp(-t*(k+3*n)) for n in (1, 3, 5)) * np.minimum(1, t/.003) * np.minimum(1, (d-t)/.03)
def pad(ms, d, a=.4): t = tt(d); e = np.minimum(1, t/a) * np.minimum(1, (d-t)/.5); return sum(np.sin(2*np.pi*hz(m)*t + .7*np.sin(2*np.pi*.2*t+m)) + .4*np.sin(2*np.pi*hz(m)*1.004*t) + .22*np.sin(4*np.pi*hz(m)*t) for m in ms) * e / len(ms)
def bass(m, d): t = tt(d); f = hz(m); return (np.sin(2*np.pi*f*t) + .3*np.sin(4*np.pi*f*t) + .12*np.sin(6*np.pi*f*t)) * np.minimum(1, t/.008) * np.exp(-t*1.6) * np.minimum(1, (d-t)/.04)
def kick(): t = tt(.35); return np.sin(2*np.pi*np.cumsum(46 + 105*np.exp(-t*32))/SR) * np.exp(-t*9)
def clap(): t = tt(.22); return filt(rng.standard_normal(len(t)), [900, 4200], 'band') * (np.exp(-t*24) + .6*np.exp(-np.abs(t-.012)*300))
def hat(d=.05): t = tt(d); return filt(rng.standard_normal(len(t)), 7000, 'high') * np.exp(-t*70)
def boom(d=1.8): t = tt(d); return np.sin(2*np.pi*np.cumsum(40 + 70*np.exp(-t*18))/SR) * np.exp(-t*2.6)
def rise(d, lo=500, hi=7000): t = tt(d); x = rng.standard_normal(len(t)); u = t/d; return (filt(x, [lo, lo*4], 'band')*(1-u) + filt(x, [hi/3, hi], 'band')*u) * u**2.2
def swish(d=.3): t = tt(d); return filt(rng.standard_normal(len(t)), [1200, 6000], 'band') * np.sin(np.pi*t/d)**2
def tick(): t = tt(.03); return filt(rng.standard_normal(len(t)), [1400, 6000], 'band') * np.exp(-t*160)
def typing(t, n, key, g=.16):
    for i in range(n): put(tick(), t + i*key + rng.uniform(0, .006), g, rev=.05)
def tone(a, b, d): t = tt(d); return np.sin(2*np.pi*np.cumsum(a + (b-a)*(t/d))/SR) * np.sin(np.pi*t/d)
D, Bm, G, A = (38, [50, 57, 62, 66]), (35, [47, 54, 59, 62, 66]), (31, [50, 55, 59, 62]), (33, [49, 52, 57, 61, 64])
def chord(c, t, d, g): put(pad(c[1], d), t, g, bed=True); put(pad([m + 12 for m in c[1][1:]], d), t, g*.35, .2, .5, True)
def arp(c, t, bars, g, step=B/2, up=12):
    n = c[1] + [c[1][1] + 12]
    for i in range(int(bars*4*B/step)): put(pluck(n[[0, 2, 1, 3, 2, 1, 3, 2][i % 8] % len(n)] + up, .45), t + i*step, g*(1.2 if i % 4 == 0 else .8), .45*np.sin(i*1.9), .4, True)
def beatbar(t, c, g=1.0, claps=True, hats=True):
    for k in range(4):
        put(kick(), t + k*B, .42*g, rev=.03); i = int((t + k*B)*SR); L = int(.3*SR); duck[i:i+L] = np.minimum(duck[i:i+L], 1 - .45*g*np.exp(-np.arange(L)/SR*11))
        if claps and k % 2: put(clap(), t + k*B, .16*g, rev=.3)
        if hats:
            for h in range(4): put(hat(), t + k*B + h*B/4, (.03, .018, .05, .018)[h]*g*2, .3, .05)
        put(bass(c[0] + 12*(k == 3), B*.9), t + k*B, .24*g, rev=0, bed=True)
# 1 a thought
typing(.4, 27, .062); chord(D, .2, 4.6, .10); put(swish(1.1), 2.35, .14); put(tone(180, 620, 1.1), 2.35, .05); put(boom(), 3.45, .30, rev=.1)
for m in (74, 78, 81): put(bell(m, 2), 3.6 + (m-74)*.012, .10, rev=.6)
# 2 the exchange
chord(G, 4.5, 2.4, .12); chord(A, 6.75, 2.4, .12); arp(G, 4.5, .75, .06); arp(A, 6.75, .75, .07); put(swish(.7), 4.5, .07, -.4); put(swish(.7), 4.6, .07, .4)
for t, n in ((5.0, 14), (5.55, 14), (6.4, 12), (6.9, 12)): typing(t, n, .036, .09)
put(bell(81, 1.8), 8.6, .12, rev=.6); put(bell(86, 1.8), 8.72, .10, rev=.6)
# 3 the world grows
for i, c in enumerate((D, Bm, G)):
    t = 9 + i*3; chord(c, t, 3.2, .12); arp(c, t, 1, .07 + .01*i, B/2 if i == 0 else B/4); beatbar(t, c, .55 + .2*i, i > 0, i > 0)
for t, n in ((9.65, 26), (12.35, 25), (15.15, 32)): typing(t, n, .02, .05)
for i in range(18): put(pluck([62, 64, 66, 69, 71, 74, 76, 78, 81][i % 9] + 12*(i // 9), .3), 9.3 + i*.44, .05, .6*np.sin(i*2.4), .4)  # buildings going up
put(rise(2.6), 15.4, .20, rev=.2)
# 4 seven thoughts: the beat drops away
put(boom(2.6), 18, .5, rev=.25); chord(A, 18, 3.2, .11)
for i, m in enumerate((69, 71, 73, 76, 78, 81, 85)): put(bell(m, 1.4), 18.25 + i*.12, .10, -.6 + i*.2, .6)
put(rise(1.3, 900, 9000), 19.7, .15)
# 5 seven episodes
for i, c in enumerate((D, Bm, G, A, D, Bm, A)):
    t = 21 + i*3; chord(c, t, 3.15, .12); arp(c, t, 1, .075, B/4); beatbar(t, c, 1.0); put(boom(1.0), t, .22, rev=.1); put(swish(.28), t - .05, .10)
    put(bell(74 + [0, 2, 4, 7, 4, 2, 7][i], 1.6), t + .05, .10, rev=.6)
for i in range(5): put(pluck(69 + [0, 2, 5, 7, 9][i], .4), 21.55 + i*.42, .13, -.5 + i*.25)
for i in range(6): put(pluck(76 + (i % 3)*2, .25, 10), 24.4 + i*.42, .10, .3)
for i in range(6): put(filt(pluck(57 + i % 2, .25), [500, 2500], 'band'), 27.15 + i*.375, .26, (-1)**i*.6)
put(bell(83, 1.2), 31.0, .20, rev=.6); put(bell(88, 1.4), 31.08, .18, rev=.6)
for k in range(4): put(bell(88 + k % 2, .5), 32.2 + k*.35, .07, .3)
put(tone(150, 120, .9), 33.4, .05); put(bell(81, 1.4), 35.45, .15, .4, .6); put(bell(86, 1.4), 35.55, .13, .4, .6)
for k in range(36): put(bell(86 + rng.integers(0, 9), .3), 36.3 + k*.07, .028, rng.uniform(-.8, .8), .3)
for k in range(4): put(tone(420, 900, .5) if k % 2 == 0 else tone(900, 420, .5), 39 + k*B, .045, (-.4, .4)[k % 2])
put(rise(1.4, 700, 8000), 40.6, .18)
# 6 the name
put(boom(2.6), 42, .55, rev=.25)
for i, c in enumerate((D, G, A)): t = 42 + i*3; chord(c, t, 3.2, .14); arp(c, t, 1, .07, B/4 if i == 0 else B/2); beatbar(t, c, .9 if i == 0 else .55, i == 0, i == 0)
for i, m in enumerate([62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86]): put(pluck(m, .4), 42.6 + i*.216, .12, .5*np.sin(i*2.3))
typing(45.75, 11, .08, .2); typing(48.0, 21, .04, .14); chord((38, [50, 57, 62, 66, 69]), 51, 3.4, .17)
put(boom(2.6), 51, .45, rev=.25)
for k, m in enumerate((62, 69, 74, 78, 81, 86)): put(bell(m, 2.8, 4), 51 + k*.05, .11, (k - 2.5)*.14, .7)
put(swish(.6), 53.4, .08)
# mix: the bed breathes with the kick, everything shares one room
N = int(2 * SR); ir = rng.standard_normal((N, 2)) * np.exp(-tt(2) * 3.4)[:, None]; ir[:, 0] = filt(ir[:, 0], 5000, 'low'); ir[:, 1] = filt(ir[:, 1], 5000, 'low'); ir /= np.sqrt((ir ** 2).sum(0)); F = len(out) + N
rv = np.fft.irfft(np.fft.rfft(wet, F, axis=0) * np.fft.rfft(ir, F, axis=0), F, axis=0)[:len(out)]
y = (out + music * duck[:, None] + rv * .55 * duck[:, None])[:int(END * SR)]; f = int(.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
y = np.tanh(y / np.percentile(np.abs(y), 99.7) * .8); y *= .79 / np.abs(y).max()
os.makedirs(here + '/build', exist_ok=True); wavfile.write(here + '/build/sound.wav', SR, (y * 32767).astype('int16'))
print('rms by 6 s:', [round(float(np.sqrt((y[int(a*SR):int((a+6)*SR)]**2).mean())), 3) for a in range(0, 54, 6)])
