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
def piano(m, d=3.0, k=1.2): t = tt(d); f = hz(m); return sum(np.sin(2*np.pi*f*h*(1 + .0004*h*h)*t)/h**1.15*np.exp(-t*(k + h*.8)) for h in range(1, 8)) * np.minimum(1, t/.004) * np.minimum(1, (d-t)/.2)
def braam(m, d=3.4):  # the big film-trailer horn: stacked saws, bright at first, then closing
    t = tt(d); x = sum(np.sin(2*np.pi*(hz(n)+q)*h*t)/h**1.05*np.exp(-t*(.5+h*.2)) for n in (m, m+7, m+12) for q in (-.4, 0, .5) for h in range(1, 22)); return x/np.abs(x).max() * np.minimum(1, t/.02) * np.minimum(1, (d-t)/.4)
def impact(d=2.6): t = tt(d); return (np.sin(2*np.pi*np.cumsum(34 + 75*np.exp(-t*10))/SR)*np.exp(-t*1.7) + filt(rng.standard_normal(len(t)), 900, 'low')*np.exp(-t*8)*.9 + filt(rng.standard_normal(len(t)), [1500, 6000], 'band')*np.exp(-t*22)*.25) * np.minimum(1, (d-t)/.3)
def clock(hi): t = tt(.06); return filt(rng.standard_normal(len(t)), [2000, 7000], 'band')*np.exp(-t*110) + .5*np.sin(2*np.pi*(2500 if hi else 1900)*t)*np.exp(-t*120)
def hum(ms, d, a=1.5, r=.5):
    t = tt(d); x = sum(np.sin(2*np.pi*(hz(m)+q)*h*t + h*m)/h**1.5 for m in ms for q in (-.25, .25) for h in range(1, 10)); return filt(x, 420, 'low')/len(ms) * np.minimum(1, t/a) * np.minimum(1, (d-t)/r) * (.85 + .15*np.sin(2*np.pi*.3*t))
Dm, Bb, F, C, D = (38, [50, 57, 62, 65]), (34, [46, 53, 58, 62, 65]), (41, [48, 53, 57, 60]), (36, [48, 55, 60, 64]), (38, [50, 57, 62, 66, 69])
def chord(c, t, d, g): put(pad(c[1], d), t, g, bed=True); put(pad([m + 12 for m in c[1][1:]], d), t, g*.35, .2, .5, True)
def keys(c, t, bars, g, step=B/2, up=12):  # the piano pattern
    n = c[1][-3:]
    for i in range(round(bars*4*B/step)): put(piano(n[[0, 1, 2, 1, 0, 1, 2, 1][i % 8]] + up + (12 if i % 8 == 6 else 0), 1.8, 2), t + i*step, g*(1.35 if i % 4 == 0 else .85), .3*np.sin(i*1.9), .35, True)
def beatbar(t, c, g=1.0, claps=True, hats=True):
    for k in range(4):
        put(kick(), t + k*B, .42*g, rev=.03); i = int((t + k*B)*SR); L = int(.3*SR); duck[i:i+L] = np.minimum(duck[i:i+L], 1 - .45*g*np.exp(-np.arange(L)/SR*11))
        if claps and k % 2: put(clap(), t + k*B, .16*g, rev=.3)
        if hats:
            for h in range(4): put(hat(), t + k*B + h*B/4, (.03, .018, .05, .018)[h]*g*2, .3, .05)
        put(bass(c[0] + 12*(k == 3), B*.9), t + k*B, .24*g, rev=0, bed=True)
# 1 a thought: almost nothing, a low hum and the keys
put(hum([26, 38], 4.9, 1.6), 0, .085, rev=.2); typing(.4, 27, .062, .2); put(piano(74, 3, .9), 1.95, .10, rev=.7)
put(rise(1.15, 300, 4000), 2.3, .12); put(impact(2.2), 3.45, .30, rev=.2); put(piano(62, 3.5, .8), 3.5, .13, rev=.6); put(piano(77, 3.5, .8), 3.6, .11, rev=.7)
# 2 the exchange: two questions on the piano
put(hum([34, 41], 2.5, .4), 4.5, .10); put(hum([36, 43], 2.5, .4), 6.75, .11)
for t, m, g in ((4.6, 65, .12), (5.35, 70, .10), (6.0, 69, .10), (6.75, 67, .12), (7.5, 72, .10), (8.25, 76, .11)): put(piano(m, 3, .9), t, g, rev=.65); put(piano(m - 12, 3, .9), t, g*.5, rev=.5)
for t, n in ((5.0, 14), (5.55, 14), (6.4, 12), (6.9, 12)): typing(t, n, .036, .09)
# 3 the world grows: the clock speeds up, 1, 2 then 4 ticks a beat, 8 at the end
for i, c in enumerate((Dm, Bb, C)):
    t = 9 + i*3; put(hum([c[0] - 12*(c[0] > 40), c[0] + 7], 3.2, .3), t, .12 + .03*i); chord(c, t, 3.1, .05 + .035*i); put(impact(), t, .24 + .08*i, rev=.25); put(piano(c[1][-1] + 12, 3), t, .13, rev=.6); put(piano(c[1][-3] + 12, 3), t + 1.5, .09, rev=.6)
t = 9.0; k = 0
while t < 17.7:
    put(clock(k % 2 == 0), t, .10 + .14*(t - 9)/9, .25*(-1)**k, .15); t += B/(1 if t < 11.99 else 2 if t < 14.99 else 4 if t < 16.49 else 8); k += 1
for i in range(8): t = 15 + i*B/2; put(kick(), t, .16 + .03*i, rev=.1)
put(rise(2.75, 300, 8000), 15, .26, rev=.2); put(tone(110, 440, 5.5)[:int(2.75*SR)] * np.linspace(0, 1, int(2.75*SR))**2, 15, .06)
# 4 everything stops (STOP below), then the hit
put(braam(38), 18, .50, rev=.35); put(impact(3), 18, .80, rev=.35)
for i, m in enumerate((62, 65, 69, 72, 74, 77, 81)): put(piano(m, 2.2), 18.25 + i*.12, .09, -.6 + i*.2, .7)
put(rise(1.2, 900, 9000), 19.8, .17)
# 5 seven episodes: piano over a beat
for i, c in enumerate((Dm, Bb, F, C, Dm, Bb, C)):
    t = 21 + i*3; chord(c, t, 3.15, .10); keys(c, t, 1, .13, B/2 if i < 4 else B/4); beatbar(t, c if c[0] < 40 else (29, 0), .95); put(impact(1.4), t, .26, rev=.12); put(swish(.28), t - .05, .10); put(piano([77, 74, 72, 76, 77, 74, 79][i], 2.6), t, .15, rev=.6)
for i in range(5): put(pluck(69 + [0, 3, 5, 8, 10][i], .4), 21.55 + i*.42, .11, -.5 + i*.25)
for i in range(6): put(pluck([74, 77, 82][i % 3], .25, 10), 24.4 + i*.42, .09, .3)
for i in range(6): put(filt(pluck(57 + 3*(i % 2), .25), [500, 2500], 'band'), 27.15 + i*.375, .24, (-1)**i*.6)
put(bell(79, 1.2), 31.0, .20, rev=.6); put(bell(84, 1.4), 31.08, .18, rev=.6)
for k in range(4): put(bell(84 + 4*(k % 2), .5), 32.2 + k*.35, .07, .3)
put(bell(81, 1.4), 35.45, .14, .4, .6); put(bell(86, 1.4), 35.55, .12, .4, .6)
for k in range(36): put(bell(rng.choice([86, 89, 91, 94]), .3), 36.3 + k*.07, .028, rng.uniform(-.8, .8), .3)
for k in range(4): put(tone(420, 900, .5) if k % 2 == 0 else tone(900, 420, .5), 39 + k*B, .04, (-.4, .4)[k % 2])
put(rise(1.6, 600, 9000), 40.4, .24)
# 6 the name: wide open, then a build, then the hit on the season's name. It ends in major: the lights come on
put(braam(34), 42, .26, rev=.3); put(impact(3), 42, .55, rev=.3); chord(Bb, 42, 3.2, .13); keys(Bb, 42, 1, .13); put(hum([34, 41], 3.1, .1), 42, .10)
for i, m in enumerate([62, 65, 67, 70, 72, 74, 77, 79, 82, 84, 86]): put(pluck(m, .4), 42.6 + i*.216, .10, .5*np.sin(i*2.3))
chord(C, 45, 2.8, .13); keys(C, 45, .9, .12, B/4); put(hum([36, 43], 2.75, .2), 45, .13); typing(45.75, 11, .08, .2); put(rise(2.6, 300, 9000), 45.15, .28, rev=.2)
for i in range(22): put(clock(i % 2 == 0), 45 + i*B/6, .08 + .006*i, .25*(-1)**i, .15)
for i in range(7): put(kick(), 45 + i*B/2, .2 + .03*i, rev=.1)
put(braam(38, 4.5), 48, .50, rev=.35); put(impact(3), 48, .80, rev=.35); typing(48.0, 21, .04, .14); chord(D, 48, 5.6, .15); put(hum([38, 45], 5.4, .1, 1.5), 48, .10)
for k, m in enumerate((62, 66, 69, 74, 78)): put(piano(m, 4.5, .6), 48 + k*.02, .11, (k - 2)*.2, .6)
put(impact(2.6), 49.8, .42, rev=.3)
for k, m in enumerate((69, 74, 78, 81, 86)): put(piano(m, 4, .7), 49.8 + k*.05, .11, (k - 2)*.2, .7)
# mix: the bed breathes with the kick, everything shares one room
N = int(2 * SR); ir = rng.standard_normal((N, 2)) * np.exp(-tt(2) * 3.4)[:, None]; ir[:, 0] = filt(ir[:, 0], 5000, 'low'); ir[:, 1] = filt(ir[:, 1], 5000, 'low'); ir /= np.sqrt((ir ** 2).sum(0)); F = len(out) + N
rv = np.fft.irfft(np.fft.rfft(wet, F, axis=0) * np.fft.rfft(ir, F, axis=0), F, axis=0)[:len(out)]
y = (out + music * duck[:, None] + rv * .55 * duck[:, None])[:int(END * SR)]
for a, b in ((17.74, 18), (47.8, 48)): i, j, n = int(a*SR), int(b*SR), int(.05*SR); y[i:j] *= np.concatenate([np.linspace(1, 0, n), np.zeros(j - i - n)])[:, None]  # STOP: a breath of silence before each big hit
f = int(1.2 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
y = np.tanh(y / np.percentile(np.abs(y), 99.4) * .85); y *= .79 / np.abs(y).max()
os.makedirs(here + '/build', exist_ok=True); wavfile.write(here + '/build/sound.wav', SR, (y * 32767).astype('int16'))
print('rms by 6 s:', [round(float(np.sqrt((y[int(a*SR):int((a+6)*SR)]**2).mean())), 3) for a in range(0, 54, 6)])
