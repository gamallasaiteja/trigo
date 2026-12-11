#!/usr/bin/env python3
"""Render MINDematics S01E01 as an animatic: pixel-art scenes, data cards,
synthetic scratch narration (espeak-ng + mbrola en1), captions and an ambient score.

Usage: python3 build.py [--preview SECONDS_LIST] [--workers N]
"""
import math, os, re, subprocess, sys, wave, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from script_data import SCRIPT, TITLE, SUBTITLE, CREATOR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TMP = os.path.join(HERE, "build_tmp")
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

W, H, S = 480, 270, 4           # low-res pixel canvas, x4 nearest-neighbour
FW, FH = W * S, H * S
FPS = 30
SR = 48000

CHAR = (27, 27, 29); IVORY = (243, 238, 226); RED = (163, 25, 43)
GREY = (120, 118, 112); GOLD = (214, 170, 60)

FONTS = {
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "sans": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "sansb": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
}
_fc = {}
def F(kind, size):
    k = (kind, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS[kind], size)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerpc(c1, c2, a): return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))

# ============================================================ AUDIO: NARRATION
def spoken(s):
    s = s.replace("Türkiye", "Turkiye").replace("ChatGPT", "Chat G P T").replace("ARPANET", "Arpanet")
    s = s.replace("VOC", "V O C").replace("U.S.", "U S").replace(" AI ", " A I ").replace("AI ", "A I ")
    s = s.replace(" AI", " A I").replace("Airbnb", "Air B N B").replace("Mindematics", "Mind-ematics")
    s = re.sub(r"(\d+)\s*BCE", r"\1 B C E", s)
    s = s.replace("BCE", "B C E").replace("Berners-Lee", "Berners Lee")
    return s

def spoken_kokoro(s):
    s = s.replace("Türkiye", "Turkiye").replace("ChatGPT", "Chat G P T").replace("VOC", "V O C")
    s = s.replace("BCE", "B C E").replace("Mindematics", "Mind-ematics").replace("ARPANET", "Arpanet")
    s = s.replace("AI ", "A I ").replace(" AI", " A I")
    return s

def spoken_neural(s):
    s = s.replace("Türkiye", "Turkiye").replace("ChatGPT", "Chat GPT").replace("VOC", "V.O.C.")
    s = s.replace("BCE", "B.C.E.").replace("Mindematics", "Mind-ematics")
    return s

VOICE = os.environ.get("MD_VOICE", "bm_george")
_pv = None
def tts(text, idx):
    global _pv
    path = os.path.join(TMP, f"line_{VOICE}_{idx:03d}.wav")
    jpath = path[:-4] + ".json"
    if VOICE[:3] in ("bm_", "bf_", "am_", "af_") and not os.path.exists(jpath) and os.path.exists(path):
        os.remove(path)
    if not os.path.exists(path):
        model = os.path.join(HERE, "voices", VOICE + ".onnx")
        if VOICE[:3] in ("bm_", "bf_", "am_", "af_"):
            os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
            from kokoro import KPipeline
            import soundfile as sf
            if _pv is None: _pv = KPipeline(lang_code=VOICE[0])
            chunks, words, off = [], [], 0.0
            for r in _pv(spoken_kokoro(text), voice=VOICE, speed=0.95):
                au = np.asarray(r.audio); chunks.append(au)
                for tk in (r.tokens or []):
                    if tk.start_ts is not None and any(ch.isalnum() for ch in tk.text):
                        words.append((tk.text, off + tk.start_ts, off + (tk.end_ts or tk.start_ts)))
                off += len(au) / 24000
            sf.write(path, np.concatenate(chunks), 24000)
            json.dump(words, open(jpath, "w"))
        elif os.path.exists(model) and VOICE[:3] in ("hi_", "te_", "ta_", "ml_", "kn_"):
            from indian_voice import IndianVoice
            if _pv is None: _pv = IndianVoice(model, length_scale=1.1)
            _pv.to_wav(spoken_neural(text), path)
        elif os.path.exists(model):
            from piper import PiperVoice, SynthesisConfig
            if _pv is None: _pv = PiperVoice.load(model)
            with wave.open(path, "wb") as wf:
                _pv.synthesize_wav(spoken_neural(text), wf, syn_config=SynthesisConfig(length_scale=1.12))
        else:
            subprocess.run(["espeak-ng", "-v", "mb-en1", "-s", "142", "-p", "42", "-g", "4",
                            "-w", path, spoken(text)], check=True)
    with wave.open(path) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    # trim silence
    nz = np.nonzero(np.abs(x) > 0.01)[0]
    cut = 0
    if len(nz): cut = max(0, nz[0] - 200); x = x[cut: nz[-1] + 800]
    t_old = np.arange(len(x)) / sr
    t_new = np.arange(int(len(x) / sr * SR)) / SR
    words = []
    if os.path.exists(jpath):
        words = [(w, max(0.0, s0 - cut / sr), max(0.0, e0 - cut / sr)) for w, s0, e0 in json.load(open(jpath))]
    else:  # approximate by character position
        ws = text.split(); tot = sum(len(w) + 1 for w in ws); acc = 0; d = len(x) / sr
        for w in ws: words.append((w, acc / tot * d, (acc + len(w)) / tot * d)); acc += len(w) + 1
    return np.interp(t_new, t_old, x).astype(np.float32), words

# ============================================================ TIMELINE
def build_timeline():
    items, cur, li = [], 0.0, 0
    for e in SCRIPT:
        if e["kind"] == "title":
            items.append(dict(e, start=cur, dur=8.0, lines=[])); cur += 8.0
        elif e["kind"] == "chapter":
            items.append(dict(e, start=cur, dur=4.0, lines=[])); cur += 4.0
        elif e["kind"] == "end":
            items.append(dict(e, start=cur, dur=9.0, lines=[])); cur += 9.0
        else:
            st = cur; t = cur + 0.9; lines = []
            for i, ln in enumerate(e["lines"]):
                a, wd = tts(ln, li); li += 1
                d = len(a) / SR
                lines.append(dict(text=ln, start=t, dur=d, audio=a, idx=i, words=[(w, t + s0, t + e0) for w, s0, e0 in wd]))
                t += d + (1.7 if len(ln) < 40 else 1.2)
            dur = max(4.5, t - st + 1.2)
            items.append(dict(e, start=st, dur=dur, lines=lines)); cur += dur
    return items, cur

# ============================================================ AUDIO: SCORE
def make_audio(items, total):
    n = int(total * SR) + SR
    narr = np.zeros(n, np.float32); pres = np.zeros(n // 480 + 2, np.float32)
    for it in items:
        for ln in it["lines"]:
            a = ln["audio"]; s = int(ln["start"] * SR)
            narr[s:s + len(a)] += a
            pres[s // 480:(s + len(a)) // 480 + 1] = 1
    narr *= 0.85 / max(1e-6, np.abs(narr).max())
    # smooth presence -> ducking
    k = np.ones(40) / 40
    pres = np.convolve(pres, k, "same")
    duck = np.interp(np.arange(n) / 480, np.arange(len(pres)), pres).astype(np.float32)
    # chords (A minor-ish): semitone offsets from A2 (110 Hz)
    prog = [[0, 7, 12, 15, 19], [-4, 3, 8, 12, 15], [3, 10, 15, 19, 22], [-2, 5, 10, 14, 17]]
    music = np.zeros(n, np.float32)
    blk = 8.0; hop = int(blk / 2 * SR); L = int(blk * SR)
    win = np.hanning(L).astype(np.float32)
    tt = np.arange(L) / SR
    rng = np.random.default_rng(3)
    for b, s in enumerate(range(0, n, hop)):
        ch = prog[(b // 2) % 4]
        sig = np.zeros(L, np.float32)
        for j, semi in enumerate(ch):
            f = 110 * 2 ** (semi / 12)
            for det in (-0.6, 0.6):
                sig += (0.5 / (1 + j * 0.6)) * np.sin(2 * np.pi * (f + det) * tt + rng.uniform(0, 6)).astype(np.float32)
        sig += 0.35 * np.sin(2 * np.pi * 55 * 2 ** (ch[0] / 12) * tt).astype(np.float32)
        e = min(L, n - s); music[s:s + e] += (sig * win)[:e]
    music /= max(1e-6, np.abs(music).max())
    # chapter booms
    for it in items:
        if it["kind"] in ("chapter", "title", "end"):
            s = int(it["start"] * SR); m = int(3 * SR); tb = np.arange(m) / SR
            boom = (np.sin(2 * np.pi * 48 * tb) * np.exp(-tb * 1.6) * 0.9).astype(np.float32)
            e = min(m, n - s); music[s:s + e] += boom[:e]
    gain = 0.16 - 0.10 * duck
    mix = narr + music * gain
    # fade in/out
    fi = int(2 * SR); mix[:fi] *= np.linspace(0, 1, fi)
    fo = int(4 * SR); end = int(total * SR); mix[end - fo:end] *= np.linspace(1, 0, fo); mix[end:] = 0
    mix = np.clip(mix, -1, 1)
    path = os.path.join(TMP, "mix.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix[:end] * 32767).astype(np.int16).tobytes())
    return path

# ============================================================ PIXEL SPRITES
SKIN = [(224, 172, 120), (190, 135, 90), (150, 100, 65), (110, 72, 48)]

def person(d, x, y, col, t, walking=True, skin=0, hat=None):
    x = int(x); y = int(y)
    ph = int(t * 6) % 2 if walking else 0
    d.rectangle([x, y - 9, x + 2, y - 7], fill=SKIN[skin % 4])
    if hat: d.rectangle([x - 1, y - 10, x + 3, y - 10], fill=hat)
    d.rectangle([x, y - 6, x + 2, y - 3], fill=col)
    if ph: d.point([(x, y - 2), (x, y - 1), (x + 2, y - 2), (x + 3, y - 1)], fill=(50, 40, 35))
    else: d.point([(x, y - 2), (x - 1, y - 1), (x + 2, y - 2), (x + 2, y - 1)], fill=(50, 40, 35))

def tree(d, x, y, s=1, col=(52, 110, 60)):
    d.rectangle([x, y - 6 * s, x + 1, y], fill=(90, 60, 35))
    d.ellipse([x - 5 * s, y - 16 * s, x + 6 * s, y - 5 * s], fill=col)
    d.ellipse([x - 3 * s, y - 15 * s, x + 2 * s, y - 10 * s], fill=lerpc(col, (255, 255, 200), 0.2))

def hut(d, x, y):
    d.rectangle([x, y - 10, x + 14, y], fill=(176, 140, 95))
    d.polygon([(x - 3, y - 10), (x + 7, y - 19), (x + 17, y - 10)], fill=(140, 110, 50))
    d.rectangle([x + 5, y - 6, x + 8, y], fill=(70, 50, 30))

def field(d, x, y, w, t, grow=1.0):
    for r in range(4):
        for c in range(0, w, 3):
            h = int(1 + 3 * grow + math.sin(c * 0.7 + t * 2 + r) * 0.6)
            d.line([(x + c, y - r * 4), (x + c, y - r * 4 - h)], fill=(200, 175, 70) if grow > 0.6 else (110, 160, 60))

def mudhouse(d, x, y, w=16, h=12, col=(196, 160, 110)):
    d.rectangle([x, y - h, x + w, y], fill=col)
    d.rectangle([x, y - h, x + w, y - h + 1], fill=lerpc(col, (255, 255, 255), 0.25))
    d.rectangle([x + w // 2 - 1, y - 5, x + w // 2 + 2, y], fill=(80, 55, 35))

def ziggurat(d, x, y):
    for i in range(4):
        d.rectangle([x + i * 6, y - (i + 1) * 9, x + 60 - i * 6, y - i * 9], fill=lerpc((180, 140, 90), (220, 185, 130), i / 4))
    d.rectangle([x + 27, y - 36, x + 33, y], fill=(150, 110, 70))

def roofhouse(d, x, y, w=18, h=16, wall=(222, 210, 180), roof=(160, 60, 45)):
    d.rectangle([x, y - h, x + w, y], fill=wall)
    d.polygon([(x - 2, y - h), (x + w // 2, y - h - 9), (x + w + 2, y - h)], fill=roof)
    for wx in range(x + 3, x + w - 3, 6): d.rectangle([wx, y - h + 4, wx + 2, y - h + 7], fill=(70, 80, 100))

def stall(d, x, y, col):
    d.rectangle([x, y - 8, x + 14, y], fill=(120, 85, 50))
    for i in range(0, 16, 4): d.rectangle([x - 1 + i, y - 13, x + 2 + i, y - 9], fill=col if (i // 4) % 2 else IVORY)
    d.point([(x + 3, y - 9), (x + 7, y - 10), (x + 10, y - 9)], fill=(230, 120, 40))

def gablehouse(d, x, y, col):
    w, h = 12, 30
    d.rectangle([x, y - h, x + w, y], fill=col)
    d.polygon([(x, y - h), (x + 6, y - h - 8), (x + 12, y - h)], fill=col)
    for r in range(3):
        d.rectangle([x + 2, y - h + 3 + r * 9, x + 4, y - h + 7 + r * 9], fill=(240, 230, 200))
        d.rectangle([x + 8, y - h + 3 + r * 9, x + 10, y - h + 7 + r * 9], fill=(240, 230, 200))

def factory(d, x, y, t, col=(130, 70, 55)):
    d.rectangle([x, y - 22, x + 44, y], fill=col)
    for i in range(4): d.polygon([(x + i * 11, y - 22), (x + i * 11 + 11, y - 30), (x + i * 11 + 11, y - 22)], fill=lerpc(col, (40, 40, 40), 0.3))
    d.rectangle([x + 34, y - 52, x + 39, y - 22], fill=(95, 55, 45))
    for wx in range(x + 3, x + 30, 7): d.rectangle([wx, y - 15, wx + 3, y - 9], fill=(250, 200, 110))
    for k in range(6):
        a = (t * 0.35 + k / 6) % 1
        r = 2 + a * 7
        cx, cy = x + 36 + a * 18, y - 54 - a * 38
        g = int(120 + a * 60)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(g, g - 5, g - 10))

def brick(d, x, y, w, h, col=(150, 80, 60), lit=False, t=0, seed=0):
    d.rectangle([x, y - h, x + w, y], fill=col)
    rr = random.Random(seed)
    for wy in range(y - h + 4, y - 4, 7):
        for wx in range(x + 3, x + w - 3, 6):
            on = lit and (rr.random() < 0.55 or (math.sin(t * 0.7 + wx * 1.3 + wy) > 0.97))
            d.rectangle([wx, wy, wx + 2, wy + 3], fill=(255, 214, 120) if on else lerpc(col, (40, 50, 70), 0.6))

def skyscraper(d, x, y, w, h, col, lit, t, seed):
    d.rectangle([x, y - h, x + w, y], fill=col)
    d.rectangle([x, y - h, x + 1, y], fill=lerpc(col, (255, 255, 255), 0.2))
    rr = random.Random(seed)
    for wy in range(y - h + 3, y - 3, 5):
        for wx in range(x + 2, x + w - 2, 4):
            on = rr.random() < (0.6 if lit else 0.0)
            if on and math.sin(t * 0.5 + wx * 7.1 + wy * 3.3) > 0.985: on = False
            d.rectangle([wx, wy, wx + 1, wy + 2], fill=(255, 220, 140) if on else lerpc(col, (150, 190, 230) if not lit else (20, 25, 40), 0.5))
    if h > 90: d.line([(x + w // 2, y - h), (x + w // 2, y - h - 10)], fill=(200, 60, 60) if int(t * 2) % 2 else col)

def sailship(d, x, y, t, big=False, flag=None):
    bob = int(round(math.sin(t * 1.6 + x * 0.05)))
    y += bob
    L = 44 if big else 28
    d.polygon([(x, y - 6), (x + L, y - 6), (x + L - 5, y), (x + 4, y)], fill=(105, 65, 35))
    d.rectangle([x, y - 6, x + L, y - 5], fill=(140, 90, 50))
    masts = [x + L // 4, x + L // 2, x + 3 * L // 4] if big else [x + L // 2]
    for m in masts:
        mh = 28 if big else 20
        d.line([(m, y - 6), (m, y - 6 - mh)], fill=(80, 55, 35))
        for s in range(2 if big else 1):
            d.rectangle([m - 6, y - 6 - mh + 3 + s * 12, m + 6, y - 6 - mh + 11 + s * 12], fill=IVORY)
    if flag: d.rectangle([masts[-1], y - 6 - (28 if big else 20) - 3, masts[-1] + 5, y - 6 - (28 if big else 20)], fill=flag)

def train(d, x, y, t, cars=4, modern=False):
    body = (40, 40, 45)
    d.rectangle([x, y - 12, x + 24, y - 3], fill=body)
    d.rectangle([x + 16, y - 18, x + 24, y - 12], fill=body)
    d.rectangle([x + 3, y - 18, x + 7, y - 12], fill=(60, 60, 65))
    d.rectangle([x, y - 5, x + 24, y - 4], fill=RED)
    for wx in (x + 4, x + 12, x + 20): d.ellipse([wx - 2, y - 4, wx + 2, y], fill=(20, 20, 20))
    for k in range(5):
        a = (t * 0.8 + k / 5) % 1; r = 1 + a * 5
        cx, cy = x + 5 - a * 25, y - 20 - a * 18
        g = int(200 + a * 40)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(g, g, g))
    for c in range(cars):
        cx = x - 22 * (c + 1)
        d.rectangle([cx, y - 11, cx + 19, y - 3], fill=[(120, 40, 35), (70, 90, 60), (90, 70, 50)][c % 3])
        for wx in (cx + 4, cx + 15): d.ellipse([wx - 2, y - 4, wx + 2, y], fill=(20, 20, 20))

def car(d, x, y, col, night=False, oldstyle=False):
    if oldstyle:
        d.rectangle([x, y - 6, x + 11, y - 3], fill=col); d.rectangle([x + 3, y - 10, x + 9, y - 6], fill=col)
    else:
        d.rectangle([x, y - 5, x + 13, y - 2], fill=col); d.rectangle([x + 3, y - 8, x + 10, y - 5], fill=lerpc(col, (180, 210, 240), 0.5))
    d.ellipse([x + 1, y - 3, x + 4, y], fill=(20, 20, 20)); d.ellipse([x + 8, y - 3, x + 11, y], fill=(20, 20, 20))
    if night: d.rectangle([x + 13, y - 4, x + 18, y - 3], fill=(255, 240, 170))

def containership(d, x, y, t):
    bob = int(round(math.sin(t * 1.2)))
    y += bob
    d.polygon([(x, y - 10), (x + 120, y - 10), (x + 112, y), (x + 6, y)], fill=(50, 60, 75))
    d.rectangle([x, y - 4, x + 116, y - 3], fill=RED)
    d.rectangle([x + 100, y - 26, x + 112, y - 10], fill=IVORY)
    cols = [(170, 60, 45), (60, 110, 150), (200, 150, 50), (80, 130, 80), (140, 140, 150)]
    rr = random.Random(5)
    for cx in range(x + 6, x + 96, 9):
        for r in range(rr.randint(1, 3)):
            d.rectangle([cx, y - 15 - r * 5, cx + 8, y - 11 - r * 5], fill=cols[rr.randint(0, 4)])

def crane(d, x, y, t):
    c = (200, 160, 40)
    d.rectangle([x, y - 60, x + 2, y], fill=c); d.rectangle([x + 18, y - 60, x + 20, y], fill=c)
    d.rectangle([x - 30, y - 62, x + 30, y - 59], fill=c)
    tx = x - 20 + int((math.sin(t * 0.4) + 1) * 18)
    ly = y - 50 + int((math.sin(t * 0.8) + 1) * 8)
    d.line([(tx, y - 59), (tx, ly)], fill=(60, 60, 60))
    d.rectangle([tx - 4, ly, tx + 4, ly + 4], fill=(60, 110, 150))

def truck(d, x, y, col):
    d.rectangle([x, y - 9, x + 22, y - 3], fill=col)
    d.rectangle([x + 23, y - 8, x + 29, y - 3], fill=(220, 220, 225))
    for wx in (x + 4, x + 18, x + 26): d.ellipse([wx - 2, y - 4, wx + 2, y], fill=(20, 20, 20))

def datacentre(d, x, y, t):
    d.rectangle([x, y - 28, x + 70, y], fill=(45, 50, 65))
    for r in range(8):
        rx = x + 4 + r * 8
        d.rectangle([rx, y - 24, rx + 5, y - 3], fill=(25, 28, 38))
        for k in range(5):
            on = math.sin(t * 5 + r * 3.1 + k * 1.7) > 0.2
            d.point((rx + 1 + (k % 2) * 2, y - 21 + k * 4), fill=(90, 220, 140) if on else (40, 70, 60))

# ============================================================ WORLD (one evolving civilisation)
ERAS = [
    dict(name="Agricultural age", sky=((130, 175, 215), (215, 225, 220)), hills=((110, 145, 110), (80, 120, 85)), ground=(98, 128, 62)),
    dict(name="Agricultural age", sky=((135, 180, 220), (235, 220, 190)), hills=((115, 150, 105), (85, 125, 80)), ground=(112, 136, 60)),
    dict(name="Commercial age", sky=((120, 170, 220), (240, 215, 170)), hills=((170, 150, 110), (150, 130, 90)), ground=(184, 160, 110)),
    dict(name="Merchant age", sky=((120, 165, 215), (235, 220, 190)), hills=((120, 140, 110), (95, 120, 90)), ground=(150, 130, 92), sea=True),
    dict(name="Corporate age", sky=((110, 140, 185), (220, 205, 185)), hills=((105, 125, 105), (85, 105, 90)), ground=(120, 110, 95), sea=True),
    dict(name="Industrial age", sky=((140, 130, 125), (200, 180, 160)), hills=((110, 105, 100), (90, 85, 80)), ground=(95, 85, 75), rail=True),
    dict(name="Management age", sky=((150, 175, 200), (220, 210, 190)), hills=((120, 125, 120), (100, 105, 100)), ground=(100, 98, 95), road=True, rail=True),
    dict(name="Global age", sky=((110, 160, 215), (230, 230, 225)), hills=((130, 145, 160), (110, 125, 140)), ground=(110, 112, 118), sea=True, road=True),
    dict(name="Digital & AI age", sky=((12, 16, 40), (60, 45, 90)), hills=((30, 35, 60), (22, 26, 45)), ground=(35, 38, 50), road=True, night=True),
]
WW = 960

def _gen_objects():
    out = []
    for e in range(len(ERAS)):
        r = random.Random(100 + e); objs = []
        x = 0
        while x < WW:
            if e == 0: objs.append(("tree", x, r.choice([1, 1, 2]))); x += r.randint(18, 50)
            elif e == 1:
                k = r.random()
                objs.append(("hut", x, 0) if k < .35 else ("field", x, r.randint(30, 50)) if k < .7 else ("tree", x, 1))
                x += 60 if objs[-1][0] == "field" else r.randint(24, 40)
            elif e == 2:
                k = r.random()
                if k < 0.08: objs.append(("zig", x, 0)); x += 75
                else: objs.append(("mud", x, r.randint(12, 26))); x += r.randint(18, 30)
            elif e == 3:
                objs.append(("stall", x, r.randint(0, 3)) if r.random() < .4 else ("roof", x, r.randint(14, 22))); x += r.randint(20, 30)
            elif e == 4: objs.append(("gable", x, r.randint(0, 5))); x += 14
            elif e == 5:
                objs.append(("factory", x, 0) if r.random() < .5 else ("brick", x, r.randint(25, 50))); x += r.randint(50, 64)
            elif e == 6: objs.append(("brick", x, r.randint(40, 90))); x += r.randint(30, 44)
            elif e == 7:
                k = r.random()
                objs.append(("crane", x, 0) if k < .2 else ("sky", x, r.randint(60, 150))); x += r.randint(32, 48)
            elif e == 8:
                k = r.random()
                objs.append(("dc", x, 0) if k < .12 else ("sky", x, r.randint(70, 170))); x += 80 if objs[-1][0] == "dc" else r.randint(26, 40)
        out.append(objs)
    return out
OBJS = _gen_objects()

def sky(d, top, bot, night=False, t=0):
    for y in range(0, H, 6):
        d.rectangle([0, y, W, y + 6], fill=lerpc(top, bot, y / H))
    if night:
        r = random.Random(9)
        for i in range(70):
            x, y = r.randint(0, W), r.randint(0, 130)
            if math.sin(t * 2 + i) > -0.6: d.point((x, y), fill=(230, 230, 255))
        d.ellipse([380, 30, 396, 46], fill=(240, 235, 210))

def hills(d, cam, col, base, amp, freq, seed, par):
    pts = [(0, H)]
    for x in range(0, W + 4, 4):
        wx = x + cam * par
        y = base - amp * (math.sin(wx * freq + seed) * 0.6 + math.sin(wx * freq * 2.3 + seed * 2) * 0.4)
        pts.append((x, int(y)))
    pts.append((W, H)); d.polygon(pts, fill=col)

def world(img, d, era, t, cam=None):
    E = ERAS[era]; night = E.get("night", False)
    if cam is None: cam = t * 9
    sky(d, *E["sky"], night=night, t=t)
    if not night: d.ellipse([370, 34, 392, 56], fill=(250, 235, 180))
    hills(d, cam, E["hills"][0], 150, 18, 0.012, era, 0.2)
    hills(d, cam, E["hills"][1], 178, 14, 0.02, era + 3, 0.45)
    GY = 214
    d.rectangle([0, GY, W, H], fill=E["ground"])
    for obj in OBJS[era]:
        typ, ox, arg = obj
        x = int((ox - cam) % WW) - 80
        if x < -90 or x > W + 10: continue
        if typ == "tree": tree(d, x, GY, arg)
        elif typ == "hut": hut(d, x, GY)
        elif typ == "field": field(d, x, GY, arg, t, grow=0.3 + 0.7 * ((math.sin(t * 0.15) + 1) / 2))
        elif typ == "zig": ziggurat(d, x, GY)
        elif typ == "mud": mudhouse(d, x, GY, 16, arg)
        elif typ == "stall": stall(d, x, GY, [RED, (60, 100, 160), (70, 130, 70), (200, 150, 40)][arg])
        elif typ == "roof": roofhouse(d, x, GY, 18, arg)
        elif typ == "gable": gablehouse(d, x, GY, [(150, 70, 55), (110, 80, 60), (170, 120, 80), (90, 60, 50), (130, 100, 85), (160, 90, 60)][arg])
        elif typ == "factory": factory(d, x, GY, t)
        elif typ == "brick": brick(d, x, GY, 26, arg, (150, 80, 60) if era == 5 else (165, 100, 75), False, t, ox)
        elif typ == "sky": skyscraper(d, x, GY, 22, arg, (70, 80, 100) if night else (140, 160, 180), night, t, ox)
        elif typ == "crane": crane(d, x, GY, t)
        elif typ == "dc": datacentre(d, x, GY, t)
    # foreground strip
    if E.get("sea"):
        d.rectangle([0, 236, W, H], fill=(40, 90, 130) if era != 7 else (35, 75, 110))
        for i in range(40):
            sx = int((i * 37 - cam * 1.4) % W); sy = 240 + (i * 13) % 28
            d.line([(sx, sy), (sx + 4, sy)], fill=(120, 170, 200))
        d.rectangle([0, 230, W, 236], fill=(110, 90, 70))
        if era in (3, 4):
            for k in range(3 if era == 4 else 2):
                sx = int((k * 190 + t * (10 + k * 3)) % (W + 120)) - 60
                sailship(d, sx, 258, t, big=(era == 4), flag=RED if era == 4 and k == 0 else None)
        if era == 7:
            cx = int((t * 7) % (W + 260)) - 130
            containership(d, cx, 262, t)
    if E.get("rail"):
        d.rectangle([0, 226, W, 228], fill=(70, 60, 55))
        for x in range(0, W, 6): d.rectangle([x, 228, x + 3, 229], fill=(100, 80, 60))
        tx = int((t * 40) % (W + 200)) - 30
        train(d, tx, 226, t, 4)
    if E.get("road"):
        ry = 252 if not E.get("sea") else 224
        if era == 7: ry = 226
        d.rectangle([0, ry - 2, W, ry + 3], fill=(60, 60, 65))
        for x in range(0, W, 16): d.rectangle([(x - int(cam * 2)) % W, ry, (x - int(cam * 2)) % W + 6, ry], fill=(200, 200, 160))
        for k in range(4):
            v = 30 + k * 9
            cx = int((k * 130 + t * v) % (W + 60)) - 30
            if era == 7 and k % 2 == 0: truck(d, cx, ry + 1, [(170, 60, 45), (60, 110, 150)][k // 2 % 2])
            else: car(d, cx, ry + 1, [(30, 30, 30), (150, 40, 40), (40, 80, 140), (200, 200, 200)][k] if era != 6 else (25, 25, 25), night, oldstyle=(era == 6))
    # people
    npeople = [3, 6, 8, 9, 7, 8, 7, 6, 5][era]
    cols = [(140, 90, 60), (170, 150, 110), (120, 60, 50), (60, 80, 120), (150, 40, 40), (90, 90, 100), (40, 40, 60), (60, 120, 160), (120, 200, 220)]
    for k in range(npeople):
        v = (8 + (k * 7) % 11) * (1 if k % 2 else -1)
        px = int((k * 71 + t * v) % (W + 20)) - 10
        py = 222 + (k % 3) * 3 if not E.get("sea") else 228
        if E.get("rail") and not E.get("road"): py = 220
        person(d, px, py, cols[(k + era) % len(cols)], t + k, True, k)

# ============================================================ LOW-RES BACKDROPS
def dark_bg(d, t, tint=CHAR):
    d.rectangle([0, 0, W, H], fill=tint)
    r = random.Random(2)
    for i in range(110):
        x, y = r.randint(0, W), r.randint(0, H)
        if (i + int(t * 2)) % 9: d.point((x, y), fill=lerpc(tint, IVORY, 0.08))

def dissolve_mask(p, seed=1):
    rng = np.random.default_rng(seed)
    if not hasattr(dissolve_mask, "noise"):
        dissolve_mask.noise = rng.random((H, W))
    return dissolve_mask.noise < p

def tint(img, col, a):
    ov = Image.new("RGB", img.size, col)
    return Image.blend(img, ov, a)

# ============================================================ OVERLAY HELPERS (hi-res)
def A(c, a): return (c[0], c[1], c[2], int(255 * clamp(a)))

def text(D, xy, s, size, col=IVORY, a=1.0, kind="sans", anchor="la"):
    D.text(xy, s, font=F(kind, size), fill=A(col, a), anchor=anchor)

def wrap(s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if font.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def panel(D, box, a, fill=CHAR, alpha=0.86, border=None):
    D.rounded_rectangle(box, radius=10, fill=A(fill, a * alpha), outline=A(border, a) if border else None, width=3)

def kicker(D, s, a, y=110):
    text(D, (160, y), s, 30, RED, a, "sansb")
    D.rectangle([160, y + 44, 260, y + 48], fill=A(RED, a))

# ============================================================ SCENES
def sc_prologue(img, d, t, p, dur, it):
    a = world_img(8, t); b = world_img(0, t)
    m = dissolve_mask(ease((t - dur * 0.25) / (dur * 0.5)))
    arr = np.where(m[..., None], np.asarray(b), np.asarray(a))
    return Image.fromarray(arr.astype(np.uint8))

_wcache = {}
def world_img(era, t, cam=None):
    im = Image.new("RGB", (W, H)); world(im, ImageDraw.Draw(im), era, t, cam); return im

def make_world(era):
    def f(img, d, t, p, dur, it): return world_img(era, t + it["start"] * 0.0)
    return f

def sc_specialise(img, d, t, p, dur, it):
    im = world_img(1, t); im = tint(im, CHAR, 0.55); dd = ImageDraw.Draw(im)
    # two characters
    for i, (x, col) in enumerate([(70, (200, 170, 60)), (170, (120, 120, 140))]):
        dd.ellipse([x - 22, 170, x + 22, 182], fill=(40, 40, 40))
    return im

def ov_specialise(D, t, p, dur, a, it):
    panel(D, (980, 130, 1840, 760), a)
    text(D, (1020, 160), "MINDEMATICS EXPLAINS", 26, RED, a, "sansb")
    text(D, (1020, 200), "What happens when people specialise?", 40, IVORY, a, "serif")
    groups = [("Each makes everything", 6, 2), ("Specialise & exchange", 10, 4)]
    mx = 10
    for gi, (lab, wheat, tools) in enumerate(groups):
        y0 = 300 + gi * 200
        g = ease((t - 2 - gi * 4) / 2.5)
        text(D, (1020, y0), lab, 30, IVORY, a * clamp(t - 1 - gi * 4), "sansb")
        for bi, (nm, v, c) in enumerate([("Wheat", wheat, GOLD), ("Tools", tools, (150, 160, 175))]):
            yy = y0 + 50 + bi * 52
            text(D, (1020, yy + 6), nm, 26, IVORY, a * g)
            D.rectangle([1130, yy, 1130 + int(620 * v / mx * g), yy + 38], fill=A(c, a))
            text(D, (1140 + int(620 * v / mx * g), yy + 4), f"{v}", 28, IVORY, a * g, "sansb")
    text(D, (1020, 720), "Illustrative model: two villagers, one season. Not historical data.", 22, GREY, a)
    # pixel labels for characters (low-res figures drawn below)
    text(D, (240, 770), "FARMER", 28, GOLD, a, "sansb", "ma")
    text(D, (680, 770), "TOOLMAKER", 28, (180, 190, 205), a, "sansb", "ma")
    # exchange arrows
    k = (t * 0.6) % 1
    for i in range(3):
        x = 330 + ((k + i / 3) % 1) * 260
        D.polygon([(x, 650), (x + 24, 662), (x, 674)], fill=A(GOLD, a))
        x2 = 590 - ((k + i / 3) % 1) * 260
        D.polygon([(x2, 700), (x2 - 24, 712), (x2, 724)], fill=A((180, 190, 205), a))

def post_specialise(im, t):
    d = ImageDraw.Draw(im)
    # draw big pixel figures (2x) by drawing person into temp and scaling
    fig = Image.new("RGBA", (12, 14), (0, 0, 0, 0)); fd = ImageDraw.Draw(fig)
    person(fd, 4, 13, (200, 170, 60), t, False, 0)
    fig2 = Image.new("RGBA", (12, 14), (0, 0, 0, 0)); fd2 = ImageDraw.Draw(fig2)
    person(fd2, 4, 13, (110, 110, 130), t, False, 2)
    im.paste(fig.resize((48, 56), Image.NEAREST), (36, 126), fig.resize((48, 56), Image.NEAREST))
    im.paste(fig2.resize((48, 56), Image.NEAREST), (146, 126), fig2.resize((48, 56), Image.NEAREST))
    # wheat sheaf and hammer
    for i in range(5): d.line([(64 + i * 2, 150), (64 + i * 2, 128)], fill=GOLD)
    d.rectangle([176, 132, 188, 136], fill=(150, 150, 160)); d.rectangle([181, 136, 183, 150], fill=(120, 80, 40))
    return im

def sc_tablet(img, d, t, p, dur, it):
    dark_bg(d, t, (40, 32, 26))
    d.rounded_rectangle([40, 40, 220, 220], radius=12, fill=(170, 130, 90))
    d.rounded_rectangle([46, 46, 214, 214], radius=10, fill=(190, 150, 105))
    n = int(min(1, t / (dur * 0.6)) * 28)
    for i in range(n):
        r, c = divmod(i, 7)
        x, y = 60 + c * 21, 62 + r * 36
        if i % 7 == 6: d.line([(x - 120, y + 18), (x + 6, y + 4)], fill=(120, 85, 55), width=2)
        else:
            d.polygon([(x, y), (x + 6, y), (x + 3, y + 5)], fill=(120, 85, 55)); d.line([(x + 3, y + 5), (x + 3, y + 22)], fill=(120, 85, 55), width=2)
    return img

def ov_tablet(D, t, p, dur, a, it):
    panel(D, (1000, 260, 1840, 760), a)
    text(D, (1040, 290), "URUK, MESOPOTAMIA · c. 3300 BCE", 26, RED, a, "sansb")
    text(D, (1040, 340), "The first accountants", 52, IVORY, a, "serif")
    for i, s in enumerate(["Grain, livestock, labour and rations", "recorded as numbers on clay.",
                           "", "Most of the earliest proto-cuneiform", "tablets are administrative records,", "not literature."]):
        text(D, (1040, 430 + i * 44), s, 32, IVORY, a * clamp(t - 1 - i * 0.3))

def sc_barter(img, d, t, p, dur, it):
    dark_bg(d, t)
    pos = [(120, 190), (240, 70), (360, 190)]
    cols = [(200, 170, 60), (150, 90, 60), (110, 110, 130)]
    for (x, y), c in zip(pos, cols):
        fig = Image.new("RGBA", (12, 14), (0, 0, 0, 0)); person(ImageDraw.Draw(fig), 4, 13, c, t, False, 1)
        big = fig.resize((36, 42), Image.NEAREST); img.paste(big, (x - 18, y - 42), big)
    return img

def ov_barter(D, t, p, dur, a, it):
    labels = [((480, 790), "FARMER", "has wheat · wants shoes", GOLD),
              ((960, 310), "SHOEMAKER", "has shoes · wants a tool", (210, 140, 100)),
              ((1440, 790), "TOOLMAKER", "has tools · wants wheat", (180, 190, 205))]
    for i, ((x, y), n, s, c) in enumerate(labels):
        aa = a * clamp((t - i * 2.5) / 0.8)
        text(D, (x, y), n, 34, c, aa, "sansb", "ma"); text(D, (x, y + 46), s, 28, IVORY, aa, anchor="ma")
    ln = it["lines"]
    seg = [(560, 640, 860, 380), (1060, 380, 1360, 640), (1360, 820, 560, 820)]
    for i, (x1, y1, x2, y2) in enumerate(seg):
        g = ease((t - 5 - i * 2) / 1.5)
        if g <= 0: continue
        xe, ye = x1 + (x2 - x1) * g, y1 + (y2 - y1) * g
        D.line([(x1, y1), (xe, ye)], fill=A(RED, a), width=8)
    if t > 11:
        text(D, (960, 560), "?", 160, RED, a * clamp(t - 11), "serif", "mm")
    panel(D, (110, 120, 900, 230), a * clamp(t - 14), alpha=0.0)
    text(D, (130, 140), "THE DOUBLE COINCIDENCE OF WANTS", 34, RED, a * clamp((t - 14) / 0.8), "sansb")

def sc_functions(img, d, t, p, dur, it):
    dark_bg(d, t)
    # coin, ruler, vault icons in pixels
    cx = [80, 240, 400]
    g = [ease((t - 4 - i * 1.6) / 0.6) for i in range(3)]
    if g[0] > 0:
        for k in range(3): d.ellipse([cx[0] - 16, 120 - k * 5, cx[0] + 16, 132 - k * 5], fill=GOLD, outline=(150, 110, 30))
    if g[1] > 0:
        d.rectangle([cx[1] - 30, 112, cx[1] + 30, 126], fill=(200, 190, 160))
        for k in range(0, 60, 6): d.line([(cx[1] - 30 + k, 112), (cx[1] - 30 + k, 118 if k % 12 else 121)], fill=CHAR)
    if g[2] > 0:
        d.rectangle([cx[2] - 18, 100, cx[2] + 18, 134], fill=(110, 115, 125)); d.ellipse([cx[2] - 8, 109, cx[2] + 8, 125], outline=GOLD, width=2)
    return img

def ov_functions(D, t, p, dur, a, it):
    text(D, (960, 130), "MINDEMATICS EXPLAINS", 28, RED, a, "sansb", "ma")
    text(D, (960, 180), "The three functions of money", 58, IVORY, a, "serif", "ma")
    items = [("Medium of exchange", ["Something people accept", "for goods and services."]),
             ("Unit of account", ["A common way to measure", "and compare value."]),
             ("Store of value", ["Preserves purchasing power", "for later, though its value", "can change."])]
    for i, (h, body) in enumerate(items):
        x = 320 + i * 640; aa = a * clamp((t - 4 - i * 1.6) / 0.6)
        text(D, (x, 620), f"0{i + 1}", 40, RED, aa, "sansb", "ma")
        text(D, (x, 680), h, 40, IVORY, aa, "serif", "ma")
        for j, s in enumerate(body): text(D, (x, 745 + j * 40), s, 30, IVORY, aa * 0.85, anchor="ma")
    text(D, (960, 290), "Grain · Silver · Shells · Precious metals", 32, GOLD, a * clamp(t - 0.5), "sansb", "ma")

def sc_coins(img, d, t, p, dur, it):
    dark_bg(d, t, (34, 28, 22))
    for i in range(5):
        x = 70 + i * 85; y = 135 + int(math.sin(t * 1.3 + i) * 6)
        w = abs(math.cos(t * 1.1 + i * 0.7)) * 26 + 3
        d.ellipse([x - w, y - 26, x + w, y + 26], fill=(205, 175, 90), outline=(140, 110, 40), width=2)
        if w > 14:
            d.ellipse([x - w * 0.45, y - 9, x + w * 0.35, y + 9], fill=(170, 130, 55))  # lion's head blob
            d.point([(int(x - w * 0.2), y - 3)], fill=(110, 80, 30))
    return img

def ov_coins(D, t, p, dur, a, it):
    text(D, (960, 140), "LYDIA · LATE 7TH CENTURY BCE", 30, RED, a, "sansb", "ma")
    text(D, (960, 190), "Some of the earliest known coins", 56, IVORY, a, "serif", "ma")
    text(D, (960, 640), "Electrum: a natural alloy of gold and silver", 34, GOLD, a * clamp(t - 3), "sansb", "ma")
    text(D, (960, 690), "Stamped coins made value easier to standardise and count", 30, IVORY, a * clamp(t - 4), anchor="ma")

def sc_hammurabi(img, d, t, p, dur, it):
    im = world_img(2, t); im = tint(im, CHAR, 0.35); dd = ImageDraw.Draw(im)
    x = 70
    dd.rounded_rectangle([x, 40, x + 70, 215], radius=30, fill=(38, 40, 46))
    dd.rectangle([x, 120, x + 70, 215], fill=(38, 40, 46))
    dd.rectangle([x + 10, 52, x + 60, 95], fill=(55, 58, 66))
    for r in range(18):
        for c in range(9):
            if (r * 7 + c * 3) % 5: dd.point((x + 8 + c * 6, 104 + r * 6), fill=(85, 88, 96))
    return im

def ov_hammurabi(D, t, p, dur, a, it):
    panel(D, (840, 260, 1840, 700), a)
    text(D, (880, 290), "BABYLON · c. 1750 BCE", 26, RED, a, "sansb")
    text(D, (880, 340), "The Code of Hammurabi", 52, IVORY, a, "serif")
    for i, s in enumerate(["Debts", "Wages", "Contracts", "Commercial obligations"]):
        aa = a * clamp((t - 1.5 - i * 0.7) / 0.6)
        D.rectangle([880, 452 + i * 56, 892, 464 + i * 56], fill=A(RED, aa))
        text(D, (910, 440 + i * 56), s, 34, IVORY, aa)

CONT = [
    [(150, 60), (200, 50), (230, 70), (215, 95), (185, 102), (160, 95), (148, 80)],
    [(168, 110), (232, 105), (262, 140), (250, 192), (226, 232), (206, 232), (194, 182), (164, 150)],
    [(250, 108), (286, 114), (292, 140), (272, 152), (256, 132)],
    [(232, 44), (330, 34), (420, 48), (445, 78), (418, 110), (390, 122), (362, 150), (336, 140), (300, 118), (290, 104), (244, 100), (236, 74)],
    [(302, 118), (336, 118), (326, 162), (316, 162)],
    [(360, 140), (382, 146), (376, 176), (366, 170)],
    [(388, 180), (420, 186), (414, 196), (386, 192)],
]
SILK = [(178, 84), (215, 92), (252, 98), (292, 94), (335, 84), (372, 90), (408, 96)]
OCEAN = [(232, 196), (262, 160), (296, 150), (318, 170), (350, 168), (372, 150), (392, 132), (414, 112)]

def polyline_point(pts, g):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.dist(a, b) for a, b in segs]; tot = sum(lens); tgt = g * tot
    for (a_, b_), l in zip(segs, lens):
        if tgt <= l: f = tgt / l; return (a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f)
        tgt -= l
    return pts[-1]

def sc_trademap(img, d, t, p, dur, it):
    d.rectangle([0, 0, W, H], fill=(30, 58, 88))
    for y in range(0, H, 3):
        for x in range((y // 3) % 2 * 3, W, 6): d.point((x, y), fill=(36, 66, 98))
    for poly in CONT: d.polygon(poly, fill=(196, 176, 130), outline=(150, 130, 90))
    for pts, col, start in ((SILK, RED, 3), (OCEAN, GOLD, 8)):
        g = ease((t - start) / 4)
        if g <= 0: continue
        n = 60
        for i in range(int(n * g)):
            if i % 2 == 0:
                a_ = polyline_point(pts, i / n); b_ = polyline_point(pts, (i + 1) / n)
                d.line([a_, b_], fill=col, width=2)
        if g >= 1:
            for k in range(4):
                q = ((t * 0.05 + k / 4) % 1)
                x, y = polyline_point(pts, q)
                d.rectangle([x - 2, y - 2, x + 2, y + 2], fill=IVORY)
    return img

def ov_trademap(D, t, p, dur, a, it):
    text(D, (1860, 80), "THE OLD WORLD'S TRADE NETWORKS", 30, IVORY, a, "sansb", "ra")
    if t > 5: text(D, (1180, 280), "SILK ROADS", 32, RED, a * clamp(t - 5), "sansb")
    if t > 10: text(D, (1240, 720), "INDIAN OCEAN", 32, GOLD, a * clamp(t - 10), "sansb")
    goods = ["Silk", "Spices", "Textiles", "Ceramics", "Precious metals"]
    for i, gname in enumerate(goods):
        aa = a * clamp((t - 14 - i * 0.6) / 0.5)
        panel(D, (1560, 300 + i * 74, 1860, 360 + i * 74), aa, alpha=0.8)
        text(D, (1710, 315 + i * 74), gname, 28, IVORY, aa, anchor="ma")
    text(D, (1860, 125), "Simplified, not to scale", 22, (200, 210, 220), a, "sans", "ra")

def sc_ledger(img, d, t, p, dur, it):
    dark_bg(d, t, (36, 30, 26))
    d.rectangle([40, 30, 440, 240], fill=(232, 220, 190))
    d.rectangle([240, 30, 241, 240], fill=(170, 60, 50))
    for y in range(60, 240, 18): d.line([(48, y), (432, y)], fill=(205, 192, 160))
    return img

def ov_ledger(D, t, p, dur, a, it):
    INK = (60, 45, 35)
    text(D, (560, 150), "DEBIT · what we own / receive", 30, (150, 40, 35), a, "sansb", "ma")
    text(D, (1360, 150), "CREDIT · what we owe / give", 30, (150, 40, 35), a, "sansb", "ma")
    rows = [("Cloth inventory", "400", "Owed to the weaver", "400"),
            ("Cash", "650", "Sale of cloth", "650"),
            ("Ship's cargo", "1,200", "Partners' capital", "1,200"),
            ("Insurance paid", "80", "Cash", "80")]
    for i, (l1, v1, l2, v2) in enumerate(rows):
        aa = a * clamp((t - 2 - i * 2.2) / 0.7)
        y = 260 + i * 144
        text(D, (200, y), l1, 34, INK, aa, "serif"); text(D, (920, y), v1, 34, INK, aa, "mono", "ra")
        text(D, (1000, y), l2, 34, INK, aa, "serif"); text(D, (1720, y), v2, 34, INK, aa, "mono", "ra")
    text(D, (960, 1000), "Every entry is recorded twice — totals must balance.  (Illustrative entries)", 28, IVORY, a * clamp(t - 10), anchor="ma")

def sc_jointstock(img, d, t, p, dur, it):
    dark_bg(d, t, (24, 30, 40))
    # investors
    for k in range(24):
        x = 26 + (k % 6) * 22; y = 60 + (k // 6) * 40
        person(d, x, y, [(150, 40, 40), (60, 80, 120), (120, 110, 90)][k % 3], 0, False, k)
    # coins travelling into pool
    for k in range(14):
        q = (t * 0.35 + k / 14) % 1
        sx, sy = 26 + (k % 6) * 22, 60 + (k // 6 % 4) * 40 - 12
        ex, ey = 240, 140
        x = sx + (ex - sx) * q; y = sy + (ey - sy) * q - math.sin(q * math.pi) * 20
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=GOLD)
    # pool (chest)
    fill = clamp(t / (dur * 0.6))
    d.rectangle([215, 112, 270, 168], fill=(90, 60, 35)); d.rectangle([219, min(166, 168 - int(52 * fill)), 266, 166], fill=GOLD)
    d.rectangle([215, 112, 270, 116], fill=(60, 40, 25))
    # arrow to ship
    d.polygon([(285, 136), (305, 140), (285, 144)], fill=RED)
    d.rectangle([272, 139, 285, 141], fill=RED)
    d.rectangle([310, 175, 480, 270], fill=(40, 90, 130))
    sailship(d, 330, 190, t, big=True, flag=RED)
    return img

def ov_jointstock(D, t, p, dur, a, it):
    text(D, (1580, 90), "JOINT-STOCK COMPANIES", 30, RED, a, "sansb", "ma")
    for i, (x, s) in enumerate([(300, "Individual investors"), (970, "Collective capital"), (1600, "Larger enterprises")]):
        text(D, (x, 780), s, 36, IVORY, a * clamp(t - 0.5 - i * 1.5), "serif", "ma")
    for i, s in enumerate(["Pool capital", "Spread risk", "Tradable shares", "Separate ownership & management"]):
        aa = a * clamp((t - dur * 0.55 - i * 0.8) / 0.6)
        panel(D, (1300, 150 + i * 80, 1860, 214 + i * 80), aa, alpha=0.9, border=RED)
        text(D, (1580, 166 + i * 80), s, 28, IVORY, aa, "sansb", "ma")

def sc_power(img, d, t, p, dur, it):
    im = world_img(4, t)
    im = tint(im, (90, 10, 20), 0.55)
    return im

def ov_power(D, t, p, dur, a, it):
    qs = ["Who controls markets?", "Who benefits?", "Who bears the costs?"]
    for i, q in enumerate(qs):
        aa = a * clamp((t - 11 - i * 1.4) / 0.6)
        text(D, (960, 260 + i * 110), q, 64, IVORY, aa, "serif", "ma")
    text(D, (960, 140), "BUSINESS AND POWER", 32, (255, 190, 190), a, "sansb", "ma")

def sc_billion(img, d, t, p, dur, it):
    dark_bg(d, t)
    # steel beams
    for k in range(6):
        y = 200 + (k % 2) * 8; x = 30 + k * 72
        d.rectangle([x, y, x + 60, y + 6], fill=(110, 115, 125)); d.rectangle([x, y, x + 60, y + 1], fill=(170, 175, 185))
    return img

def ov_billion(D, t, p, dur, a, it):
    text(D, (960, 130), "MINDEMATICS · HISTORICAL MILESTONE", 30, RED, a, "sansb", "ma")
    text(D, (960, 200), "1901", 70, IVORY, a, "serif", "ma")
    g = ease(t / (dur * 0.45))
    val = int(1_000_000_000 * g)
    text(D, (960, 360), f"${val:,}", 150, GOLD, a, "serif", "ma")
    text(D, (960, 560), "U.S. STEEL", 60, IVORY, a * clamp(t - 3), "sansb", "ma")
    text(D, (960, 650), "The emergence of the billion-dollar corporation", 36, IVORY, a * clamp(t - 4), anchor="ma")
    text(D, (960, 710), "Capitalised at roughly $1.4 billion on formation", 26, GREY, a * clamp(t - 5), anchor="ma")

def sc_assembly(img, d, t, p, dur, it):
    d.rectangle([0, 0, W, H], fill=(70, 66, 60))
    for x in range(0, W, 40): d.rectangle([x, 0, x + 20, 90], fill=(80, 76, 70))
    for x in range(0, W, 60): d.rectangle([x + 10, 20, x + 40, 50], fill=(200, 210, 190))
    d.rectangle([0, 190, W, 200], fill=(40, 40, 40))
    off = int(t * 18) % 12
    for x in range(-12, W, 12): d.rectangle([x + off, 192, x + off + 6, 196], fill=(80, 80, 80))
    st = [80, 190, 300, 410]
    for i, sx in enumerate(st):
        d.rectangle([sx - 20, 205, sx + 20, 208], fill=(160, 150, 40))
        person(d, sx - 4, 186, (40, 50, 80), 0, False, i)
    for k in range(5):
        x = int((t * 18 + k * 110) % (W + 110)) - 70
        stage = sum(1 for s in st if x + 20 > s)
        d.rectangle([x, 178, x + 40, 186], fill=(30, 30, 32))   # chassis
        d.ellipse([x + 2, 182, x + 12, 192], fill=(20, 20, 20)); d.ellipse([x + 28, 182, x + 38, 192], fill=(20, 20, 20))
        if stage >= 1: d.rectangle([x + 4, 170, x + 22, 178], fill=(25, 25, 28))   # engine/hood
        if stage >= 2: d.rectangle([x + 20, 160, x + 36, 178], fill=(25, 25, 28))  # cab
        if stage >= 3: d.rectangle([x + 22, 162, x + 34, 168], fill=(140, 170, 190))
        if stage >= 4: d.rectangle([x + 18, 156, x + 38, 158], fill=(25, 25, 28))
    return img

def ov_assembly(D, t, p, dur, a, it):
    panel(D, (960, 380, 1840, 560), a)
    text(D, (1000, 410), "HIGHLAND PARK · 1913", 30, RED, a, "sansb")
    text(D, (1000, 455), "The car moves. The workers stay.", 46, IVORY, a, "serif")
    for i, s in enumerate(["Chassis", "Engine", "Body", "Glass", "Roof"]):
        pass

def sc_forddata(img, d, t, p, dur, it):
    dark_bg(d, t); return img

def ov_forddata(D, t, p, dur, a, it):
    text(D, (160, 110), "MINDEMATICS · IN NUMBERS", 30, RED, a, "sansb")
    text(D, (160, 160), "How Ford transformed manufacturing", 60, IVORY, a, "serif")
    text(D, (160, 245), "Approximate Model T assembly time, minutes", 30, GREY, a)
    g = ease((t - 1) / 2.5); g2 = ease((t - 4) / 1.5)
    D.rectangle([160, 330, 160 + int(1400 * g), 410], fill=A(GREY, a))
    text(D, (160, 420), "Before the moving assembly line", 30, IVORY, a)
    text(D, (180 + int(1400 * g), 345), "750 min", 44, IVORY, a * clamp(g * 3 - 2), "sansb")
    D.rectangle([160, 520, 160 + int(1400 * 93 / 750 * g2), 600], fill=A(RED, a))
    text(D, (160, 610), "After the moving assembly line", 30, IVORY, a * clamp(t - 4))
    text(D, (190 + int(1400 * 93 / 750 * g2), 535), "93 min", 44, IVORY, a * clamp(t - 5), "sansb")
    for i, (big, small) in enumerate([("87.6%", "Reduction in assembly time"), ("8.1×", "Original ÷ improved time")]):
        aa = a * clamp((t - 7 - i * 1.2) / 0.6)
        text(D, (160 + i * 700, 720), big, 110, RED if i == 0 else IVORY, aa, "serif")
        text(D, (160 + i * 700, 860), small, 32, IVORY, aa)
    text(D, (160, 960), "Source: The Henry Ford (approx. 12.5 hours → 93 minutes, 1913–14)", 24, GREY, a)

def sc_supply(img, d, t, p, dur, it):
    d.rectangle([0, 0, W, H], fill=(22, 30, 42))
    for poly in CONT: d.polygon(poly, fill=(40, 52, 68))
    # extra americas
    d.polygon([(20, 50), (110, 40), (125, 90), (90, 120), (75, 150), (105, 175), (95, 235), (80, 240), (70, 180), (40, 130), (20, 90)], fill=(40, 52, 68))
    nodes = SUPPLY_NODES
    for a_, b_ in SUPPLY_EDGES:
        d.line([nodes[a_][:2], nodes[b_][:2]], fill=(70, 90, 115))
    for k, (a_, b_) in enumerate(SUPPLY_EDGES):
        q = (t * 0.25 + k * 0.37) % 1
        x = nodes[a_][0] + (nodes[b_][0] - nodes[a_][0]) * q; y = nodes[a_][1] + (nodes[b_][1] - nodes[a_][1]) * q
        d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=[(170, 60, 45), (60, 110, 150), GOLD][k % 3])
    for x, y, c in nodes: d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=c)
    return img
SUPPLY_NODES = [(70, 80, IVORY),             # 0 design
                (380, 70, (60, 140, 200)), (400, 110, (60, 140, 200)), (230, 70, (60, 140, 200)),  # 1-3 components
                (370, 130, RED),             # 4 assembly
                (300, 100, GOLD), (90, 100, GOLD), (190, 80, GOLD), (240, 200, GOLD)]  # 5-8 markets
SUPPLY_EDGES = [(0, 4), (1, 4), (2, 4), (3, 4), (4, 5), (4, 6), (4, 7), (4, 8)]

def ov_supply(D, t, p, dur, a, it):
    text(D, (1860, 80), "HOW A GLOBAL SUPPLY CHAIN WORKS", 30, RED, a, "sansb", "ra")
    leg = [(IVORY, "Design"), ((60, 140, 200), "Components"), (RED, "Assembly"), (GOLD, "Distribution & customers")]
    for i, (c, s) in enumerate(leg):
        D.rectangle([1500, 560 + i * 46, 1524, 584 + i * 46], fill=A(c, a))
        text(D, (1536, 556 + i * 46), s, 28, IVORY, a)
    text(D, (1860, 125), "Illustrative representation, not a specific product", 22, GREY, a, "sans", "ra")

NET = None
def _net():
    global NET
    if NET is None:
        r = random.Random(4); nodes = [(r.randint(20, 460), r.randint(20, 250)) for _ in range(70)]
        edges = [(i, j) for i in range(70) for j in range(i + 1, 70) if math.dist(nodes[i], nodes[j]) < 62]
        order = sorted(range(70), key=lambda i: math.dist(nodes[i], (60, 200)))
        NET = (nodes, edges, {n: k for k, n in enumerate(order)})
    return NET

def sc_network(img, d, t, p, dur, it):
    d.rectangle([0, 0, W, H], fill=(10, 14, 30))
    nodes, edges, rank = _net()
    lit = int(70 * ease(t / (dur * 0.85))) + 1
    for i, j in edges:
        on = rank[i] < lit and rank[j] < lit
        d.line([nodes[i], nodes[j]], fill=(60, 140, 200) if on else (25, 32, 55))
    for i, (x, y) in enumerate(nodes):
        on = rank[i] < lit
        c = (120, 220, 255) if on and math.sin(t * 3 + i) > 0 else (70, 160, 210) if on else (40, 50, 80)
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c)
    return img

def ov_network(D, t, p, dur, a, it):
    nodes, edges, rank = _net()
    lit = int(70 * ease(t / (dur * 0.85))) + 1
    text(D, (1840, 80), "CONNECTED", 26, (120, 220, 255), a, "sansb", "ra")
    text(D, (1840, 115), f"{lit:02d} / 70 nodes", 40, IVORY, a, "mono", "ra")
    yrs = [(0, "1969 · ARPANET"), (0.18, "1989 · Web proposed"), (0.3, "1991 · Web public"), (0.45, "1995 · Amazon"),
           (0.6, "2004 · Facebook"), (0.7, "2006 · AWS"), (0.8, "2008 · Airbnb"), (0.88, "2009 · Uber")]
    for i, (q, s) in enumerate(yrs):
        aa = a * clamp((t - q * dur) / 0.5)
        text(D, (1840, 190 + i * 52), s, 32, IVORY, aa, "sans", "ra")

def sc_platform(img, d, t, p, dur, it):
    dark_bg(d, t); return img

def ov_platform(D, t, p, dur, a, it):
    text(D, (960, 80), "THE EVOLUTION OF BUSINESS MODELS", 30, RED, a, "sansb", "ma")
    rows = [("Traditional hotel", "Owns or operates accommodation", "Accommodation platform", "Connects hosts and travellers"),
            ("Traditional taxi operator", "Manages a fleet or transport service", "Ride-hailing platform", "Coordinates drivers and riders")]
    for i, (h1, b1, h2, b2) in enumerate(rows):
        y = 200 + i * 300; aa = a * clamp((t - 3 - i * 3) / 0.6); ab = a * clamp((t - 4.5 - i * 3) / 0.6)
        panel(D, (160, y, 880, y + 240), aa, fill=(50, 50, 54), alpha=0.95)
        text(D, (200, y + 50), h1, 44, IVORY, aa, "serif"); text(D, (200, y + 130), b1, 32, IVORY, aa * 0.85)
        D.polygon([(920, y + 100), (990, y + 120), (920, y + 140)], fill=A(RED, ab))
        panel(D, (1040, y, 1760, y + 240), ab, fill=(70, 20, 28), alpha=0.95, border=RED)
        text(D, (1080, y + 50), h2, 44, IVORY, ab, "serif"); text(D, (1080, y + 130), b2, 32, IVORY, ab * 0.85)
    aa = a * clamp((t - dur * 0.62) / 0.8)
    text(D, (960, 830), "Physical product: every extra unit costs materials and labour.", 32, IVORY, aa, anchor="ma")
    text(D, (960, 880), "Software: an extra digital copy costs relatively little.", 32, GOLD, aa, anchor="ma")

def sc_ai(img, d, t, p, dur, it):
    im = world_img(8, t, cam=200 + t * 4); dd = ImageDraw.Draw(im)
    datacentre(dd, 160, 214, t); datacentre(dd, 240, 214, t + 1)
    return im

def ov_ai(D, t, p, dur, a, it):
    panel(D, (1000, 120, 1800, 330), a)
    text(D, (1040, 150), "NOVEMBER 2022", 28, RED, a, "sansb")
    text(D, (1040, 195), "Generative AI goes mainstream", 46, IVORY, a, "serif")
    s = "> write a business plan for a pottery studio"
    n = int(clamp((t - 2) / 3) * len(s))
    text(D, (1040, 265), s[:n] + ("_" if int(t * 2) % 2 else ""), 28, (120, 220, 140), a, "mono")

def sc_automation(img, d, t, p, dur, it):
    dark_bg(d, t); return img

def ov_automation(D, t, p, dur, a, it):
    text(D, (960, 100), "MINDEMATICS · THE EVOLUTION OF AUTOMATION", 30, RED, a, "sansb", "ma")
    cols = [("Industrial Revolution", "Mechanisation of", "physical work", "1760s"),
            ("Computer Revolution", "Automation of", "information processing", "20th century"),
            ("Internet Revolution", "Global information", "distribution", "1990s"),
            ("Generative AI", "Automation & augmentation", "of cognitive tasks", "2020s")]
    for i, (h, b1, b2, yr) in enumerate(cols):
        x = 150 + i * 420; aa = a * clamp((t - 0.5 - i * 1.8) / 0.6)
        panel(D, (x, 300, x + 380, 760), aa, fill=(70, 20, 28) if i == 3 else (50, 50, 54), alpha=0.95, border=RED if i == 3 else None)
        text(D, (x + 190, 340), yr, 44, RED if i < 3 else IVORY, aa, "serif", "ma")
        text(D, (x + 190, 450), h, 30, IVORY, aa, "sansb", "ma")
        text(D, (x + 190, 540), b1, 28, IVORY, aa * 0.85, anchor="ma"); text(D, (x + 190, 580), b2, 28, IVORY, aa * 0.85, anchor="ma")
        if i < 3: D.polygon([(x + 388, 520), (x + 412, 530), (x + 388, 540)], fill=A(IVORY, aa))

def sc_aiq(img, d, t, p, dur, it):
    im = world_img(8, t, cam=500 + t * 3); return tint(im, CHAR, 0.6)

def ov_aiq(D, t, p, dur, a, it):
    qs = [(0, "What happens to workers whose tasks are automated?"), (1, "Who captures the value that AI creates?"),
          (1, "New paths for entrepreneurs — or more concentrated power?")]
    ls = it["lines"]
    for i, (li, q) in enumerate(qs):
        st = ls[li]["start"] - it["start"] + (i == 2) * ls[1]["dur"] * 0.45
        aa = a * clamp((t - st) / 0.6)
        text(D, (960, 260 + i * 120), q, 52, IVORY, aa, "serif", "ma")

def sc_recap(img, d, t, p, dur, it):
    era = min(8, int(p * 9.0))
    return world_img(era, t * 2)

def ov_recap(D, t, p, dur, a, it):
    era = min(8, int(p * 9.0))
    yrs = ["10,000 BCE", "10,000 BCE", "3000 BCE", "Medieval era", "1600s", "1760s", "1900s", "1950s", "1990s–2020s"]
    panel(D, (80, 80, 760, 230), a)
    text(D, (120, 100), yrs[era], 32, RED, a, "sansb")
    text(D, (120, 145), ERAS[era]["name"], 52, IVORY, a, "serif")

def sc_ages(img, d, t, p, dur, it):
    dark_bg(d, t); return img

def ov_ages(D, t, p, dur, a, it):
    text(D, (960, 90), "MINDEMATICS · 12,000 YEARS OF BUSINESS", 30, RED, a, "sansb", "ma")
    ages = [("Agricultural", "Surplus &", "specialisation", "10,000 BCE"), ("Commercial", "Money &", "exchange", "3000 BCE"),
            ("Merchant", "Trade &", "finance", "Medieval"), ("Corporate", "Capital &", "ownership", "1600s"),
            ("Industrial", "Machines &", "production", "1760s"), ("Management", "People &", "processes", "1900s"),
            ("Global", "International", "supply chains", "1950s"), ("Digital", "Software &", "networks", "1990s"),
            ("AI", "Intelligent", "automation", "2020s")]
    D.rectangle([110, 470, 1810, 476], fill=A(IVORY, a * 0.6))
    for i, (n, b1, b2, yr) in enumerate(ages):
        x = 150 + i * 202; aa = a * clamp((t - 0.3 - i * 0.35) / 0.5)
        D.ellipse([x - 12, 461, x + 12, 485], fill=A(RED, aa))
        text(D, (x, 410), yr, 26, IVORY, aa, "sansb", "ma")
        text(D, (x, 520), n, 28, IVORY, aa, "serif", "ma")
        text(D, (x, 565), b1, 22, IVORY, aa * 0.8, anchor="ma"); text(D, (x, 593), b2, 22, IVORY, aa * 0.8, anchor="ma")
    text(D, (960, 670), "Conceptual historical periods; many developments overlap.", 24, GREY, a, anchor="ma")
    aa = a * clamp((t - it["lines"][1]["start"] + it["start"]) / 0.8)
    text(D, (960, 760), "Create value for others. Capture enough of it to keep going.", 46, GOLD, aa, "serif", "ma")

def sc_governance(img, d, t, p, dur, it):
    sky(d, (60, 70, 100), (200, 160, 140))
    d.rectangle([0, 214, W, H], fill=(70, 70, 75))
    d.rectangle([239, 0, 241, H], fill=IVORY)
    # business side
    for k, (x, h) in enumerate([(30, 120), (60, 160), (95, 100), (130, 140), (170, 90), (200, 130)]):
        skyscraper(d, x, 214, 24, h, (90, 100, 125), True, t, k)
    # government side
    gx = 290
    d.rectangle([gx, 150, gx + 150, 214], fill=(225, 215, 195))
    d.polygon([(gx - 6, 150), (gx + 75, 118), (gx + 156, 150)], fill=(210, 200, 180))
    d.ellipse([gx + 50, 80, gx + 100, 130], fill=(200, 190, 170)); d.rectangle([gx + 50, 105, gx + 100, 125], fill=(200, 190, 170))
    for c in range(9): d.rectangle([gx + 8 + c * 16, 156, gx + 13 + c * 16, 210], fill=(250, 245, 230))
    d.rectangle([gx + 74, 66, gx + 76, 82], fill=(60, 60, 60)); d.rectangle([gx + 77, 66, gx + 86, 72], fill=RED)
    for k in range(6):
        person(d, int((k * 80 + t * (10 if k % 2 else -10)) % W), 226, [(60, 80, 120), (150, 40, 40), (120, 110, 90)][k % 3], t + k, True, k)
    return img

def ov_governance(D, t, p, dur, a, it):
    text(D, (480, 90), "BUSINESS", 40, IVORY, a, "sansb", "ma")
    text(D, (1440, 90), "GOVERNMENT", 40, IVORY, a, "sansb", "ma")
    pairs = [("Management", "Governance"), ("Financial systems", "Fiscal systems")]
    L1 = it["lines"][1]["start"] - it["start"]
    for i, (b, g) in enumerate(pairs):
        aa = a * clamp((t - L1 - i * 4) / 0.6)
        panel(D, (230, 860 + i * 0, 730, 940), 0)
        text(D, (480, 160 + i * 60), b, 34, GOLD, aa, "serif", "ma")
        text(D, (1440, 160 + i * 60), g, 34, GOLD, aa, "serif", "ma")
    L2 = it["lines"][2]["start"] - it["start"]
    aa = a * clamp((t - L2) / 0.6)
    panel(D, (360, 300, 1560, 470), aa, alpha=0.88)
    text(D, (960, 325), "A government is not simply a business.", 42, IVORY, aa, "serif", "ma")
    text(D, (960, 390), "A citizen is not simply a customer.", 42, IVORY, aa, "serif", "ma")

def sc_questions(img, d, t, p, dur, it):
    dark_bg(d, t); return img

def ov_questions(D, t, p, dur, a, it):
    text(D, (960, 110), "MINDematics QUESTIONS", 40, RED, a, "sansb", "ma")
    qs = [("01 — UNDERSTANDING BUSINESS", ["What is the most transformative innovation", "in the history of business?"]),
          ("02 — RETHINKING GOVERNANCE", ["What parallels can we draw between the evolution", "of business and the evolution of governance?"])]
    for i, (h, body) in enumerate(qs):
        st = it["lines"][i]["start"] - it["start"]
        aa = a * clamp((t - st + 0.3) / 0.6); y = 260 + i * 330
        text(D, (960, y), h, 32, RED, aa, "sansb", "ma")
        for j, s in enumerate(body): text(D, (960, y + 60 + j * 66), s, 52, IVORY, aa, "serif", "ma")

def sc_closing(img, d, t, p, dur, it):
    im = world_img(1, t * 0.7)
    return tint(im, (40, 20, 30), clamp(p * 1.2) * 0.65)

def ov_closing(D, t, p, dur, a, it):
    L = it["lines"][-1]["start"] - it["start"]
    for i, w_ in enumerate(["LEARN.", "UNDERSTAND.", "QUESTION."]):
        aa = a * clamp((t - L - 1.0 - i * 0.9) / 0.5)
        text(D, (960, 320 + i * 120), w_, 90, IVORY if i < 2 else RED, aa, "serif", "ma")

def sc_card(img, d, t, p, dur, it):
    dark_bg(d, t)
    if it["kind"] == "chapter":
        for k in range(4):
            x = int((k * 140 + t * 12) % (W + 40)) - 20
            person(d, x, 250, (70, 70, 76), t + k, True, k)
        d.rectangle([0, 251, W, 252], fill=(60, 60, 64))
    return img

def ov_card(D, t, p, dur, a, it):
    k = it["kind"]
    if k == "chapter":
        text(D, (960, 340), it["num"], 36, RED, a * clamp(t / 0.6), "sansb", "ma")
        D.rectangle([900, 400, 1020, 405], fill=A(RED, a * clamp(t / 0.6)))
        text(D, (960, 440), it["title"], 76, IVORY, a * clamp((t - 0.3) / 0.6), "serif", "ma")
        if it["dates"]: text(D, (960, 560), it["dates"], 36, GREY, a * clamp((t - 0.7) / 0.6), "sans", "ma")
    elif k == "title":
        text(D, (960, 230), "MINDematics ORIGINAL", 34, RED, a * clamp(t / 0.8), "sansb", "ma")
        text(D, (960, 290), "SEASON 01 · EPISODE 01", 30, GREY, a * clamp((t - 0.6) / 0.8), "sans", "ma")
        text(D, (960, 400), TITLE, 104, IVORY, a * clamp((t - 1.2) / 1.0), "serif", "ma")
        text(D, (960, 540), SUBTITLE, 40, IVORY, a * clamp((t - 2.2) / 0.8), "sans", "ma")
        text(D, (960, 760), "CREATED & WRITTEN BY", 26, GREY, a * clamp((t - 3.4) / 0.8), "sans", "ma")
        text(D, (960, 800), CREATOR, 36, IVORY, a * clamp((t - 3.6) / 0.8), "sansb", "ma")
    elif k == "end":
        text(D, (960, 300), "MINDematics", 120, IVORY, a * clamp(t / 1.0), "serif", "ma")
        text(D, (960, 460), "Understanding business. Rethinking governance.", 40, IVORY, a * clamp((t - 0.8) / 0.8), "sans", "ma")
        text(D, (960, 600), "CREATED, WRITTEN & DIRECTED BY", 26, GREY, a * clamp((t - 1.6) / 0.8), "sans", "ma")
        text(D, (960, 640), CREATOR, 36, IVORY, a * clamp((t - 1.8) / 0.8), "sansb", "ma")
        text(D, (960, 780), "LEARN. UNDERSTAND. QUESTION.", 36, RED, a * clamp((t - 2.6) / 0.8), "sansb", "ma")
        text(D, (960, 1000), "Animatic with synthetic scratch narration", 22, GREY, a * clamp((t - 3) / 0.8), "sans", "ma")

def ov_world(D, t, p, dur, a, it): pass

SCENES = {
    "prologue": (sc_prologue, ov_world), "specialise": (sc_specialise, ov_specialise), "tablet": (sc_tablet, ov_tablet),
    "barter": (sc_barter, ov_barter), "functions": (sc_functions, ov_functions), "coins": (sc_coins, ov_coins),
    "hammurabi": (sc_hammurabi, ov_hammurabi), "trademap": (sc_trademap, ov_trademap), "ledger": (sc_ledger, ov_ledger),
    "jointstock": (sc_jointstock, ov_jointstock), "power": (sc_power, ov_power), "billion": (sc_billion, ov_billion),
    "assembly": (sc_assembly, ov_assembly), "forddata": (sc_forddata, ov_forddata), "supply": (sc_supply, ov_supply),
    "network": (sc_network, ov_network), "platform": (sc_platform, ov_platform), "ai": (sc_ai, ov_ai),
    "automation": (sc_automation, ov_automation), "aiquestions": (sc_aiq, ov_aiq), "recap": (sc_recap, ov_recap),
    "ages": (sc_ages, ov_ages), "governance": (sc_governance, ov_governance), "questions": (sc_questions, ov_questions),
    "closing": (sc_closing, ov_closing),
}
for e in range(9): SCENES[f"world{e}"] = (make_world(e), ov_world)

exec(open(os.path.join(HERE, "shots.py")).read())

def shot_state(it, t, k=None):
    sh = it.get("shots")
    if not sh or it["kind"] != "seg": return None
    L = it["lines"]; T = it["start"] + t
    ws = [it["start"]] + [ln["start"] - 0.25 for ln in L[1:]]
    we = ws[1:] + [it["start"] + it["dur"]]
    if k is None: k = max(j for j in range(len(ws)) if ws[j] <= T + 1e-9)
    ctx = dict(dur=we[k] - ws[k], words=[(w, s0 - ws[k], e0 - ws[k]) for w, s0, e0 in L[k]["words"]], it=it, k=k,
               hi=lambda x, y: (x * S, y * S))
    return SHOTS[sh[k]], ctx, T - ws[k]

def shot_low(shot, ctx, tl):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    out = shot["low"](d, img, tl, ctx) or img
    # lift the stage so characters sit clear of the captions
    arr = np.asarray(out); lifted = np.empty_like(arr)
    lifted[:H - LIFT] = arr[LIFT:]; lifted[H - LIFT:] = arr[H - 1]
    return Image.fromarray(lifted)

LIFT = 18

def low_frame(it, t):
    st = shot_state(it, t)
    if st:
        shot, ctx, tl = st
        out = shot_low(shot, ctx, tl)
        if tl < 0.25 and ctx["k"] > 0:
            ps, pc, _ = shot_state(it, t, ctx["k"] - 1)
            prev = shot_low(ps, pc, pc["dur"] - 0.01)
            m = dissolve_mask(tl / 0.25)
            out = Image.fromarray(np.where(m[..., None], np.asarray(out), np.asarray(prev)).astype(np.uint8))
        return out
    if it["kind"] != "seg": fn = sc_card
    else: fn = SCENES[it["scene"]][0]
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    dur = it["dur"]; p = clamp(t / dur)
    out = fn(img, d, t, p, dur, it) or img
    if it.get("scene") == "specialise": out = post_specialise(out, t)
    return out

# ============================================================ FRAME
def render_frame(items, idx_cache, T):
    i = idx_cache(T); it = items[i]; t = T - it["start"]
    low = low_frame(it, t)
    if i > 0 and t < 0.6:
        prev = items[i - 1]
        pl = low_frame(prev, prev["dur"] - 0.01 + t)
        m = dissolve_mask(t / 0.6)
        low = Image.fromarray(np.where(m[..., None], np.asarray(low), np.asarray(pl)).astype(np.uint8))
    st = shot_state(it, t)
    if st:
        shot, ctx, tl = st
        z, cx, cy = shot["cam"](tl, ctx)
        cw, ch = W / z, H / z
        x0 = min(max(0, cx - cw / 2), W - cw); y0 = min(max(0, cy - ch / 2), H - ch)
        hi = low.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((FW, FH), Image.NEAREST).convert("RGBA")
        ctx["hi"] = lambda x, y, x0=x0, y0=y0, cw=cw, ch=ch: ((x - x0) * FW / cw, (y - LIFT - y0) * FH / ch)
    else:
        hi = low.resize((FW, FH), Image.NEAREST).convert("RGBA")
    ov = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); D = ImageDraw.Draw(ov)
    dur = it["dur"]
    a = clamp(min((t - 0.3) / 0.6, (dur - t) / 0.4))
    if it["kind"] == "seg" and st:
        a2 = clamp(min((tl - 0.1) / 0.3, (ctx["dur"] - tl) / 0.2)) * clamp((dur - t) / 0.4)
        shot["ov"](D, tl, ctx, a2)
    elif it["kind"] == "seg":
        SCENES[it["scene"]][1](D, t, t / dur, dur, a, it)
    if it["kind"] == "seg":
        # milestone chips
        chips = []
        for li, lst in (it.get("stamps") or {}).items():
            st = it["lines"][li]["start"] - it["start"]
            for k, (dt, lab) in enumerate(lst): chips.append((st + k * 0.8, dt, lab))
        chips = [c for c in chips if c[0] <= t][-3:]
        for k, (st, dt, lab) in enumerate(chips):
            aa = clamp((t - st) / 0.5) * clamp((dur - t) / 0.4)
            y = 84 + k * 64
            fdt, flab = F("sansb", 26), F("sans", 26)
            wbox = int(fdt.getlength(dt) + flab.getlength(lab)) + 70
            D.rounded_rectangle([60, y, 60 + wbox, y + 54], radius=8, fill=A(CHAR, aa * 0.88))
            D.rectangle([60, y, 68, y + 54], fill=A(RED, aa))
            text(D, (86, y + 13), dt, 26, RED, aa, "sansb")
            text(D, (100 + fdt.getlength(dt), y + 13), lab, 26, IVORY, aa)
        # chapter label + brand bug
        if it.get("chapter"): text(D, (1860, 40), it["chapter"], 22, IVORY, 0.75 * a, "sansb", "ra")
        # captions
        for ln in it["lines"]:
            if ln["start"] - 0.1 <= T <= ln["start"] + ln["dur"] + 0.25:
                f = F("sans", 36); ls = wrap(ln["text"], f, 1560)
                hb = 52 * len(ls) + 24; y0 = FH - 28 - hb
                wmax = max(f.getlength(l) for l in ls) / 2 + 40
                D.rounded_rectangle([960 - wmax, y0, 960 + wmax, y0 + hb], radius=10, fill=(20, 20, 22, 150))
                for k, l in enumerate(ls): text(D, (960, y0 + 14 + k * 52), l, 36, IVORY, 1, "sans", "ma")
                break
    else:
        ov_card(D, t, t / dur, dur, clamp(min(1, (dur - t) / 0.5)), it)
    if it["kind"] not in ("title", "end"):
        D.text((60, 34), "MIND", font=F("sansb", 26), fill=(243, 238, 226, 200))
        D.text((60 + F("sansb", 26).getlength("MIND"), 34), "ematics", font=F("sans", 26), fill=(243, 238, 226, 200))
    hi.alpha_composite(ov)
    return hi.convert("RGB")

def indexer(items):
    starts = [it["start"] for it in items]
    import bisect
    return lambda T: max(0, bisect.bisect_right(starts, T) - 1)

def render_chunk(args):
    items, total, f0, f1, path = args
    idx = indexer(items)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-tune", "animation", "-pix_fmt", "yuv420p",
           "-threads", "2", path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        pr.stdin.write(render_frame(items, idx, f / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    return path

def srt_time(s):
    h, r = divmod(s, 3600); m, r = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(r):02d},{int((r % 1) * 1000):03d}"

def main():
    import multiprocessing as mp
    items, total = build_timeline()
    print(f"total duration {total/60:.2f} min, items {len(items)}")
    if "--preview" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
        idx = indexer(items)
        for T in ts:
            render_frame(items, idx, T).save(os.path.join(TMP, f"preview_{int(T):04d}.png"))
        return
    # captions + timing sheet
    with open(os.path.join(OUT, "S01E01_captions.srt"), "w") as fh:
        n = 1
        for it in items:
            for ln in it["lines"]:
                fh.write(f"{n}\n{srt_time(ln['start'])} --> {srt_time(ln['start'] + ln['dur'])}\n{ln['text']}\n\n"); n += 1
    with open(os.path.join(TMP, "timeline.json"), "w") as fh:
        json.dump([dict(kind=it["kind"], scene=it.get("scene"), title=it.get("title"), start=round(it["start"], 2), dur=round(it["dur"], 2)) for it in items], fh, indent=1)
    audio = make_audio(items, total)
    nf = int(total * FPS)
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    if "--frames" in sys.argv: nf = min(nf, int(sys.argv[sys.argv.index("--frames") + 1]))
    if "--until" in sys.argv: nf = min(nf, int(float(sys.argv[sys.argv.index("--until") + 1]) * FPS))
    bounds = np.linspace(0, nf, workers + 1).astype(int)
    jobs = [(items, total, int(bounds[k]), int(bounds[k + 1]), os.path.join(TMP, f"chunk_{k}.mp4")) for k in range(workers)]
    with mp.Pool(workers) as pool: parts = pool.map(render_chunk, jobs)
    lst = os.path.join(TMP, "chunks.txt")
    with open(lst, "w") as fh:
        for p_ in parts: fh.write(f"file '{p_}'\n")
    final = os.path.join(OUT, "MINDematics_S01E01_The_History_of_Business.mp4" if "--until" not in sys.argv else "MINDematics_S01E01_preview.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    print("wrote", final)

if __name__ == "__main__":
    main()
