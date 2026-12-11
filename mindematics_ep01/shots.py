# Line-by-line storytelling shots. Exec'd inside build.py's namespace (uses its helpers).
# Each narration line gets its own shot; shots key their action to word timestamps.

# ------------------------------------------------------------------ actor kit
PALS = {
    "farmer": dict(skin=SKIN[1], hair=(60, 40, 25), shirt=(170, 150, 90), pants=(110, 80, 50)),
    "maker": dict(skin=SKIN[2], hair=(30, 25, 20), shirt=(90, 100, 120), pants=(60, 55, 50)),
    "weaver": dict(skin=SKIN[0], hair=(120, 60, 30), shirt=(150, 60, 70), pants=(90, 60, 60)),
    "potter": dict(skin=SKIN[3], hair=(20, 20, 20), shirt=(190, 120, 70), pants=(100, 70, 50)),
    "builder": dict(skin=SKIN[1], hair=(40, 30, 20), shirt=(120, 130, 70), pants=(80, 70, 55)),
    "scribe": dict(skin=SKIN[2], hair=(15, 15, 15), shirt=(225, 215, 190), pants=(200, 190, 165)),
    "modern": dict(skin=SKIN[0], hair=(70, 45, 30), shirt=(60, 110, 160), pants=(40, 45, 60)),
    "hunter": dict(skin=SKIN[2], hair=(40, 30, 20), shirt=(130, 95, 60), pants=(110, 80, 50)),
}
PAL_LIST = list(PALS.values())

def actor(d, x, y, k, pal, pose="stand", t=0.0, face=1, prop=None, bob=True):
    """Pixel person: feet at (x, y), k pixels per grid cell. Returns hand position."""
    x = int(x); y = int(y)
    if bob and pose in ("stand", "give"): y -= int(abs(math.sin(t * 2.2)) * 0.6 * k) if pose == "cheer" else 0
    def R(g0, y0, g1, y1, c):
        a_, b_ = (g0, g1) if face == 1 else (-g1, -g0)
        d.rectangle([x + a_ * k, y + y0 * k, x + (b_ + 1) * k - 1, y + (y1 + 1) * k - 1], fill=c)
    sk, hr, sh, pa = pal["skin"], pal["hair"], pal["shirt"], pal["pants"]
    sl = lerpc(sh, (0, 0, 0), 0.25); dark = (35, 28, 24)
    up = math.sin(t * 7) > 0
    if pose == "cheer": y -= int((math.sin(t * 9) > 0) * k)
    # legs
    walk = pose == "walk" and int(t * 6) % 2
    R(-1, -5, -1, -3, pa); R(1, -5, 1, -3, pa)
    if walk: R(-2, -2, -2, -1, pa); R(2, -2, 2, -1, pa); R(-2, 0, -2, 0, dark); R(2, 0, 2, 0, dark)
    else: R(-1, -2, -1, -1, pa); R(1, -2, 1, -1, pa); R(-1, 0, -1, 0, dark); R(1, 0, 1, 0, dark)
    # torso + head
    R(-1, -11, 1, -6, sh); R(0, -6, 0, -6, pa)
    R(-1, -14, 1, -12, sk); R(-1, -15, 1, -15, hr); R(-1, -14, -1, -13, hr)
    R(1, -13, 1, -13, dark)
    # arms
    hand = None
    if pose == "work":
        R(-2, -11, -2, -8, sl); R(-2, -7, -2, -7, sk)
        if up: R(2, -14, 2, -11, sl); R(2, -15, 2, -15, sk); hand = (2, -15)
        else: R(2, -10, 3, -10, sl); R(4, -9, 4, -9, sk); hand = (4, -9)
    elif pose == "give":
        R(-2, -11, -2, -8, sl); R(-2, -7, -2, -7, sk)
        R(2, -10, 4, -10, sl); R(5, -10, 5, -10, sk); hand = (5, -10)
    elif pose == "cheer":
        R(-2, -15, -2, -11, sl); R(2, -15, 2, -11, sl); R(-2, -16, -2, -16, sk); R(2, -16, 2, -16, sk); hand = (2, -16)
    elif pose == "carry":   # item held overhead / on head
        R(-2, -14, -2, -11, sl); R(2, -14, 2, -11, sl); hand = (0, -17)
    else:
        swing = (1 if walk else 0)
        R(-2, -11, -2, -8 + swing, sl); R(-2, -7 + swing, -2, -7 + swing, sk)
        R(2, -11, 2, -8, sl); R(2, -7, 2, -7, sk); hand = (2, -7)
    hx = x + (hand[0] * k if face == 1 else -hand[0] * k) + k // 2
    hy = y + hand[1] * k + k // 2
    if prop: draw_prop(d, prop, hx, hy, k, face, pose, up)
    return hx, hy

def draw_prop(d, prop, hx, hy, k, face, pose, up):
    if prop == "hoe":
        ex, ey = hx + face * 3 * k, hy + (2 * k if up else 9 * k)
        d.line([(hx, hy), (ex, ey)], fill=(120, 80, 40), width=max(1, k // 2))
        d.rectangle([ex - k, ey - k // 2, ex + k, ey], fill=(140, 140, 150))
    elif prop == "hammer":
        ex, ey = hx + face * 2 * k, hy - 2 * k
        d.line([(hx, hy), (ex, ey)], fill=(120, 80, 40), width=max(1, k // 2))
        d.rectangle([ex - k, ey - k, ex + k, ey], fill=(150, 150, 160))
    elif prop == "sack":
        d.ellipse([hx - 2 * k, hy - 3 * k, hx + 2 * k, hy + k], fill=(200, 175, 120), outline=(150, 125, 80))
    elif prop == "wheat":
        for i in range(4): d.line([(hx + (i - 1.5) * k // 2, hy), (hx + (i - 1.5) * k, hy - 5 * k)], fill=GOLD, width=max(1, k // 3))
    elif prop == "tool":
        d.line([(hx, hy), (hx + face * k, hy - 4 * k)], fill=(120, 80, 40), width=max(1, k // 2))
        d.polygon([(hx + face * k, hy - 4 * k), (hx + face * 3 * k, hy - 5 * k), (hx + face * 3 * k, hy - 2 * k)], fill=(160, 165, 175))
    elif prop == "pot":
        d.ellipse([hx - 2 * k, hy - 3 * k, hx + 2 * k, hy + k], fill=(180, 100, 60))
    elif prop == "phone":
        d.rectangle([hx - k, hy - 2 * k, hx + k, hy + k], fill=(30, 30, 40)); d.rectangle([hx - k + 1, hy - 2 * k + 1, hx + k - 1, hy], fill=(140, 210, 255))
    elif prop == "spear":
        d.line([(hx, hy + 4 * k), (hx + face * 2 * k, hy - 10 * k)], fill=(120, 80, 40), width=max(1, k // 2))
    elif prop == "stylus":
        d.line([(hx, hy), (hx + face * 2 * k, hy + 2 * k)], fill=(150, 120, 70), width=max(1, k // 2))
    elif prop == "parcel":
        d.rectangle([hx - 2 * k, hy - 3 * k, hx + 2 * k, hy], fill=(190, 150, 100)); d.line([(hx, hy - 3 * k), (hx, hy)], fill=(140, 100, 60))

def sheep(d, x, y, k=2, t=0.0, face=1, col=(235, 232, 220)):
    x, y = int(x), int(y)
    d.ellipse([x - 4 * k, y - 6 * k, x + 4 * k, y - 2 * k], fill=col)
    hx = x + face * 4 * k
    d.rectangle([hx - k, y - 6 * k, hx + k, y - 4 * k], fill=(40, 35, 35))
    ph = int(t * 6) % 2
    for lx in (-3, -1, 1, 3):
        o = (ph if lx in (-3, 1) else 1 - ph)
        d.rectangle([x + lx * k, y - 2 * k, x + lx * k + max(0, k - 1), y - o], fill=(40, 35, 35))

def goat(d, x, y, k=2, t=0.0, face=1): sheep(d, x, y, k, t, face, (150, 120, 90))

def puff(d, x, y, age, r=10, col=(240, 236, 226)):
    if not (0 <= age <= 1): return
    for i in range(7):
        a_ = i / 7 * 6.283
        rr = r * age * 1.8; s = int((1 - age) * r * 0.6) + 1
        cx, cy = x + math.cos(a_) * rr, y + math.sin(a_) * rr * 0.6
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=col)

def sparkle(d, x, y, t, r=10, col=(255, 230, 140)):
    for i in range(8):
        a_ = i / 8 * 6.283 + t * 1.5
        r0, r1 = r * 0.5, r * (1.0 + 0.25 * math.sin(t * 6 + i))
        d.line([(x + math.cos(a_) * r0, y + math.sin(a_) * r0), (x + math.cos(a_) * r1, y + math.sin(a_) * r1)], fill=col, width=2)
    d.ellipse([x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35], fill=(255, 250, 220))

def sky2(d, top, bot, y1=H):
    for y in range(0, y1, 5): d.rectangle([0, y, W, y + 5], fill=lerpc(top, bot, y / max(1, y1)))

DAY = ((120, 175, 225), (225, 230, 215)); DUSK = ((60, 60, 110), (240, 170, 120)); NIGHT = ((12, 16, 40), (45, 40, 80))

def kinetic(D, s, t0, t, y=420, size=150, col=IVORY, sub=None, a=1.0, kind="serif"):
    if t < t0: return
    g = clamp((t - t0) / 0.25)
    sz = int(size * (0.82 + 0.18 * ease(g))) // 4 * 4
    aa = a * g
    D.text((963, y + 4), s, font=F(kind, sz), fill=A((0, 0, 0), aa * 0.6), anchor="mm")
    D.text((960, y), s, font=F(kind, sz), fill=A(col, aa), anchor="mm")
    if sub: text(D, (960, y + sz // 2 + 40), sub, 40, IVORY, aa * clamp((t - t0 - 0.3) / 0.4), "sans", "ma")

def label(D, ctx, x, y, s, a, size=30, col=IVORY, kind="sansb"):
    hx, hy = ctx["hi"](x, y)
    tw = F(kind, size).getlength(s)
    D.rounded_rectangle([hx - tw / 2 - 14, hy - 6, hx + tw / 2 + 14, hy + size + 10], radius=8, fill=A(CHAR, a * 0.8))
    text(D, (hx, hy), s, size, col, a, kind, "ma")

def wt(ctx, word, n=0, default=None):
    c = 0
    for w, s0, e0 in ctx["words"]:
        if w.lower().strip(".,:;!?'\"").startswith(word.lower()):
            if c == n: return s0
            c += 1
    return ctx["dur"] * 0.5 if default is None else default

def ph(t, a, b): return clamp((t - a) / max(1e-6, b - a))

# ------------------------------------------------------------------ PROLOGUE
_SKY_R = random.Random(11); SKYLINE = [(_SKY_R.randint(0, 200), _SKY_R.randint(20, 95), _SKY_R.randint(12, 26)) for _ in range(16)]

def s_wake_low(d, img, t, c):
    p = ph(t, 0, c["dur"])
    wall = lerpc((40, 34, 52), (110, 85, 80), p)
    d.rectangle([0, 0, W, H], fill=wall)
    # window
    wx0, wy0, wx1, wy1 = 240, 30, 440, 170
    top = lerpc(NIGHT[0], (250, 170, 120), p); bot = lerpc(NIGHT[1], (255, 215, 160), p)
    for y in range(wy0, wy1, 4): d.rectangle([wx0, y, wx1, y + 4], fill=lerpc(top, bot, (y - wy0) / (wy1 - wy0)))
    sy = int(170 - p * 90); d.ellipse([380, sy, 404, sy + 24], fill=(255, 225, 160))
    for bx, bh, bw in SKYLINE:
        x = wx0 + bx; d.rectangle([x, wy1 - bh, x + bw, wy1], fill=lerpc((25, 25, 45), (90, 70, 80), p))
        for yy in range(wy1 - bh + 4, wy1 - 2, 6):
            for xx in range(x + 3, x + bw - 2, 5):
                if (xx * 7 + yy * 3) % 5 and p < 0.6: d.point((xx, yy), fill=(255, 220, 130))
    d.rectangle([wx0 - 6, wy0 - 6, wx1 + 6, wy0], fill=(80, 60, 45)); d.rectangle([wx0 - 6, wy1, wx1 + 6, wy1 + 6], fill=(80, 60, 45))
    d.rectangle([wx0 - 6, wy0, wx0, wy1], fill=(80, 60, 45)); d.rectangle([wx1, wy0, wx1 + 6, wy1], fill=(80, 60, 45))
    d.rectangle([338, wy0, 342, wy1], fill=(80, 60, 45))
    # floor, bed, nightstand
    d.rectangle([0, 215, W, H], fill=lerpc((50, 40, 40), (120, 90, 70), p))
    d.rectangle([30, 185, 220, 215], fill=(110, 70, 50)); d.rectangle([30, 170, 40, 215], fill=(90, 55, 40))
    d.rectangle([40, 178, 220, 190], fill=(230, 225, 215))
    d.rectangle([44, 172, 70, 182], fill=(245, 245, 240))
    sit = t > c["dur"] * 0.45
    if not sit:
        d.rectangle([52, 168, 62, 178], fill=SKIN[1]); d.rectangle([52, 166, 62, 168], fill=(60, 40, 25))
        d.rectangle([66, 174, 215, 190], fill=(150, 60, 70))
    else:
        actor(d, 60, 196, 3, PALS["modern"], "cheer" if t > c["dur"] * 0.65 else "stand", t, 1)
        d.rectangle([40, 180, 215, 192], fill=(150, 60, 70))
    d.rectangle([228, 190, 236, 215], fill=(90, 60, 40))
    d.rectangle([224, 182, 240, 192], fill=(30, 30, 30))

def s_wake_ov(D, t, c, a):
    hx, hy = c["hi"](232, 183)
    on = int(t * 2) % 2 or t > c["dur"] * 0.45
    if on: text(D, (hx, hy - 2), "7:00", 26, (255, 80, 80), a, "mono", "ma")

def s_wake_cam(t, c): return (1.0 + 0.12 * ease(t / c["dur"]), 300, 130)

STORES = [("SUPERMARKET", (60, 140, 80), "supermarkets"), ("RESTAURANT", (180, 60, 50), "restaurants"), ("BANK", (120, 125, 140), "banks")]

def s_vanish_low(d, img, t, c):
    sky2(d, *DAY, 200)
    d.rectangle([0, 200, W, H], fill=(90, 92, 96)); d.rectangle([0, 196, W, 200], fill=(170, 165, 155))
    for x in range(0, W, 24): d.rectangle([x, 232, x + 12, 234], fill=(220, 210, 160))
    for i, (name, col, word) in enumerate(STORES):
        x0 = 14 + i * 116; t0 = wt(c, word)
        g = ph(t, t0 + 0.15, t0 + 0.6)
        if g < 1:
            h = int(120 * (1 - ease(g)))
            d.rectangle([x0, 196 - h, x0 + 100, 196], fill=lerpc((215, 205, 185), (245, 240, 230), 0.2))
            if h > 30:
                d.rectangle([x0, 196 - h, x0 + 100, 196 - h + 22], fill=col)
                if name == "BANK":
                    for cx in range(x0 + 10, x0 + 95, 16): d.rectangle([cx, 196 - h + 30, cx + 6, 196], fill=(240, 236, 226))
                else:
                    for k_ in range(0, 100, 10): d.rectangle([x0 + k_, 196 - h + 22, x0 + k_ + 5, 196 - h + 30], fill=IVORY)
                    d.rectangle([x0 + 10, 150, x0 + 45, 190], fill=(150, 200, 230)); d.rectangle([x0 + 60, 160, x0 + 85, 196], fill=(90, 60, 40))
        if t0 + 0.1 < t < t0 + 1.2: puff(d, x0 + 50, 160, ph(t, t0 + 0.1, t0 + 1.2), 26)
        if g >= 1: d.rectangle([x0, 192, x0 + 100, 196], fill=(140, 125, 100))
    # person with phone
    tp = wt(c, "smartphones")
    has = t < tp + 0.2
    actor(d, 410, 196, 4, PALS["modern"], "give" if has else "stand", t, -1, "phone" if has else None)
    if tp + 0.1 < t < tp + 1.0: puff(d, 392, 150, ph(t, tp + 0.1, tp + 1.0), 12)
    for i in range(3):
        x = int((i * 170 + t * 25) % (W + 40)) - 20
        car(d, x, 228, [(40, 80, 140), (160, 50, 50), (220, 220, 220)][i])

def s_vanish_ov(D, t, c, a):
    for i, (name, col, word) in enumerate(STORES):
        t0 = wt(c, word)
        if t < t0 + 0.25:
            x0 = 14 + i * 116; hx, hy = c["hi"](x0 + 50, 196 - 120 + 4)
            text(D, (hx, hy), name, 30, IVORY, a, "sansb", "ma")
    for i, w_ in enumerate(["supermarkets", "restaurants", "banks", "smartphones"]):
        t0 = wt(c, w_)
        if t > t0: text(D, (1880, 120 + i * 60), "NO " + w_.upper(), 34, RED, a * clamp((t - t0) / 0.3), "sansb", "ra")

def s_alone_low(d, img, t, c):
    tc = wt(c, "clothes")
    if t < tc - 0.1:
        sky2(d, *DAY, 190); d.ellipse([400, 30, 426, 56], fill=(255, 230, 150))
        hills(d, 0, (110, 150, 105), 160, 12, 0.02, 1, 0)
        d.rectangle([0, 190, W, H], fill=(120, 90, 55))
        for r in range(6):
            y = 200 + r * 12
            d.line([(0, y), (W, y)], fill=(95, 70, 40))
            for x in range(10, int(60 + t * 45), 14): d.line([(x, y), (x, y - 4)], fill=(90, 160, 60))
        actor(d, int(60 + t * 45) + 10, 236, 4, PALS["farmer"], "work", t, 1, "hoe")
        for i in range(2):
            age = (t * 1.2 + i * 0.5) % 1
            d.point((int(60 + t * 45) + 20, int(170 + age * 14)), fill=(140, 200, 255))
    else:
        tt = t - tc
        d.rectangle([0, 0, W, H], fill=(70, 55, 45)); d.rectangle([0, 220, W, H], fill=(95, 75, 55))
        d.rectangle([180, 80, 186, 220], fill=(110, 75, 45)); d.rectangle([330, 80, 336, 220], fill=(110, 75, 45))
        d.rectangle([180, 80, 336, 86], fill=(110, 75, 45))
        for x in range(190, 328, 5): d.line([(x, 86), (x, 200)], fill=(225, 215, 190))
        rows = int(tt * 7)
        cols = [(170, 60, 60), (200, 170, 70), (60, 90, 150)]
        for r in range(min(rows, 22)): d.rectangle([188, 198 - r * 5, 328, 202 - r * 5], fill=cols[(r // 3) % 3])
        actor(d, 150, 236, 4, PALS["farmer"], "work", tt, 1)
        d.rectangle([40, 200, 80, 220], fill=(160, 130, 90))

def s_alone_ov(D, t, c, a):
    tc = wt(c, "clothes")
    if t < tc - 0.1: text(D, (960, 110), "Grow your own food", 56, IVORY, a * clamp(t - 0.3), "serif", "ma")
    else: text(D, (960, 110), "Make your own clothes", 56, IVORY, a * clamp(t - tc), "serif", "ma")

def s_survive_low(d, img, t, c):
    cyc = (t / 3.0) % 1
    day = 0.5 + 0.5 * math.sin(cyc * 6.283 - 1.57)
    sky2(d, lerpc(NIGHT[0], DAY[0], day), lerpc(NIGHT[1], DAY[1], day), 200)
    ang = cyc * 6.283
    sx, sy = 240 - math.cos(ang) * 210, 190 - math.sin(ang) * 160
    if sy < 195: d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(255, 230, 150))
    mx, my = 240 + math.cos(ang) * 210, 190 + math.sin(ang) * 160
    if my < 195: d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(230, 230, 240))
    hills(d, 0, lerpc((40, 60, 50), (110, 150, 105), day), 165, 12, 0.02, 2, 0)
    d.rectangle([0, 200, W, H], fill=lerpc((40, 50, 30), (112, 136, 60), day))
    for x in (60, 120, 380): hut(d, x, 205)
    field(d, 180, 230, 120, t, 0.4 + 0.6 * cyc)
    actor(d, 200, 238, 3, PALS["farmer"], "work", t, 1, "hoe")
    actor(d, 270, 238, 3, PALS["builder"], "work", t + 0.3, -1, "hammer")
    actor(d, int(40 + (t * 30) % 380), 252, 3, PALS["weaver"], "carry", t, 1, "pot")
    actor(d, 330, 238, 3, PALS["hunter"], "work", t + 0.7, 1, "tool")

def s_survive_ov(D, t, c, a):
    day = int(t / 3.0) + 1
    text(D, (1880, 120), f"DAY {day}", 40, IVORY, a, "mono", "ra")

def s_idea_low(d, img, t, c):
    sky2(d, *DUSK); hills(d, t * 4, (70, 80, 90), 190, 12, 0.02, 4, 0.3)
    d.rectangle([0, 230, W, H], fill=(60, 70, 50))
    actor(d, 240, 250, 8, PALS["farmer"], "stand", t, 1)
    te = wt(c, "extraordinary")
    if t > te - 0.1: sparkle(d, 252, 102, t, 6 + 18 * ease(ph(t, te - 0.1, te + 0.4)))

def s_idea_cam(t, c): return (1.0 + 0.35 * ease(t / c["dur"]), 245, 150)

JUG = ["hoe", "pot", "hammer", "wheat", "sack"]
def s_juggle_low(d, img, t, c):
    sky2(d, *DAY, 220); d.rectangle([0, 220, W, H], fill=(112, 136, 60))
    fall = ph(t, c["dur"] * 0.55, c["dur"] * 0.8)
    actor(d, 240, 236, 5, PALS["farmer"], "cheer" if fall < 0.1 else "stand", t, 1)
    for i, pr in enumerate(JUG):
        a_ = t * 3 + i / 5 * 6.283
        x = 240 + math.cos(a_) * 60; y = 120 + math.sin(a_) * 22
        if fall > 0:
            y = y + (236 - y) * ease(fall) ** 2; x = x + (i - 2) * 30 * fall
        draw_prop(d, pr, int(x), int(y), 3, 1, "stand", True)
    if fall >= 1:
        for i in range(3): d.point((262 + i * 3, 150 - i * 4), fill=(140, 200, 255))

def s_juggle_ov(D, t, c, a):
    if t > c["dur"] * 0.8: text(D, (1260, 360), "too much!", 46, IVORY, a * clamp(t - c["dur"] * 0.8), "serif")

def s_tript_low(d, img, t, c):
    dark_bg(d, t)
    words = ["specialise", "exchange", "collaborate"]
    for i, w_ in enumerate(words):
        t0 = wt(c, w_)
        if t < t0: continue
        x0 = 10 + i * 156; g = ease(ph(t, t0, t0 + 0.3))
        y0 = int(30 + 30 * (1 - g))
        d.rectangle([x0, y0, x0 + 148, y0 + 180], fill=(120, 170, 220))
        d.rectangle([x0, y0 + 140, x0 + 148, y0 + 180], fill=(112, 136, 60))
        tt = t - t0
        if i == 0:
            field(d, x0 + 70, y0 + 170, 70, tt, 0.9)
            actor(d, x0 + 40, y0 + 172, 3, PALS["farmer"], "work", tt, 1, "hoe")
        elif i == 1:
            q = (math.sin(tt * 2) + 1) / 2
            actor(d, x0 + 30, y0 + 172, 3, PALS["farmer"], "give", tt, 1)
            actor(d, x0 + 118, y0 + 172, 3, PALS["maker"], "give", tt, -1)
            draw_prop(d, "sack", int(x0 + 50 + 48 * q), y0 + 140, 2, 1, "", True)
            draw_prop(d, "tool", int(x0 + 98 - 48 * q), y0 + 146, 2, -1, "", True)
        else:
            d.rectangle([x0 + 20, y0 + 80, x0 + 128, y0 + 86], fill=(120, 80, 45))
            for j in range(4): actor(d, x0 + 28 + j * 30, y0 + 172, 3, PAL_LIST[j], "cheer", tt + j * 0.2, 1)
            d.rectangle([x0 + 20, y0 + 104, x0 + 128, y0 + 110], fill=(140, 95, 55))
        d.rectangle([x0, y0, x0 + 148, y0 + 180], outline=IVORY)

def s_tript_ov(D, t, c, a):
    for i, w_ in enumerate(["SPECIALISE", "EXCHANGE", "COLLABORATE"]):
        t0 = wt(c, w_.lower())
        if t > t0:
            hx, hy = c["hi"](10 + i * 156 + 74, 214)
            text(D, (hx, hy), w_, 44, RED if i == 1 else IVORY, a * clamp((t - t0) / 0.3), "serif", "ma")

def s_grow_low(d, img, t, c):
    p = clamp(t / (c["dur"] * 0.9)); era = min(8, int(p * 9)); f = p * 9 - era
    im = world_img(era, t * 3)
    if f > 0.8 and era < 8:
        im2 = world_img(era + 1, t * 3); m = dissolve_mask((f - 0.8) / 0.2)
        im = Image.fromarray(np.where(m[..., None], np.asarray(im2), np.asarray(im)).astype(np.uint8))
    return im

def s_grow_ov(D, t, c, a):
    p = clamp(t / (c["dur"] * 0.9)); era = min(8, int(p * 9))
    text(D, (1880, 120), ERAS[era]["name"].upper(), 34, IVORY, a, "sansb", "ra")

def s_business_low(d, img, t, c):
    return tint(world_img(8, t * 2), CHAR, 0.45)

def s_business_ov(D, t, c, a):
    kinetic(D, "Business.", wt(c, "business", default=0.2), t, 470, 200, IVORY, a=a)

def s_business_cam(t, c): return (1.0 + 0.1 * ease(t / c["dur"]), 240, 135)

def s_delivery_low(d, img, t, c):
    ta, tt = wt(c, "arrive"), wt(c, "trillions")
    if t < ta - 0.2:
        sky2(d, *DAY, 170); d.rectangle([0, 170, W, H], fill=(40, 95, 140))
        for i in range(50):
            sx = int((i * 41 - t * 30) % W); sy = 175 + (i * 17) % 90
            d.line([(sx, sy), (sx + 5, sy)], fill=(120, 170, 210))
        containership(d, int(-130 + t * 60), 215, t)
    elif t < tt - 0.3:
        u = t - ta
        sky2(d, *DAY, 190); d.rectangle([0, 190, W, H], fill=(112, 136, 60))
        d.rectangle([250, 70, 440, 200], fill=(170, 95, 75)); d.polygon([(240, 70), (345, 25), (450, 70)], fill=(110, 60, 50))
        d.rectangle([320, 130, 360, 200], fill=(80, 55, 40))
        door = ph(u, 1.4, 1.8)
        if door > 0: d.rectangle([320, 130, 320 + int(40 * (1 - door)), 200], fill=(80, 55, 40)); d.rectangle([320 + int(40 * (1 - door)), 130, 360, 200], fill=(240, 210, 150))
        d.rectangle([0, 214, W, 230], fill=(90, 90, 95))
        tx = int(-40 + min(1, u / 0.8) * 160)
        truck(d, tx, 228, (60, 110, 150))
        if u > 0.9: draw_prop(d, "parcel", 300, 200, 3, 1, "", True)
        if u > 1.7: actor(d, 340, 200, 3, PALS["modern"], "cheer", u, -1)
    else:
        return tint(world_img(8, t * 2, cam=300), CHAR, 0.4)

def s_delivery_ov(D, t, c, a):
    tt = wt(c, "trillions")
    if t < wt(c, "arrive") - 0.2: text(D, (1880, 120), "Made thousands of kilometres away", 38, IVORY, a, "serif", "ra")
    elif t < tt - 0.3: text(D, (1880, 120), "…at your door within days", 38, IVORY, a, "serif", "ra")
    else:
        g = ease(ph(t, tt - 0.3, tt + 1.2))
        text(D, (960, 360), f"${int(1e12 * g):,}", 120, GOLD, a, "serif", "ma")
        text(D, (960, 520), "corporate valuations now reach the trillions", 40, IVORY, a * g, "sans", "ma")

def s_split_low(d, img, t, c):
    left = world_img(1, t); right = world_img(8, t)
    out = Image.new("RGB", (W, H)); out.paste(left.crop((0, 0, 240, H)), (0, 0)); out.paste(right.crop((240, 0, W, H)), (240, 0))
    dd = ImageDraw.Draw(out)
    q = (math.sin(t * 2) + 1) / 2
    actor(dd, 70, 230, 3, PALS["farmer"], "give", t, 1); actor(dd, 170, 230, 3, PALS["maker"], "give", t, -1)
    draw_prop(dd, "sack", int(95 + 50 * q), 200, 2, 1, "", True); draw_prop(dd, "tool", int(145 - 50 * q), 206, 2, -1, "", True)
    # rising chart on right
    tc = wt(c, "corporations")
    g = ease(ph(t, tc, tc + 2.5))
    pts = [(260 + i * 20, 160 - int((i ** 1.6) * 6 * g)) for i in range(10)]
    dd.line(pts, fill=(120, 230, 140), width=3)
    dd.rectangle([238, 0, 242, H], fill=IVORY)
    return out

def s_split_ov(D, t, c, a):
    text(D, (480, 110), "Exchanging grain & tools", 42, IVORY, a * clamp((t - wt(c, "grain")) / 0.4), "serif", "ma")
    text(D, (1440, 110), "Corporations · markets · AI", 42, IVORY, a * clamp((t - wt(c, "corporations")) / 0.4), "serif", "ma")

def s_rewind_low(d, img, t, c):
    p = clamp(t / (c["dur"] * 0.85)); era = max(0, 8 - int(p * 9))
    im = world_img(era, -t * 20)
    arr = np.asarray(im).copy()
    off = int(t * 60) % H
    arr[off:off + 3] = np.clip(arr[off:off + 3].astype(int) + 60, 0, 255)
    return Image.fromarray(arr.astype(np.uint8))

def s_rewind_ov(D, t, c, a):
    p = ease(clamp(t / (c["dur"] * 0.85)))
    yr = int(2026 - p * 12026)
    s = f"{yr} CE" if yr > 0 else f"{-yr:,} BCE"
    panel(D, (1340, 90, 1860, 210), a)
    text(D, (1600, 100), "◀◀ REWIND", 30, RED, a, "sansb", "ma")
    text(D, (1600, 140), s, 56, IVORY, a, "mono", "ma")

# ------------------------------------------------------------------ CHAPTER 1
def s_plant_low(d, img, t, c):
    im = world_img(0, 0, cam=60); dd = ImageDraw.Draw(im)
    g = ph(t, 1.5, c["dur"])
    span = int(g * 260)
    for r in range(5):
        y = 222 + r * 9
        for x in range(240 - span, 240 + span, 10):
            if 0 < x < W:
                dist = abs(x - 240) / max(1, span)
                hgt = int(1 + 5 * (1 - dist) * min(1, g * 2))
                dd.line([(x, y), (x, y - hgt)], fill=(90, 160, 60) if g < 0.7 else (200, 175, 70))
    actor(dd, 232, 230, 4, PALS["farmer"], "work", t, 1, "hoe")
    for i in range(2):
        actor(dd, int(-20 + t * 22 + i * 30), 250, 3, PALS["hunter"], "walk", t + i, 1, "spear")
    return im

def s_plant_ov(D, t, c, a):
    kinetic(D, "The Agricultural Revolution", wt(c, "agricultural"), t, 200, 84, IVORY, "c. 10,000 BCE", a)

def s_domestic_low(d, img, t, c):
    sky2(d, *DAY, 200); hills(d, 0, (110, 150, 105), 170, 12, 0.02, 7, 0)
    d.rectangle([0, 200, W, H], fill=(112, 136, 60))
    # pen
    for x in range(40, 170, 12): d.rectangle([x, 212, x + 2, 236], fill=(120, 80, 45))
    d.rectangle([40, 218, 170, 220], fill=(120, 80, 45)); d.rectangle([40, 228, 170, 230], fill=(120, 80, 45))
    for i in range(5):
        st = 300 + i * 28; en = 60 + i * 22
        q = ease(ph(t, 0.3 + i * 0.2, 3.5 + i * 0.2))
        x = st + (en - st) * q
        (sheep if i % 2 else goat)(d, x, 246 - (i % 2) * 6, 2, t * (1 - q * 0.8), -1)
    actor(d, int(440 - 150 * ease(ph(t, 0.3, 3.8))), 250, 3, PALS["hunter"], "walk" if t < 3.8 else "stand", t, -1, "spear")
    ts = wt(c, "settling")
    for i, x in enumerate((250, 300, 350, 400)):
        g = ease(ph(t, ts + i * 0.25, ts + i * 0.25 + 0.6))
        if g > 0:
            tmp = Image.new("RGBA", (24, 22), (0, 0, 0, 0)); hut(ImageDraw.Draw(tmp), 3, 21)
            h = max(1, int(22 * g)); img.paste(tmp.resize((24, h), Image.NEAREST), (x, 205 - h), tmp.resize((24, h), Image.NEAREST))

def s_domestic_ov(D, t, c, a):
    for i, (w_, s) in enumerate([("cultivating", "Crops"), ("domesticating", "Animals"), ("settling", "Permanent homes")]):
        t0 = wt(c, w_); text(D, (1880, 110 + i * 56), s, 40, IVORY, a * clamp((t - t0) / 0.3), "serif", "ra")

def s_surplus_low(d, img, t, c):
    sky2(d, *DAY, 200); d.rectangle([0, 200, W, H], fill=(112, 136, 60))
    d.rectangle([150, 90, 330, 210], fill=(176, 140, 95)); d.polygon([(140, 90), (240, 40), (340, 90)], fill=(140, 110, 50))
    d.rectangle([165, 105, 315, 210], fill=(90, 65, 40))
    ts = wt(c, "surplus")
    n = int(min(40, t * 3 + (max(0, t - ts) * 14)))
    for i in range(n):
        r, col = divmod(i, 8)
        x = 170 + col * 18 + (r % 2) * 6; y = 200 - r * 12
        if y < 100:
            x = 120 + (i * 37) % 240; y = 205
        d.ellipse([x, y - 10, x + 16, y + 2], fill=(205, 180, 120), outline=(150, 125, 80))
    for i in range(3):
        q = ((t * 0.4 + i / 3) % 1)
        actor(d, int(20 + q * 150), 236, 3, PAL_LIST[i], "carry", t + i, 1, "sack")

def s_surplus_ov(D, t, c, a):
    kinetic(D, "Surplus.", wt(c, "surplus"), t, 160, 140, GOLD, None, a)

TRADES = [("farmers", "FARMER", "hoe"), ("potters", "POTTER", None), ("builders", "BUILDER", "hammer"), ("weavers", "WEAVER", None), ("toolmakers", "TOOLMAKER", "hammer")]
def s_trades_low(d, img, t, c):
    sky2(d, *DAY, 200); d.rectangle([0, 200, W, H], fill=(150, 130, 92))
    for i, (w_, lab, pr) in enumerate(TRADES):
        t0 = wt(c, w_)
        if t < t0: continue
        x0 = 20 + i * 92; tt = t - t0; g = ease(ph(tt, 0, 0.3))
        y = 232 + int((1 - g) * 40)
        if i == 0: field(d, x0 + 30, 236, 40, tt, 0.9)
        if i == 1:
            w = int(10 + 4 * math.sin(tt * 4)); d.ellipse([x0 + 40, 222, x0 + 70, 232], fill=(100, 80, 60)); d.rectangle([x0 + 55 - w // 2, 208, x0 + 55 + w // 2, 224], fill=(180, 100, 60))
        if i == 2:
            for r in range(min(6, int(tt * 2) + 1)): d.rectangle([x0 + 40, 230 - r * 6, x0 + 72, 234 - r * 6], fill=(170, 90, 70), outline=(120, 60, 50))
        if i == 3:
            d.rectangle([x0 + 40, 190, x0 + 43, 234], fill=(110, 75, 45)); d.rectangle([x0 + 70, 190, x0 + 73, 234], fill=(110, 75, 45))
            for r in range(min(8, int(tt * 3))): d.rectangle([x0 + 44, 228 - r * 4, x0 + 69, 230 - r * 4], fill=[(170, 60, 60), (60, 90, 150)][r % 2])
        if i == 4:
            d.rectangle([x0 + 45, 222, x0 + 70, 228], fill=(60, 60, 65)); d.rectangle([x0 + 52, 228, x0 + 62, 234], fill=(60, 60, 65))
            if math.sin(tt * 7) < -0.6:
                for k_ in range(5): d.point((x0 + 58 + k_ * 3 - 6, 216 - k_ % 3 * 2), fill=(255, 200, 80))
        actor(d, x0 + 25, y, 3, PAL_LIST[i], "work", tt, 1, pr)

def s_trades_ov(D, t, c, a):
    for i, (w_, lab, pr) in enumerate(TRADES):
        t0 = wt(c, w_)
        if t > t0: label(D, c, 20 + i * 92 + 40, 244, lab, a * clamp((t - t0) / 0.3), 26)

def s_twovill_low(d, img, t, c):
    sky2(d, *DAY, 200); d.rectangle([0, 200, W, H], fill=(112, 136, 60)); d.rectangle([238, 0, 242, H], fill=IVORY)
    tw = wt(c, "wheat"); tt = wt(c, "tools")
    field(d, 30, 236, 170, t, 1.0)
    actor(d, 120, 236, 5, PALS["farmer"], "work" if t > tw - 0.5 else "stand", t, 1, "wheat" if t > tw else None)
    d.rectangle([330, 222, 380, 230], fill=(60, 60, 65)); d.rectangle([345, 230, 365, 240], fill=(60, 60, 65))
    actor(d, 300, 240, 5, PALS["maker"], "work" if t > tt - 0.5 else "stand", t, 1, "hammer")
    if t > tt and math.sin(t * 7) < -0.6:
        for k_ in range(8): d.point((355 + (k_ * 7) % 20 - 10, 212 - (k_ * 3) % 10), fill=(255, 200, 80))

def s_twovill_ov(D, t, c, a):
    label(D, c, 120, 246, "GOOD AT GROWING WHEAT", a * clamp(t - wt(c, "wheat") + 0.3), 28, GOLD)
    label(D, c, 330, 246, "GOOD AT MAKING TOOLS", a * clamp(t - wt(c, "tools") + 0.3), 28, (190, 200, 215))

def s_swap_low(d, img, t, c):
    sky2(d, *DAY, 200); d.rectangle([0, 200, W, H], fill=(112, 136, 60))
    for x in (40, 400): hut(d, x, 205)
    g = ease(ph(t, 0, 1.6)); xa = 60 + 120 * g; xb = 420 - 120 * g
    tb = wt(c, "benefit")
    sw = ease(ph(t, 2.0, 3.0))
    cheer = t > tb - 0.2
    actor(d, xa, 240, 5, PALS["farmer"], "cheer" if cheer else ("give" if g >= 1 else "walk"), t, 1, None)
    actor(d, xb, 240, 5, PALS["maker"], "cheer" if cheer else ("give" if g >= 1 else "walk"), t, -1, None)
    # items swap along arcs
    ax, bx = xa + 30, xb - 30
    wx = ax + (bx - ax) * sw; wy = 185 - math.sin(sw * math.pi) * 30
    tx = bx + (ax - bx) * sw; ty = 185 - math.sin(sw * math.pi) * 18
    draw_prop(d, "wheat", int(wx), int(wy) + 8, 3, 1, "", True)
    draw_prop(d, "tool", int(tx), int(ty) + 8, 3, -1, "", True)
    if cheer:
        for i in range(10):
            q = ((t - tb) * 0.8 + i / 10) % 1
            x = 240 + math.cos(i * 2.4) * 80 * q; y = 150 - q * 60
            d.text((x, y), "+", fill=GOLD)

def s_swap_ov(D, t, c, a):
    kinetic(D, "Both benefit.", wt(c, "both", 0, c["dur"] * 0.8), t, 210, 100, GOLD, None, a)

def s_division_low(d, img, t, c):
    return post_specialise(tint(world_img(1, t), CHAR, 0.55), t)

def s_division_ov(D, t, c, a):
    ov_specialise(D, t + 6, 0, 30, a, c["it"])
    kinetic(D, "The division of labour", wt(c, "division"), t, 70, 64, RED, None, a, "serif")

def s_market_low(d, img, t, c):
    sky2(d, (120, 170, 220), (240, 215, 170), 200); d.rectangle([0, 200, W, H], fill=(184, 160, 110))
    for i, x in enumerate(range(10, W, 60)): mudhouse(d, x, 200, 22, 20 + (i * 7) % 14)
    for i, x in enumerate(range(20, W, 90)): stall(d, x, 226, [RED, (60, 100, 160), (70, 130, 70), (200, 150, 40)][i % 4])
    for j in range(8):
        x = int((j * 61 + t * (12 if j % 2 else -12)) % (W + 20)) - 10
        actor(d, x, 250 + (j % 3) * 4, 3, PAL_LIST[j % len(PAL_LIST)], "walk", t + j, 1 if j % 2 else -1, ["sack", None, "pot", None][j % 4])
    for j in range(3):
        q = ((t * 0.7 + j / 3) % 1); x0 = 60 + j * 150
        x = x0 + 40 * q; y = 214 - math.sin(q * math.pi) * 14
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=GOLD)

def s_market_ov(D, t, c, a): pass

def s_citygrow_low(d, img, t, c):
    tt, tc = wt(c, "towns"), wt(c, "cities", 1, wt(c, "cities"))
    if t < tt: return world_img(1, t, cam=100)
    im = world_img(2, t, cam=100)
    if t > tc:
        dd = ImageDraw.Draw(im); g = ease(ph(t, tc, tc + 0.8))
        wh = int(34 * g)
        ziggurat(dd, 150, 200); ziggurat(dd, 300, 196)
        dd.rectangle([0, 214 - wh, W, 214], fill=(165, 125, 82))
        for x in range(0, W, 10): dd.rectangle([x, 214 - wh - 5, x + 5, 214 - wh], fill=(165, 125, 82))
        for x in range(20, W, 110): dd.rectangle([x, 214 - wh - 18, x + 22, 214], fill=(150, 112, 74))
        dd.rectangle([228, 214 - int(wh * 0.7), 252, 214], fill=(70, 50, 35))
    if tt < t < tt + 0.6 or tc < t < tc + 0.6:
        dd = ImageDraw.Draw(im)
        for x in range(30, W, 80): puff(dd, x, 200, ph(t, tt if t < tc else tc, (tt if t < tc else tc) + 0.6), 14, (220, 200, 160))
    return im

def s_citygrow_ov(D, t, c, a):
    tt, tc = wt(c, "towns"), wt(c, "cities", 1, wt(c, "cities"))
    s = "VILLAGES" + (" → TOWNS" if t > tt else "") + (" → CITIES" if t > tc else "")
    text(D, (960, 110), s, 56, IVORY, a, "serif", "ma")

def s_scribe_low(d, img, t, c):
    sky2(d, (120, 170, 220), (240, 215, 170), 190); d.rectangle([0, 190, W, H], fill=(196, 170, 120))
    for x in range(0, W, 46): mudhouse(d, x, 190, 30, 26)
    d.rectangle([300, 214, 360, 220], fill=(120, 85, 50)); d.rectangle([305, 220, 310, 240], fill=(120, 85, 50)); d.rectangle([350, 220, 355, 240], fill=(120, 85, 50))
    d.rectangle([318, 208, 340, 214], fill=(170, 130, 90))
    actor(d, 380, 240, 4, PALS["scribe"], "work", t * 0.6, -1, "stylus")
    passed = 0
    for i in range(14):
        st = 0.6 + i * 0.9; q = (t - st) / 3.0
        if q < 0: continue
        x = -20 + q * 320
        if x > 290: passed += 1; continue
        if i % 3 == 2: sheep(d, x, 250, 2, t, 1)
        else: draw_prop(d, "sack", int(x), 246, 2, 1, "", True)
    # tablet close-up inset
    d.rounded_rectangle([20, 40, 180, 140], radius=8, fill=(170, 130, 90)); d.rounded_rectangle([24, 44, 176, 136], radius=6, fill=(190, 150, 105))
    for i in range(passed):
        r, col = divmod(i, 7); x = 36 + col * 20; y = 56 + r * 40
        d.polygon([(x, y), (x + 6, y), (x + 3, y + 5)], fill=(120, 85, 55)); d.line([(x + 3, y + 5), (x + 3, y + 24)], fill=(120, 85, 55), width=2)

def s_scribe_ov(D, t, c, a):
    label(D, c, 100, 144, "URUK, MESOPOTAMIA · c. 3300 BCE", a, 26, IVORY)

def s_accounts_low(d, img, t, c):
    dark_bg(d, t, (40, 32, 26))
    tn = wt(c, "not"); ta = wt(c, "accounts")
    d.rectangle([60, 70, 200, 190], fill=(225, 215, 190)); d.ellipse([52, 60, 72, 200], fill=(200, 190, 160)); d.ellipse([188, 60, 208, 200], fill=(200, 190, 160))
    for y in range(90, 180, 10): d.line([(80, y), (180, y)], fill=(160, 150, 130))
    if t > tn: g = ph(t, tn, tn + 0.4); d.line([(50, 200), (50 + 160 * g, 200 - 140 * g)], fill=RED, width=5)
    g = ease(ph(t, ta - 0.2, ta + 0.4))
    if g > 0:
        cx, cy = 360, 130
        if g >= 1: sparkle(d, cx, cy, t, 70, (255, 210, 120))
        d.rounded_rectangle([cx - 60 * g, cy - 60 * g, cx + 60 * g, cy + 60 * g], radius=8, fill=(190, 150, 105))
        if g >= 1:
            for i in range(12):
                r, col = divmod(i, 4); x = cx - 40 + col * 22; y = cy - 40 + r * 28
                d.polygon([(x, y), (x + 6, y), (x + 3, y + 5)], fill=(120, 85, 55)); d.line([(x + 3, y + 5), (x + 3, y + 18)], fill=(120, 85, 55), width=2)

def s_accounts_ov(D, t, c, a):
    label(D, c, 130, 212, "POEMS & STORIES", a, 30, (200, 190, 170))
    if t > wt(c, "accounts"): label(D, c, 360, 212, "ACCOUNTS", a, 34, GOLD)

def s_sheet_low(d, img, t, c):
    dark_bg(d, t)
    g = ease(ph(t, 0.8, c["dur"] * 0.7))
    tab = Image.new("RGB", (W, H), CHAR); td = ImageDraw.Draw(tab)
    td.rounded_rectangle([140, 40, 340, 230], radius=10, fill=(190, 150, 105))
    for i in range(20):
        r, col = divmod(i, 5); x = 160 + col * 36; y = 60 + r * 42
        td.polygon([(x, y), (x + 8, y), (x + 4, y + 6)], fill=(120, 85, 55)); td.line([(x + 4, y + 6), (x + 4, y + 26)], fill=(120, 85, 55), width=2)
    sh = Image.new("RGB", (W, H), CHAR); sd = ImageDraw.Draw(sh)
    sd.rectangle([100, 40, 380, 230], fill=(245, 245, 240))
    sd.rectangle([100, 40, 380, 58], fill=(33, 115, 70))
    for x in range(100, 381, 56): sd.line([(x, 58), (x, 230)], fill=(200, 200, 200))
    for y in range(58, 231, 19): sd.line([(100, y), (380, y)], fill=(200, 200, 200))
    m = dissolve_mask(g)
    return Image.fromarray(np.where(m[..., None], np.asarray(sh), np.asarray(tab)).astype(np.uint8))

def s_sheet_ov(D, t, c, a):
    g = ease(ph(t, 0.8, c["dur"] * 0.7))
    if g > 0.6:
        aa = a * clamp((g - 0.6) / 0.4)
        heads = ["Item", "Qty", "Unit", "Value", "Total"]
        for i, h in enumerate(heads): text(D, (400 + 56 * 4 * i + 20, 172), h, 26, IVORY, aa, "sansb")
        rows = [("Grain", "120", "sacks", "2", "240"), ("Sheep", "14", "head", "9", "126"), ("Oil", "30", "jars", "3", "90"), ("Rations", "60", "days", "1", "60")]
        for r, row in enumerate(rows):
            for i, v in enumerate(row): text(D, (400 + 56 * 4 * i + 20, 240 + r * 76), v, 28, (40, 40, 40), aa, "mono")
    text(D, (960, 960), "c. 3300 BCE" if g < 0.5 else "Today", 40, IVORY, a, "serif", "ma")

def s_measure_low(d, img, t, c):
    sky2(d, *DAY, 210); d.rectangle([0, 210, W, H], fill=(150, 130, 92))
    tilt = math.sin(t * 2.2) * 0.25 * (1 - ph(t, c["dur"] * 0.75, c["dur"]))
    cx, cy = 240, 120
    d.rectangle([cx - 3, cy, cx + 3, 214], fill=(110, 80, 45)); d.rectangle([cx - 30, 210, cx + 30, 216], fill=(110, 80, 45))
    dx, dy = math.cos(tilt) * 90, math.sin(tilt) * 90
    lx, ly, rx, ry = cx - dx, cy - dy, cx + dx, cy + dy
    d.line([(lx, ly), (rx, ry)], fill=(150, 120, 60), width=4)
    for px, py in ((lx, ly), (rx, ry)):
        d.line([(px, py), (px - 20, py + 30)], fill=(150, 120, 60)); d.line([(px, py), (px + 20, py + 30)], fill=(150, 120, 60))
        d.rectangle([px - 26, py + 30, px + 26, py + 34], fill=(150, 120, 60))
    goat(d, lx, ly + 30, 2, 0, 1)
    draw_prop(d, "pot", int(rx - 10), int(ry + 28), 2, 1, "", True); draw_prop(d, "pot", int(rx + 10), int(ry + 28), 2, 1, "", True)
    draw_prop(d, "wheat", int(rx), int(ry + 22), 2, 1, "", True)
    actor(d, 400, 240, 4, PALS["farmer"], "stand", t, -1)

def s_measure_ov(D, t, c, a):
    text(D, (1600, 470), "?", 140, RED, a * clamp(t - 1), "serif", "mm")
    text(D, (960, 110), "How many pots is a goat worth?", 50, IVORY, a * clamp(t - 0.5), "serif", "ma")

def _cam1(t, c): return (1.0, W / 2, H / 2)

SHOTS = {}
for _n in ["wake", "vanish", "alone", "survive", "idea", "juggle", "tript", "grow", "business", "delivery", "split", "rewind",
           "plant", "domestic", "surplus", "trades", "twovill", "swap", "division", "market", "citygrow", "scribe",
           "accounts", "sheet", "measure"]:
    SHOTS[_n] = dict(low=globals()[f"s_{_n}_low"], ov=globals().get(f"s_{_n}_ov", lambda D, t, c, a: None),
                     cam=globals().get(f"s_{_n}_cam", _cam1))
