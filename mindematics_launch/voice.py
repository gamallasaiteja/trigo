"""Clean a phone recording and cut one take: python3 voice.py recording.wav start end noise_from noise_to out.wav (48 kHz mono in and out).
Takes the room noise out (learned from a quiet stretch), then evens the tone and the level."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import stft, istft, butter, sosfiltfilt, sosfilt, resample_poly
from scipy.ndimage import uniform_filter, uniform_filter1d
def band(x, lo, hi, sr): return sosfiltfilt(butter(1, [lo, hi], 'band', fs=sr, output='sos'), x)
def clean(x, sr, n0, n1):
    x = sosfiltfilt(butter(3, 85, 'high', fs=sr, output='sos'), x); k = dict(fs=sr, nperseg=2048, noverlap=1536)
    N = (np.abs(stft(x[int(n0*sr):int(n1*sr)], **k)[2])**2).mean(1)[:, None]; X = stft(x, **k)[2]; P = np.abs(X)**2; g = np.ones_like(P); S = P.copy()
    G = np.zeros_like(P); prev = np.zeros(P.shape[0])
    for i in range(P.shape[1]):  # decision-directed Wiener filter: smooth, so it doesn't leave a watery sound
        post = P[:, i]/(N[:, 0]*1.6); pri = .96*prev + .04*np.maximum(post - 1, 0); G[:, i] = pri/(1 + pri); prev = G[:, i]**2*post
    G = np.maximum(np.maximum(G, np.roll(G, -1, 1)), .06); return istft(X*uniform_filter(G, (3, 1)), **k)[1][:len(x)]
if __name__ == '__main__':
    f, a, b, n0, n1, out = sys.argv[1:]; a, b = float(a), float(b); sr, x = wavfile.read(f); x = clean(x/32768, sr, float(n0), float(n1))[int(a*sr):int(b*sr)]
    x = x - .3*band(x, 220, 420, sr) + .35*band(x, 2200, 5000, sr) + .12*band(x, 90, 180, sr)  # less boxy, clearer, a little warmer
    e = np.sqrt(uniform_filter1d(x**2, int(.03*sr))) + 1e-6; top = np.percentile(e, 95); x *= np.minimum(1, (top*.45/e))**.45  # gentle compression
    n = int(.03*sr); m = int(.12*sr); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m)
    x *= .13/np.sqrt((x[e > top*.15]**2).mean()); x = np.tanh(x/.6)*.6; wavfile.write(out, sr, (x*32767).astype('int16'))
    print(out, round(len(x)/sr, 2), 's, peak', round(float(np.abs(x).max()), 2))
