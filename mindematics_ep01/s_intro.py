"""Shots: prologue + chapter 1. Each function draws one narration line: f(c, t, x)."""
from motion import *

def navy(c, t=0.0, top="#1D2D50", bot="#0B132B", dots=True):
    sky(c, top, bot)
    if dots:
        for i in range(40):
            r = random.Random(i); circle(c, r.uniform(0, W), r.uniform(0, H), r.uniform(1, 2.2), "#FFFFFF", 0.15 + 0.1 * math.sin(t + i))

def headline(c, s, t, t0=0.2, y=120, size=62, col=IVORY, kind="display"):
    rise_text(c, s, W / 2, y, size, t0, t, col, kind)

def kicker(c, s, t, t0=0.1, y=70, col=GOLD):
    if t < t0: return
    g = eout(ph(t, t0, t0 + 0.4)); text(c, s, W / 2, y, 26, col, g, "semi")

# ------------------------------------------------------------------ PROLOGUE
def wake(c, t, x):
    p = ease(ph(t, 0.2, x.dur * 0.8)); up = t > x.dur * 0.42
    with camera(c, 1.0 + 0.1 * ease(t / x.dur), 980, 560):
        grad_rect(c, 0, 0, W, H, mix("#2B2D42", "#E8A87C", p * 0.6), mix("#1B1B2F", "#C38D9E", p * 0.5))
        wx, wy, ww, wh = 960, 150, 780, 520
        c.save(); c.clipRect(skia.Rect.MakeXYWH(wx, wy, ww, wh))
        grad_rect(c, wx, wy, ww, wh, mix("#0B132B", "#FF9E7A", p), mix("#1C2541", "#FFD6A5", p))
        sun(c, wx + 560, wy + wh + 40 - p * 300, 60, "#FFE8A3")
        with at(c, wx - 40, wy + wh + 40, 0.7): skyline(c, 0, t, p < 0.6, 3, 1.0, mix("#1C2541", "#6D597A", p))
        c.restore()
        rect(c, wx - 18, wy - 18, ww + 36, 18, "#6B4F3A", 1, 4); rect(c, wx - 18, wy + wh, ww + 36, 24, "#6B4F3A", 1, 4)
        rect(c, wx - 18, wy, 18, wh, "#6B4F3A"); rect(c, wx + ww, wy, 18, wh, "#6B4F3A"); rect(c, wx + ww / 2 - 8, wy, 16, wh, "#6B4F3A")
        rect(c, 0, 880, W, 200, mix("#3D2C2E", "#8D6E63", p))
        # bed
        rect(c, 120, 720, 720, 170, "#8D5B4C", 1, 18); rect(c, 100, 600, 40, 290, "#6F4E37", 1, 10)
        rect(c, 140, 700, 680, 50, "#F8F9FA", 1, 20); rect(c, 160, 660, 150, 60, "#FFFFFF", 1, 26)
        if not up:
            circle(c, 250, 680, 34, SKINS[0]); arc(c, 250, 676, 36, 180, 180, "#4A3022", 18)
            rect(c, 290, 690, 520, 70, "#5E60CE", 1, 30)
            for k in range(3):
                q = (t * 0.6 + k / 3) % 1; text(c, "z", 330 + q * 80 + k * 10, 600 - q * 140, 30 + q * 20, IVORY, 1 - q, "display")
        else:
            person(c, 270, 800, 1.15, CAST["modern"], "cheer", t, 1, mood="smile")
            rect(c, 200, 700, 620, 80, "#5E60CE", 1, 30)
        rect(c, 870, 780, 90, 110, "#6F4E37", 1, 6); rect(c, 870, 730, 90, 56, "#1B1B1D", 1, 10)
        if int(t * 2) % 2 or up: text(c, "7:00", 915, 758, 30, "#FF4D4D", 1, "mono")

def _shop(c, x, y, kind, g, t):
    if g >= 1: return
    sy = 1 - ease(g)
    with at(c, x, y, 1.0, 0, 1.0 + 0.2 * ease(g)):
        c.save(); c.scale(1, sy)
        if kind == "SUPERMARKET":
            rect(c, -170, -300, 340, 300, "#E9F5DB", 1, 6); rect(c, -170, -300, 340, 70, "#2A9D8F", 1, 6)
            rect(c, -140, -200, 180, 140, "#A8DADC", 1, 6); rect(c, 70, -150, 70, 150, "#457B9D", 1, 4)
            text(c, "SUPERMARKET", 0, -265, 34, "#FFFFFF", 1, "display")
        elif kind == "RESTAURANT":
            rect(c, -170, -300, 340, 300, "#FFE5D9", 1, 6);
            for k in range(8): rect(c, -170 + k * 42.5, -230, 42.5, 40, RED if k % 2 else "#FFFFFF")
            rect(c, -170, -300, 340, 70, "#9D0208", 1, 6); text(c, "RESTAURANT", 0, -265, 34, "#FFFFFF", 1, "display")
            rect(c, -140, -170, 150, 110, "#FFD6A5", 1, 6); rect(c, 60, -150, 70, 150, "#6F4E37", 1, 4)
        else:
            rect(c, -170, -300, 340, 300, "#E5E5E5", 1, 4); poly(c, [(-190, -300), (0, -380), (190, -300)], "#CED4DA")
            for k in range(6): rect(c, -150 + k * 56, -280, 30, 280, "#FFFFFF", 1, 6)
            text(c, "BANK", 0, -322, 34, INK, 1, "display")
        c.restore()

def vanish(c, t, x):
    sky(c, "#A2D2FF", "#F1FAEE"); clouds(c, t, 3, 150, 14, 2)
    skyline(c, 760, t, False, 4, 0.7, "#ADB5BD")
    ground(c, 760, "#CED4DA"); rect(c, 0, 900, W, 180, "#6C757D")
    for k in range(0, W, 160): rect(c, k, 980, 80, 10, "#F8F9FA")
    for i, (kind, word) in enumerate([("SUPERMARKET", "supermarkets"), ("RESTAURANT", "restaurants"), ("BANK", "banks")]):
        t0 = x.w(word); g = ph(t, t0 + 0.1, t0 + 0.6)
        _shop(c, 260 + i * 450, 900, kind, g, t); poof(c, 260 + i * 450, 760, t0 + 0.2, t, 140, "#FFFFFF")
    tp = x.w("smartphones")
    has = t < tp + 0.25
    person(c, 1640, 920, 1.25, CAST["modern2"], "give" if has else "shrug", t, -1, "phone" if has else None, mood="smile" if has else "wow")
    poof(c, 1560, 760, tp + 0.2, t, 60)
    for k in range(3): car(c, (k * 700 + t * 220) % (W + 400) - 200, 1040, [CORAL, BLUE, SAND][k], 0.9)
    for i, wd in enumerate(["supermarkets", "restaurants", "banks", "smartphones"]):
        t0 = x.w(wd)
        if t > t0:
            g = eout(ph(t, t0, t0 + 0.35))
            pill(c, 60, 60 + i * 70, 420, 56, CHAR, 0.75 * g); text(c, "NO " + wd.upper(), 80, 88 + i * 70, 28, IVORY, g, "display", "l")
            line(c, 80, 88 + i * 70, 80 + tw("NO " + wd.upper(), 28) * eout(ph(t, t0 + 0.2, t0 + 0.6)), 88 + i * 70, RED, 5, g)

def alone(c, t, x):
    tc = x.w("clothes")
    if t < tc - 0.15:
        sky(c, "#FFB703", "#FFE8A3"); sun(c, 1500, 200, 90, "#FFF3B0")
        hills(c, 640, 50, "#BC6C25", 3); ground(c, 760, "#A47148", "#7F5539")
        for r in range(6):
            y = 800 + r * 46; line(c, 0, y, W, y, "#6F4518", 6)
            for k in range(0, int(400 + t * 160), 60): line(c, k, y - 4, k, y - 26, "#55A630", 6)
        px = 420 + t * 160
        person(c, px, 900, 1.5, CAST["farmer"], "work", t, 1, "hoe", mood="sad")
        for k in range(3):
            q = (t * 1.2 + k / 3) % 1; circle(c, px + 40, 560 + q * 70, 7 * (1 - q), "#8ECAE6", 1 - q)
        headline(c, "Grow your own food", t, 0.4, 110, 64, INK)
    else:
        u = t - tc
        sky(c, "#6D4C41", "#3E2723"); rect(c, 0, 880, W, 200, "#5D4037")
        rect(c, 760, 300, 24, 600, "#8D6E63", 1, 6); rect(c, 1340, 300, 24, 600, "#8D6E63", 1, 6); rect(c, 760, 290, 604, 26, "#8D6E63", 1, 6)
        for k in range(0, 560, 14): line(c, 790 + k, 320, 790 + k, 780, "#F1E3C6", 3)
        rows = int(u * 9)
        for r in range(min(rows, 40)): rect(c, 784, 770 - r * 11, 556, 11, ["#C1121F", "#E9C46A", "#1D3557", "#2A9D8F"][(r // 4) % 4])
        person(c, 600, 900, 1.5, CAST["farmer"], "work", u, 1, mood="sad")
        headline(c, "Make your own clothes", u, 0.1, 110, 64, IVORY)

def survive(c, t, x):
    cyc = (t / 3.2) % 1; day = 0.5 + 0.5 * math.sin(cyc * 6.283 - 1.57)
    sky(c, mix("#0B132B", "#8ECAE6", day), mix("#3A506B", "#FFF3D6", day))
    ang = cyc * 6.283
    sx, sy = W / 2 - math.cos(ang) * 900, 900 - math.sin(ang) * 700
    if sy < 900: sun(c, sx, sy, 60)
    mx, my = W / 2 + math.cos(ang) * 900, 900 + math.sin(ang) * 700
    if my < 900: moon(c, mx, my, 40)
    hills(c, 700, 60, mix("#1B4332", "#95D5B2", day), 2); ground(c, 820, mix("#1B4332", "#74C69D", day))
    for k in range(4): hut(c, 160 + k * 520, 860, 1.0)
    person(c, 460, 1000, 1.0, CAST["farmer"], "work", t, 1, "hoe")
    person(c, 760, 1000, 1.0, CAST["builder"], "hammer", t, -1, "hammer")
    person(c, (300 + t * 120) % W, 1000, 1.0, CAST["weaver"], "carry", t, 1, "pot")
    person(c, 1300, 1000, 1.0, CAST["potter"], "work", t + 1, -1, "basket")
    person(c, 1600, 1000, 1.0, CAST["hunter"], "walk", t, -1, "spear")
    pill(c, W / 2 - 110, 40, 220, 64, CHAR, 0.7); text(c, f"DAY {int(t / 3.2) + 1}", W / 2, 72, 34, IVORY, 1, "mono")

def idea(c, t, x):
    te = x.w("extraordinary")
    with camera(c, 1.0 + 0.3 * ease(t / x.dur), 960, 520):
        sky(c, "#3D405B", "#F2CC8F"); hills(c, 760, 50, "#3D405B", 4, 0.003, t * 20); ground(c, 900, "#2B2D42")
        person(c, 960, 980, 2.4, CAST["farmer"], "think" if t < te else "point", t, 1, mood="smile" if t < te else "wow")
        if t > te - 0.2: bulb(c, 1020, 340, 1.4 * back(ph(t, te - 0.2, te + 0.3)), t, ease(ph(t, te - 0.2, te + 0.3)))

JUG = ["hoe", "pot", "hammer", "wheat", "sack"]
def juggle(c, t, x):
    sky(c, "#BDE0FE", "#FFFFFF"); ground(c, 860, "#A7C957")
    fall = ph(t, x.dur * 0.55, x.dur * 0.8)
    person(c, 960, 960, 1.6, CAST["farmer"], "juggle" if fall < 0.05 else "sad", t, 1, mood="wow" if fall < 0.05 else "sad")
    for i, pr in enumerate(JUG):
        a_ = t * 3.2 + i / 5 * 6.283
        px, py = 960 + math.cos(a_) * 200, 460 + math.sin(a_) * 70
        if fall > 0: py = lerp(py, 900, ein(fall)); px += (i - 2) * 120 * fall
        if pr in ("hoe", "hammer"): draw_prop(c, pr, px, py, (t * 300 + i * 70) % 360 if fall == 0 else 80, 1, t)
        else: item(c, pr, px, py, 1.3, t)
    if fall >= 1: text(c, "Too much to do alone", W / 2, 150, 60, INK, ph(t, x.dur * 0.8, x.dur * 0.9), "display")

def tript(c, t, x):
    navy(c, t)
    words = ["specialise", "exchange", "collaborate"]
    for i, wd in enumerate(words):
        t0 = x.w(wd)
        if t < t0: continue
        g = back(ph(t, t0, t0 + 0.45)); u = t - t0
        cx = 340 + i * 620
        with at(c, cx, 540 + 60 * (1 - g), 0.6 + 0.4 * g):
            card(c, -270, -330, 540, 560, "#F1FAEE", 1, 28)
            c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-270, -330, 540, 560), 28, 28), True)
            grad_rect(c, -270, -330, 540, 560, "#BDE0FE", "#F1FAEE"); rect(c, -270, 80, 540, 160, "#A7C957")
            if i == 0:
                for r in range(3):
                    for k in range(8): line(c, -10 + k * 30, 120 + r * 30, -6 + k * 30, 96 + r * 30, "#C9A227", 5)
                person(c, -120, 190, 1.0, CAST["farmer"], "work", u, 1, "hoe")
            elif i == 1:
                q = (math.sin(u * 2.2) + 1) / 2
                person(c, -150, 190, 1.0, CAST["farmer"], "give", u, 1); person(c, 150, 190, 1.0, CAST["maker"], "give", u, -1)
                item(c, "sack", lerp(-80, 80, q), 20 - math.sin(q * math.pi) * 50, 0.9); item(c, "tool" if False else "pot", lerp(80, -80, q), -10 - math.sin(q * math.pi) * 30, 0.8)
            else:
                rect(c, -220, -80, 440, 26, "#9C6644", 1, 8)
                for j in range(4): person(c, -165 + j * 110, 190, 0.95, CASTL[j], "carry", u + j * 0.2, 1)
            c.restore()
            text(c, wd.upper(), 0, 300, 44, [IVORY, GOLD, CORAL][i], 1, "display")

def grow(c, t, x):
    p = clamp(t / (x.dur * 0.92)); era = min(8, int(p * 9)); f = p * 9 - era
    era_scene(c, era, t * 2)
    if f > 0.82 and era < 8:
        with layer(c, (f - 0.82) / 0.18): era_scene(c, era + 1, t * 2)
    pill(c, W - 460, 40, 400, 64, CHAR, 0.7); text(c, ERA_NAMES[era].upper(), W - 260, 72, 28, IVORY, 1, "display")

def business(c, t, x):
    with camera(c, 1.0 + 0.08 * ease(t / x.dur), 960, 560): era_scene(c, 8, t * 2)
    rect(c, 0, 0, W, H, "#000000", 0.35)
    t0 = x.w("business", 0, 0.2)
    pop_text(c, "Business.", W / 2, 480, 220, t0, t, IVORY, "black")
    if t > t0 + 0.2: line(c, W / 2 - 420 * eout(ph(t, t0 + 0.2, t0 + 0.8)), 620, W / 2 + 420 * eout(ph(t, t0 + 0.2, t0 + 0.8)), 620, RED, 10)

def delivery(c, t, x):
    ta, tt = x.w("arrive"), x.w("trillions")
    if t < ta - 0.1:
        world_map(c, "#2B4162", "#0B132B")
        a_, b_ = WCITY["China"], WCITY["USA"]
        g = ease(ph(t, 0.3, ta - 0.3))
        pts = [(a_[0] + (b_[0] + W - a_[0]) * q / 40, a_[1] - math.sin(q / 40 * math.pi) * 120) for q in range(41)]
        pts = [((px if px < W else px - W), py) for px, py in pts]
        pin(c, *a_, CORAL, 1.2); text(c, "Made here", a_[0], a_[1] + 40, 28, IVORY, 1, "semi")
        k = int(40 * g)
        seg = [p_ for p_ in pts[:k + 1] if p_[0] >= a_[0]]
        if len(seg) > 1: polyline(c, seg, GOLD, 6)
        seg2 = [p_ for p_ in pts[:k + 1] if p_[0] < a_[0]]
        if len(seg2) > 1: polyline(c, seg2, GOLD, 6)
        if k > 0:
            px, py = pts[min(k, 40)]; item(c, "box", px, py - 20, 0.5)
        pin(c, *b_, TEAL, 1.2 * eout(ph(t, ta - 0.8, ta - 0.4)))
        headline(c, "Thousands of kilometres…", t, 0.4, 110, 58)
    elif t < tt - 0.2:
        u = t - ta
        sky(c, "#A2D2FF", "#F1FAEE"); clouds(c, t, 3, 140, 14, 5); ground(c, 820, "#90BE6D"); rect(c, 0, 900, W, 180, "#6C757D")
        house(c, 1260, 820, 1.4, door_open=ease(ph(u, 1.6, 2.0)))
        tx = lerp(-300, 640, eout(ph(u, 0, 1.0))); truck(c, tx, 1000, TEAL, 1.2)
        if u > 1.0: item(c, "parcel", 1120, 790, 1.4)
        if u > 1.9: person(c, 1300, 830, 1.2, CAST["modern"], "cheer", u, -1)
        headline(c, "…at your door within days", u, 0.1, 110, 58, INK)
    else:
        u = t - tt
        era_scene(c, 8, t * 2); rect(c, 0, 0, W, H, "#000000", 0.45)
        g = eout(ph(u, -0.1, 1.6))
        text(c, f"${1e12 * g:,.0f}", W / 2, 470, 140, GOLD, 1, "black", shadow=True)
        rise_text(c, "Some companies are valued in the trillions", W / 2, 610, 44, 0.6, u, IVORY, "semi")

def split(c, t, x):
    tg, tc = x.w("grain"), x.w("corporations")
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 0, W / 2, H)); era_scene(c, 1, t); c.restore()
    c.save(); c.clipRect(skia.Rect.MakeXYWH(W / 2, 0, W / 2, H)); era_scene(c, 8, t)
    g = eout(ph(t, tc, tc + 2.5))
    pts = [(1020 + i * 90, 640 - (i ** 1.7) * 9 * g) for i in range(10)]
    polyline(c, pts, "#72EFDD", 8)
    if t > tc + 1.0: item(c, "chip", 1700, 300, 1.6 * back(ph(t, tc + 1.0, tc + 1.5)))
    c.restore()
    rect(c, W / 2 - 4, 0, 8, H, IVORY)
    q = (math.sin(t * 2.4) + 1) / 2
    person(c, 250, 1000, 1.1, CAST["farmer"], "give", t, 1); person(c, 690, 1000, 1.1, CAST["maker"], "give", t, -1)
    item(c, "sack", lerp(340, 600, q), 820 - math.sin(q * math.pi) * 60, 1.0); draw_prop(c, "tool", lerp(600, 340, q), 860 - math.sin(q * math.pi) * 40, 90, -1)
    if t > tg - 0.2: card(c, 140, 60, 680, 90, CHAR, 0.75 * eout(ph(t, tg - 0.2, tg + 0.2)), 20, False); text(c, "Exchanging grain & tools", 480, 105, 42, IVORY, eout(ph(t, tg - 0.2, tg + 0.2)))
    if t > tc - 0.2: card(c, 1100, 60, 680, 90, CHAR, 0.75 * eout(ph(t, tc - 0.2, tc + 0.2)), 20, False); text(c, "Corporations · markets · AI", 1440, 105, 42, IVORY, eout(ph(t, tc - 0.2, tc + 0.2)))

def rewind(c, t, x):
    p = ease(clamp(t / (x.dur * 0.85))); era = max(0, 8 - int(p * 9))
    era_scene(c, era, -t * 6, -t * 400)
    for k in range(5):
        y = (k * 230 + t * 900) % H; rect(c, 0, y, W, 6, "#FFFFFF", 0.12)
    yr = int(2026 - p * 12026); s = f"{yr} CE" if yr > 0 else f"{-yr:,} BCE"
    card(c, W / 2 - 300, 50, 600, 150, CHAR, 0.85, 24, False)
    text(c, "◀◀  REWIND", W / 2, 90, 28, CORAL, 1, "display"); text(c, s, W / 2, 152, 64, IVORY, 1, "mono")

# ------------------------------------------------------------------ CHAPTER 1
def plant(c, t, x):
    ta = x.w("agricultural")
    sky(c, "#89C2D9", "#E9F5DB"); sun(c, 1550, 200, 70); clouds(c, t, 3, 150, 10, 1)
    hills(c, 650, 70, "#95D5B2", 1); hills(c, 760, 40, "#74C69D", 5); ground(c, 830, "#52B788")
    for k in (120, 300, 1650, 1800): tree(c, k, 840, 1.1, "#2D6A4F", math.sin(t + k) * 2)
    g = ph(t, 1.0, x.dur)
    span = 900 * ease(g)
    for r in range(5):
        y = 880 + r * 40
        for k in range(-30, 31):
            px = 960 + k * 30
            if abs(px - 960) > span: continue
            dist = abs(px - 960) / max(1, span); hgt = 8 + 34 * (1 - dist) * min(1, g * 1.6)
            line(c, px, y, px, y - hgt, "#55A630" if g < 0.65 else "#C9A227", 5)
    person(c, 960, 900, 1.3, CAST["farmer"], "work", t, 1, "hoe")
    for i in range(2): person(c, -100 + t * 90 + i * 110, 1010, 1.0, CAST["hunter"], "walk", t, 1, "spear", i)
    if t > ta - 0.2:
        card(c, W / 2 - 520, 70, 1040, 170, CHAR, 0.7 * eout(ph(t, ta - 0.2, ta + 0.2)), 28, False)
        pop_text(c, "The Agricultural Revolution", W / 2, 135, 66, ta - 0.2, t, IVORY, "display")
        rise_text(c, "c. 10,000 BCE", W / 2, 205, 32, ta + 0.2, t, GOLD, "semi")

def domestic(c, t, x):
    sky(c, "#8ECAE6", "#FFF3D6"); sun(c, 300, 200, 60); clouds(c, t, 3, 150, 12, 2)
    hills(c, 680, 60, "#A7C957", 7); ground(c, 800, "#7AA95C")
    for k in range(0, 9): line(c, 120 + k * 70, 900, 120 + k * 70, 990, "#7F5539", 10)
    line(c, 110, 920, 690, 920, "#7F5539", 8); line(c, 110, 960, 690, 960, "#7F5539", 8)
    for i in range(5):
        q = ease(ph(t, 0.3 + i * 0.25, 3.2 + i * 0.25))
        sx = lerp(1300 + i * 110, 200 + i * 110, q)
        (sheep if i % 2 else goat)(c, sx, 1000 - (i % 2) * 30, 1.0, t * (1 - q * 0.9), -1, walking=q < 1) if i % 2 else goat(c, sx, 1000, 1.0, t * (1 - q * 0.9), -1)
    person(c, lerp(1850, 900, ease(ph(t, 0.3, 3.6))), 1020, 1.1, CAST["hunter"], "walk" if t < 3.6 else "point", t, -1, None)
    ts = x.w("settling")
    for i, hx in enumerate((1000, 1260, 1520, 1780)):
        g = back(ph(t, ts + i * 0.22, ts + i * 0.22 + 0.6))
        if g > 0:
            with at(c, hx, 830, 1.0, 0, 1.0): c.save(); c.scale(1, max(0.01, g)); hut(c, 0, 0, 0.9); c.restore()
    for i, (wd, s) in enumerate([("cultivating", "Crops"), ("domesticating", "Animals"), ("settling", "Permanent homes")]):
        t0 = x.w(wd)
        if t > t0:
            g = eout(ph(t, t0, t0 + 0.35)); pill(c, 60, 60 + i * 76, 420, 60, CHAR, 0.75 * g)
            circle(c, 96, 90 + i * 76, 14, GOLD, g); text(c, s, 126, 90 + i * 76, 32, IVORY, g, "display", "l")

def surplus(c, t, x):
    ts = x.w("surplus")
    sky(c, "#8ECAE6", "#FFF3D6"); ground(c, 820, "#A7C957")
    with at(c, 1100, 840, 1.0):
        rect(c, -320, -380, 640, 380, "#C8A27A", 1, 10); poly(c, [(-360, -360), (0, -560), (360, -360)], "#8C6A3F")
        rect(c, -270, -330, 540, 330, "#6F4E37", 1, 8)
        n = int(min(46, t * 3.5 + max(0, t - ts) * 16))
        for i in range(n):
            r_, col = divmod(i, 9); sx = -230 + col * 56 + (r_ % 2) * 20; sy = -36 - r_ * 52
            if sy < -320: sx = -420 + (i * 97) % 840; sy = -20
            item(c, "sack", sx, sy, 0.9)
    for i in range(3):
        q = (t * 0.33 + i / 3) % 1
        person(c, lerp(-60, 720, q), 1000, 1.0, CASTL[i], "carry", t, 1, "sack", i)
    if t > ts - 0.1:
        pop_text(c, "Surplus.", 520, 300, 150, ts - 0.1, t, GOLD, "black"); burst(c, 520, 300, ts, t, GOLD, 14, 320)
        rise_text(c, "more food than people need right now", 520, 420, 36, ts + 0.4, t, INK, "semi", shadow=False)

TRADES = [("farmers", "FARMER", "hoe", "farmer"), ("potters", "POTTER", None, "potter"), ("builders", "BUILDER", "hammer", "builder"), ("weavers", "WEAVER", None, "weaver"), ("toolmakers", "TOOLMAKER", "hammer", "maker")]
def trades(c, t, x):
    sky(c, "#8ECAE6", "#FFF3D6"); hills(c, 700, 50, "#A7C957", 8); ground(c, 780, "#C2A878")
    tsp = x.w("specialise")
    if t < x.w("farmers") - 0.2:
        for k in range(5): person(c, 300 + k * 330, 960, 1.1, CASTL[k], "walk", t, 1 if k % 2 else -1, None, k)
        if t > tsp: pop_text(c, "Specialise!", W / 2, 300, 110, tsp, t, CORAL, "black")
        return
    for i, (wd, lab, pr, look) in enumerate(TRADES):
        t0 = x.w(wd)
        if t < t0: continue
        u = t - t0; g = back(ph(u, 0, 0.4)); cx = 220 + i * 370
        with at(c, cx, 960 + 80 * (1 - g), 1.0):
            if i == 0:
                for r in range(3):
                    for k in range(6): line(c, 60 + k * 26, -10 - r * 26, 64 + k * 26, -36 - r * 26, "#C9A227", 5)
            elif i == 1:
                oval(c, 110, -30, 120, 30, "#6F4E37"); w_ = 50 + 10 * math.sin(u * 5); item(c, "pot", 110, -70, 1.1)
            elif i == 2:
                for r in range(min(7, int(u * 2.5) + 1)): rect(c, 60, -24 - r * 22, 110, 20, "#BC4749", 1, 3)
            elif i == 3:
                rect(c, 60, -200, 12, 200, "#7F5539"); rect(c, 160, -200, 12, 200, "#7F5539")
                for r in range(min(12, int(u * 4))): rect(c, 72, -22 - r * 13, 88, 11, ["#C1121F", "#1D3557"][r % 2])
            else:
                rect(c, 70, -60, 100, 24, "#495057", 1, 4); rect(c, 100, -36, 40, 36, "#495057")
                if math.sin(u * 5) > 0.7:
                    for k in range(8): circle(c, 120 + math.cos(k) * 30, -80 + math.sin(k) * 20, 4, "#FFB703")
            person(c, -10, 0, 1.0, CAST[look], "hammer" if pr == "hammer" else "work", u, 1, pr)
        pill(c, cx - 100, 1000, 200, 50, CHAR, 0.8 * g); text(c, lab, cx, 1025, 26, IVORY, g, "display")

def twovill(c, t, x):
    tw_, tt = x.w("wheat"), x.w("tools")
    sky(c, "#8ECAE6", "#FFF3D6"); ground(c, 820, "#A7C957")
    rect(c, W / 2 - 4, 0, 8, H, IVORY)
    for r in range(4):
        for k in range(16): line(c, 80 + k * 40, 900 + r * 30, 84 + k * 40, 860 + r * 30, "#C9A227", 6)
    person(c, 480, 960, 1.7, CAST["farmer"], "work" if t > tw_ - 0.6 else "stand", t, 1, "wheat" if t > tw_ else None)
    rect(c, 1320, 840, 220, 40, "#495057", 1, 6); rect(c, 1390, 880, 80, 80, "#495057")
    person(c, 1150, 960, 1.7, CAST["maker"], "hammer" if t > tt - 0.6 else "stand", t, 1, "hammer")
    if t > tt and math.sin(t * 5) > 0.6:
        for k in range(10): circle(c, 1420 + math.cos(k) * 50, 800 + math.sin(k) * 30, 5, "#FFB703")
    if t > tw_ - 0.3: pill(c, 260, 80, 440, 64, CHAR, 0.8); text(c, "Great at growing wheat", 480, 112, 32, GOLD, eout(ph(t, tw_ - 0.3, tw_)), "display")
    if t > tt - 0.3: pill(c, 1220, 80, 440, 64, CHAR, 0.8); text(c, "Great at making tools", 1440, 112, 32, SKY, eout(ph(t, tt - 0.3, tt)), "display")

def swap(c, t, x):
    tb = x.w("benefit")
    sky(c, "#8ECAE6", "#FFF3D6"); hills(c, 720, 40, "#A7C957", 3); ground(c, 820, "#7AA95C")
    hut(c, 180, 860, 1.0); hut(c, 1740, 860, 1.0)
    g = ease(ph(t, 0, 1.6)); xa, xb = lerp(300, 760, g), lerp(1620, 1160, g)
    sw = ease(ph(t, 2.0, 3.2)); ch = t > tb - 0.25
    person(c, xa, 1000, 1.5, CAST["farmer"], "cheer" if ch else ("give" if g >= 1 else "walk"), t, 1, mood="smile")
    person(c, xb, 1000, 1.5, CAST["maker"], "cheer" if ch else ("give" if g >= 1 else "walk"), t, -1, mood="smile")
    ax, bx = xa + 90, xb - 90
    item(c, "wheat", lerp(ax, bx, sw), 700 - math.sin(sw * math.pi) * 120, 1.4)
    draw_prop(c, "tool", lerp(bx, ax, sw), 760 - math.sin(sw * math.pi) * 80, 80, -1)
    if ch:
        pop_text(c, "Both benefit.", W / 2, 230, 110, tb - 0.25, t, GOLD, "black")
        for i in range(10):
            q = ((t - tb) * 0.7 + i / 10) % 1
            text(c, "+", W / 2 + math.cos(i * 2.4) * 300 * q, 600 - q * 220, 50, GOLD, 1 - q, "black")

def division(c, t, x):
    navy(c, t)
    td = x.w("division")
    text(c, "MINDEMATICS EXPLAINS", W / 2, 90, 26, GOLD, 1, "semi")
    text(c, "What happens when people specialise?", W / 2, 150, 52, IVORY, 1, "display")
    rows = [("Each makes everything", 6, 2, 0.2), ("Specialise & exchange", 10, 4, 1.2)]
    for i, (lab, wheat, tools, t0) in enumerate(rows):
        y = 300 + i * 260; g = eout(ph(t, t0, t0 + 1.0))
        text(c, lab, 260, y, 36, IVORY, 1, "display", "l")
        for j, (nm, v, col) in enumerate([("Wheat", wheat, GOLD), ("Tools", tools, SKY)]):
            yy = y + 60 + j * 70; text(c, nm, 260, yy + 22, 28, IVORY, 0.8, "body", "l")
            bar(c, 420, yy, 1100 * v / 10, 46, col, g, 10)
            if g > 0.9: text(c, str(v), 440 + 1100 * v / 10, yy + 22, 32, IVORY, 1, "display", "l")
    text(c, "Illustrative model: two villagers, one season", W / 2, 880, 24, GREY, 1, "body")
    if t > td - 0.2:
        card(c, W / 2 - 520, 920, 1040, 110, RED, eout(ph(t, td - 0.2, td + 0.2)), 26, False)
        pop_text(c, "The division of labour", W / 2, 975, 62, td - 0.2, t, IVORY, "display", shadow=False)

def market(c, t, x):
    sky(c, "#90E0EF", "#FFE8C2"); hills(c, 640, 50, "#E9C46A", 2);
    ziggurat(c, 1500, 780, 0.8)
    for k in range(11): mudhouse(c, k * 180 - 40, 800, 140, 80 + (k * 37) % 70)
    ground(c, 800, "#E3C08D")
    for k in range(4): stall(c, 260 + k * 460, 900, [RED, TEAL, GOLD, "#6A4C93"][k], 1.0, [("pot", "basket"), ("sack", "fish"), ("wheat", "pot"), ("shoes", "basket")][k])
    for j in range(9):
        d = 1 if j % 2 else -1
        person(c, (j * 260 + t * 70 * d) % (W + 200) - 100, 1020 + (j % 3) * 16, 0.95, CASTL[j % len(CASTL)], "walk", t, d, ["sack", None, "pot", None, "basket"][j % 5], j)
    for j in range(4):
        q = ((t * 0.6 + j / 4) % 1); x0 = 300 + j * 420
        item(c, "coin", x0 + 120 * q, 760 - math.sin(q * math.pi) * 60, 0.8, t)
    headline(c, "Larger, more permanent, more complex", t, 0.6, 110, 52, INK)

def citygrow(c, t, x):
    tt, tc = x.w("towns"), x.w("cities", 1, x.w("cities"))
    if t < tt: era_scene(c, 1, t)
    else:
        era_scene(c, 2, t)
        if t > tc:
            g = back(ph(t, tc, tc + 0.8)); wh = 150 * clamp(g, 0, 1.1)
            rect(c, 0, 820 - wh, W, wh, "#C9A27E")
            for k in range(0, W, 40): rect(c, k, 820 - wh - 24, 24, 26, "#C9A27E")
            for k in range(120, W, 420): rect(c, k, 820 - wh - 70, 90, wh + 70, "#B08968", 1, 4)
            rect(c, W / 2 - 60, 820 - wh * 0.75, 120, wh * 0.75, "#6F4E37", 1, 50)
    for tq in (tt, tc): poof(c, W / 2, 760, tq, t, 300, "#F1E3C6")
    s = "Villages" + ("  →  Towns" if t > tt else "") + ("  →  Cities" if t > tc else "")
    card(c, W / 2 - 560, 60, 1120, 110, CHAR, 0.7, 26, False); text(c, s, W / 2, 115, 58, IVORY, 1, "display")

def scribe(c, t, x):
    sky(c, "#90E0EF", "#FFE8C2"); ground(c, 780, "#E3C08D")
    for k in range(9): mudhouse(c, k * 230 - 30, 780, 170, 110)
    rect(c, 1300, 860, 260, 26, "#8D6E4F", 1, 6); rect(c, 1320, 886, 20, 100, "#8D6E4F"); rect(c, 1520, 886, 20, 100, "#8D6E4F")
    item(c, "tablet", 1420, 830, 1.0)
    person(c, 1660, 1000, 1.3, CAST["scribe"], "work", t * 0.5, -1, "stylus")
    passed = 0
    for i in range(14):
        st = 0.4 + i * 0.85; q = (t - st) / 3.2
        if q < 0: continue
        px = -80 + q * 1400
        if px > 1240: passed += 1; continue
        if i % 3 == 2: sheep(c, px, 1010, 1.0, t, 1)
        else: item(c, ["sack", "pot", "sack"][i % 3], px, 980, 1.1)
    card(c, 80, 140, 520, 420, "#E6CCB2", 1, 30)
    rect(c, 110, 170, 460, 360, "#D4A373", 1, 24)
    for i in range(passed):
        r_, col = divmod(i, 7); tx_, ty_ = 150 + col * 60, 210 + r_ * 110
        poly(c, [(tx_ - 12, ty_), (tx_ + 12, ty_), (tx_, ty_ + 16)], "#7F5539"); line(c, tx_, ty_ + 12, tx_, ty_ + 70, "#7F5539", 6)
    pill(c, 120, 580, 440, 54, CHAR, 0.8); text(c, "URUK · c. 3300 BCE", 340, 607, 28, IVORY, 1, "display")
    text(c, f"Items recorded: {passed}", 340, 100, 34, INK, 1, "display")

def accounts(c, t, x):
    tn, ta = x.w("not"), x.w("accounts")
    navy(c, t, "#3D2C2E", "#1B1B1D")
    with at(c, 560, 520, 1.6): item(c, "scroll", 0, 0, 2.2)
    text(c, "Poems & stories", 560, 860, 44, "#D6CCC2", 1, "display")
    if t > tn:
        g = eout(ph(t, tn, tn + 0.4)); line(c, 330, 800, 330 + 460 * g, 800 - 560 * g, RED, 16)
    if t > ta - 0.2:
        g = back(ph(t, ta - 0.2, ta + 0.4))
        sparkle(c, 1360, 520, t, 260 * clamp(g), "#FFD166", clamp(g))
        with at(c, 1360, 520, 3.4 * g): item(c, "tablet", 0, 0, 1.0)
        text(c, "Accounts", 1360, 860, 64, GOLD, clamp(g), "black")

def sheet(c, t, x):
    navy(c, t)
    g = ease(ph(t, 0.8, x.dur * 0.65))
    with layer(c, 1 - g):
        with at(c, W / 2, 540, 5.0): item(c, "tablet", 0, 0, 1.0)
    with layer(c, g):
        card(c, 460, 200, 1000, 640, "#FFFFFF", 1, 16)
        rect(c, 460, 200, 1000, 70, "#1D7A46", 1, 16); rect(c, 460, 250, 1000, 20, "#1D7A46")
        for k in range(6): line(c, 460 + k * 200, 270, 460 + k * 200, 840, "#DEE2E6", 2)
        for k in range(10): line(c, 460, 270 + k * 57, 1460, 270 + k * 57, "#DEE2E6", 2)
        heads = ["Item", "Qty", "Unit", "Value", "Total"]
        for i, h in enumerate(heads): text(c, h, 560 + i * 200, 235, 30, "#FFFFFF", 1, "display")
        rows = [("Grain", "120", "sacks", "2", "240"), ("Sheep", "14", "head", "9", "126"), ("Oil", "30", "jars", "3", "90"), ("Rations", "60", "days", "1", "60")]
        for r_, row in enumerate(rows):
            for i, v in enumerate(row): text(c, v, 560 + i * 200, 300 + r_ * 57, 28, INK, clamp((t - 2 - r_ * 0.3) / 0.3), "mono")
    pill(c, W / 2 - 170, 900, 340, 70, GOLD if g > 0.5 else CORAL, 1); text(c, "Today" if g > 0.5 else "c. 3300 BCE", W / 2, 935, 36, CHAR, 1, "display")

def measure(c, t, x):
    sky(c, "#FFE8C2", "#F1FAEE"); ground(c, 860, "#E3C08D")
    tilt = math.sin(t * 2.0) * 12 * (1 - ph(t, x.dur * 0.75, x.dur))
    cx, cy = 820, 380
    rect(c, cx - 12, cy, 24, 480, "#7F5539", 1, 6); rect(c, cx - 120, 840, 240, 30, "#7F5539", 1, 8)
    with at(c, cx, cy, 1.0, tilt):
        line(c, -380, 0, 380, 0, "#9C6644", 14)
    r = math.radians(tilt)
    for side, (dx) in ((-1, -380), (1, 380)):
        px, py = cx + math.cos(r) * dx, cy + math.sin(r) * dx
        line(c, px, py, px - 90, py + 160, "#9C6644", 4); line(c, px, py, px + 90, py + 160, "#9C6644", 4)
        rect(c, px - 120, py + 160, 240, 16, "#9C6644", 1, 6)
        if side < 0: goat(c, px, py + 160, 1.3, 0, 1)
        else:
            item(c, "pot", px - 60, py + 128, 1.0); item(c, "pot", px + 10, py + 128, 1.0); item(c, "fish", px + 80, py + 140, 1.0)
    person(c, 1500, 980, 1.5, CAST["farmer"], "think", t, -1, mood="wow")
    pop_text(c, "?", 1600, 480, 200, 1.0, t, RED, "black")
    headline(c, "How many pots is a goat worth?", t, 0.5, 120, 60, INK)
