"""MINDematics Originals: Season 1 teaser trailer (~80 s, 1920x1080, 30 fps).

  python3 trailer.py                 # render out/MINDematics_Originals_S1_Trailer.mp4
  python3 trailer.py --frame 12,30   # still frames to build/
"""
import os, sys, math, subprocess, wave, random
import numpy as np
import skia
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mindematics_ep01"))
from motion import font, tw, hexc
import iso
from iso import P, render_world, shoot, clamp, ease

FPS, SR = 30, 48000
TOTAL = 80.0
FW, FH = 1920, 1080
BAR = 132  # letterbox
OUT = os.path.join(HERE, "out"); BUILD = os.path.join(HERE, "build")
os.makedirs(OUT, exist_ok=True); os.makedirs(BUILD, exist_ok=True)

def lerp(a, b, k): return a + (b - a) * k
def ph(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def keys(t, ks):
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1: return lerp(v0, v1, ease(ph(t, t0, t1)))
    return ks[-1][1]

EPISODES = [
    ("01", "The History of Business", "How Trade Built the Modern World"),
    ("02", "How Businesses Actually Work", "From Creating Value to Making Money"),
    ("03", "The Customer Is the Business", "The Science of Understanding People"),
    ("04", "The Science of Running Things", "The Art of Strategy and Operations"),
    ("05", "The Technology That Changes Everything", "From the Industrial Revolution to Artificial Intelligence"),
    ("06", "Can We Run Governments Like Businesses?", "Business Meets Governance"),
    ("07", "Rethinking the World", "Building Better Businesses, Institutions and Societies"),
]
QUESTIONS = ["How did business shape civilisation?", "Why do customers choose one business over another?",
             "Can we run governments like businesses?", "How can we build a better world?"]
VIG0 = 27.5; VIGD = 3.0; Q0 = 48.5; QD = 2.25

# ------------------------------------------------------------------ text
def col(c, a=1.0):
    r, g, b = hexc(c) if isinstance(c, str) else c
    return skia.Color(r, g, b, int(255 * clamp(a)))

def ttext(c, s, x, y, size, kind="display", color="#F3EEE2", a=1.0, track=0.0, align="c"):
    """Tracked text centred vertically on y."""
    if a <= 0 or not s: return
    f = font(kind, size); p = skia.Paint(AntiAlias=True, Color=col(color, a))
    ws = [f.measureText(ch) for ch in s]; total = sum(ws) + track * size * (len(s) - 1)
    x0 = x - total / 2 if align == "c" else x if align == "l" else x - total
    m = f.getMetrics(); yb = y - (m.fAscent + m.fDescent) / 2
    if track == 0:
        c.drawString(s, x0, yb, f, p); return
    for ch, w in zip(s, ws):
        c.drawString(ch, x0, yb, f, p); x0 += w + track * size

def reveal(c, s, x, y, size, t, t0, t1, kind="display", color="#F3EEE2", track=0.12, drift=0.04, align="c", fade=0.45):
    """Trailer-style title: fades in, slowly widens its tracking, fades out."""
    if t < t0 or t > t1: return
    a = min(ph(t, t0, t0 + fade), 1 - ph(t, t1 - fade, t1))
    tr = track + drift * ph(t, t0, t1)
    ttext(c, s, x, y + 8 * (1 - eout(ph(t, t0, t0 + 0.6))), size, kind, color, a, tr, align)

def rect(c, x, y, w, h, color, a=1.0):
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(Color=col(color, a), AntiAlias=True))

# ------------------------------------------------------------------ scene effects drawn in world space
def coins_into_shop(img, t, k=1.0):
    d = ImageDraw.Draw(img); sx, sy = P(10, 13.5, 6)
    for i in range(14):
        q = (t * 0.7 + i / 14) % 1
        a = i / 14 * 6.283; r0 = 60
        x0, y0 = sx + math.cos(a) * r0 * 1.6, sy + 30 + math.sin(a) * r0 * 0.5
        x, y = lerp(x0, sx, q), lerp(y0, sy, q) - math.sin(q * math.pi) * 30
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(242, 193, 78)); d.point([(x, y)], fill=(255, 236, 160))
    for i in range(4):
        q = (t * 0.5 + i / 4) % 1
        x, y = lerp(sx + 4, sx + 70, q), lerp(sy + 4, sy + 40, q) - math.sin(q * math.pi) * 20
        d.rectangle([x - 2, y - 2, x + 2, y + 1], fill=(201, 142, 91)); d.line([(x - 2, y - 2), (x + 2, y - 2)], fill=(232, 180, 120))

def crowd_to_shop(img, t):
    d = ImageDraw.Draw(img); sx, sy = P(10, 13.6)
    for i in range(26):
        r = random.Random(i); a = r.uniform(0.6, 3.6); q = (t * 0.18 + r.random()) % 1
        gx, gy = 10 + math.cos(a) * (5.5 * (1 - q) + 0.4), 13.8 + math.sin(a) * (3.5 * (1 - q) + 0.3)
        if iso.is_water(int(gx), int(gy)): continue
        x, y = P(gx, gy)
        iso.person(d, x, y, iso.HOUSE_COLS[i % 6][0], t, i * 0.37)
        if q > 0.75 and i % 3 == 0:
            hy = y - 10 - (q - 0.75) * 40
            d.point([(x - 1, hy), (x + 1, hy), (x - 2, hy + 1), (x, hy + 1), (x + 2, hy + 1), (x - 1, hy + 2), (x, hy + 2), (x + 1, hy + 2), (x, hy + 3)], fill=(226, 69, 60))

def crowd_at_hall(img, t):
    d = ImageDraw.Draw(img)
    for i in range(34):
        r = random.Random(i + 200)
        gx, gy = r.uniform(14.6, 18.6), r.uniform(14.1, 15.9)
        x, y = P(gx, gy); iso.person(d, x, y, iso.HOUSE_COLS[i % 6][0], t * (0.2 if i % 4 else 1), i * 0.37)
    x, y = P(16.5, 14.8)
    d.rectangle([x - 4, y - 6, x + 4, y], fill=(69, 123, 157)); d.rectangle([x - 2, y - 7, x + 2, y - 6], fill=(21, 21, 27))

def packets(img, t):
    d = ImageDraw.Draw(img); x0, y0 = P(16.5, 2, 14)
    targets = [P(7, 5, 60), P(3, 8, 40), P(9, 2, 90), P(22, 13, 40), P(10, 13, 14), P(16, 12, 30), P(22, 6, 70)]
    for k, (x1, y1) in enumerate(targets):
        d.line([(x0, y0), (x1, y1)], fill=(40, 90, 110))
        for j in range(3):
            q = (t * 0.6 + j / 3 + k * 0.17) % 1
            x, y = lerp(x0, x1, q), lerp(y0, y1, q)
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(92, 242, 201) if k % 2 else (89, 184, 255))

def conveyor(img, t):
    d = ImageDraw.Draw(img)
    for k in range(6):
        q = (t * 0.25 + k / 6) % 1; gx = 13.2 + q * 11.5
        x, y = P(gx, 7.3)
        iso.box(d, gx, 7.6, 0.6, 0.35, 0, 4, iso.sh(iso.HOUSE_COLS[k % 6][0], 1.2), iso.sh(iso.HOUSE_COLS[k % 6][0]), iso.sh(iso.HOUSE_COLS[k % 6][1]))

# ------------------------------------------------------------------ shots
def era_at(t):
    return keys(t, [(7.5, 0.0), (9.5, 1.0), (11.0, 2.0), (13.3, 3.2), (16.4, 5.2), (19.5, 7.3), (22.0, 8.3), (24.0, 8.6)])

YEARS = [(0, -10000), (1, -8000), (2, -3500), (3, -800), (3.2, -500), (4, 1600), (5, 1780), (5.2, 1800), (6, 1910), (7, 1956), (7.3, 1970), (8, 1995), (8.3, 2010), (8.6, 2026)]
def year_of(era):
    for (e0, y0), (e1, y1) in zip(YEARS, YEARS[1:]):
        if era <= e1: return int(lerp(y0, y1, (era - e0) / (e1 - e0)))
    return 2026

def world_frame(t):
    """Returns (rgb array, darken factor) for the world layer at time t, or None for black."""
    if t < 7.5:
        u = t / 7.5
        w = render_world(0, t, lerp(0.32, 0.85, ease(u)))
        return shoot(w, 480, lerp(330, 360, ease(u)), lerp(0.56, 1.0, ease(u))), 1.0
    if t < 24.0:
        e = era_at(t); u = ph(t, 7.5, 24)
        cyc = (t - 7.5) * (0.35 + 0.5 * u)
        dl = 0.55 + 0.42 * math.sin(cyc * 6.283)
        if t > 21.5: dl = lerp(dl, 0.15, ph(t, 21.5, 23.0))
        w = render_world(e, t * 2, dl)
        return shoot(w, lerp(475, 490, u), lerp(355, 330, u), lerp(1.0, 0.95, u)), 1.0
    if t < VIG0: return None
    if t < Q0:
        k = int((t - VIG0) // VIGD); u = (t - VIG0 - k * VIGD) / VIGD
        if k == 0:
            w = render_world(2.6, t, 0.78); x, y = P(4.5, 9)
            return shoot(w, x + u * 30, y - 20, 2.0 + u * 0.25), 1.0
        if k == 1:
            w = render_world(8.6, t, 0.9); coins_into_shop(w, t); x, y = P(10, 13.5)
            return shoot(w, x, y - 10, 3.0 + u * 0.4), 1.0
        if k == 2:
            w = render_world(8.6, t, 0.62); crowd_to_shop(w, t); x, y = P(9, 14)
            return shoot(w, x - 20 + u * 40, y - 10, 2.4), 1.0
        if k == 3:
            w = render_world(6.2, t, 0.6); conveyor(w, t); x, y = P(18, 4.5)
            return shoot(w, x - 20 * u, y - 20, 2.1 + 0.2 * u), 1.0
        if k == 4:
            w = render_world(8.6, t, 0.08); packets(w, t); x, y = P(15, 5)
            return shoot(w, x, y - 40 + 20 * u, 1.9 + 0.2 * u), 1.0
        if k == 5:
            w = render_world(8.6, t, 0.85); crowd_at_hall(w, t); x, y = P(16.5, 13.5)
            return shoot(w, x + 20 - 40 * u, y - 18, 2.6 + 0.2 * u), 1.0
        w = render_world(9.2, t, lerp(0.55, 0.8, u)); return shoot(w, 480, 340, lerp(1.25, 1.0, ease(u))), 1.0
    if t < 57.5:
        k = int((t - Q0) // QD); u = (t - Q0 - k * QD) / QD
        spots = [(P(3, 3), 2.6, 2.6, 0.7), (P(9, 14), 8.6, 2.6, 0.5), (P(16.5, 13), 8.6, 2.4, 0.3), (P(12, 10), 9.2, 1.4, 0.7)]
        (x, y), e, z, dl = spots[min(k, 3)]
        w = render_world(e, t, dl)
        return shoot(w, x, y - 20, z + 0.25 * u, bloom=0.3), 0.42
    if t < 60.0: return None
    if t < 71.0:
        u = ph(t, 60, 71)
        w = render_world(8.6, t, 0.1)
        return shoot(w, lerp(420, 540, u), lerp(330, 310, u), lerp(1.05, 1.2, u)), 0.5 if t > 62 else lerp(0.0, 0.5, ph(t, 60.2, 62))
    u = ph(t, 71, TOTAL)
    w = render_world(9.2, t, lerp(0.45, 0.85, ease(u)))
    return shoot(w, 480, lerp(380, 340, u), lerp(1.3, 0.95, ease(u))), 0.55

# ------------------------------------------------------------------ titles
def logo(c, x, y, size, a, track=0.06):
    f1, f2 = font("black", size), font("display", size)
    s1, s2 = "MIND", "EMATICS"
    w1 = sum(f1.measureText(ch) for ch in s1) + track * size * len(s1)
    w2 = sum(f2.measureText(ch) for ch in s2) + track * size * (len(s2) - 1)
    x0 = x - (w1 + w2) / 2
    ttext(c, s1, x0, y, size, "black", "#E0313F", a, track, "l")
    ttext(c, s2, x0 + w1, y, size, "display", "#F3EEE2", a, track, "l")

def titles(c, t):
    Y = FH / 2
    # A
    reveal(c, "12,000 YEARS AGO", FW / 2, Y, 54, t, 1.2, 3.9, "display", track=0.3, drift=0.06)
    reveal(c, "someone made a trade.", FW / 2, Y, 64, t, 4.1, 7.0, "serif", "#F3EEE2", track=0.02, drift=0.02)
    # B: year counter + words
    if 7.5 <= t < 24.0:
        e = era_at(t); y = year_of(e); a = min(ph(t, 7.5, 8.2), 1 - ph(t, 23.4, 24))
        s = f"{-y:,} BCE" if y < 0 else f"{y} CE"
        ttext(c, s, FW - 120, FH - BAR - 50, 40, "mono", "#F2C14E", a, 0.05, "r")
        ttext(c, iso_era_name(e).upper(), FW - 120, FH - BAR - 98, 22, "semi", "#F3EEE2", a * 0.8, 0.3, "r")
        for word, t0 in (("MONEY.", 10.6), ("TRADE.", 13.0), ("MACHINES.", 16.0), ("NETWORKS.", 19.1), ("INTELLIGENCE.", 21.8)):
            reveal(c, word, FW / 2, Y, 120, t, t0, t0 + 1.9, "black", "#FFFFFF", track=0.16, drift=0.05, fade=0.25)
    # C
    reveal(c, "But how does it all", FW / 2, Y - 50, 72, t, 24.3, 27.3, "serif", track=0.01, drift=0.01)
    reveal(c, "actually work?", FW / 2, Y + 50, 72, t, 24.7, 27.3, "serif", "#F2C14E", track=0.01, drift=0.01)
    # D: episodes
    if VIG0 <= t < Q0:
        k = int((t - VIG0) // VIGD); t0 = VIG0 + k * VIGD; num, ttl, sub = EPISODES[k]
        x = 140; yb = FH - BAR - 70
        a = min(ph(t, t0 + 0.15, t0 + 0.55), 1 - ph(t, t0 + VIGD - 0.3, t0 + VIGD))
        rect(c, 0, yb - 190, FW * 0.62, 260, "#000000", 0.0)
        ttext(c, f"EPISODE {num}", x, yb - 120, 26, "semi", "#F2C14E", a, 0.35, "l")
        sz = 66 if len(ttl) < 32 else 54
        ttext(c, ttl, x + 20 * (1 - eout(ph(t, t0, t0 + 0.8))), yb - 58, sz, "display", "#FFFFFF", a, 0.0, "l")
        ttext(c, sub, x, yb + 4, 30, "serif", "#E6DCC8", a * 0.95, 0.01, "l")
        for i in range(7):
            rect(c, FW - 140 - (6 - i) * 34, yb - 4, 24, 6, "#F2C14E" if i == k else "#FFFFFF", a * (1 if i == k else 0.35))
    # E: questions
    if Q0 <= t < 57.5:
        k = int((t - Q0) // QD); t0 = Q0 + k * QD
        q = QUESTIONS[min(k, 3)]
        size = 76 if len(q) < 40 else 62
        reveal(c, q, FW / 2, Y, size, t, t0 + 0.05, t0 + QD - 0.02, "serif", "#FFFFFF", track=0.0, drift=0.01, fade=0.2)
    # G: signature
    reveal(c, "PRESENTING", FW / 2, Y, 34, t, 60.3, 62.0, "semi", "#F3EEE2", track=0.6, drift=0.15)
    if 62.0 <= t < 65.6:
        a = min(ph(t, 62.0, 62.4), 1 - ph(t, 65.1, 65.6)); g = eout(ph(t, 62.0, 64.5))
        logo(c, FW / 2, Y - 30, 118, a, 0.05 + 0.04 * g)
        ttext(c, "O R I G I N A L S", FW / 2, Y + 70, 34, "semi", "#F3EEE2", a * ph(t, 62.5, 63.1), 0.25 + 0.1 * g)
        lw = 180 * eout(ph(t, 62.6, 63.6))
        rect(c, FW / 2 - 300 - lw, Y + 68, lw, 2, "#E0313F", a); rect(c, FW / 2 + 300, Y + 68, lw, 2, "#E0313F", a)
    reveal(c, "Written, Directed & Screenplay by", FW / 2, Y - 40, 34, t, 65.8, 68.4, "serif", "#E6DCC8", track=0.02, drift=0.01)
    reveal(c, "SAI TEJA GAMALLA", FW / 2, Y + 30, 62, t, 66.1, 68.4, "display", "#FFFFFF", track=0.22, drift=0.05)
    reveal(c, "A JOURNEY THROUGH", FW / 2, Y - 50, 30, t, 68.6, 71.0, "semi", "#E6DCC8", track=0.4, drift=0.1)
    reveal(c, "OYO  ·  UBER  ·  OXFORD  ·  TIKTOK", FW / 2, Y + 25, 56, t, 68.9, 71.0, "display", "#F2C14E", track=0.12, drift=0.04)
    # H: season + signature line
    reveal(c, "SEASON 1", FW / 2, Y - 60, 32, t, 71.2, 74.4, "semi", "#F2C14E", track=0.5, drift=0.1)
    reveal(c, "Understanding How the World Works", FW / 2, Y + 15, 76, t, 71.5, 74.4, "serif", "#FFFFFF", track=0.0, drift=0.01)
    if t >= 74.6:
        a = ph(t, 74.6, 74.9) * (1 - ph(t, 79.4, 80))
        ttext(c, "LET'S GET TO BUSINESS.", FW / 2, Y - 40, 96, "black", "#FFFFFF", a, 0.08 + 0.03 * ph(t, 74.6, 80))
        ttext(c, "Learn.  Understand.  Question.", FW / 2, Y + 60, 34, "serif", "#E6DCC8", a * ph(t, 76.0, 76.6), 0.03)
        logo(c, FW / 2, FH - BAR - 60, 40, a * ph(t, 76.6, 77.2), 0.05)
        ttext(c, "COMING SOON", FW / 2, BAR + 50, 24, "semi", "#F2C14E", a * ph(t, 77.0, 77.6), 0.5)

ERA_LABELS = ["Wilderness", "First farms", "First cities", "Merchants & empires", "The corporation", "Industry", "Management", "Globalisation", "Digital", "Tomorrow"]
def iso_era_name(e): return ERA_LABELS[min(9, int(e + 0.25))]

def scrim(t):
    a = 0.0
    for t0, t1 in ((1.2, 3.9), (4.1, 7.0), (10.6, 12.5), (13.0, 14.9), (16.0, 17.9), (19.1, 21.0), (21.8, 23.7)):
        if t0 - 0.3 <= t <= t1 + 0.3: a = max(a, min(ph(t, t0 - 0.3, t0 + 0.1), 1 - ph(t, t1 - 0.1, t1 + 0.3)))
    return a

# ------------------------------------------------------------------ frame
def frame(t):
    wf = world_frame(t)
    arr = np.zeros((FH, FW, 4), np.uint8); arr[..., 3] = 255
    if wf is not None:
        rgb, dk = wf
        fade = 1.0
        # dip-to-black around hard cuts
        for tc in (24.0, VIG0, Q0, 57.5, 60.0, 71.0):
            if abs(t - tc) < 0.18: fade = min(fade, abs(t - tc) / 0.18)
        if t < 1.5: fade = min(fade, ph(t, 0.0, 1.5))
        if t > 79.0: fade = min(fade, 1 - ph(t, 79.0, 80.0))
        arr[..., :3] = (rgb.astype(np.float32) * dk * fade).astype(np.uint8)
    surf = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType)
    c = surf.getCanvas()
    sa = scrim(t)
    if sa > 0: rect(c, 0, 0, FW, FH, "#000000", 0.38 * sa)
    if VIG0 <= t < Q0:
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, FH), (0, FH - 520)], [col("#000000", 0.78), col("#000000", 0.0)]))
        c.drawRect(skia.Rect.MakeXYWH(0, FH - 520, FW, 520), p)
    titles(c, t)
    bar = BAR * eout(ph(t, 0.0, 1.0))
    rect(c, 0, 0, FW, bar, "#000000"); rect(c, 0, FH - bar, FW, bar, "#000000")
    return arr

# ------------------------------------------------------------------ score
def score():
    n = int(TOTAL * SR) + SR; out = np.zeros(n, np.float32); rng = np.random.default_rng(7)
    T = np.arange(n) / SR
    def put(sig, t0, g=1.0):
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
        s *= np.minimum(1, tt / 0.03)
        put(s / np.abs(s).max(), t0, g)
    def impact(t0, g=1.0):
        L = int(3.0 * SR); tt = np.arange(L) / SR
        fr = 30 + 60 * np.exp(-tt * 8); ph_ = 2 * np.pi * np.cumsum(fr) / SR
        sub = np.sin(ph_) * np.exp(-tt * 1.6)
        nz = lp(rng.standard_normal(L).astype(np.float32), 0.08) * np.exp(-tt * 9) * 2.5
        put((sub + nz).astype(np.float32), t0, g)
    def riser(t0, t1, g=0.5):
        L = int((t1 - t0) * SR); tt = np.arange(L) / SR; u = tt / tt[-1]
        nz = rng.standard_normal(L).astype(np.float32)
        bright = nz - lp(nz, 0.02 + 0.3 * float(1))  # high-passed
        tone = np.sin(2 * np.pi * np.cumsum(180 + 900 * u ** 2) / SR)
        s = (bright * 0.5 + tone * 0.25) * u ** 2.2
        put(s.astype(np.float32), t0, g)
    def whoosh(t0, g=0.35):
        L = int(0.8 * SR); tt = np.arange(L) / SR; nz = rng.standard_normal(L).astype(np.float32)
        s = lp(nz, 0.15) * np.sin(np.pi * tt / tt[-1]) ** 2
        put(s, t0 - 0.4, g)
    def tick(t0, g=0.25):
        L = int(0.05 * SR); nz = rng.standard_normal(L).astype(np.float32); s = (nz - lp(nz, 0.3)) * np.exp(-np.arange(L) / SR * 90)
        s += np.sin(2 * np.pi * 2400 * np.arange(L) / SR) * np.exp(-np.arange(L) / SR * 120) * 0.6
        put(s.astype(np.float32), t0, g)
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
    # A + B: drone and accelerating clock
    drone(0.0, 24.2, [A1, A1 * 1.5], 0.22)
    tt_ = 7.5; iv = 0.9
    while tt_ < 24.0:
        tick(tt_, 0.12 + 0.18 * ph(tt_, 7.5, 24)); iv = lerp(0.9, 0.16, ph(tt_, 7.5, 23.5)); tt_ += iv
    for t0 in (10.6, 13.0, 16.0, 19.1, 21.8): impact(t0, 0.35); piano(t0, 220.0 * [1, 1.189, 1.335, 1.498, 1.782][[10.6, 13.0, 16.0, 19.1, 21.8].index(t0)], 0.12)
    riser(21.0, 24.0, 0.35)
    braam(24.0, A1, 1.0); impact(24.0, 0.9)
    # D: pulse + piano arpeggios over 7 episodes
    drone(VIG0, Q0 + 0.5, [A1 * 0.75, A1 * 1.12], 0.14)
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
    # E: questions: faster ticks + riser
    drone(Q0, 57.6, [A1, A1 * 1.19], 0.18)
    for k in range(4): impact(Q0 + k * QD, 0.4); braam(Q0 + k * QD, A1 * [1, 0.89, 0.84, 0.75][k], 0.25, 2.0)
    tt_ = Q0
    while tt_ < 57.4: tick(tt_, 0.15); tt_ += lerp(0.5, 0.12, ph(tt_, Q0, 57.5))
    riser(54.5, 57.5, 0.5)
    impact(57.5, 1.0); braam(57.5, A1 * 0.75, 0.8)
    # G: signature
    piano(60.3, 110, 0.25, 4); piano(60.3, 220, 0.15, 4)
    braam(62.0, A1, 0.85); impact(62.0, 0.7)
    drone(62.0, 71.5, [A1, A1 * 1.5, A1 * 2], 0.16)
    piano(65.8, 329.6, 0.18); piano(66.1, 261.6, 0.14); piano(68.6, 293.7, 0.18); piano(68.9, 220, 0.14)
    # H
    drone(71.0, TOTAL, [A1 * 1.12, A1 * 1.68], 0.16)
    for j in range(8): piano(71.2 + j * 0.4, [261.6, 329.6, 392, 523.3][j % 4], 0.12)
    riser(72.0, 74.6, 0.55)
    braam(74.6, A1, 1.0); impact(74.6, 1.0)
    piano(76.6, 440, 0.15, 3.5); piano(76.6, 220, 0.12, 3.5)
    # reverb
    from scipy.signal import fftconvolve
    L = int(2.4 * SR); ir = (rng.standard_normal(L) * np.exp(-np.arange(L) / SR * 2.6)).astype(np.float32); ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(out, ir)[:n].astype(np.float32)
    mixd = out + wet * 0.35
    mixd /= np.abs(mixd).max() / 0.89
    e = int(TOTAL * SR); mixd[e - SR:e] *= np.linspace(1, 0, SR); mixd = mixd[:e]
    path = os.path.join(BUILD, "trailer_score.wav")
    st = np.stack([mixd, mixd], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
    return path

# ------------------------------------------------------------------ render
def render_chunk(args):
    f0, f1, path = args
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-threads", "1", path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1): pr.stdin.write(frame(f / FPS).tobytes())
    pr.stdin.close(); pr.wait(); return path

def main():
    if "--frame" in sys.argv:
        for T in [float(v) for v in sys.argv[sys.argv.index("--frame") + 1].split(",")]:
            Image.fromarray(frame(T)[..., :3]).save(os.path.join(BUILD, f"tf_{T:05.1f}.png"))
        return
    if "--audio" in sys.argv: print(score()); return
    import multiprocessing as mp
    audio = score()
    nf = int(TOTAL * FPS); k = 16
    b = np.linspace(0, nf, k + 1).astype(int)
    jobs = [(int(b[i]), int(b[i + 1]), os.path.join(BUILD, f"c_{i:02d}.mp4")) for i in range(k)]
    with mp.Pool(4) as pool: parts = pool.map(render_chunk, jobs, chunksize=1)
    lst = os.path.join(BUILD, "list.txt")
    with open(lst, "w") as fh:
        for p_ in parts: fh.write(f"file '{p_}'\n")
    final = os.path.join(OUT, "MINDematics_Originals_S1_Trailer.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", final], check=True)
    print("wrote", final)

if __name__ == "__main__":
    main()
