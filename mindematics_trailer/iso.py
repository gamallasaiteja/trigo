"""Mindematics World: an isometric pixel-art diorama that grows from wilderness (era 0) to a future city (era 9).

The world is drawn at low resolution (960x640 world pixels) with hard-edged PIL polygons, then cropped by a
camera and scaled up with nearest-neighbour so every world pixel stays a crisp square.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 26; TW = 32; TH = 16; OX = 480; OY = 150; CW, CH = 960, 640

def P(gx, gy, h=0.0):
    return (OX + (gx - gy) * TW / 2, OY + (gx + gy) * TH / 2 - h)

def hx(s): s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def mixc(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def rnd(*k): return random.Random(hash(k) & 0xFFFFFFFF).random()

PAL = {k: hx(v) for k, v in dict(
    grass="#6DAA44", grass2="#5E9A3A", grass3="#7FBE52", dirt="#8A5A3C", dirt2="#6B4430", stone="#6E6A72", stone2="#55525A",
    sand="#E3C88E", water="#2F7FB8", water2="#2569A0", foam="#BFE6F5", field="#D9B44A", field2="#B89130", fieldg="#8DBF4E",
    road="#9A8468", road2="#5C5A63", line="#E8DFC8", plaza="#C9BBA0", plaza2="#B7A88C",
    straw="#C9A55A", straw2="#A9853E", mud="#C98E5B", mud2="#A8713F", mud3="#8D5A30",
    brick="#A2442E", brick2="#7E3222", brick3="#5E2418", cream="#EFE3C6", cream2="#D3C3A0", cream3="#B4A280",
    glass="#4A6D8C", glass2="#36536E", glass3="#2A4258", steel="#8C9AA8", steel2="#6C7A88", steel3="#505C68",
    roofred="#B5473A", roofred2="#8E3328", roofblue="#4E6A92", green="#3E8E41", green2="#2E6E32", trunk="#5A3A24",
    win="#20283A", lit="#FFD77A", lit2="#FFB84D", led="#5CF2C9", ledb="#59B8FF", red="#E2453C", gold="#F2C14E",
    white="#F4F1E8", black="#15151B", skin="#E3B184", skin2="#A86F4C", solar="#25407A", solar2="#3A63B0").items()}

HOUSE_COLS = [("#C2553F", "#9A3F2E"), ("#E0A43A", "#B6802A"), ("#5F7FA8", "#465F80"), ("#7A9A58", "#5C7840"), ("#B07AA1", "#8A5C7E"), ("#D9CBB0", "#B3A486")]
HOUSE_COLS = [(hx(a), hx(b)) for a, b in HOUSE_COLS]

# ------------------------------------------------------------------ light
class Light:
    mult = (1.0, 1.0, 1.0); night = 0.0; dl = 1.0
L = Light()
NIGHT = (0.28, 0.32, 0.56); DUSK = (1.0, 0.74, 0.62); DAY = (1.0, 1.0, 1.0)

def set_light(dl):
    L.dl = dl
    if dl < 0.5: m = tuple(NIGHT[i] + (DUSK[i] - NIGHT[i]) * dl * 2 for i in range(3))
    else: m = tuple(DUSK[i] + (DAY[i] - DUSK[i]) * (dl - 0.5) * 2 for i in range(3))
    L.mult = m; L.night = clamp((0.55 - dl) / 0.4)

def sh(c, k=1.0):
    if isinstance(c, str): c = PAL[c]
    m = L.mult
    return (min(255, int(c[0] * m[0] * k)), min(255, int(c[1] * m[1] * k)), min(255, int(c[2] * m[2] * k)))

def em(c):  # emissive: ignores light
    return PAL[c] if isinstance(c, str) else c

# ------------------------------------------------------------------ geography
def coast(gx): return 19.5 + 1.2 * math.sin(gx * 0.55) + max(0, gx - 14) * 0.5
def is_water(gx, gy): return gy + 0.5 > coast(gx + 0.5)
def near_coast(gx, gy): return not is_water(gx, gy) and is_water(gx, gy + 1)

def road_kind(gx, gy, era):
    if is_water(gx, gy): return None
    main = (gx == 12) or (gy == 10)
    sec = (gx in (5, 19) or gy in (4, 16))
    if main and era >= 1.6: return "paved" if era >= 5 else "dirt"
    if sec and era >= 4.5:
        if reserved(gx, gy): return None
        return "paved" if era >= 5.5 else "dirt"
    return None

def rail(gx, gy, era): return gy == 9 and gx >= 13 and 5.0 <= era

SPECIAL = []  # (style, gx, gy, w, d, e0, e1, extra)
def special(style, gx, gy, w, d, e0, e1=99, **kw): SPECIAL.append(dict(style=style, gx=gx, gy=gy, w=w, d=d, e0=e0, e1=e1, **kw))

special("ziggurat", 1, 1, 3, 3, 2.0)
special("townhall", 15, 12, 3, 2, 4.2)
for (fx, fy) in ((14, 1), (17, 1), (21, 1), (14, 5), (21, 5)):
    special("factory", fx, fy, 2, 2, 5.0 + rnd(fx, fy) * 0.3, 7.7)
special("datacentre", 14, 1, 5, 2, 7.8)
special("office", 21, 1, 2, 2, 7.8, h=70)
special("office", 21, 5, 2, 2, 7.9, h=52)
special("office", 14, 5, 2, 2, 8.0, h=40)
special("shop", 9, 13, 2, 1, 6.2)
special("crane", 3, 0, 1, 1, 7.2, anchor="coast")
special("crane", 8, 0, 1, 1, 7.3, anchor="coast")

def plaza(gx, gy, era):
    if 15 <= gx <= 18 and 14 <= gy <= 15 and era >= 4.2: return True
    if 6 <= gx <= 8 and 13 <= gy <= 15 and era >= 2.0: return True
    return False

RES = set()
for s in SPECIAL:
    if s.get("anchor"): continue
    for i in range(s["w"]):
        for j in range(s["d"]): RES.add((s["gx"] + i, s["gy"] + j))
def reserved(gx, gy): return (gx, gy) in RES

def district(gx, gy):
    if gx < 12 and gy < 10: return 1
    if gx > 12 and gy < 9: return 2
    if gx < 12: return 3
    return 4

# ------------------------------------------------------------------ static plan of generic buildings
PLAN = []  # dict(style, gx, gy, e0, e1, h, col, seed)
def add(style, gx, gy, e0, e1=99, h=10, **kw): PLAN.append(dict(style=style, gx=gx, gy=gy, e0=e0, e1=e1, h=h, **kw))

for gx in range(N):
    for gy in range(N):
        if is_water(gx, gy) or reserved(gx, gy): continue
        if gx == 12 or gy == 10 or (gy == 9 and gx >= 13): continue
        sec = gx in (5, 19) or gy in (4, 16)
        r = rnd(gx, gy); r2 = rnd(gy, gx, 7); dq = district(gx, gy)
        col = int(r2 * len(HOUSE_COLS))
        dev = {1: 1.0, 2: 0.9, 3: 1.4, 4: 0.9}[dq]
        if r < 0.55: add("tree", gx, gy, -1, dev + r * 0.6, h=0, big=r2 > 0.5)
        if plaza(gx, gy, 9): continue
        if near_coast(gx, gy) and gx <= 11: continue  # docks
        sec_e = 4.5  # secondary roads arrive
        if dq == 1:
            if r < 0.45: add("hut", gx, gy, 1.0 + r, 2.4 if not sec else min(2.4, sec_e))
            if r < 0.8 and not sec: add("mud", gx, gy, 2.0 + r * 0.4, 4.2, h=9 + int(r2 * 6))
            if r < 0.85 and not sec: add("merchant", gx, gy, 4.0 + r * 0.3, 6.2, h=20 + int(r2 * 8), col=col)
            if r < 0.8 and not sec: add("office", gx, gy, 6.0 + r * 0.3, 7.6, h=26 + int(r2 * 22))
            if not sec:
                if r < 0.42: add("tower", gx, gy, 7.5 + r * 0.4, h=56 + int(r2 * 80))
                else: add("house", gx, gy, 7.5, col=col)
        elif dq == 2:
            if r < 0.3 and not sec: add("warehouse", gx, gy, 5.2 + r, 7.7, h=10)
            if r < 0.45 and not sec: add("office", gx, gy, 7.7 + r * 0.3, h=24 + int(r2 * 30))
            elif not sec: add("solar", gx, gy, 8.9 + r * 0.2)
        elif dq == 3:
            if r < 0.35: add("hut", gx, gy, 1.5 + r, 2.8)
            if r < 0.65 and not sec: add("mud", gx, gy, 2.2 + r * 0.6, 3.4 + r, h=8 + int(r2 * 5))
            if not sec and r < 0.85:
                if gy >= coast(gx) - 3.5: add("warehouse", gx, gy, 3.0 + r * 0.4, 5.6, h=12)
                else: add("merchant", gx, gy, 3.4 + r * 0.4, 5.8, h=18 + int(r2 * 8), col=col)
            if not sec and r < 0.85: add("brick", gx, gy, 5.4 + r * 0.4, 7.4, h=18 + int(r2 * 10))
            if not sec:
                if r < 0.22: add("tower", gx, gy, 7.7 + r * 0.4, h=50 + int(r2 * 60))
                elif r < 0.85: add("shopb", gx, gy, 7.3 + r * 0.3, h=14 + int(r2 * 8), col=col)
        else:
            if gx > 12 and gy > 10 and not sec:
                if r < 0.6: add("house", gx, gy, 4.3 + r * 0.6, 7.6 if r < 0.3 else 99, col=col)
                if r < 0.2 and gx >= 21: add("tower", gx, gy, 7.8 + r, h=44 + int(r2 * 50))
                elif r >= 0.6: add("tree", gx, gy, 4.6 + r * 0.3, h=0, big=True)

for (sx, sy) in ((6, 13), (8, 13), (6, 15), (8, 15), (7, 14)):
    add("stall", sx, sy, 2.1, 5.8, col=int(rnd(sx, sy) * 6))

def field(gx, gy, era):
    dq = district(gx, gy)
    if dq == 2 and 1.0 <= era < 5.0: return True
    if dq == 4 and 1.0 <= era < 4.2 and gy < 20: return True
    if dq == 1 and 1.2 <= era < 2.0: return rnd(gx, gy, 3) < 0.4
    return False

# ------------------------------------------------------------------ smooth-mode draw proxy
class SD:
    """Wraps ImageDraw: world coords -> supersampled viewport canvas (for the smooth style)."""
    def __init__(s, d, K, ox, oy): s.d, s.K, s.ox, s.oy = d, K, ox, oy
    def _p(s, x, y): return ((x - s.ox) * s.K, (y - s.oy) * s.K)
    def _pts(s, xy):
        if len(xy) and isinstance(xy[0], (tuple, list)): return [s._p(*p) for p in xy]
        return [s._p(xy[i], xy[i + 1]) for i in range(0, len(xy), 2)]
    def polygon(s, xy, fill=None): s.d.polygon(s._pts(xy), fill=fill)
    def line(s, xy, fill=None, width=1): s.d.line(s._pts(xy), fill=fill, width=max(1, int(round(width * s.K * 0.75))), joint="curve")
    def rectangle(s, b, fill=None):
        a = s._p(b[0], b[1]); c = s._p(b[2] + 1, b[3] + 1); s.d.rectangle([a[0], a[1], c[0] - 1, c[1] - 1], fill=fill)
    def ellipse(s, b, fill=None):
        a = s._p(b[0], b[1]); c = s._p(b[2], b[3]); s.d.ellipse([a[0], a[1], c[0], c[1]], fill=fill)
    def pieslice(s, b, st, en, fill=None):
        a = s._p(b[0], b[1]); c = s._p(b[2], b[3]); s.d.pieslice([a[0], a[1], c[0], c[1]], st, en, fill=fill)
    def point(s, xy, fill=None):
        for p in s._pts(xy) if not (len(xy) == 2 and not isinstance(xy[0], (tuple, list))) else [s._p(*xy)]:
            s.d.rectangle([p[0], p[1], p[0] + s.K - 1, p[1] + s.K - 1], fill=fill)

def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

SHV = (0.95, 0.42)  # screen offset of a shadow per unit height
def shadow_of(kind, o, era):
    """(footprint in grid coords, height in px) for the soft-shadow pass."""
    if kind == 0:
        st = o["style"]; g = grow(o, era)
        if g <= 0.05 or st == "solar": return None
        gx, gy = o["gx"], o["gy"]; h = o.get("h", 10) * g
        if st == "tree": return ("tree", gx, gy, 13 * g)
        ins = {"hut": 0.2, "mud": 0.12, "merchant": 0.15, "warehouse": 0.08, "brick": 0.1, "house": 0.15, "shopb": 0.1, "office": 0.1, "tower": 0.12, "stall": 0.2}.get(st, 0.12)
        hh = {"hut": 13 * g, "merchant": h + 7 * g, "warehouse": h + 5 * g, "house": 14 * g, "stall": 8 * g}.get(st, h)
        w = o.get("w", 1); dd = o.get("d", 1)
        return ((gx + ins, gy + ins, gx + w - ins, gy + dd - ins), hh)
    g = grow(o, era)
    if g <= 0.05: return None
    hh = {"ziggurat": 33, "townhall": 30, "factory": 16, "datacentre": 15, "shop": 12, "office": o.get("h", 50)}.get(o["style"], 12) * g
    return ((o["gx"] + 0.1, o["gy"] + 0.1, o["gx"] + o["w"] - 0.1, o["gy"] + o["d"] - 0.1), hh)

# ------------------------------------------------------------------ primitives
def ell(d, b, fill):
    x0, y0, x1, y1 = b
    if x1 - x0 < 1 or y1 - y0 < 1: return
    d.ellipse([x0, y0, x1, y1], fill=fill)

def tile_poly(gx, gy, h=0.0):
    return [P(gx, gy, h), P(gx + 1, gy, h), P(gx + 1, gy + 1, h), P(gx, gy + 1, h)]

def box(d, gx, gy, w, dd, h0, h, top, left, right):
    if h <= 0.2: return
    a, b, c, e = P(gx, gy, h0 + h), P(gx + w, gy, h0 + h), P(gx + w, gy + dd, h0 + h), P(gx, gy + dd, h0 + h)
    eb, cb, bb = P(gx, gy + dd, h0), P(gx + w, gy + dd, h0), P(gx + w, gy, h0)
    d.polygon([eb, cb, c, e], fill=left)
    d.polygon([cb, bb, b, c], fill=right)
    d.polygon([a, b, c, e], fill=top)

def face_pt(gx, gy, w, dd, side, u, z):
    if side == "L": p0, p1 = P(gx, gy + dd), P(gx + w, gy + dd)
    else: p0, p1 = P(gx + w, gy + dd), P(gx + w, gy)
    return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u - z)

def windows(d, gx, gy, w, dd, h0, h, seed, dark="win", litp=0.55, rowh=6, colw=5, glow=True, size=(1, 2)):
    for side in ("L", "R"):
        span = (w if side == "L" else dd) * 17.9
        nc = int((span - 3) // colw)
        if nc <= 0: continue
        for k in range(nc):
            u = (k + 0.7) / (nc + 0.4)
            z = h0 + 3
            row = 0
            while z + size[1] < h0 + h - 2:
                x, y = face_pt(gx, gy, w, dd, side, u, z + size[1])
                on = glow and L.night > 0.05 and rnd(seed, side, k, row) < litp * (0.4 + 0.6 * L.night)
                c = mixc(sh(dark), em("lit" if rnd(seed, k, row) < 0.7 else "lit2"), L.night) if on else sh(dark, 1.0 if side == "L" else 0.8)
                d.rectangle([x, y, x + size[0], y + size[1]], fill=c)
                z += rowh; row += 1

def pyramid(d, gx, gy, w, dd, h0, rh, c1, c2):
    cx, cy = P(gx + w / 2, gy + dd / 2, h0 + rh)
    d.polygon([P(gx, gy + dd, h0), P(gx + w, gy + dd, h0), (cx, cy)], fill=c1)
    d.polygon([P(gx + w, gy + dd, h0), P(gx + w, gy, h0), (cx, cy)], fill=c2)

def gable(d, gx, gy, w, dd, h0, rh, c1, c2):
    r0, r1 = P(gx, gy + dd / 2, h0 + rh), P(gx + w, gy + dd / 2, h0 + rh)
    d.polygon([P(gx, gy + dd, h0), P(gx + w, gy + dd, h0), r1, r0], fill=c1)
    d.polygon([P(gx + w, gy + dd, h0), P(gx + w, gy, h0), r1], fill=c2)

def tree(d, gx, gy, big=False, s=1.0, col=None):
    x, y = P(gx + 0.5, gy + 0.5)
    s *= 1.25 if big else 1.0
    g1, g2, g3 = sh(col or "green"), sh("green2"), sh("grass3", 1.05)
    d.rectangle([x - 1, y - 5 * s, x, y], fill=sh("trunk"))
    r = 5 * s
    ell(d, [x - r, y - 6 * s - r * 1.4, x + r, y - 6 * s + r * 0.5], fill=g2)
    ell(d, [x - r + 1, y - 6 * s - r * 1.5, x + r - 2, y - 6 * s + r * 0.1], fill=g1)
    ell(d, [x - r * 0.4, y - 6 * s - r * 1.4, x + r * 0.1, y - 6 * s - r * 0.8], fill=g3)

def person(d, x, y, col, t, ph=0.0):
    step = int((t * 6 + ph * 7)) % 2
    d.rectangle([x, y - 4, x + 1, y - 2], fill=sh(col))
    d.rectangle([x, y - 6, x + 1, y - 5], fill=sh("skin" if ph % 1 < 0.6 else "skin2"))
    d.point([(x + step, y - 1)], fill=sh("black"))

def car(d, gx, gy, col, axis):
    w, dd = (0.45, 0.28) if axis == "x" else (0.28, 0.45)
    box(d, gx - w / 2, gy - dd / 2, w, dd, 0, 3, sh(col, 1.15), sh(col), sh(col, 0.75))
    box(d, gx - w / 4, gy - dd / 4, w / 2, dd / 2, 3, 2, sh("glass", 1.3), sh("glass"), sh("glass", 0.8))
    if L.night > 0.3:
        x, y = P(gx + (w / 2 if axis == "x" else 0), gy + (0 if axis == "x" else dd / 2), 1)
        d.point([(x, y)], fill=em("lit"))

# ------------------------------------------------------------------ buildings
def grow(b, era):
    up = ease((era - b["e0"]) / 0.18); down = 1 - ease((era - b["e1"]) / 0.12)
    return up * down

def draw_building(d, b, era, t, fx):
    g = grow(b, era)
    if g <= 0.01: return
    st = b["style"]; gx, gy = b["gx"], b["gy"]; h = b.get("h", 10) * g; seed = (gx, gy, st)
    if st == "tree":
        tree(d, gx, gy, b.get("big"), g); return
    if st == "hut":
        box(d, gx + 0.25, gy + 0.25, 0.5, 0.5, 0, 6 * g, sh("mud"), sh("mud"), sh("mud2"))
        pyramid(d, gx + 0.15, gy + 0.15, 0.7, 0.7, 6 * g, 7 * g, sh("straw"), sh("straw2"))
        x, y = face_pt(gx + 0.25, gy + 0.25, 0.5, 0.5, "L", 0.5, 0); d.rectangle([x - 1, y - 4 * g, x, y], fill=sh("mud3"))
        if L.night > 0.3 and g > 0.9 and rnd(*seed) < 0.6: fx.append(("fire", x + 4, y + 2))
        return
    if st == "mud":
        k = 0.86 + rnd(gx, gy, 11) * 0.28
        box(d, gx + 0.12, gy + 0.12, 0.76, 0.76, 0, h, sh("mud", 1.12 * k), sh("mud", k), sh("mud2", k))
        x, y = face_pt(gx + 0.12, gy + 0.12, 0.76, 0.76, "L", 0.35, 0); d.rectangle([x, y - 5 * g, x + 1, y], fill=sh("mud3"))
        x, y = face_pt(gx + 0.12, gy + 0.12, 0.76, 0.76, "R", 0.6, h * 0.6); d.rectangle([x, y, x + 1, y + 1], fill=sh("mud3") if L.night < 0.4 else em("lit2"))
        d.line([P(gx + 0.12, gy + 0.88, h), P(gx + 0.88, gy + 0.88, h), P(gx + 0.88, gy + 0.12, h)], fill=sh("mud", 1.3 * k))
        rr = rnd(gx, gy, 5)
        if rr < 0.35: box(d, gx + 0.3, gy + 0.3, 0.25, 0.25, h, 3, sh("mud", 1.2 * k), sh("mud", k), sh("mud2", k))
        elif rr < 0.6:
            c1 = HOUSE_COLS[int(rr * 60) % 6][0]; d.polygon([P(gx + 0.4, gy + 0.4, h + 3), P(gx + 0.8, gy + 0.4, h + 3), P(gx + 0.8, gy + 0.8, h + 3), P(gx + 0.4, gy + 0.8, h + 3)], fill=sh(c1))
        elif rr < 0.75: item_pot = P(gx + 0.6, gy + 0.6, h); d.rectangle([item_pot[0] - 1, item_pot[1] - 3, item_pot[0] + 1, item_pot[1]], fill=sh("mud3"))
        return
    if st == "stall":
        c1, c2 = HOUSE_COLS[b.get("col", 0)]
        box(d, gx + 0.25, gy + 0.25, 0.5, 0.5, 0, 3 * g, sh("dirt", 1.2), sh("dirt"), sh("dirt2"))
        for k in range(4): x, y = P(gx + 0.25 + k * 0.15, gy + 0.3, 3 * g); d.rectangle([x, y - 2, x + 1, y], fill=sh(["gold", "red", "fieldg", "white"][k]))
        box(d, gx + 0.18, gy + 0.18, 0.64, 0.64, 7 * g, 1.5, sh(c1, 1.15), sh(c1), sh(c2))
        for k in range(2): x, y = face_pt(gx + 0.18, gy + 0.18, 0.64, 0.64, "L", 0.2 + k * 0.6, 0); d.line([(x, y), (x, y - 7 * g)], fill=sh("dirt2"))
        return
    if st == "merchant":
        c1, c2 = HOUSE_COLS[b.get("col", 0)]
        box(d, gx + 0.15, gy + 0.15, 0.7, 0.7, 0, h, sh(c1, 1.1), sh(c1), sh(c2))
        windows(d, gx + 0.15, gy + 0.15, 0.7, 0.7, 0, h, seed, "win", 0.6, 7, 5)
        gable(d, gx + 0.15, gy + 0.15, 0.7, 0.7, h, 7 * g, sh("roofred"), sh("roofred2"))
        return
    if st == "warehouse":
        box(d, gx + 0.08, gy + 0.08, 0.84, 0.84, 0, h, sh("dirt", 1.2), sh("dirt", 1.05), sh("dirt2"))
        gable(d, gx + 0.08, gy + 0.08, 0.84, 0.84, h, 5 * g, sh("stone", 1.1), sh("stone2"))
        x, y = face_pt(gx + 0.08, gy + 0.08, 0.84, 0.84, "L", 0.5, 0); d.rectangle([x - 2, y - 6 * g, x + 2, y], fill=sh("dirt2"))
        return
    if st == "brick":
        box(d, gx + 0.1, gy + 0.1, 0.8, 0.8, 0, h, sh("brick", 1.15), sh("brick"), sh("brick2"))
        windows(d, gx + 0.1, gy + 0.1, 0.8, 0.8, 0, h, seed, "win", 0.6, 6, 4)
        box(d, gx + 0.1, gy + 0.1, 0.8, 0.8, h, 1.5, sh("brick3", 1.3), sh("brick3"), sh("brick3", 0.8))
        return
    if st == "house":
        c1, c2 = HOUSE_COLS[b.get("col", 0)]
        box(d, gx + 0.18, gy + 0.18, 0.64, 0.64, 0, 8 * g, sh("cream", 1.05), sh("cream"), sh("cream2"))
        pyramid(d, gx + 0.1, gy + 0.1, 0.8, 0.8, 8 * g, 6 * g, sh(c1), sh(c2))
        x, y = face_pt(gx + 0.18, gy + 0.18, 0.64, 0.64, "L", 0.6, 3)
        d.rectangle([x, y, x + 1, y + 1], fill=em("lit") if L.night > 0.3 else sh("glass"))
        if era >= 8.9: fx.append(("solarroof", gx, gy))
        return
    if st == "shopb":
        c1, c2 = HOUSE_COLS[b.get("col", 0)]
        box(d, gx + 0.1, gy + 0.1, 0.8, 0.8, 0, h, sh("cream", 1.1), sh("cream"), sh("cream2"))
        box(d, gx + 0.1, gy + 0.1, 0.8, 0.8, 0, 6 * g, sh(c1, 1.1), sh("glass", 1.4) if L.night < 0.3 else em("lit"), sh(c2))
        windows(d, gx + 0.1, gy + 0.1, 0.8, 0.8, 7, h - 7, seed, "glass2", 0.7, 6, 4)
        if era >= 8.9: box(d, gx + 0.1, gy + 0.1, 0.8, 0.8, h, 1.5, sh("grass3"), sh("green"), sh("green2"))
        return
    if st == "office":
        w = b.get("w", 1) - 0.2; dd = b.get("d", 1) - 0.2
        box(d, gx + 0.1, gy + 0.1, w, dd, 0, h, sh("steel", 1.15), sh("steel"), sh("steel2"))
        windows(d, gx + 0.1, gy + 0.1, w, dd, 0, h, seed, "glass2", 0.65, 5, 4)
        if era >= 8.9: box(d, gx + 0.1, gy + 0.1, w, dd, h, 2, sh("grass3"), sh("green"), sh("green2"))
        return
    if st == "tower":
        box(d, gx + 0.12, gy + 0.12, 0.76, 0.76, 0, h, sh("glass", 1.35), sh("glass"), sh("glass2"))
        windows(d, gx + 0.12, gy + 0.12, 0.76, 0.76, 0, h, seed, "glass3", 0.7, 4, 3, size=(1, 1))
        # vertical light edge
        a, b_ = P(gx + 0.88, gy + 0.88, 0), P(gx + 0.88, gy + 0.88, h); d.line([a, b_], fill=sh("glass", 1.7))
        if h > 70:
            x, y = P(gx + 0.5, gy + 0.5, h); d.line([(x, y), (x, y - 8)], fill=sh("steel"))
            if int(t * 1.5 + gx) % 2 and g > 0.95: fx.append(("blink", x, y - 9))
        if era >= 8.9: box(d, gx + 0.12, gy + 0.12, 0.76, 0.76, h, 2, sh("grass3"), sh("green"), sh("green2")); tree(d, gx - 0.1, gy - 0.1 - h / 16 * 2 * 0, False, 0.5) if False else None
        return
    if st == "solar":
        g2 = ease((era - b["e0"]) / 0.18)
        if g2 <= 0: return
        for i in range(2):
            for j in range(2):
                q = tile_poly(gx + 0.1 + i * 0.42, gy + 0.1 + j * 0.42, 2)
                q = [(x, y) for x, y in [P(gx + 0.1 + i * 0.42, gy + 0.1 + j * 0.42, 2), P(gx + 0.48 + i * 0.42, gy + 0.1 + j * 0.42, 4), P(gx + 0.48 + i * 0.42, gy + 0.48 + j * 0.42, 4), P(gx + 0.1 + i * 0.42, gy + 0.48 + j * 0.42, 2)]]
                d.polygon(q, fill=sh("solar")); d.line([q[0], q[2]], fill=sh("solar2"))
        return

def draw_special(d, s, era, t, fx):
    g = grow(s, era)
    if g <= 0.01: return
    st = s["style"]; gx, gy, w, dd = s["gx"], s["gy"], s["w"], s["d"]
    if st == "ziggurat":
        for k in range(3):
            m = k * 0.45
            box(d, gx + m, gy + m, w - 2 * m, dd - 2 * m, k * 9 * g, 9 * g, sh("mud", 1.15), sh("mud"), sh("mud2"))
        x, y = face_pt(gx, gy, w, dd, "L", 0.5, 0)
        for k in range(9): d.rectangle([x - 2, y - k * 3 - 3, x + 2, y - k * 3 - 2], fill=sh("mud3"))
        box(d, gx + 1.2, gy + 1.2, 0.6, 0.6, 27 * g, 6 * g, sh("cream"), sh("cream2"), sh("cream3"))
        return
    if st == "townhall":
        box(d, gx, gy, w, dd, 0, 3 * g, sh("stone", 1.4), sh("stone", 1.2), sh("stone"))
        box(d, gx + 0.15, gy + 0.15, w - 0.3, dd - 0.3, 3 * g, 16 * g, sh("cream", 1.1), sh("cream"), sh("cream2"))
        for k in range(7):
            x, y = face_pt(gx + 0.15, gy + 0.15, w - 0.3, dd - 0.3, "L", (k + 0.5) / 7, 3 * g)
            d.rectangle([x, y - 13 * g, x + 1, y], fill=sh("white"))
        gable(d, gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, 19 * g, 6 * g, sh("cream2"), sh("cream3"))
        cx, cy = P(gx + w / 2, gy + dd / 2, 24 * g)
        d.rectangle([cx - 8, cy - 4, cx + 8, cy + 4], fill=sh("cream"))
        d.pieslice([cx - 9, cy - 14, cx + 9, cy + 4], 180, 360, fill=sh("roofblue", 1.2)); d.pieslice([cx - 9, cy - 14, cx + 9, cy + 4], 270, 360, fill=sh("roofblue"))
        d.line([(cx, cy - 13), (cx, cy - 24)], fill=sh("steel3"))
        wave = int(t * 4) % 2
        d.polygon([(cx, cy - 24), (cx + 7, cy - 23 + wave), (cx, cy - 20)], fill=sh("red"))
        if L.night > 0.3:
            for k in range(3):
                x, y = face_pt(gx + 0.15, gy + 0.15, w - 0.3, dd - 0.3, "R", (k + 0.5) / 3, 9 * g); d.rectangle([x, y, x + 1, y + 3], fill=em("lit"))
        return
    if st == "factory":
        box(d, gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, 0, 14 * g, sh("brick", 1.15), sh("brick"), sh("brick2"))
        for k in range(3):
            o = 0.1 + k * (w - 0.2) / 3
            d.polygon([P(gx + o, gy + dd - 0.1, 14 * g), P(gx + o + (w - 0.2) / 3, gy + dd - 0.1, 14 * g), P(gx + o + (w - 0.2) / 3, gy + 0.1, 14 * g),
                       P(gx + o + (w - 0.2) / 3, gy + 0.1, 20 * g), P(gx + o + (w - 0.2) / 3, gy + dd - 0.1, 20 * g)], fill=sh("brick3", 1.2))
        windows(d, gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, 0, 12 * g, (gx, gy), "win", 0.8, 6, 5)
        box(d, gx + 1.3, gy + 0.25, 0.3, 0.3, 14 * g, 26 * g, sh("brick3", 1.3), sh("brick3"), sh("brick3", 0.75))
        if g > 0.9:
            x, y = P(gx + 1.45, gy + 0.4, 40 * g); fx.append(("smoke", x, y, gx * 3 + gy))
        return
    if st == "datacentre":
        box(d, gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, 0, 12 * g, sh("steel3", 1.3), sh("steel3"), sh("steel3", 0.75))
        for k in range(int((w - 0.2) * 6)):
            for r_ in range(2):
                x, y = face_pt(gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, "L", (k + 0.5) / ((w - 0.2) * 6), 3 + r_ * 4)
                on = rnd(k, r_, int(t * 6) // 1 + k) < 0.55
                d.point([(x, y)], fill=em("led" if (k + r_) % 3 else "ledb") if on else sh("win"))
        for k in range(4): box(d, gx + 0.5 + k * 1.1, gy + 0.6, 0.6, 0.6, 12 * g, 3 * g, sh("steel", 1.2), sh("steel"), sh("steel2"))
        return
    if st == "office":
        draw_building(d, dict(style="office", gx=gx, gy=gy, w=w, d=dd, h=s.get("h", 50), e0=s["e0"], e1=s["e1"]), era, t, fx); return
    if st == "shop":
        box(d, gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, 0, 12 * g, sh("cream", 1.1), sh("cream"), sh("cream2"))
        box(d, gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, 0, 7 * g, sh("cream"), em("lit") if L.night > 0.3 else sh("glass", 1.4), sh("cream2"))
        for k in range(8):
            x, y = face_pt(gx + 0.1, gy + 0.1, w - 0.2, dd - 0.2, "L", (k + 0.5) / 8, 8 * g)
            d.rectangle([x - 2, y - 2, x + 2, y + 1], fill=sh("red" if k % 2 else "white"))
        x, y = P(gx + w / 2, gy + dd / 2, 12 * g); d.rectangle([x - 8, y - 9, x + 8, y - 3], fill=sh("gold"))
        return

def draw_crane(d, x, y, t, s=1.0):
    c, c2 = sh("gold"), sh("gold", 0.75)
    d.line([(x - 4, y), (x - 4, y - 46)], fill=c, width=2); d.line([(x + 4, y + 2), (x + 4, y - 44)], fill=c2, width=2)
    d.line([(x - 22, y - 46), (x + 26, y - 34)], fill=c, width=2)
    tx = x - 16 + (math.sin(t * 0.7) + 1) * 18; ty = y - 40 + (math.sin(t * 0.7) + 1) * 6
    ly = y - 30 + 10 * math.sin(t * 1.4)
    d.line([(tx, ty), (tx, ly)], fill=sh("black"))
    d.rectangle([tx - 5, ly, tx + 5, ly + 4], fill=sh(HOUSE_COLS[int(t * 0.2) % 6][0]))

def sail_ship(d, x, y, t, s=1.0, flag="red"):
    bob = round(math.sin(t * 2 + x) * 0.8)
    y += bob
    d.polygon([(x - 12 * s, y - 3 * s), (x + 12 * s, y - 3 * s), (x + 8 * s, y + 2 * s), (x - 9 * s, y + 2 * s)], fill=sh("dirt"))
    d.line([(x - 10 * s, y - 3 * s), (x + 10 * s, y - 3 * s)], fill=sh("dirt2"))
    for k, (mx, mh) in enumerate(((-4, 18), (4, 22))):
        d.line([(x + mx * s, y - 3 * s), (x + mx * s, y - mh * s)], fill=sh("dirt2"))
        d.rectangle([x + (mx - 4) * s, y - (mh - 2) * s, x + (mx + 3) * s, y - (mh - 9) * s], fill=sh("white"))
        d.rectangle([x + (mx - 4) * s, y - (mh - 11) * s, x + (mx + 3) * s, y - (mh - 16) * s], fill=sh("cream2"))
    d.point([(x + 4 * s + 1, y - 23 * s)], fill=sh(flag))

def container_ship(d, x, y, t):
    bob = round(math.sin(t * 1.5) * 0.6); y += bob
    d.polygon([(x - 48, y - 6), (x + 50, y - 6), (x + 42, y + 3), (x - 44, y + 3)], fill=sh("black", 1.6))
    d.line([(x - 48, y - 1), (x + 46, y - 1)], fill=sh("red"))
    for k in range(13):
        for r_ in range(1 + (k * 7) % 3):
            d.rectangle([x - 40 + k * 6, y - 10 - r_ * 4, x - 35 + k * 6, y - 7 - r_ * 4], fill=sh(HOUSE_COLS[(k + r_ * 2) % 6][0]))
    d.rectangle([x + 38, y - 18, x + 44, y - 6], fill=sh("white")); d.point([(x + 40, y - 15)], fill=em("lit") if L.night > 0.3 else sh("glass"))

# ------------------------------------------------------------------ sky
def sky(img, d, dl, t, stars=True, view=None):
    top = mixc(hx("#0B1026"), hx("#7EC8F0"), ease(dl)); bot = mixc(hx("#2A2550"), hx("#E8F4F8"), ease(dl))
    if 0.25 < dl < 0.75:
        k = 1 - abs(dl - 0.5) / 0.25; bot = mixc(bot, hx("#F3A56B"), k * 0.8); top = mixc(top, hx("#6A5C9A"), k * 0.4)
    W_, H_ = img.size
    y0, y1 = (0, CH) if view is None else (view[1], view[3])
    a = np.clip(np.linspace(y0, y1, H_) / CH, 0, 1)[:, None]
    arr = (np.array(top)[None, None, :] * (1 - a[..., None]) + np.array(bot)[None, None, :] * a[..., None])
    arr = np.repeat(arr, W_, axis=1).astype(np.uint8)
    img.paste(Image.fromarray(arr.reshape(H_, W_, 3)))
    if stars and dl < 0.45:
        k = (0.45 - dl) / 0.45
        for i in range(160):
            r = random.Random(i); x, y = r.uniform(0, CW), r.uniform(0, CH * 0.75)
            if (math.sin(t * 2 + i) + 1) / 2 * k > 0.3: d.point([(x, y)], fill=(255, 255, 230))

def clouds(d, t, dl, front=False):
    for i in range(7 if not front else 3):
        r = random.Random(i + (50 if front else 0))
        x = (r.uniform(0, CW + 200) + t * (6 + r.uniform(0, 6)) * (2 if front else 1)) % (CW + 200) - 100
        y = r.uniform(30, 220) if not front else r.uniform(10, 120)
        s = r.uniform(0.8, 1.6) * (1.6 if front else 1.0)
        c1 = mixc(hx("#3A3F6A"), hx("#FFFFFF"), ease(dl)); c2 = mixc(hx("#2B2F55"), hx("#D9E8F2"), ease(dl))
        if 0.25 < dl < 0.75: c1 = mixc(c1, hx("#FFC9A0"), 0.5); c2 = mixc(c2, hx("#D88A7A"), 0.4)
        for k in range(4):
            dx = (k - 1.5) * 9 * s; rr = (7 + 3 * (k % 2 == 1)) * s
            ell(d, [x + dx - rr, y - rr, x + dx + rr, y + rr * 0.6], fill=c2)
        for k in range(3):
            dx = (k - 1) * 9 * s; rr = (6 + 3 * (k == 1)) * s
            ell(d, [x + dx - rr, y - rr - 2, x + dx + rr, y + rr * 0.3 - 2], fill=c1)

# ------------------------------------------------------------------ world
def walkers(era, t):
    """people / carts / cars moving along roads."""
    out = []
    n = int(6 + era * 7)
    for i in range(n):
        r = random.Random(i)
        axis = "x" if r.random() < 0.5 else "y"
        if era < 1.6:
            gx0, gy0 = r.uniform(2, 22), r.uniform(2, 16); sp = r.uniform(0.15, 0.4) * (1 if r.random() < .5 else -1)
            p = (t * sp + r.random() * 10) % 4 - 2
            gx, gy = (gx0 + p, gy0) if axis == "x" else (gx0, gy0 + p)
            if is_water(int(gx), int(gy)): continue
            out.append(("p", gx, gy, i))
            continue
        lane = 0.3 if r.random() < 0.5 else 0.7
        sp = r.uniform(0.25, 0.6) * (1 if r.random() < 0.5 else -1)
        if axis == "x":
            road_y = 10 if r.random() < 0.6 or era < 4.5 else r.choice([4, 16])
            span = 25; gx = (r.random() * span + t * sp) % span; gy = road_y + lane
            if is_water(int(gx), int(gy)): continue
        else:
            road_x = 12 if r.random() < 0.6 or era < 4.5 else r.choice([5, 19])
            span = coast(road_x) - 0.6; gy = (r.random() * span + t * sp) % span; gx = road_x + lane
        is_car = era >= 6 and r.random() < 0.45
        out.append(("c" if is_car else "p", gx, gy, i, axis))
    return out

def render_world(era, t, dl, focus=None, extra=None, view=None, K=1, post=None):
    """Pixel style: the full 960x640 world. Smooth style (view+K): only the viewport, supersampled K times."""
    set_light(dl)
    smooth = view is not None
    if smooth:
        img = Image.new("RGB", (int((view[2] - view[0]) * K), int((view[3] - view[1]) * K))); d = SD(ImageDraw.Draw(img), K, view[0], view[1])
    else:
        img = Image.new("RGB", (CW, CH)); d = ImageDraw.Draw(img)
    sky(img, d, dl, t, view=view)
    clouds(d, t, dl)
    # slab under the board
    SL = 46
    for gx in range(N):
        top = P(gx, N); top2 = P(gx + 1, N)
        wet = is_water(gx, N - 1)
        c = "water" if wet else "grass"
        d.polygon([top, top2, (top2[0], top2[1] + 3), (top[0], top[1] + 3)], fill=sh(c, 0.85))
        d.polygon([(top[0], top[1] + 3), (top2[0], top2[1] + 3), (top2[0], top2[1] + 18), (top[0], top[1] + 18)], fill=sh("water2" if wet else "dirt", 0.95))
        d.polygon([(top[0], top[1] + 18), (top2[0], top2[1] + 18), (top2[0], top2[1] + SL), (top[0], top[1] + SL)], fill=sh("stone"))
    for gy in range(N):
        top = P(N, gy); top2 = P(N, gy + 1)
        wet = is_water(N - 1, gy)
        c = "water" if wet else "grass"
        d.polygon([top, top2, (top2[0], top2[1] + 3), (top[0], top[1] + 3)], fill=sh(c, 0.7))
        d.polygon([(top[0], top[1] + 3), (top2[0], top2[1] + 3), (top2[0], top2[1] + 18), (top[0], top[1] + 18)], fill=sh("water2" if wet else "dirt2", 0.85))
        d.polygon([(top[0], top[1] + 18), (top2[0], top2[1] + 18), (top2[0], top2[1] + SL), (top[0], top[1] + SL)], fill=sh("stone2"))
    for k in range(0, SL, 7):  # strata lines
        d.line([(P(0, N)[0], P(0, N)[1] + 18 + k), (P(N, N)[0], P(N, N)[1] + 18 + k)], fill=sh("stone2", 0.95))
    # ground tiles
    future = era >= 8.9
    for s_ in range(2 * N - 1):
        for gx in range(max(0, s_ - N + 1), min(N, s_ + 1)):
            gy = s_ - gx
            q = tile_poly(gx, gy)
            if is_water(gx, gy):
                d.polygon(q, fill=sh("water"))
                if (gx * 7 + gy * 13 + int(t * 3)) % 7 == 0:
                    x, y = P(gx + 0.5, gy + 0.5); d.line([(x - 3, y), (x + 1, y)], fill=sh("foam", 0.9))
                if not is_water(gx, gy - 1): d.line([q[0], q[1]], fill=sh("foam"))
                continue
            rk = road_kind(gx, gy, era)
            if rail(gx, gy, era):
                d.polygon(q, fill=sh("plaza2"))
                for k in range(4):
                    a, b = P(gx + k / 4 + 0.1, gy + 0.2), P(gx + k / 4 + 0.1, gy + 0.8); d.line([a, b], fill=sh("dirt2"))
                d.line([P(gx, gy + 0.35), P(gx + 1, gy + 0.35)], fill=sh("steel")); d.line([P(gx, gy + 0.65), P(gx + 1, gy + 0.65)], fill=sh("steel"))
            elif rk:
                d.polygon(q, fill=sh("road2" if rk == "paved" else "road"))
                if rk == "paved" and (gx + gy) % 2 == 0:
                    if gx in (5, 12, 19): d.line([P(gx + 0.5, gy + 0.3), P(gx + 0.5, gy + 0.7)], fill=sh("line"))
                    else: d.line([P(gx + 0.3, gy + 0.5), P(gx + 0.7, gy + 0.5)], fill=sh("line"))
            elif plaza(gx, gy, era):
                d.polygon(q, fill=sh("plaza" if (gx + gy) % 2 else "plaza2"))
            elif field(gx, gy, era):
                ripe = (math.sin(era * 6 + t * 0.3) + 1) / 2
                d.polygon(q, fill=sh(mixc(PAL["fieldg"], PAL["field"], ripe)))
                for k in range(1, 4): d.line([P(gx + k / 4, gy + 0.05), P(gx + k / 4, gy + 0.95)], fill=sh("field2"))
            elif near_coast(gx, gy) and gx <= 11 and era >= 3:
                if era >= 7: d.polygon(q, fill=sh("road2", 1.1)); d.line([q[3], q[2]], fill=sh("gold"))
                else:
                    d.polygon(q, fill=sh("dirt", 1.1))
                    for k in range(1, 4): d.line([P(gx + k / 4, gy), P(gx + k / 4, gy + 1)], fill=sh("dirt2"))
            else:
                near_sand = is_water(gx, gy + 1) or is_water(gx + 1, gy)
                base = "sand" if near_sand and era < 3 else ("grass2" if (gx + gy) % 2 else "grass")
                if future and not near_sand: base = "grass3" if (gx + gy) % 2 else "grass"
                d.polygon(q, fill=sh(base))
    # soft shadows (smooth style)
    if smooth:
        mask = Image.new("L", img.size, 0); md = SD(ImageDraw.Draw(mask), K, view[0], view[1])
        for b in PLAN:
            if b["e0"] <= era <= b["e1"] + 0.1:
                sd_ = shadow_of(0, b, era)
                if sd_ and sd_[0] == "tree":
                    _, gx, gy, h = sd_; x, y = P(gx + 0.5, gy + 0.5)
                    md.ellipse([x - 4 + h * SHV[0] * 0.5, y - 2 + h * SHV[1] * 0.3, x + 6 + h * SHV[0] * 0.8, y + 3 + h * SHV[1] * 0.6], fill=150)
                elif sd_: _shadow(md, *sd_)
        for s_ in SPECIAL:
            if not s_.get("anchor") and s_["e0"] <= era <= s_["e1"] + 0.1:
                sd_ = shadow_of(1, s_, era)
                if sd_: _shadow(md, *sd_)
        mask = mask.filter(ImageFilter.GaussianBlur(K * 1.6))
        a = np.asarray(img, dtype=np.float32); m = np.asarray(mask, dtype=np.float32)[..., None] / 255.0
        tint = np.array([0.55, 0.58, 0.72], np.float32) if L.night < 0.5 else np.array([0.62, 0.64, 0.78], np.float32)
        img = Image.fromarray((a * (1 - m * (1 - tint))).astype(np.uint8)); d = SD(ImageDraw.Draw(img), K, view[0], view[1])
    # objects in painter order
    fx = []
    objs = []
    for b in PLAN:
        if b["e0"] - 0.2 <= era <= b["e1"] + 0.15: objs.append((b["gx"] + b["gy"] + 1.0, 0, b))
    for s in SPECIAL:
        if s.get("anchor"): continue
        if s["e0"] - 0.2 <= era <= s["e1"] + 0.15: objs.append((s["gx"] + s["w"] - 1 + s["gy"] + s["d"] - 1 + 1.0, 1, s))
    for w_ in walkers(era, t):
        objs.append((w_[1] + w_[2] + 0.01, 2, w_))
    if extra:
        for e in extra: objs.append(e)
    objs.sort(key=lambda o: o[0])
    for _, kind, o in objs:
        if kind == 0: draw_building(d, o, era, t, fx)
        elif kind == 1: draw_special(d, o, era, t, fx)
        elif kind == 2:
            if o[0] == "p":
                x, y = P(o[1], o[2]); col = HOUSE_COLS[o[3] % 6][0] if era >= 3 else ("dirt" if o[3] % 2 else "straw2")
                person(d, x, y, col, t, o[3] * 0.37)
            else:
                car(d, o[1], o[2], HOUSE_COLS[o[3] % 6][0], o[4])
        elif kind == 3: o(d, era, t, fx)
    # train
    if era >= 5.0:
        q = (t * 0.12) % 1.6 - 0.3
        for k in range(4):
            gx = 13 + (q * 14) - k * 0.95
            if 13 <= gx <= 25.2:
                col = "black" if k == 0 else HOUSE_COLS[k][0]
                box(d, gx, 9.3, 0.85, 0.4, 1, 5, sh(col, 1.2), sh(col), sh(col, 0.75))
                if k == 0 and era < 7: x, y = P(gx + 0.6, 9.5, 8); fx.append(("smoke", x, y, 99))
    # ships + port
    if 3.0 <= era < 7.2:
        for k in range(2):
            x, y = P(3.5 + k * 4 + math.sin(t * 0.2 + k) * 1.5, coast(4 + k * 4) + 1.4 + k * 0.8)
            sail_ship(d, x, y, t, 1.0, ["red", "gold"][k])
    if era >= 7.2:
        x, y = P(6 + math.sin(t * 0.1) * 0.5, coast(6) + 2.0); container_ship(d, x, y, t)
        for s in SPECIAL:
            if s["style"] == "crane" and grow(s, era) > 0.05:
                x, y = P(s["gx"] + 0.5, coast(s["gx"]) - 0.5); draw_crane(d, x, y, t)
        for k in range(5):
            gx = 1.5 + k * 2
            for r_ in range(1 + k % 3):
                box(d, gx, coast(gx) - 1.4, 0.9, 0.35, r_ * 3, 3, sh(HOUSE_COLS[(k + r_) % 6][0], 1.15), sh(HOUSE_COLS[(k + r_) % 6][0]), sh(HOUSE_COLS[(k + r_) % 6][1]))
    if future:  # wind turbines on the right edge
        for k in range(3):
            x, y = P(23.5, 12 + k * 3.5)
            d.line([(x, y), (x, y - 40)], fill=sh("white")); a0 = t * 2.4 + k
            for j in range(3):
                a = a0 + j * 2.094; d.line([(x, y - 40), (x + math.cos(a) * 14, y - 40 + math.sin(a) * 14)], fill=sh("white"), width=2)
    # effects
    for f in fx:
        if f[0] == "smoke":
            x, y, sd = f[1], f[2], f[3]
            for k in range(6):
                q = ((t * 0.5 + k / 6 + sd * 0.13) % 1)
                r = 2 + q * 6
                c = mixc(sh("stone", 1.5), sh("stone", 1.1), q)
                ell(d, [x + q * 14 - r, y - q * 30 - r, x + q * 14 + r, y - q * 30 + r], fill=c)
        elif f[0] == "fire":
            x, y = f[1], f[2]; fl = int(t * 10) % 2
            d.rectangle([x, y - 2 - fl, x + 1, y], fill=em("lit2")); d.point([(x, y - 3 - fl)], fill=em("lit"))
        elif f[0] == "blink":
            d.rectangle([f[1] - 1, f[2] - 1, f[1], f[2]], fill=em("red"))
    if post: post(d, t)
    clouds(d, t * 1.5, dl, front=True)
    return img

def _shadow(md, fp, h):
    x0, y0, x1, y1 = fp
    base = [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
    top = [(x + h * SHV[0], y + h * SHV[1]) for x, y in base]
    md.polygon(hull(base + top), fill=150)

# ------------------------------------------------------------------ camera + post
FW, FH = 1920, 1080
_vig = None
def vignette_arr():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:FH, 0:FW]
        r = np.sqrt(((x - FW / 2) / (FW / 2)) ** 2 + ((y - FH / 2) / (FH / 2)) ** 2)
        _vig = (1 - 0.38 * np.clip(r - 0.45, 0, 1) ** 1.6).astype(np.float32)[..., None]
    return _vig

def view_box(cx, cy, z, margin=0.0):
    w, h = 480 / z, 270 / z
    return (cx - w / 2 - margin, cy - h / 2 - margin, cx + w / 2 + margin, cy + h / 2 + margin)

_tilt = None
def shoot_smooth(img, bloom=0.4, tilt=1.0):
    global _tilt
    im = img.resize((FW, FH), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32)
    if tilt > 0:
        if _tilt is None:
            y = np.arange(FH)[:, None, None]; _tilt = np.clip((np.abs(y - FH * 0.55) - 200) / 300, 0, 1).astype(np.float32)
        b = np.asarray(im.filter(ImageFilter.GaussianBlur(7)), dtype=np.float32)
        a = a + (b - a) * _tilt * tilt
    bloom *= 0.12 + 0.88 * L.night
    if bloom > 0:
        small = im.resize((240, 135), Image.BILINEAR); sm = np.asarray(small, dtype=np.float32)
        lum = sm.max(axis=2, keepdims=True); br = sm * np.clip((lum - 170) / 85, 0, 1)
        bb = Image.fromarray(br.astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)).resize((FW, FH), Image.BILINEAR)
        a = a + np.asarray(bb, dtype=np.float32) * bloom
    # gentle filmic grade: lifted shadows, warm highlights
    a = a / 255.0
    a = 0.04 + a * 0.96
    a = a * np.array([1.03, 1.0, 0.96], np.float32)
    a *= vignette_arr()
    return np.clip(a * 255, 0, 255).astype(np.uint8)

def shoot(world, cx, cy, z, bloom=0.55):
    """Crop the world around (cx, cy) at zoom z (z=1 -> 480x270 world px on screen) and upscale crisp."""
    w, h = 480 / z, 270 / z
    box_ = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    big = np.asarray(world.resize((FW, FH), Image.NEAREST, box=box_), dtype=np.float32)
    bloom *= 0.12 + 0.88 * L.night
    if bloom > 0:
        small = np.asarray(world.resize((240, 135), Image.BILINEAR, box=box_), dtype=np.float32)
        lum = small.max(axis=2, keepdims=True)
        bright = small * np.clip((lum - 170) / 85, 0, 1)
        b = Image.fromarray(bright.astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)).resize((FW, FH), Image.BILINEAR)
        big = big + np.asarray(b, dtype=np.float32) * bloom
    big *= vignette_arr()
    return np.clip(big, 0, 255).astype(np.uint8)
