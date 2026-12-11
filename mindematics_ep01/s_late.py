"""Shots: chapters 6-10 and the epilogue."""
from motion import *
from s_intro import navy, headline, kicker

def gear(c, x, y, r, col, t=0.0, teeth=8, a=1.0):
    with at(c, x, y, 1, t * 60):
        for k in range(teeth):
            with at(c, 0, 0, 1, k * 360 / teeth): rect(c, -r * 0.18, -r * 1.22, r * 0.36, r * 0.4, col, a, 3)
        circle(c, 0, 0, r, col, a); circle(c, 0, 0, r * 0.38, "#FFFFFF", a * 0.9)

def monitor(c, x, y, s=1.0, scr="#219EBC"):
    with at(c, x, y, s):
        rect(c, -90, -70, 180, 120, "#2B2D42", 1, 10); rect(c, -80, -62, 160, 100, scr, 1, 6)
        rect(c, -12, 50, 24, 26, "#2B2D42"); rect(c, -50, 74, 100, 10, "#2B2D42", 1, 4)

def globe(c, x, y, r, t=0.0, col="#219EBC", land="#90BE6D"):
    circle(c, x, y, r, col)
    c.save(); p = skia.Path(); p.addCircle(x, y, r); c.clipPath(p, doAntiAlias=True)
    off = (t * 40) % (r * 4)
    for k in range(-1, 3):
        bx = x - r * 2 + k * r * 2 + off
        oval(c, bx, y - r * 0.3, r * 0.9, r * 0.6, land); oval(c, bx + r * 0.3, y + r * 0.35, r * 0.5, r * 0.7, land)
    c.restore()
    for k in (-0.5, 0, 0.5): oval(c, x, y + k * r, r * 2 * math.sqrt(1 - k * k), 4, "#FFFFFF", 0.0)
    arc(c, x, y, r, 0, 360, "#FFFFFF", 4, 0.5)

def icon(c, kind, x, y, s=1.0, t=0.0, col=None):
    with at(c, x, y, s):
        if kind == "gear": gear(c, 0, 0, 40, col or GREY, t)
        elif kind == "monitor": monitor(c, 0, 0, 0.5)
        elif kind == "globe": globe(c, 0, 0, 44, t)
        elif kind == "brain":
            circle(c, -18, -6, 34, col or CORAL); circle(c, 18, -6, 34, col or CORAL); circle(c, 0, 20, 30, col or CORAL)
            line(c, 0, -36, 0, 40, "#FFFFFF", 4)
            for k in range(3): circle(c, -20 + k * 20, -6 + (k % 2) * 20, 5, "#FFFFFF")
        elif kind == "container": container(c, -50, -24, 100, 48, col or RED)
        elif kind == "factory": factory(c, -10, 40, t, 0.28)
        elif kind == "person": person(c, 0, 50, 0.5, CAST["suit"], "stand", t, 1)
        elif kind == "ship": sailship(c, 0, 20, 0.3, t)
        elif kind == "chest": rect(c, -44, -20, 88, 56, BROWN, 1, 8); rect(c, -44, -30, 88, 20, "#9C6644", 1, 8); rect(c, -8, -10, 16, 16, GOLD)
        elif kind == "cloud": cloud(c, 0, 0, 0.7, 1, "#FFFFFF")
        elif kind == "house": house(c, 0, 40, 0.35)
        elif kind == "car": car(c, 0, 30, col or BLUE, 0.6)
        elif kind == "book":
            rect(c, -40, -50, 80, 100, col or TEAL, 1, 6); rect(c, -30, -40, 60, 14, "#FFFFFF", 0.8, 3)
        elif kind == "people":
            for k in range(3): person(c, -36 + k * 36, 50, 0.4, CASTL[k], "stand", t, 1)
        elif kind == "ballot":
            rect(c, -40, -10, 80, 60, "#457B9D", 1, 6); rect(c, -24, -4, 48, 8, CHAR); rect(c, -16, -50, 32, 44, "#FFFFFF", 1, 3)
            line(c, -8, -30, -2, -22, GREEN, 4); line(c, -2, -22, 10, -40, GREEN, 4)
        elif kind == "bag":
            rect(c, -36, -24, 72, 64, CORAL, 1, 8); arc(c, 0, -24, 20, 180, 180, CHAR, 5)
        elif kind == "scales":
            line(c, -46, -20, 46, -20, CHAR, 5); line(c, 0, -40, 0, 40, CHAR, 5); line(c, -26, 40, 26, 40, CHAR, 6)
            arc(c, -40, -4, 16, 0, 180, CHAR, 4); arc(c, 40, -4, 16, 0, 180, CHAR, 4)
        else: item(c, kind, 0, 0, 1.4, t)

def icard(c, x, y, lab, kind, g, s=1.4, t=0.0, w=300, h=300, col="#FFFFFF", tcol=INK, icol=None):
    if g <= 0: return
    b = back(g)
    with at(c, x, y + 40 * (1 - clamp(g)), 0.7 + 0.3 * b):
        card(c, -w / 2, -h / 2, w, h, col, 1, 26)
        icon(c, kind, 0, -h * 0.12, s, t, icol)
        text(c, lab, 0, h / 2 - 50, 32 if len(lab) < 14 else 26, tcol, 1, "display")

# ------------------------------------------------------------------ CHAPTER 6
def taylor(c, t, x):
    tp, tc = x.w("principles"), x.w("critics")
    crit = t > tc - 0.2
    sky(c, "#DEE2E6", "#F8F9FA") if not crit else sky(c, "#6C757D", "#343A40"); rect(c, 0, 820, W, 260, "#ADB5BD" if not crit else "#495057")
    rect(c, 1120, 700, 360, 120, "#6C757D", 1, 10)
    for k in range(3): gear(c, 1180 + k * 120, 650, 40, "#495057", t * (1 if k % 2 else -1))
    person(c, 1300, 960, 1.5, CAST["worker"], "hammer", t * (1.0 + 1.5 * crit), -1, "hammer")
    person(c, 760, 960, 1.5, CAST["suit"], "stopwatch", t, 1, "stopwatch", mood="smile")
    sec = (t * 7) % 60
    card(c, 520, 330, 300, 120, CHAR, 0.9, 20, False); text(c, f"00:{int(sec):02d}.{int((sec % 1) * 10)}", 670, 390, 50, GOLD, 1, "mono")
    if t > tp - 0.6:
        g = back(ph(t, tp - 0.6, tp))
        with at(c, 1650, 330, g):
            card(c, -170, -220, 340, 440, "#1D3557", 1, 12); rect(c, -150, -200, 12, 400, "#E9C46A")
            text(c, "The", 10, -130, 32, IVORY, 1, "body"); text(c, "Principles", 10, -80, 44, IVORY, 1, "display")
            text(c, "of Scientific", 10, -30, 36, IVORY, 1, "display"); text(c, "Management", 10, 20, 40, GOLD, 1, "display"); text(c, "F. W. Taylor · 1911", 10, 140, 24, "#ADB5BD", 1, "body")
    if crit:
        g = eout(ph(t, tc - 0.2, tc + 0.3))
        rect(c, 0, 0, W, H, RED, 0.1 * g)
        card(c, 120, 100, 760, 100, "#000000", 0.75 * g, 22, False); text(c, "Critics: workers as parts of a machine", 500, 150, 36, IVORY, g, "display")

def assembly(c, t, x):
    ti, tm = x.w("instead"), x.w("past")
    sky(c, "#E9ECEF", "#CED4DA"); rect(c, 0, 820, W, 260, "#ADB5BD")
    for k in range(6): rect(c, 80 + k * 320, 120, 200, 140, "#ADB5BD", 0.5, 8)
    pill(c, 60, 60, 640, 70, CHAR, 0.85); text(c, "HIGHLAND PARK · 1913–1914", 380, 95, 32, GOLD, 1, "display")
    if t < tm - 1.2:
        car(c, 960, 900, "#2B2D42", 2.0, old=True)
        for k in range(4):
            a_ = t * 0.8 + k * 1.57; person(c, 960 + math.cos(a_) * 420, 960 + math.sin(a_) * 40, 1.1, CAST["worker"], "walk", t, -1 if math.sin(a_) > 0 else 1, "tool" if False else None, k)
        if t > ti - 0.2: text(c, "Workers move around the car", W / 2, 260, 50, INK, ph(t, ti - 0.2, ti + 0.2), "display")
    else:
        u = t - (tm - 1.2)
        rect(c, 0, 900, W, 50, "#495057");
        for k in range(0, W + 80, 80): circle(c, (k - u * 160) % (W + 80), 925, 18, "#6C757D")
        for k in range(5):
            px = (k * 480 + u * 160) % (W + 480) - 240; prog = clamp(px / W)
            car(c, px, 900, mix("#ADB5BD", "#1B1B1D", prog), 1.4, old=True)
        for k in range(4): person(c, 300 + k * 440, 1010, 1.0, CAST["worker"], "hammer", u + k, -1, "hammer", k)
        pop_text(c, "The car moves past the workers", W / 2, 260, 56, 0.2, u, INK, "display", shadow=False)

def fordchart(c, t, x):
    navy(c, t)
    tn, te = x.w("ninety"), x.w("eighty")
    text(c, "Time to assemble one Model T", W / 2, 120, 52, IVORY, 1, "display")
    g1 = eout(ph(t, 0.4, 1.4)); bar(c, 360, 300, 1200 * g1, 120, GREY, 1, 14)
    text(c, "Before", 340, 360, 34, IVORY, 1, "display", "r"); text(c, "~12.5 hours (750 min)", 380 + 1200 * g1, 360, 36, IVORY, g1, "display", "l") if g1 < 0.99 else text(c, "~12.5 hours", 1420, 360, 40, CHAR, 1, "display")
    g2 = eout(ph(t, tn - 0.3, tn + 0.6))
    if g2 > 0:
        w2 = lerp(1200, 1200 * 93 / 750, g2); bar(c, 360, 500, w2, 120, GOLD, 1, 14)
        text(c, "After", 340, 560, 34, IVORY, 1, "display", "r"); text(c, f"~{int(lerp(750, 93, g2))} minutes", 390 + w2, 560, 40, GOLD, 1, "display", "l")
    if t > te - 0.3:
        g = back(ph(t, te - 0.3, te + 0.3))
        with at(c, W / 2, 820, g):
            circle(c, 0, 0, 140, RED); text(c, "-88%", 0, 0, 90, IVORY, 1, "black")

def system(c, t, x):
    sky(c, "#F1FAEE", "#E9F5DB")
    ts = x.w("system")
    z = 1 + 1.2 * (1 - ease(ph(t, ts - 0.6, ts + 0.8)))
    with camera(c, z, 1460, 620):
        nodes = [("Parts", "box", 300), ("Line", "gear", 760), ("Workers", "people", 1120), ("Model T", "car", 1460)]
        for i, (lab, kind, px) in enumerate(nodes):
            card(c, px - 130, 500, 260, 240, "#FFFFFF", 1, 24); icon(c, kind, px, 590, 1.4, t, "#2B2D42" if kind == "car" else None)
            text(c, lab, px, 700, 34, INK, 1, "display")
            if i < 3: arrow(c, px + 140, 620, nodes[i + 1][2] - 140, 620, TEAL, 8)
        q = (t * 0.4) % 1; item(c, "box", lerp(300, 1460, q), 470, 0.8)
    if t > ts - 0.2:
        g = eout(ph(t, ts - 0.2, ts + 0.3)); card(c, W / 2 - 520, 100, 1040, 130, CHAR, 0.9 * g, 26, False)
        text(c, "Not just a car: a system for building cars", W / 2, 165, 44, GOLD, g, "display")

def innovation(c, t, x):
    navy(c, t)
    tn = x.w("product")
    g0 = ph(t, tn - 0.2, tn + 0.3)
    with at(c, W / 2, 330, back(g0)):
        bulb(c, 0, -20, 1.6, t, 1); text(c, "New product", 0, 140, 40, IVORY, 1, "display")
    if g0 > 0.9: line(c, W / 2 - 160, 460, W / 2 + 160, 300, RED, 10, 0.8) if t > tn + 0.8 else None
    for i, (wd, lab, kind) in enumerate([("producing", "Producing", "factory"), ("delivering", "Delivering", "box"), ("organising", "Organising", "gear")]):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.3)
        icard(c, 460 + i * 500, 760, lab, kind, g, 1.6, t, 380, 300)
    kicker(c, "A BETTER WAY OF...", t, x.w("better", 0, 3) - 0.2, 570)

def office(c, t, x):
    sky(c, "#BDE0FE", "#F1FAEE")
    tp = x.w("professional")
    bx = W / 2
    rect(c, bx - 600, 300, 1200, 520, "#E9ECEF", 1, 10); rect(c, bx - 600, 260, 1200, 60, "#264653", 1, 10)
    text(c, "THE MODERN FIRM", bx, 290, 34, IVORY, 1, "display")
    deps = [("finance", "Finance", "coin", GOLD), ("marketing", "Marketing", "bag", CORAL), ("operations", "Operations", "gear", TEAL), ("strategy", "Strategy", "chess", BLUE)]
    for i, (wd, lab, kind, col) in enumerate(deps):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.3)
        if g <= 0: continue
        cx = bx - 450 + i * 300
        with at(c, cx, 560, 0.6 + 0.4 * back(g)):
            rect(c, -130, -160, 260, 320, col, 0.18, 14); rect(c, -130, -160, 260, 50, col, 1, 14)
            text(c, lab, 0, -134, 30, "#FFFFFF", 1, "display")
            if kind == "chess":
                circle(c, 0, -40, 22, CHAR); poly(c, [(-30, 40), (30, 40), (12, -20), (-12, -20)], CHAR); rect(c, -40, 40, 80, 14, CHAR, 1, 4)
            else: icon(c, kind, 0, -10, 1.3, t, col)
            person(c, 0, 150, 0.6, CASTL[i + 8 if i + 8 < len(CASTL) else i], "type", t, 1)
    if t > tp - 0.3:
        g = back(ph(t, tp - 0.3, tp + 0.3))
        person(c, bx + 760, 1000, 1.5 * clamp(g), CAST["suit"], "wave", t, -1, "briefcase")
        text(c, "The professional manager", bx, 900, 48, INK, clamp(g), "display")

def expand(c, t, x):
    world_map(c, "#3A506B", "#0B132B")
    order = ["USA", "Europe", "Brazil", "India", "China", "Africa"] + [k for k in WCITY if k not in ("USA", "Europe", "Brazil", "India", "China", "Africa")]
    hq = WCITY["USA"]
    for i, k in enumerate(order):
        if k not in WCITY: continue
        g = ph(t, 0.4 + i * 0.35, 0.9 + i * 0.35)
        if g <= 0: continue
        px, py = WCITY[k]
        if k != "USA": curve_arrow(c, hq[0], hq[1], px, py, -100, eout(g), GOLD, 4, 0.8)
        with at(c, px, py, back(g)): rect(c, -18, -46, 36, 46, IVORY, 1, 3); rect(c, -12, -40, 10, 8, "#219EBC"); rect(c, 2, -40, 10, 8, "#219EBC"); rect(c, -12, -26, 10, 8, "#219EBC"); rect(c, 2, -26, 10, 8, "#219EBC")
    headline(c, "Across the planet", t, 0.3, 120, 60)

# ------------------------------------------------------------------ CHAPTER 7
def metalbox(c, t, x):
    tc, ts, tb = x.w("computer"), x.w("smartphone"), x.w("box")
    navy(c, t)
    for i, (tq, kind, lab) in enumerate([(tc, "monitor", "Computer"), (ts, "phone", "Smartphone")]):
        if t > tq - 0.2:
            g = ph(t, tq - 0.2, tq + 0.2); cx = 560 + i * 800
            with at(c, cx, 420, back(g) * (1 - ph(t, tb - 0.6, tb - 0.2))):
                if kind == "monitor": monitor(c, 0, 0, 1.4)
                else: rect(c, -60, -110, 120, 220, "#2B2D42", 1, 20); rect(c, -50, -96, 100, 180, "#219EBC", 1, 10)
                line(c, -130, -130, 130, 130, RED, 14)
                text(c, "Not a " + lab.lower(), 0, 200, 36, IVORY, 1, "display")
    if t > tb - 0.4:
        q = ph(t, tb - 0.4, tb); y = lerp(-200, 640, ein(q))
        if q >= 1:
            sh = 14 * math.exp(-(t - tb) * 6) * math.sin((t - tb) * 60); c.translate(0, sh)
            poof(c, W / 2, 800, tb, t, 260, "#ADB5BD")
        rect(c, 0, 800, W, 280, "#2B2D42", 0.6)
        container(c, W / 2 - 330, y - 160, 660, 320, RED)
        text(c, "It was a metal box.", W / 2, 140, 72, GOLD, ph(t, tb, tb + 0.3), "black")

US = [(200, 300), (420, 260), (700, 250), (980, 230), (1260, 180), (1500, 170), (1660, 230), (1640, 330), (1560, 420), (1480, 520), (1440, 640), (1400, 760), (1460, 900), (1380, 960), (1300, 820), (1150, 760), (1000, 760), (900, 800), (780, 880), (640, 820), (460, 780), (300, 640), (200, 480)]
def idealx(c, t, x):
    tn, th, tf, tm = x.w("newark"), x.w("houston"), x.w("fifty"), x.w("malcom")
    rect(c, 0, 0, W, H, "#1D3557"); smooth_poly(c, US, "#E9D8A6")
    nw, hs = (1600, 300), (980, 790)
    pts = [nw, (1720, 400), (1560, 560), (1520, 760), (1440, 980), (1300, 900), (1180, 860), hs]
    sp = []
    for i in range(1, len(pts)):
        for q in range(12): sp.append((lerp(pts[i - 1][0], pts[i][0], q / 12), lerp(pts[i - 1][1], pts[i][1], q / 12)))
    sp.append(hs)
    g = ease(ph(t, tn, th + 2.5))
    draw_route(c, sp, g, "#FFFFFF", 6)
    for nm, (px, py), tq in (("Newark", nw, tn), ("Houston", hs, th)):
        if t > tq - 0.3: pin(c, px, py, RED, back(ph(t, tq - 0.3, tq + 0.2))); text(c, nm, px - 120 if nm == "Newark" else px, py + 50, 32, CHAR, 1, "display")
    px, py = along(sp, g)
    with at(c, px, py, 0.7):
        poly(c, [(-120, 0), (120, 0), (100, 40), (-100, 40)], "#495057")
        for k in range(6): container(c, -110 + k * 36, -30, 34, 30, CONT_COLS[k % 6])
    card(c, 80, 70, 560, 200, CHAR, 0.9, 26, False)
    text(c, "IDEAL X · 1956", 120, 120, 40, GOLD, 1, "display", "l")
    n = int(58 * eout(ph(t, tf - 0.3, tf + 0.9))) if t > tf - 0.3 else 0
    text(c, f"{n} containers", 120, 200, 56, IVORY, 1, "black", "l")
    if t > tm - 0.2:
        gg = eout(ph(t, tm - 0.2, tm + 0.3)); card(c, 80, 880, 620, 110, "#FFFFFF", gg, 22)
        person(c, 150, 975, 0.5, CAST["suit"], "wave", t, 1); text(c, "Entrepreneur Malcom McLean", 210, 935, 32, INK, gg, "display", "l")

def breakbulk(c, t, x):
    ts = x.w("standard")
    rect(c, W / 2 - 4, 0, 8, H, IVORY)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 0, W / 2, H))
    sky(c, "#ADB5BD", "#E9ECEF"); water(c, 820, t); rect(c, 0, 760, 560, 60, "#6F4E37")
    sailship(c, 760, 860, 1.2, t)
    for k in range(6):
        q = (t * 0.35 + k / 6) % 1; px = lerp(120, 700, q)
        person(c, px, 760, 0.9, CASTL[k % len(CASTL)], "carry", t, 1, ["sack", "pot", "basket"][k % 3], k)
    text(c, "BEFORE: piece by piece", W / 4, 120, 44, CHAR, 1, "display")
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeXYWH(W / 2, 0, W / 2, H))
    sky(c, "#8ECAE6", "#F1FAEE"); water(c, 820, t, "#1D6996"); rect(c, W / 2, 760, 560, 60, "#6C757D")
    containership(c, 1650, 860, t, 0.8)
    q = (t * 0.4) % 1
    crane(c, 1300, 760, t, 1.0)
    truck(c, 1060 + 40 * math.sin(t), 760, TEAL, 0.9)
    train(c, 1000 + ((t * 120) % 600), 1000, t, 3, 0.6)
    text(c, "AFTER: standard boxes", W * 0.75, 120, 44, CHAR, ph(t, ts - 0.3, ts), "display")
    c.restore()

def supplychain(c, t, x):
    world_map(c, "#3A506B", "#0B132B")
    steps = [("design", "Design", "USA", BLUE), ("components", "Components", "China", GOLD), ("sell", "Sell", "Europe", CORAL)]
    prev = None
    for i, (wd, lab, where, col) in enumerate(steps):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.4)
        if g <= 0: continue
        px, py = WCITY[where]
        if prev: curve_arrow(c, prev[0], prev[1], px, py, -140, eout(g), col, 6)
        with at(c, px, py - 60, back(g)): pill(c, -110, -30, 220, 60, col, 1); text(c, lab, 0, 0, 30, "#FFFFFF", 1, "display")
        circle(c, px, py, 10, col)
        prev = (px, py)
    th = x.w("hundreds")
    if t > th - 0.3:
        g = ph(t, th - 0.3, th + 1.2)
        cx, cy = 960, 820
        for k in range(int(120 * g)):
            r = random.Random(k); tx, ty = r.uniform(200, 1700), r.uniform(200, 700)
            line(c, tx, ty, cx, cy, "#72EFDD", 1, 0.25); circle(c, tx, ty, 4, "#72EFDD")
        rect(c, cx - 50, cy - 90, 100, 180, "#2B2D42", 1, 16); rect(c, cx - 40, cy - 78, 80, 150, "#219EBC", 1, 8)
        text(c, "1 phone · hundreds of suppliers", cx, 960, 36, IVORY, ph(t, th, th + 0.4), "display")

def gattwto(c, t, x):
    navy(c, t)
    tg, tw_ = x.w("general"), x.w("world")
    line(c, 260, 600, 1660, 600, IVORY, 6)
    for i, (tq, yr, nm, xx) in enumerate([(tg, "1947", "GATT", 460), (tw_, "1995", "WTO", 1460)]):
        g = ph(t, tq - 0.2, tq + 0.4)
        if g <= 0: continue
        with at(c, xx, 600, back(g)):
            circle(c, 0, 0, 22, GOLD); text(c, yr, 0, -70, 56, GOLD, 1, "black")
            card(c, -230, 60, 460, 150, "#FFFFFF", 1, 22); text(c, nm, 0, 110, 50, INK, 1, "black")
            text(c, ["General Agreement on", "World Trade"][i], 0, 160, 24, GREY, 1, "body"); text(c, ["Tariffs and Trade", "Organization"][i], 0, 186, 24, GREY, 1, "body")
    # tariff wall lowering
    hgt = 300 * (1 - ease(ph(t, tg, x.dur * 0.9)))
    for k in range(5): rect(c, 860 + (k % 2) * 0, 560 - hgt + k * hgt / 5, 200, hgt / 5 - 6, "#9C6644", 1, 4) if hgt > 10 else None
    text(c, "TARIFFS", 960, 520 - hgt, 30, CORAL, 1 if hgt > 10 else 0, "black")
    q = (t * 0.3) % 1; container(c, lerp(260, 1600, q), 520, 90, 50, CONT_COLS[int(t * 0.3) % 6])
    headline(c, "Trade rules expanded", t, 0.2, 130, 60)

def packets(c, t, x):
    ti = x.w("information")
    rect(c, 0, 0, W, H, "#0B132B")
    g = ease(ph(t, ti - 1.2, ti + 0.4))
    for r in range(4):
        y = 300 + r * 160; line(c, 0, y, W, y, mix("#6C757D", "#72EFDD", g), 4, 0.6)
        for k in range(6):
            px = ((k * 360 + t * (160 + 700 * g) * (1 if r % 2 else -1)) % (W + 300)) - 150
            col = CONT_COLS[(k + r) % 6]
            if g < 1:
                with layer(c, 1 - g): container(c, px - 60, y - 30, 120, 60, col)
            if g > 0:
                with layer(c, g): rect(c, px - 30, y - 18, 60, 36, "#72EFDD", 1, 8); text(c, "01", px, y, 20, "#0B132B", 1, "mono")
    text(c, "Goods" if g < 0.5 else "Information", W / 2, 150, 72, GOLD if g < 0.5 else "#72EFDD", 1, "black")

# ------------------------------------------------------------------ CHAPTER 8
def arpanet(c, t, x):
    rect(c, 0, 0, W, H, "#0B132B")
    t69, t89, t91 = x.w("1969"), x.w("1989"), x.w("1991")
    nodes = [(300, 400), (600, 300), (520, 640), (900, 500), (1200, 320), (1300, 700), (1600, 480), (1000, 800), (1700, 760), (760, 900)]
    n = 2 if t < t89 else int(lerp(4, len(nodes), ease(ph(t, t89, t91 + 1))))
    for i in range(n):
        for j in range(i):
            if (i * 3 + j) % 4 == 0 or j == i - 1: line(c, *nodes[i], *nodes[j], "#3A506B", 4)
    for i in range(n): circle(c, *nodes[i], 22, "#72EFDD"); glow(c, *nodes[i], 50, "#72EFDD", 0.3)
    if t < t89:
        q = ph(t, t69 + 0.5, t69 + 2.0); px, py = lerp(300, 600, q), lerp(400, 300, q)
        pill(c, px - 40, py - 26, 80, 52, GOLD, 1); text(c, "LO", px, py, 30, CHAR, 1, "mono")
        card(c, 80, 60, 560, 110, CHAR, 0.9, 22, False); text(c, "1969 · first ARPANET message", 360, 115, 34, IVORY, 1, "display")
    else:
        g = back(ph(t, t89 - 0.2, t89 + 0.4))
        with at(c, 1400, 220, g):
            card(c, -260, -150, 520, 300, "#FFFFFF", 1, 16); rect(c, -260, -150, 520, 44, "#DEE2E6", 1, 16)
            for k in range(3): circle(c, -230 + k * 26, -128, 8, [RED, GOLD, GREEN][k])
            text(c, "WorldWideWeb", 0, -60, 40, INK, 1, "display")
            for k in range(4): rect(c, -200, -10 + k * 30, 400 - (k % 2) * 120, 14, "#ADB5BD", 1, 6)
        lab = "1989 · the Web proposed" if t < t91 - 0.2 else "1991 · open to the public"
        card(c, 80, 60, 560, 110, CHAR, 0.9, 22, False); text(c, lab, 360, 115, 34, IVORY, 1, "display")

def companies(c, t, x):
    navy(c, t)
    ev = [("1995", "Online bookstore", "book", "Amazon"), ("2004", "Social network", "people", "Facebook"), ("2006", "Cloud computing", "cloud", "AWS"),
          ("2008", "Home sharing", "house", "Airbnb"), ("2009", "Ride hailing", "car", "Uber")]
    line(c, 160, 560, 1760, 560, IVORY, 4, 0.6)
    for i, (yr, lab, kind, nm) in enumerate(ev):
        t0 = x.w(yr, 0, 0.5 + i * 1.6); g = ph(t, t0 - 0.2, t0 + 0.3)
        if g <= 0: continue
        cx = 260 + i * 350
        circle(c, cx, 560, 14, GOLD)
        with at(c, cx, 380 if i % 2 == 0 else 740, 0.7 + 0.3 * back(g)):
            card(c, -150, -130, 300, 260, "#FFFFFF", 1, 24); icon(c, kind, 0, -40, 1.4, t, BLUE)
            text(c, nm, 0, 60, 36, INK, 1, "display"); text(c, lab, 0, 100, 24, GREY, 1, "body")
        text(c, yr, cx, 600 if i % 2 == 0 else 520, 32, GOLD, clamp(g), "mono")

def platform(c, t, x):
    navy(c, t)
    tp = x.w("platform")
    n = 12
    for k in range(n):
        a_ = k / n * 6.283 + t * 0.15; r_ = 380
        px, py = W / 2 + math.cos(a_) * r_ * 1.4, 560 + math.sin(a_) * r_
        g = ph(t, 0.3 + k * 0.1, 0.8 + k * 0.1)
        line(c, W / 2, 560, px, py, "#72EFDD", 3, 0.5 * g)
        q = (t * 0.6 + k / n) % 1; circle(c, lerp(W / 2, px, q), lerp(560, py, q), 6, GOLD, g)
        with at(c, px, py, g): person(c, 0, 40, 0.6, CASTL[k % len(CASTL)], "stand", t, 1)
    g = back(ph(t, tp - 0.4, tp + 0.2))
    with at(c, W / 2, 560, 0.4 + 0.6 * g):
        circle(c, 0, 0, 120, RED); circle(c, 0, 0, 100, "#D62839"); rect(c, -50, -70, 100, 140, "#FFFFFF", 1, 14); rect(c, -40, -56, 80, 100, "#219EBC", 1, 6)
    if t > tp - 0.2: pop_text(c, "The digital platform", W / 2, 110, 70, tp - 0.2, t, IVORY, "display")

def twosided(c, t, x):
    sky(c, "#F1FAEE", "#E9F5DB")
    th, tu, tr = x.w("hosts"), x.w("drivers"), x.w("rather")
    row = [("hosts", "Hosts", "house", "travellers", "Travellers", "people", 360), ("drivers", "Drivers", "car", "riders", "Riders", "people", 700)]
    for i, (w1, l1, k1, w2, l2, k2, y) in enumerate(row):
        t0 = x.w(w1); g = ph(t, t0 - 0.2, t0 + 0.3)
        if g <= 0: continue
        icard(c, 360, y, l1, k1, g, 1.4, t, 280, 240, icol=BLUE)
        icard(c, 1560, y, l2, k2, g, 1.4, t, 280, 240)
        with at(c, W / 2, y, back(g)): circle(c, 0, 0, 70, RED); rect(c, -24, -40, 48, 80, "#FFFFFF", 1, 8)
        for s_ in (-1, 1):
            q = (t * 0.6 + (s_ + 1) / 4) % 1
            line(c, 520, y, 1400, y, TEAL, 4, 0.5)
            circle(c, lerp(520, 1400, q if s_ > 0 else 1 - q), y + s_ * 20, 9, GOLD)
    if t > tr - 0.3:
        g = eout(ph(t, tr - 0.3, tr + 0.2)); card(c, W / 2 - 600, 880, 1200, 110, CHAR, 0.9 * g, 26, False)
        text(c, "Coordinates resources it doesn't own", W / 2, 935, 44, GOLD, g, "display")

def copies(c, t, x):
    navy(c, t)
    tc = x.w("copy")
    # left: factory stacks costs ; right: software copies
    text(c, "Factory", 480, 160, 50, IVORY, 1, "display"); text(c, "Software", 1440, 160, 50, "#72EFDD", 1, "display")
    rect(c, W / 2 - 2, 140, 4, 800, IVORY, 0.3)
    n = int(clamp(t / x.dur) * 30)
    for k in range(min(n, 12)):
        item(c, "box", 260 + (k % 4) * 140, 780 - (k // 4) * 120, 1.6); text(c, "$$", 260 + (k % 4) * 140, 830 - (k // 4) * 120, 22, GOLD, 1, "black")
    text(c, "each unit costs materials", 480, 900, 30, "#ADB5BD", 1, "body")
    g = ph(t, tc - 0.3, x.dur * 0.9)
    m = int(1 + 2 ** (g * 7))
    for k in range(min(m, 120)):
        col_, r_ = k % 12, k // 12
        rect(c, 1080 + col_ * 62, 260 + r_ * 62, 50, 50, "#72EFDD", 0.9, 8)
    text(c, f"{m:,} copies · ≈ $0 each", 1440, 900, 34, "#72EFDD", 1, "display")

def transforms(c, t, x):
    navy(c, t)
    for i, (wd, lab, kind, col) in enumerate([("machines", "Physical labour", "gear", GREY), ("computers", "Information", "monitor", BLUE), ("internet", "Connectivity", "globe", TEAL)]):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.4)
        if g <= 0: continue
        cx = 420 + i * 540
        with at(c, cx, 520, 0.6 + 0.4 * back(g)):
            circle(c, 0, -40, 170, col, 0.25); icon(c, kind, 0, -40, 2.4, t, col)
            text(c, ["Machines", "Computers", "The internet"][i], 0, 190, 48, IVORY, 1, "display")
            text(c, "→ " + lab, 0, 250, 32, GOLD, 1, "semi")

def whatif(c, t, x):
    rect(c, 0, 0, W, H, "#0B132B")
    g = ease(ph(t, 0.2, x.dur * 0.7))
    for k in range(40):
        r = random.Random(k); a_ = r.uniform(0, 6.283); rr = r.uniform(120, 320)
        px, py = W / 2 + math.cos(a_) * rr * 1.2, 500 + math.sin(a_) * rr * 0.9
        if r.random() < g: line(c, W / 2, 500, px, py, "#72EFDD", 2, 0.4); circle(c, px, py, 6, "#72EFDD")
    with at(c, W / 2, 500, 3.2): icon(c, "brain", 0, 0, 1, t, "#7B2CBF")
    glow(c, W / 2, 500, 300, "#7B2CBF", 0.3 * g)
    pop_text(c, "?", W / 2 + 300, 300, 200, x.w("intelligence", 0, 2), t, GOLD, "black")
    rise_text(c, "Tasks that once required human intelligence", W / 2, 900, 50, x.w("tasks", 0, 1), t, IVORY, "display")

# ------------------------------------------------------------------ CHAPTER 9
def chatui(c, t, x):
    sky(c, "#F1FAEE", "#DEE2E6")
    card(c, 360, 120, 1200, 760, "#FFFFFF", 1, 30)
    rect(c, 360, 120, 1200, 80, "#2B2D42", 1, 30); rect(c, 360, 170, 1200, 30, "#2B2D42")
    text(c, "AI assistant · November 2022", 960, 162, 34, IVORY, 1, "display")
    q = "Explain the history of business in one sentence."
    ans = "Humans learned to specialise, exchange and organise — and each new tool changed how value is created."
    k = int(clamp((t - 0.4) / 1.2) * len(q))
    pill(c, 1520 - tw(q[:k] or " ", 30, "body") - 50, 260, tw(q[:k] or " ", 30, "body") + 40, 64, BLUE, 1); text(c, q[:k], 1500, 292, 30, "#FFFFFF", 1, "body", "r")
    if t > 2.0:
        if t < 2.8:
            for j in range(3): circle(c, 460 + j * 30, 400, 9, GREY, 0.4 + 0.6 * ((math.sin(t * 8 - j) + 1) / 2))
        else:
            k2 = int(clamp((t - 2.8) / 2.5) * len(ans)); lines = wrap(ans[:k2] or " ", 32, 900, "body")
            card(c, 420, 360, 960, 60 + 48 * len(lines), "#E9ECEF", 1, 22, False)
            for j, ln in enumerate(lines): text(c, ln, 450, 400 + j * 48, 32, INK, 1, "body", "l")
    rect(c, 420, 790, 1080, 60, "#F1F3F5", 1, 30); text(c, "Message…", 460, 820, 28, GREY, 1, "body", "l")
    if t > x.w("mainstream", 0, 6) - 0.3:
        pop_text(c, "Generative AI goes mainstream", W / 2, 960, 50, x.w("mainstream", 0, 6) - 0.3, t, INK, "display", shadow=False)

def stages(c, t, x):
    navy(c, t)
    st = [("machines", "Machines", "gear", "produce goods"), ("computers", "Computers", "monitor", "process information"), ("internet", "The internet", "globe", "distribute it")]
    for i, (wd, lab, kind, dsc) in enumerate(st):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.4)
        if g <= 0: continue
        cx = 380 + i * 580
        icard(c, cx, 520, lab, kind, g, 2.0, t, 400, 380)
        text(c, dsc, cx, 780, 36, GOLD, clamp(g), "semi")
        if i < 2: arrow(c, cx + 220, 520, cx + 360, 520, IVORY, 6, clamp(g))

def capabilities(c, t, x):
    rect(c, 0, 0, W, H, "#10002B")
    with at(c, W / 2, 540, 1.0):
        rect(c, -110, -110, 220, 220, "#240046", 1, 24); rect(c, -90, -90, 180, 180, "#5A189A", 1, 16)
        text(c, "AI", 0, 0, 80, IVORY, 1, "black")
        for k in range(8):
            line(c, -110, -80 + k * 23, -140, -80 + k * 23, "#C77DFF", 4); line(c, 110, -80 + k * 23, 140, -80 + k * 23, "#C77DFF", 4)
    glow(c, W / 2, 540, 260, "#9D4EDD", 0.4)
    caps = [("language", "Language", "scroll"), ("reasoning", "Reasoning", "scales"), ("creativity", "Creativity", "bulb"), ("decision", "Decision-making", "chess")]
    for i, (wd, lab, kind) in enumerate(caps):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.4)
        if g <= 0: continue
        a_ = -2.4 + i * 1.6 + t * 0.1; px, py = W / 2 + math.cos(a_) * 620, 540 + math.sin(a_) * 330
        line(c, W / 2, 540, px, py, "#C77DFF", 3, 0.5 * clamp(g))
        with at(c, px, py, 0.6 + 0.4 * back(g)):
            card(c, -150, -90, 300, 180, "#FFFFFF", 1, 24)
            if kind == "bulb": bulb(c, 0, -30, 0.5, t, 1)
            elif kind == "chess": circle(c, 0, -50, 14, CHAR); poly(c, [(-20, 0), (20, 0), (8, -38), (-8, -38)], CHAR)
            else: icon(c, kind, 0, -20, 0.8, t)
            text(c, lab, 0, 50, 30, INK, 1, "display")

def workers(c, t, x):
    sky(c, "#E9ECEF", "#DEE2E6"); rect(c, 0, 820, W, 260, "#ADB5BD")
    rect(c, 300, 700, 1320, 30, "#6C757D", 1, 8)
    person(c, 600, 960, 1.6, CAST["modern"], "type" if t < 2.5 else "think", t, 1, mood="smile" if t < 2.5 else "wow")
    with at(c, 1320, 960, 1.6):
        rect(c, -50, -260, 100, 150, "#ADB5BD", 1, 16); rect(c, -70, -110, 140, 110, "#6C757D", 1, 10)
        circle(c, -18, -200, 12, "#72EFDD"); circle(c, 18, -200, 12, "#72EFDD"); line(c, 0, -260, 0, -290, "#6C757D", 5); circle(c, 0, -295, 8, RED)
        line(c, -60, -90, -100, -30 + 10 * math.sin(t * 6), "#6C757D", 14)
    for k in range(6):
        q = ease(ph(t, 0.4 + k * 0.3, 1.2 + k * 0.3))
        rect(c, lerp(500 + (k % 3) * 80, 1220 + (k % 3) * 80, q), 640 - (k // 3) * 50, 70, 40, [BLUE, GOLD, CORAL][k % 3], 1, 6)
    pop_text(c, "What happens to workers?", W / 2, 200, 70, x.w("workers", 0, 1.5) - 0.2, t, INK, "display", shadow=False)

def capture(c, t, x):
    navy(c, t)
    tw_, te, tp = x.w("captures"), x.w("entrepreneurs"), x.w("concentrate")
    g = ease(ph(t, 0.2, 1.6))
    cx, cy, r = 520, 560, 260
    cols = [GOLD, TEAL, CORAL, BLUE, "#9D4EDD"]
    a0 = -90
    for k, frac in enumerate([0.35, 0.2, 0.2, 0.15, 0.1]):
        p = skia.Path(); p.moveTo(cx, cy); p.arcTo(skia.Rect.MakeXYWH(cx - r, cy - r, 2 * r, 2 * r), a0, 360 * frac * g, False); p.close()
        c.drawPath(p, P(cols[k])); a0 += 360 * frac * g
    text(c, "Value AI creates", cx, cy + 330, 40, IVORY, 1, "display")
    pop_text(c, "Who captures it?", cx, 160, 60, tw_ - 0.2, t, GOLD, "display")
    if t > te - 0.3:
        g2 = ph(t, te - 0.3, te + 0.6)
        for k in range(5):
            px = 1100 + k * 150; q = ease(ph(g2, k * 0.1, k * 0.1 + 0.6))
            line(c, 1100, 820, px + 60, 820 - 400 * q, GREEN, 6, 0.7); circle(c, px + 60, 820 - 400 * q, 14, GREEN)
            person(c, px + 60, 820 - 400 * q + 14, 0.45, CASTL[k], "cheer", t, 1)
        text(c, "New paths for entrepreneurs", 1420, 880, 36, GREEN, clamp(g2), "display")
    if t > tp - 0.3:
        g3 = back(ph(t, tp - 0.3, tp + 0.4))
        with at(c, 1650, 820, g3): tower(c, 0, 0, 1.2, "#3C096C", t)
        text(c, "...or more concentrated power?", 1420, 960, 36, CORAL, ph(t, tp, tp + 0.4), "display")

def spiral(c, t, x):
    rect(c, 0, 0, W, H, "#0B132B")
    kinds = ["wheat", "coin", "ship", "chest", "factory", "gear", "container", "monitor", "brain"]
    g = ph(t, 0.2, x.dur * 0.75)
    pts = []
    for k in range(200):
        a_ = k / 200 * 6.283 * 2.2; rr = 40 + k * 2.1; pts.append((W / 2 + math.cos(a_) * rr * 1.3, 520 + math.sin(a_) * rr * 0.8))
    polyline(c, pts[:max(2, int(200 * g))], "#3A506B", 6)
    for i, kd in enumerate(kinds):
        j = int((i + 1) / len(kinds) * 199)
        if j / 199 > g: continue
        px, py = pts[j]; circle(c, px, py, 52, "#FFFFFF", 0.95); icon(c, kd, px, py, 0.8, t, BLUE)
    tw_ = x.w("know")
    rise_text(c, "We do not yet know.", W / 2, 80, 50, tw_ - 0.2, t, GOLD, "display")
    tb = x.w("business", 0, x.dur - 2)
    if t > tb - 0.2: pop_text(c, "...business changes with it.", W / 2, 990 - 60, 56, tb - 0.2, t, IVORY, "display")

# ------------------------------------------------------------------ CHAPTER 10
def recap_row(c, t, x, steps):
    navy(c, t)
    n = len(steps)
    for i, (wd, lab, kind) in enumerate(steps):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.3)
        if g <= 0: continue
        cols = 4 if n <= 8 else 5
        cx = W / 2 + ((i % cols) - (cols - 1) / 2) * 400; cy = 330 + (i // cols) * 330
        icard(c, cx, cy, lab, kind, g, 1.3, t, 340, 270)

def recap1(c, t, x):
    recap_row(c, t, x, [("agriculture", "Surplus", "wheat"), ("specialisation", "Productivity", "gear"), ("money", "Measured value", "coin"), ("trade", "Connected civilisations", "ship")])

def recap2(c, t, x):
    recap_row(c, t, x, [("corporations", "Pooled capital", "chest"), ("machines", "Production", "factory"), ("management", "Coordination", "people"), ("containers", "Supply chains", "container"),
                        ("internet", "Distribution", "globe"), ("AI", "Intellectual work", "brain")])

def challenges(c, t, x):
    navy(c, t)
    to, tc = x.w("opportunities"), x.w("challenges")
    for i, (tq, lab, col, kind) in enumerate([(to, "Opportunities", GREEN, "up"), (tc, "Challenges", CORAL, "warn")]):
        g = ph(t, tq - 0.2, tq + 0.4)
        if g <= 0: continue
        cx = 620 + i * 680
        with at(c, cx, 520, 0.6 + 0.4 * back(g)):
            circle(c, 0, 0, 200, col, 0.9)
            if kind == "up": arrow(c, -80, 80, 80, -80, "#FFFFFF", 18, 1, 50)
            else: poly(c, [(0, -100), (100, 80), (-100, 80)], "#FFFFFF"); text(c, "!", 0, 20, 110, col, 1, "black")
            text(c, lab, 0, 270, 56, IVORY, 1, "display")
    headline(c, "Every transformation brings", t, 0.2, 120, 54)

def valueloop(c, t, x):
    navy(c, t)
    tc, tp = x.w("create"), x.w("capture")
    bx, cx_ = 520, 1400
    with at(c, bx, 560): rect(c, -150, -150, 300, 300, BLUE, 1, 30); icon(c, "factory", 0, -10, 1.8, t); text(c, "Business", 0, 200, 44, IVORY, 1, "display")
    with at(c, cx_, 560): circle(c, 0, 0, 160, GREEN); icon(c, "people", 0, -20, 2.2, t); text(c, "Others", 0, 210, 44, IVORY, 1, "display")
    if t > tc - 0.3:
        g = eout(ph(t, tc - 0.3, tc + 0.5)); curve_arrow(c, bx + 170, 470, cx_ - 180, 470, -160, g, GOLD, 10)
        text(c, "Create value", W / 2 + 0, 300, 44, GOLD, g, "display")
        q = (t * 0.5) % 1; circle(c, lerp(bx + 170, cx_ - 180, q), 470 - math.sin(q * math.pi) * 150, 14, GOLD, g)
    if t > tp - 0.3:
        g = eout(ph(t, tp - 0.3, tp + 0.5)); curve_arrow(c, cx_ - 180, 660, bx + 170, 660, -160, g, TEAL, 10)
        text(c, "Capture enough to keep going", W / 2, 830, 44, "#72EFDD", g, "display")
        q = (t * 0.5 + 0.5) % 1; item(c, "coin", lerp(cx_ - 180, bx + 170, q), 660 + math.sin(q * math.pi) * 150, 0.9, t, g)
    kicker(c, "ONE PRINCIPLE REMAINS", t, 0.2, 110)

def familiar(c, t, x):
    tt = x.w("tools"); tf = x.w("familiar")
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 0, W / 2, H)); era_scene(c, 1, t); c.restore()
    c.save(); c.clipRect(skia.Rect.MakeXYWH(W / 2, 0, W / 2, H)); era_scene(c, 8, t); c.restore()
    rect(c, W / 2 - 4, 0, 8, H, IVORY)
    for side, (look1, look2), xx in ((0, ("farmer", "maker"), 480), (1, ("modern", "suit"), 1440)):
        person(c, xx - 150, 1000, 1.2, CAST[look1], "give", t, 1); person(c, xx + 150, 1000, 1.2, CAST[look2], "give", t, -1)
        q = (math.sin(t * 2) + 1) / 2
        item(c, "sack" if side == 0 else "phone", lerp(xx - 60, xx + 60, q), 830 - math.sin(q * math.pi) * 50, 1.3)
    for i, (wd, s) in enumerate([("tools", "Tools"), ("scale", "Scale"), ("speed", "Speed")]):
        t0 = x.w(wd)
        if t > t0 - 0.2:
            g = eout(ph(t, t0 - 0.2, t0 + 0.2)); pill(c, W / 2 - 400 + i * 280, 70, 240, 64, CHAR, 0.85 * g); text(c, s + " ↑", W / 2 - 280 + i * 280, 102, 32, GOLD, g, "display")
    if t > tf - 0.4:
        g = eout(ph(t, tf - 0.4, tf + 0.2)); card(c, W / 2 - 520, 190, 1040, 110, CHAR, 0.9 * g, 26, False)
        text(c, "The challenge remains familiar", W / 2, 245, 48, IVORY, g, "display")

# ------------------------------------------------------------------ EPILOGUE
def gov1(c, t, x):
    tg = x.w("governments")
    sky(c, "#BDE0FE", "#F1FAEE"); ground(c, 860, "#90BE6D")
    gb = ease(ph(t, 0.2, 2.5)); gg = ease(ph(t, tg - 0.4, tg + 1.6))
    with at(c, 600, 860, 1, 0, 1):
        c.save(); c.scale(1, max(0.02, gb)); skyscraper(c, -120, 0, 240, 560, "#415A77", True, t, 3, False); c.restore()
    text(c, "Business", 600, 920, 44, CHAR, gb, "display")
    if gg > 0:
        with at(c, 1320, 860, 1, 0, 1):
            c.save(); c.scale(1, max(0.02, gg)); gov_building(c, 0, 0, 1.3); c.restore()
        text(c, "Government", 1320, 920, 44, CHAR, gg, "display")
    headline(c, "Another dimension", t, 0.3, 120, 60, INK)

def mirror(c, t, x):
    navy(c, t)
    pairs = [("management", "Management", "governance", "Governance"), ("financial", "Financial systems", "fiscal", "Fiscal systems")]
    with at(c, 420, 220): icon(c, "factory", 0, 0, 1.6, t)
    with at(c, 1500, 220): gov_building(c, 0, 60, 0.5)
    text(c, "BUSINESSES", 420, 320, 36, BLUE, 1, "display"); text(c, "SOCIETIES", 1500, 320, 36, GOLD, 1, "display")
    for i, (w1, l1, w2, l2) in enumerate(pairs):
        y = 480 + i * 220
        for side, wd, lab, xx, col in ((0, w1, l1, 420, BLUE), (1, w2, l2, 1500, GOLD)):
            t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.3)
            if g <= 0: continue
            with at(c, xx, y, 0.7 + 0.3 * back(g)): pill(c, -300, -60, 600, 120, col, 1); text(c, lab, 0, 0, 46, "#FFFFFF", 1, "display")
        if t > x.w(w2) + 0.2: arrow(c, 760, y, 1160, y, IVORY, 6, 0.7); arrow(c, 1160, y + 20, 760, y + 20, IVORY, 0.1, 0)
        text(c, "≈", W / 2, y - 40, 60, IVORY, ph(t, x.w(w2), x.w(w2) + 0.3), "black")

def citizen(c, t, x):
    sky(c, "#F1FAEE", "#E9F5DB")
    tc = x.w("citizen"); tr = x.w("rights")
    person(c, 560, 760, 1.6, CAST["modern2"], "stand", t, 1, mood="smile"); item(c, "parcel", 700, 640, 1.2)
    text(c, "Customer", 560, 820, 44, INK, 1, "display")
    if t > tc - 0.3:
        g = back(ph(t, tc - 0.3, tc + 0.3))
        with at(c, 1360, 760, g): person(c, 0, 0, 1.6, CAST["modern"], "point", t, -1); icon(c, "ballot", -140, -120, 1.3, t)
        text(c, "Citizen", 1360, 820, 44, INK, clamp(g), "display")
        text(c, "≠", W / 2, 520, 160, RED, clamp(g), "black")
    for i, (wd, lab) in enumerate([("rights", "Rights"), ("justice", "Justice"), ("representation", "Representation"), ("accountability", "Accountability")]):
        t0 = x.w(wd); g = eout(ph(t, t0 - 0.2, t0 + 0.2))
        if g <= 0: continue
        pill(c, 160 + i * 410, 880, 380, 80, [BLUE, GOLD, TEAL, CORAL][i], g); text(c, lab, 350 + i * 410, 920, 36, "#FFFFFF", g, "display")
    headline(c, "Not simply a business", t, 0.3, 110, 60, INK)

def bridge(c, t, x):
    sky(c, "#FFD6A5", "#FFF3D6"); water(c, 860, t, "#5FA8D3", "#1B4965")
    with at(c, 300, 860): skyscraper(c, -110, 0, 220, 480, "#415A77", False, t, 3, False)
    gov_building(c, 1640, 860, 1.0)
    g = ease(ph(t, 0.4, 2.4))
    line(c, 420, 700, lerp(420, 1480, g), 700, "#6C584C", 18)
    for k in range(int(10 * g)): line(c, 460 + k * 104, 700, 460 + k * 104, 860, "#6C584C", 8)
    arc(c, 950, 860, 520, 180, 180 * g, "#9C6644", 10)
    if g >= 1:
        q = (t * 0.25) % 1; person(c, lerp(460, 1440, q), 700, 0.7, CAST["suit"], "walk", t, 1); person(c, lerp(1440, 460, q), 700, 0.7, CAST["official"], "walk", t, -1)
    headline(c, "Learning from each other", t, 0.5, 120, 60, INK)
    tq = x.w("questions")
    if t > tq - 0.3:
        for k in range(2):
            gg = back(ph(t, tq - 0.3 + k * 0.2, tq + 0.2 + k * 0.2))
            with at(c, 760 + k * 400, 400, gg): card(c, -90, -90, 180, 180, "#FFFFFF", 1, 24); text(c, "?", 0, 0, 120, RED, 1, "black")

def qcard(c, t, x, n, lines_, col):
    navy(c, t)
    g = back(ph(t, 0.2, 0.8))
    with at(c, W / 2, 520, 0.6 + 0.4 * g):
        card(c, -760, -300, 1520, 600, "#FFFFFF", 1, 40)
        rect(c, -760, -300, 24, 600, col, 1, 10)
        text(c, f"QUESTION {n}", -680, -210, 40, col, 1, "black", "l")
        for k, ln in enumerate(lines_): rise_text(c, ln, -680, -80 + k * 100, 72, 0.6 + k * 0.2, t, INK, "display", align="l", shadow=False)
    for k in range(3):
        q = (t * 0.3 + k / 3) % 1; text(c, "?", 200 + k * 700, 1000 - q * 900, 80, col, 0.25 * (1 - q), "black")

def q1(c, t, x): qcard(c, t, x, 1, ["What is the most transformative", "innovation in the history", "of business?"], RED)
def q2(c, t, x): qcard(c, t, x, 2, ["What parallels can we draw", "between business and", "governance?"], TEAL)

def discuss(c, t, x):
    sky(c, "#F1FAEE", "#E9F5DB")
    for k in range(5): person(c, 300 + k * 330, 980, 1.2, CASTL[k + 1], ["point", "think", "give", "shrug", "point"][k], t, 1 if k < 2 else -1, ph0=k)
    msgs = ["Money, obviously!", "No — the container!", "Agriculture started it all.", "What about the internet?", "Why not double-entry?"]
    for k, m in enumerate(msgs):
        g = eout(ph(t, 0.4 + k * 0.6, 0.8 + k * 0.6))
        if g <= 0: continue
        w_ = tw(m, 30, "semi") + 60; bx = 300 + k * 330 - w_ / 2 + (60 if k == 0 else 0) - (60 if k == 4 else 0); by = 560 - (k % 2) * 160
        card(c, bx, by, w_, 80, ["#FFFFFF", "#D8F3DC", "#FFE5D9", "#DDE5FF", "#FFF3B0"][k], g, 30)
        text(c, m, bx + w_ / 2, by + 40, 30, INK, g, "semi")
    headline(c, "Tell us what you think, and why", t, 0.2, 120, 60, INK)

def reasons(c, t, x):
    navy(c, t)
    tn, tm = x.w("not"), x.w("more")
    if t < tm - 0.4:
        g = ph(t, 0.3, 0.8)
        text(c, "Not what to think", W / 2, 460, 90, IVORY, g, "black")
        if t > tn + 0.6: line(c, W / 2 - 440, 460, W / 2 - 440 + 880 * eout(ph(t, tn + 0.6, tn + 1.1)), 460, RED, 14)
    else:
        u = t - (tm - 0.4)
        with at(c, W / 2, 440, 2.4 * back(ph(u, 0, 0.6))): icon(c, "brain", 0, 0, 1, u)
        for k in range(14):
            q = (u * 0.5 + k / 14) % 1; a_ = k * 0.45
            bulb(c, W / 2 + math.cos(a_ * 3) * 500 * q, 440 + math.sin(a_ * 3) * 300 * q, 0.35, u, 1 - q)
        pop_text(c, "More reasons to think.", W / 2, 800, 84, 0.3, u, GOLD, "black")

def nexttime(c, t, x):
    rect(c, 0, 0, W, H, "#14213D")
    for k, (gx, gy, r, d) in enumerate([(760, 520, 140, 1), (1010, 420, 90, -1.5), (1060, 640, 70, 2)]): gear(c, gx, gy, r, [GOLD, CORAL, TEAL][k], t * d * 0.7)
    kicker(c, "NEXT TIME", t, 0.2, 140)
    pop_text(c, "How does a business actually work?", W / 2, 860, 72, 0.5, t, IVORY, "display")

def signoff(c, t, x):
    sky(c, "#0B132B", "#1D2D50")
    for k, wd in enumerate(["Learn.", "Understand.", "Question."]):
        t0 = x.w(wd.strip(".")); pop_text(c, wd, W / 2 - 520 + k * 520, 480, 90, t0 - 0.1, t, [IVORY, GOLD, CORAL][k], "black")
    tm = x.w("mindematics", 0, x.dur - 1.5)
    if t > tm - 0.3:
        g = back(ph(t, tm - 0.3, tm + 0.4)); wm = tw("MIND", 120, "black"); we = tw("ematics", 120, "display")
        with at(c, W / 2, 720, g):
            text(c, "MIND", -(wm + we) / 2, 0, 120, RED, 1, "black", "l"); text(c, "ematics", -(wm + we) / 2 + wm, 0, 120, IVORY, 1, "display", "l")
