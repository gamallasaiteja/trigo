"""Shots: chapters 2-5 (money, trade, corporation, industry)."""
from motion import *
from s_intro import navy, headline, kicker

def village(c, t, top="#8ECAE6", bot="#FFF3D6", g="#A7C957"):
    sky(c, top, bot); clouds(c, t, 3, 150, 12, 4); hills(c, 720, 40, "#95D5B2", 6); ground(c, 820, g)

def think(c, x, y, w, h, kind, a=1.0, s=1.6, t=0.0):
    bubble(c, x, y, w, h, a, "#FFFFFF", (-60, h / 2 + 50))
    if a > 0.3: item(c, kind, x, y, s, t, a)

def icon_card(c, x, y, lab, kind, g, col=IVORY, s=1.5, t=0.0, w=300):
    if g <= 0: return
    b = back(g)
    with at(c, x, y + 40 * (1 - clamp(g)), 0.7 + 0.3 * b):
        card(c, -w / 2, -150, w, 300, "#FFFFFF", 1, 26)
        if kind: item(c, kind, 0, -40, s, t)
        text(c, lab, 0, 100, 34, INK, 1, "display")

# ------------------------------------------------------------------ CHAPTER 2
def wantshoes(c, t, x):
    village(c, t)
    tw_ = x.w("wheat"); ts = x.w("shoes")
    person(c, 760, 980, 1.8, CAST["farmer"], "stand", t, 1, "sack" if t > tw_ - 0.2 else None)
    if t > tw_ - 0.2: item(c, "sack", 860, 870, 1.6 * back(ph(t, tw_ - 0.2, tw_ + 0.2)))
    # bare feet wiggle
    if t > ts - 0.2:
        g = ph(t, ts - 0.2, ts + 0.3)
        think(c, 1180, 420, 380, 260, "shoes", g, 2.2)
        pop_text(c, "I need shoes!", 1180, 220, 64, ts, t, INK, "display", shadow=False)

def shoemaker(c, t, x):
    village(c, t)
    stall(c, 1300, 900, "#6A4C93", 1.2, ("shoes", "shoes"))
    tn = x.w("doesn't"); tt = x.w("tool")
    person(c, 520, 980, 1.6, CAST["farmer"], "give" if t < tn + 0.6 else "sad", t, 1, mood="smile" if t < tn else "sad")
    item(c, "sack", 640, 860, 1.4)
    person(c, 1300, 980, 1.6, CAST["maker"], "stand" if t < tn else "shrug", t, -1, mood="smile")
    if t > tn:
        g = eout(ph(t, tn, tn + 0.3)); bubble(c, 1000, 440, 340, 230, g, "#FFFFFF", (80, 165))
        item(c, "sack", 1000, 440, 1.8, t, g)
        line(c, 920, 360, 1080, 520, RED, 14, g); line(c, 1080, 360, 920, 520, RED, 14, g)
    if t > tt - 0.2:
        g = eout(ph(t, tt - 0.2, tt + 0.2)); bubble(c, 1600, 400, 300, 230, g, "#FFFFFF", (-80, 165))
        draw_prop(c, "tool", 1600, 420, 30, 1, t)
        burst(c, 1600, 400, tt, t, GOLD, 10, 160)

def chain(c, t, x):
    village(c, t)
    tk, tt, ts = x.w("toolmaker"), x.w("tool"), x.w("shoes")
    nodes = [(300, "farmer", "sack"), (960, "maker", None), (1620, "potter", "shoes")]
    labs = ["You", "Toolmaker", "Shoemaker"]
    for i, (px, look, pr) in enumerate(nodes):
        if i == 1 and t < tk - 0.3: continue
        g = back(ph(t, 0 if i != 1 else tk - 0.3, (0 if i != 1 else tk - 0.3) + 0.5))
        with at(c, px, 980 - 60 * (1 - clamp(g)), 1):
            person(c, 0, 0, 1.4, CAST[look], "give" if i == 0 else "stand", t, 1 if i == 0 else -1, mood="smile")
        pill(c, px - 110, 560, 220, 56, CHAR, 0.8); text(c, labs[i], px, 588, 30, IVORY, 1, "display")
    # step 1: wheat -> toolmaker, tool -> you
    g1 = ease(ph(t, tt - 1.0, tt))
    if t > tk: item(c, "sack", lerp(400, 860, g1), 800 - math.sin(g1 * math.pi) * 120, 1.3)
    if t > tt: g2 = ease(ph(t, tt, tt + 0.9)); draw_prop(c, "tool", lerp(860, 400, g2) if t < ts - 0.8 else lerp(400, 1520, ease(ph(t, ts - 0.8, ts))), 780 - math.sin(g2 * math.pi) * 100, 70, 1)
    if t > ts: g3 = ease(ph(t, ts, ts + 0.8)); item(c, "shoes", lerp(1520, 400, g3), 820 - math.sin(g3 * math.pi) * 140, 1.4)
    for k, (tq, x0, x1) in enumerate([(tk, 380, 880), (ts - 0.8, 1040, 1540)]):
        if t > tq: curve_arrow(c, x0, 700, x1, 700, -120, eout(ph(t, tq, tq + 0.6)), CORAL, 7)
    for k, tq in enumerate([tk, tt, ts]):
        if t > tq: pill(c, 60 + k * 300, 60, 270, 60, GOLD, 1); text(c, f"STEP {k + 1}", 195 + k * 300, 90, 30, CHAR, 1, "display")

def coincidence(c, t, x):
    navy(c, t)
    tc = x.w("credit")
    g = ease(ph(t, 0.3, 1.4))
    r = 260
    cl, cr = W / 2 - r * 0.7 * g - 80 * (1 - g), W / 2 + r * 0.7 * g + 80 * (1 - g)
    circle(c, cl - 200 * (1 - g), 470, r, CORAL, 0.55); circle(c, cr + 200 * (1 - g), 470, r, BLUE, 0.55)
    text(c, "I have what", cl - 150, 430, 34, IVORY, 1, "display"); text(c, "you want", cl - 150, 476, 34, IVORY, 1, "display")
    text(c, "You have what", cr + 150, 430, 34, IVORY, 1, "display"); text(c, "I want", cr + 150, 476, 34, IVORY, 1, "display")
    if g > 0.9:
        glow(c, W / 2, 470, 120, GOLD, 0.6 * (0.6 + 0.4 * math.sin(t * 4))); item(c, "sack", W / 2, 470, 1.2)
    kicker(c, "ECONOMISTS CALL THIS", t, 0.4, 90)
    rise_text(c, "The double coincidence of wants", W / 2, 160, 64, 0.6, t, IVORY, "display")
    if t > tc - 0.2:
        a_ = eout(ph(t, tc - 0.2, tc + 0.3))
        card(c, 420, 790, 1080, 150, "#FFFFFF", a_ * 0.95, 24)
        item(c, "tablet", 540, 865, 0.9, t, a_)
        text(c, "Ancient societies also ran on credit", 620, 840, 36, INK, a_, "display", "l")
        text(c, "and obligations: IOUs, debts, favours", 620, 890, 30, GREY, a_, "body", "l")

def values(c, t, x):
    sky(c, "#264653", "#2A9D8F")
    names = [("grain", "sack", "Grain"), ("silver", "silver", "Silver"), ("shells", "shell", "Shells"), ("precious", "gold", "Precious metals")]
    for i, (wd, kind, lab) in enumerate(names):
        t0 = x.w(wd); g = ph(t, t0 - 0.15, t0 + 0.4)
        icon_card(c, 330 + i * 420, 540 + 10 * math.sin(t * 2 + i), lab, kind, g, s=2.2, t=t, w=340)
    headline(c, "Things that represent value", t, 0.3, 160, 64)
    tv = x.w("value")
    if t > tv: pop_text(c, "= VALUE", W / 2, 870, 90, tv, t, GOLD, "black")

def threefn(c, t, x):
    navy(c, t)
    item(c, "coin", W / 2, 300, 4.0 * back(ph(t, 0.1, 0.6)), t)
    fns = [("medium", "Medium of exchange", "swap"), ("unit", "Unit of account", "ruler"), ("store", "Store of value", "safe")]
    for i, (wd, lab, ic) in enumerate(fns):
        t0 = x.w(wd); g = ph(t, t0 - 0.15, t0 + 0.4)
        if g <= 0: continue
        cx = 380 + i * 580; b = back(g)
        line(c, W / 2, 380, cx, 520, IVORY, 4, clamp(g) * 0.5)
        with at(c, cx, 700, 0.6 + 0.4 * b):
            card(c, -250, -170, 500, 340, "#FFFFFF", 1, 28)
            circle(c, 0, -60, 70, [CORAL, BLUE, GREEN][i])
            if ic == "swap":
                curve_arrow(c, -40, -80, 40, -80, -30, 1, "#FFFFFF", 8); curve_arrow(c, 40, -40, -40, -40, -30, 1, "#FFFFFF", 8)
            elif ic == "ruler":
                rect(c, -45, -80, 90, 40, "#FFFFFF", 1, 6)
                for k in range(5): line(c, -35 + k * 17, -80, -35 + k * 17, -64, CHAR, 3)
                text(c, "1, 2, 3", 0, -20, 24, "#FFFFFF", 1, "mono")
            else:
                rect(c, -45, -105, 90, 90, "#FFFFFF", 1, 12); circle(c, 0, -60, 22, GREEN); line(c, 0, -60, 14, -72, "#FFFFFF", 5)
            text(c, lab, 0, 80, 38, INK, 1, "display"); text(c, ["buy & sell", "measure & compare", "save for later"][i], 0, 128, 28, GREY, 1, "body")
    kicker(c, "THREE FUNCTIONS OF MONEY", t, 0.2, 80)

def lydia(c, t, x):
    tl, te = x.w("lydia"), x.w("electrum")
    if t < te - 0.4:
        old_world_map(c)
        g = ease(ph(t, 0, tl + 0.6))
        lx, ly = 975, 345
        with camera(c, 1 + 1.6 * g, lerp(W / 2, lx, g), lerp(H / 2, ly, g)):
            old_world_map(c)
            if t > tl - 0.2:
                pin(c, lx, ly, RED, 0.6 * back(ph(t, tl - 0.2, tl + 0.3)))
                text(c, "LYDIA", lx, ly + 34, 24, CHAR, eout(ph(t, tl, tl + 0.4)), "black")
                text(c, "(today's Türkiye)", lx, ly + 58, 16, CHAR, eout(ph(t, tl + 0.6, tl + 1.0)), "body")
        headline(c, "Late 7th century BCE", t, 0.4, 110, 56, IVORY)
    else:
        u = t - (te - 0.4)
        sky(c, "#3D2C2E", "#1B1B1D"); rect(c, 0, 820, W, 260, "#5D4037")
        # anvil + die
        rect(c, 640, 700, 360, 120, "#495057", 1, 12); rect(c, 740, 820, 160, 140, "#343A40")
        hit = (u * 1.1) % 1; hy = 300 + 330 * ein(ph(hit, 0.0, 0.25)) - 330 * eout(ph(hit, 0.3, 0.9))
        person(c, 1100, 960, 1.6, CAST["maker"], "hammer", u * 1.1, -1, "hammer")
        rect(c, 790, hy, 60, 150, "#ADB5BD", 1, 6)
        n = min(8, int(u * 1.1))
        for k in range(n): item(c, "coin", 200 + (k % 4) * 90, 760 - (k // 4) * 90, 1.4, u)
        circle(c, 820, 690, 46, "#D4B483"); circle(c, 820, 690, 34, "#E9D8A6");
        if hit < 0.4: burst(c, 820, 690, 0, hit * 3, "#FFE29A", 10, 140)
        card(c, 1240, 160, 600, 260, CHAR, 0.85, 24, False)
        text(c, "ELECTRUM", 1540, 220, 52, GOLD, 1, "black")
        circle(c, 1400, 320, 44, GOLD); text(c, "+", 1480, 320, 60, IVORY, 1, "display"); circle(c, 1560, 320, 44, "#CED4DA")
        text(c, "gold", 1400, 390, 26, IVORY, 1, "body"); text(c, "silver", 1560, 390, 26, IVORY, 1, "body")
        text(c, "= natural alloy", 1700, 320, 30, IVORY, 1, "semi")

def wealth(c, t, x):
    sky(c, "#14213D", "#1D3557")
    tw_, tc, tf = x.w("accumulate"), x.w("credit"), x.w("future")
    # left: coins stack up
    n = int(min(24, max(0, t - tw_ + 0.3) * 14))
    for k in range(n): oval(c, 380, 820 - k * 18, 160, 50, "#B8860B"); oval(c, 380, 814 - k * 18, 160, 46, GOLD)
    text(c, "Wealth", 380, 900, 44, IVORY, ph(t, tw_, tw_ + 0.3), "display")
    if t > tc - 0.2:
        g = ph(t, tc - 0.2, tc + 0.4)
        person(c, 820, 860, 1.2, CAST["merchant"], "give", t, 1); person(c, 1100, 860, 1.2, CAST["farmer"], "take", t, -1)
        item(c, "coin", lerp(900, 1020, ease(g)), 700, 1.4, t)
        item(c, "scroll", 960, 520, 1.4 * back(ph(t, tc + 0.3, tc + 0.8)))
        text(c, "Credit", 960, 900, 44, IVORY, clamp(g), "display")
    if t > tf - 0.2:
        g = ph(t, tf - 0.2, tf + 0.6)
        for k in range(5):
            gg = ph(g, k * 0.15, k * 0.15 + 0.4); line(c, 1420 + k * 80, 840, 1420 + k * 80, 840 - gg * (80 + k * 70), GREEN, 40)
        arrow(c, 1400, 840, 1400 + 420 * ease(g), 840 - 380 * ease(g), GOLD, 10, clamp(g * 2))
        text(c, "The future", 1600, 900, 44, IVORY, clamp(g), "display")

def stele(c, t, x):
    sky(c, "#E9C46A", "#F4A261"); ground(c, 860, "#D4A373")
    ziggurat(c, 1650, 860, 0.7)
    ty = x.w("1750", 0, 2.0)
    g = back(ph(t, 0.4, 1.4))
    with at(c, 760, 900, 1, 0, 1):
        c.save(); c.scale(1, clamp(g, 0.01, 1.2))
        rect(c, -170, -640, 340, 640, "#3D3B40", 1, 0); oval(c, 0, -640, 340, 160, "#3D3B40")
        rect(c, -140, -600, 280, 170, "#5A5560", 1, 12); person(c, -40, -440, 0.55, CAST["official"], "stand", 0, 1); person(c, 50, -440, 0.55, CAST["scribe"], "give", 0, -1)
        for r in range(14):
            for k in range(9): rect(c, -140 + k * 32, -410 + r * 28, 22, 8, "#8D8892", 1, 2)
        c.restore()
    tags = [("debts", "Debts", "coin"), ("wages", "Wages", "sack"), ("contracts", "Contracts", "scroll")]
    for i, (wd, lab, kind) in enumerate(tags):
        t0 = x.w(wd); gg = ph(t, t0 - 0.1, t0 + 0.4)
        icon_card(c, 1180 + i * 0 + (i % 3) * 0, 260 + i * 230, lab, kind, gg, s=1.2, w=360) if False else None
        if gg > 0:
            with at(c, 1240, 300 + i * 200 + 30 * (1 - eout(gg)), 1):
                card(c, 0, -70, 420, 140, "#FFFFFF", eout(gg), 24); item(c, kind, 80, 0, 1.3, t, eout(gg)); text(c, lab, 160, 0, 48, INK, eout(gg), "display", "l")
    pill(c, 560, 60, 400, 64, CHAR, 0.85); text(c, "CODE OF HAMMURABI", 760, 92, 30, GOLD, 1, "display")
    text(c, "Babylon · c. 1750 BCE", 760, 160, 34, CHAR, ph(t, 0.8, 1.2), "semi")

def rules(c, t, x):
    tm, tr, tb = x.w("money"), x.w("rules"), x.w("borders")
    navy(c, t)
    if t < tb - 0.3:
        g1 = ph(t, tm - 0.1, tm + 0.4); g2 = ph(t, tr - 0.1, tr + 0.4)
        if g1 > 0:
            with at(c, 620, 500, back(g1)): circle(c, 0, 0, 200, "#FFFFFF", 0.08); item(c, "coin", 0, -20, 4.5, t); text(c, "Exchange value", 0, 240, 44, GOLD, 1, "display")
        if g2 > 0:
            with at(c, 1300, 500, back(g2)): circle(c, 0, 0, 200, "#FFFFFF", 0.08); item(c, "scroll", 0, -20, 3.4, t); text(c, "Set expectations", 0, 240, 44, SKY, 1, "display")
        if g2 > 0.5: text(c, "+", W / 2, 480, 120, IVORY, 1, "black")
    else:
        u = t - (tb - 0.3)
        old_world_map(c)
        pts = route_pts(["Venice", "Constantinople", "Baghdad", "Samarkand", "Xi'an"])
        draw_route(c, pts, eout(ph(u, 0.2, 2.5)), GOLD, 8)
        px, py = along(pts, eout(ph(u, 0.2, 2.5))); camel(c, px, py + 10, 0.5, u, 1)
        pop_text(c, "...business would cross borders", W / 2, 120, 64, 0.1, u, IVORY, "display")

# ------------------------------------------------------------------ CHAPTER 3
def networks(c, t, x):
    world_map(c, "#3A506B", "#0B132B")
    cities = list(WCITY.values()); g = ph(t, 0.4, x.dur * 0.8)
    for i in range(len(cities)):
        for j in range(i + 1, len(cities)):
            k = (i * 7 + j * 3) % 5
            if k > 1: continue
            gg = ph(g, (i + j) / 20, (i + j) / 20 + 0.4)
            if gg <= 0: continue
            (x0, y0), (x1, y1) = cities[i], cities[j]
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 80
            pts = [(lerp(lerp(x0, mx, q), lerp(mx, x1, q), q), lerp(lerp(y0, my, q), lerp(my, y1, q), q)) for q in [s / 30 for s in range(int(31 * gg))]]
            if len(pts) > 1: polyline(c, pts, GOLD, 3, 0.7)
    for p_ in cities: circle(c, p_[0], p_[1], 9, CORAL); glow(c, p_[0], p_[1], 30, CORAL, 0.4)
    ta = x.w("aeroplanes"); ti = x.w("internet")
    for k, (tq, s) in enumerate([(ta, "No aeroplanes"), (ti, "No internet")]):
        if t > tq: pill(c, 60, 60 + k * 76, 360, 60, CHAR, 0.85); text(c, s, 240, 90 + k * 76, 30, IVORY, 1, "display"); line(c, 90, 90 + k * 76, 90 + 300 * eout(ph(t, tq + 0.2, tq + 0.6)), 90 + k * 76, RED, 4)
    rise_text(c, "International commercial networks", W / 2, 960, 56, x.w("international", 0, 2), t, IVORY, "display")

def routes(c, t, x):
    old_world_map(c)
    ts, ti = x.w("silk"), x.w("indian")
    p1 = route_pts(SILK); p2 = route_pts(OCEAN)
    g1 = eout(ph(t, ts - 0.2, ti - 0.4)); g2 = eout(ph(t, ti - 0.2, x.dur - 0.6))
    draw_route(c, p1, g1, "#E76F51", 8); draw_route(c, p2, g2, "#2A9D8F", 8)
    for nm in SILK + OCEAN:
        cx, cy = CITIES[nm]; on = (nm in SILK and g1 > 0) or (nm in OCEAN and g2 > 0)
        if on: circle(c, cx, cy, 8, CHAR); text(c, nm, cx, cy - 24, 20, CHAR, 1, "semi")
    if g1 > 0:
        for k in range(3):
            q = (t * 0.06 + k / 3) % 1; px, py = along(p1, q * g1); camel(c, px, py + 6, 0.45, t, 1)
        card(c, 60, 50, 420, 70, "#E76F51", 1, 20, False); text(c, "THE SILK ROADS", 270, 85, 32, "#FFFFFF", 1, "display")
    if g2 > 0:
        for k in range(2):
            q = (t * 0.05 + k / 2) % 1; px, py = along(p2, q * g2); dhow(c, px, py + 10, 0.35, t)
        card(c, 60, 136, 420, 70, "#2A9D8F", 1, 20, False); text(c, "INDIAN OCEAN", 270, 171, 32, "#FFFFFF", 1, "display")

def goods(c, t, x):
    sky(c, "#264653", "#E9C46A")
    ts = x.w("silk"); tsp = x.w("spices"); tt = x.w("textiles"); tc = x.w("ceramics"); tp = x.w("precious")
    if t < tp - 0.4:
        for i, (tq, lab, col) in enumerate([(ts, "Silk", "#E5989B"), (tsp, "Spices", "#E76F51"), (tt, "Textiles", "#6A4C93"), (tc, "Ceramics", "#219EBC")]):
            g = ph(t, tq - 0.1, tq + 0.4)
            if g <= 0: continue
            cx = 330 + i * 420
            with at(c, cx, 520 + 10 * math.sin(t * 2 + i), 0.6 + 0.4 * back(g)):
                card(c, -170, -200, 340, 400, "#FFFFFF", 1, 28)
                if i == 0:
                    for k in range(5): line(c, -100, -110 + k * 30, 100, -90 + k * 30 + 20 * math.sin(t * 3 + k), col, 18)
                elif i == 1:
                    for k in range(3): oval(c, -70 + k * 70, -40, 80, 50, ["#E76F51", "#E9C46A", "#9C6644"][k]);
                    for k in range(3): poly(c, [(-110 + k * 70, -40), (-30 + k * 70, -40), (-70 + k * 70, -120)], ["#E76F51", "#E9C46A", "#9C6644"][k])
                elif i == 2:
                    for r in range(6): rect(c, -110, -140 + r * 30, 220, 26, [col, GOLD][r % 2], 1, 4)
                else: item(c, "pot", 0, -40, 2.4)
                text(c, lab, 0, 140, 42, INK, 1, "display")
    else:
        u = t - (tp - 0.4)
        sky(c, "#1D3557", "#457B9D")
        rect(c, W / 2 - 3, 160, 6, 760, IVORY, 0.5)
        text(c, "Common here", 480, 220, 48, IVORY, 1, "display"); text(c, "Precious there", 1440, 220, 48, GOLD, 1, "display")
        for k in range(10):
            r_, col = divmod(k, 4) if k < 8 else (2, k - 7)
            bx = 300 + col * 110 + r_ * 55; by = 760 - r_ * 90
            poly(c, [(bx - 60, by), (bx + 60, by), (bx, by - 100)], ["#E76F51", "#E9C46A", "#9C6644"][k % 3])
        g = back(ph(u, 0.2, 0.8))
        with at(c, 1440, 560, g):
            glow(c, 0, 0, 220, GOLD, 0.5); poly(c, [(-70, 60), (70, 60), (0, -80)], "#E76F51"); sparkle(c, 0, 0, u, 180, "#FFE29A")
        text(c, "x1", 480, 900, 60, IVORY, 1, "black"); text(c, "x100", 1440, 900, 60, GOLD, ph(u, 0.5, 0.9), "black")

def storm(c, t, x):
    sky(c, "#2B2D42", "#4A4E69")
    if math.sin(t * 7) > 0.97: rect(c, 0, 0, W, H, "#FFFFFF", 0.3)
    for k in range(60):
        r = random.Random(k); xx = (r.uniform(0, W) + t * 300) % W; yy = (r.uniform(0, H) + t * 1200) % H; line(c, xx, yy, xx - 10, yy + 40, "#ADB5BD", 2, 0.5)
    water(c, 760, t * 2, "#22577A", "#0B132B")
    tk = x.w("sinks")
    sy = 760 + 220 * ein(ph(t, tk - 0.2, tk + 1.4)); rot = 18 * ph(t, tk - 0.2, tk + 1.4)
    with at(c, 960, sy, 1, rot + 6 * math.sin(t * 2)): sailship(c, 0, 0, 1.2, t)
    water(c, 820, t * 2 + 1, "#1D3557", "#0B132B")
    qs = [("finance", "How do you finance a voyage?"), ("pay", "How do you pay someone far away?"), ("sinks", "What if your ship sinks?")]
    for i, (wd, s) in enumerate(qs):
        t0 = x.w(wd); g = eout(ph(t, t0 - 0.4, t0))
        if g <= 0: continue
        card(c, 80, 70 + i * 110, 820 * g, 90, "#FFFFFF", 0.95, 22)
        text(c, "?", 125, 115 + i * 110, 52, RED, g, "black"); text(c, s, 170, 115 + i * 110, 36, INK, g, "display", "l")

def answers(c, t, x):
    navy(c, t)
    tools = [("credit", "Credit", "coin"), ("partnerships", "Partnerships", None), ("bills", "Bills of exchange", "scroll"), ("insurance", "Insurance", None)]
    for i, (wd, lab, kind) in enumerate(tools):
        t0 = x.w(wd); g = ph(t, t0 - 0.1, t0 + 0.4)
        if g <= 0: continue
        cx = 300 + i * 440
        with at(c, cx, 520 + 40 * (1 - eout(g)), 0.7 + 0.3 * back(g)):
            card(c, -190, -200, 380, 400, "#FFFFFF", 1, 28)
            if kind: item(c, kind, 0, -60, 2.2, t)
            elif i == 1:
                person(c, -50, 30, 0.8, CAST["merchant"], "give", t, 1); person(c, 50, 30, 0.8, CAST["sailor"], "give", t, -1)
            else:
                poly(c, [(-80, -130), (80, -130), (80, -40), (0, 20), (-80, -40)], TEAL); line(c, -30, -60, -5, -35, "#FFFFFF", 10); line(c, -5, -35, 40, -95, "#FFFFFF", 10)
            text(c, lab, 0, 140, 36 if len(lab) < 14 else 30, INK, 1, "display")
    kicker(c, "MERCHANTS' ANSWERS", t, 0.2, 110)

def pacioli(c, t, x):
    sky(c, "#3D2C2E", "#6F4E37")
    rect(c, 0, 840, W, 240, "#4A2E1F")
    rect(c, 300, 700, 1320, 40, "#8D5B4C", 1, 8)
    # book
    g = ease(ph(t, 0.3, 1.4)); bx, by = 960, 560
    rect(c, bx - 420 * g, by - 150, 420 * g, 300, "#FDF6E3", 1, 8); rect(c, bx, by - 150, 420 * g, 300, "#FDF6E3", 1, 8)
    line(c, bx, by - 150, bx, by + 150, "#BC8A5F", 4)
    if g > 0.9:
        text(c, "DEBIT", bx - 210, by - 110, 30, RED, 1, "black"); text(c, "CREDIT", bx + 210, by - 110, 30, TEAL, 1, "black")
        n = int((t - 1.4) * 3)
        for k in range(min(6, max(0, n))):
            line(c, bx - 380, by - 60 + k * 36, bx - 380 + 260, by - 60 + k * 36, "#6C757D", 4); line(c, bx + 40, by - 60 + k * 36, bx + 300, by - 60 + k * 36, "#6C757D", 4)
    person(c, 1720, 860, 1.5, CAST["scribe"], "point", t, -1)
    pill(c, 80, 60, 560, 70, CHAR, 0.9); text(c, "LUCA PACIOLI · 1494", 360, 95, 34, GOLD, 1, "display")
    td = x.w("invent")
    if t > td - 0.3:
        g2 = eout(ph(t, td - 0.3, td + 0.2)); card(c, 520, 860, 880, 120, "#FFFFFF", g2, 24)
        text(c, "He didn't invent it: he helped spread it", 960, 920, 40, INK, g2, "display")
        for k in range(6):
            q = ((t - td) * 0.5 + k / 6) % 1
            item(c, "scroll", bx + math.cos(k) * 900 * q, by + math.sin(k * 1.7) * 400 * q, 0.8, t, 1 - q)

def balance(c, t, x):
    navy(c, t, "#F1FAEE", "#E9F5DB", False)
    to, tw_, tt = x.w("owned"), x.w("owed"), x.w("transaction")
    card(c, 260, 200, 1400, 620, "#FFFFFF", 1, 28)
    rect(c, 958, 240, 4, 540, "#DEE2E6")
    text(c, "What we OWN", 610, 260, 44, TEAL, ph(t, to - 0.3, to), "black"); text(c, "What we OWE", 1310, 260, 44, RED, ph(t, tw_ - 0.3, tw_), "black")
    a = [("Ships", 40), ("Goods", 25), ("Coin", 15)]; l_ = [("Loans", 35), ("Partners", 45)]
    for i, (n, v) in enumerate(a):
        g = ph(t, to + i * 0.3, to + i * 0.3 + 0.4); bar(c, 360, 340 + i * 110, 5 * v, 70, TEAL, g); text(c, n, 380, 375 + i * 110, 30, "#FFFFFF", g, "display", "l")
    for i, (n, v) in enumerate(l_):
        g = ph(t, tw_ + i * 0.3, tw_ + i * 0.3 + 0.4); bar(c, 1060, 340 + i * 110, 5 * v, 70, RED, g); text(c, n, 1080, 375 + i * 110, 30, "#FFFFFF", g, "display", "l")
    if t > tt - 0.2:
        g = eout(ph(t, tt - 0.2, tt + 0.4)); q = (math.sin((t - tt) * 3) + 1) / 2
        item(c, "coin", lerp(700, 1200, q), 720, 1.6, t, g); curve_arrow(c, 700, 760, 1200, 760, 60, g, GOLD, 6)
        text(c, "Every transaction changes the position", 960, 900, 44, INK, g, "display")
    text(c, "=", 960, 520, 100, GOLD, ph(t, tw_, tw_ + 0.4), "black")

def limit(c, t, x):
    sky(c, "#ADE8F4", "#F1FAEE"); water(c, 760, t)
    tm, tf = x.w("merchant"), x.w("family")
    sailship(c, 1300, 780, 2.0, t)
    person(c, 380, 1000, 1.7, CAST["merchant"], "think", t, 1, mood="wow")
    item(c, "coin", 520, 830, 1.4, t)
    if t > tf - 0.2:
        for k in range(4): person(c, 120 + k * 90, 1000, 0.9, CASTL[k + 2], "stand", t, 1, ph0=k)
    hgt = 500 * eout(ph(t, 0.5, x.dur * 0.7))
    rect(c, 1700, 820 - hgt, 120, hgt, RED, 0.85, 8); text(c, "COST", 1760, 840 - hgt - 40, 34, RED, 1, "black")
    rect(c, 560, 820 - 120, 120, 120, GOLD, 0.9, 8); text(c, "WEALTH", 620, 660, 30, CHAR, 1, "black")
    pop_text(c, "How large can one family's business grow?", W / 2, 120, 56, tm, t, INK, "display", shadow=False)

# ------------------------------------------------------------------ CHAPTER 4
def charter(c, t, x):
    sky(c, "#BDE0FE", "#F1FAEE"); clouds(c, t, 3, 140, 10, 2)
    tv = x.w("1602"); tm = x.w("landmark")
    rect(c, 0, 640, W, 160, "#B08968")
    for k in range(12): gablehouse(c, 80 + k * 150, 650, ["#9D0208", "#BC6C25", "#6D597A", "#386641"][k % 4], 120, 200 + (k * 37) % 90)
    water(c, 800, t)
    for k in range(3): sailship(c, 260 + k * 620 + math.sin(t + k) * 20, 880, 1.2, t + k, flag=[RED, ORANGE, BLUE][k])
    for i, (tq, yr, nm, col) in enumerate([(0.3, "1600", "English East India Company", RED), (tv - 0.2, "1602", "Dutch East India Company · VOC", ORANGE)]):
        g = eout(ph(t, tq, tq + 0.5))
        if g <= 0: continue
        card(c, 220 + i * 760 - 60 * (1 - g), 90, 720, 150, "#FFFFFF", g, 24)
        rect(c, 220 + i * 760 - 60 * (1 - g), 90, 16, 150, col, g, 6)
        text(c, yr, 270 + i * 760, 140, 50, col, g, "black", "l"); text(c, nm, 270 + i * 760, 200, 30, INK, g, "display", "l")
    if t > tm - 0.2:
        g = back(ph(t, tm - 0.2, tm + 0.4))
        with at(c, W / 2, 400, g): pill(c, -400, -45, 800, 90, CHAR, 0.9); text(c, "Birth of the modern corporation", 0, 0, 40, GOLD, 1, "display")

def fleet(c, t, x):
    te, ty, tn = x.w("expensive"), x.w("years"), x.w("never")
    old_world_map(c, "#E9D8A6", "#1D3557")
    pts = [(820, 280), (700, 420), (740, 700), (900, 900), (1150, 860), (1350, 560), (1550, 620)]
    sp = [pts[0]]
    for i in range(1, len(pts)):
        for q in range(1, 13): sp.append((lerp(pts[i - 1][0], pts[i][0], q / 12), lerp(pts[i - 1][1], pts[i][1], q / 12)))
    g = ph(t, 0.3, x.dur * 0.85)
    draw_route(c, sp, g, "#FFFFFF", 5)
    px, py = along(sp, g);
    alive = not (t > tn)
    with at(c, px, py, 0.45): sailship(c, 0, 0, 1, t)
    if not alive:
        circle(c, px, py, 60 + 20 * math.sin(t * 5), RED, 0.3)
    for i, (tq, lab, col) in enumerate([(te, "$$$ expensive", GOLD), (ty, "Takes years", SKY), (tn, "May never return", RED)]):
        if t > tq - 0.2:
            gg = eout(ph(t, tq - 0.2, tq + 0.2)); card(c, 1260, 120 + i * 120, 580 * gg, 96, CHAR, 0.9, 22, False)
            text(c, lab, 1300, 168 + i * 120, 40, col, gg, "display", "l")
    if t > ty:
        yr = 1602 + int(min(3, (t - ty) * 1.5)); pill(c, 80, 60, 260, 70, CHAR, 0.9); text(c, str(yr), 210, 95, 40, IVORY, 1, "mono")

def pool(c, t, x):
    sky(c, "#F1FAEE", "#DDE5B6")
    ts = x.w("share")
    rect(c, 760, 720, 400, 220, "#7F5539", 1, 14); rect(c, 760, 700, 400, 60, "#9C6644", 1, 14); rect(c, 940, 760, 40, 60, GOLD, 1, 6)
    N = 40; arrived = 0
    for i in range(N):
        ang = i / N * 6.283; r_ = 700 + (i % 3) * 60
        sx, sy = W / 2 + math.cos(ang) * r_, 560 + math.sin(ang) * r_ * 0.5
        st = 0.3 + i * 0.05; q = ease(ph(t, st, st + 1.4))
        person(c, sx, sy + 100, 0.55, CASTL[i % len(CASTL)], "give", t, 1 if sx < W / 2 else -1, ph0=i)
        if 0 < q < 1: item(c, "coin", lerp(sx, 960, q), lerp(sy, 720, q) - math.sin(q * math.pi) * 120, 0.8, t)
        if q >= 1: arrived += 1
    for k in range(min(20, arrived // 2)): oval(c, 820 + (k % 7) * 46, 700 - (k // 7) * 14, 50, 20, GOLD)
    pill(c, 760, 380, 400, 70, CHAR, 0.85); text(c, f"{arrived * 25:,} guilders", 960, 415, 38, GOLD, 1, "mono")
    if t > ts - 0.2:
        g = back(ph(t, ts - 0.2, ts + 0.3))
        with at(c, 1520, 260, g):
            card(c, -200, -120, 400, 240, "#FFFDF4", 1, 16); rect(c, -180, -100, 360, 200, "#E9D8A6", 0.4, 10)
            text(c, "SHARE", 0, -40, 50, RED, 1, "black"); text(c, "1 / 1,000", 0, 30, 34, INK, 1, "mono")

def amsterdam(c, t, x):
    sky(c, "#BDE0FE", "#F1FAEE")
    for k in range(13): gablehouse(c, 40 + k * 150, 640, ["#9D0208", "#BC6C25", "#6D597A", "#386641"][k % 4], 120, 240 + (k * 37) % 90)
    rect(c, 0, 640, W, 440, "#D6CCC2")
    for k in range(0, W, 80): line(c, k, 640, k - 200, 1080, "#C2B5A8", 2)
    ppl = [(300, "merchant"), (650, "suit"), (1000, "merchant"), (1350, "sailor"), (1700, "suit2")]
    for i, (px, lk) in enumerate(ppl): person(c, px, 960, 1.2, CAST[lk], "give" if i % 2 else "take", t, 1 if i % 2 == 0 else -1, ph0=i)
    for k in range(4):
        q = ((t * 0.5) + k * 0.25) % 1; x0, x1 = ppl[k][0], ppl[k + 1][0]
        with at(c, lerp(x0, x1, ease(q)), 720 - math.sin(q * math.pi) * 120, 0.8):
            card(c, -60, -40, 120, 80, "#FFFDF4", 1, 8); text(c, "SHARE", 0, 0, 22, RED, 1, "black")
    tc = x.w("carries")
    rect(c, 0, 0, W, 0, CHAR)
    card(c, 60, 60, 520, 120, CHAR, 0.85, 24, False)
    text(c, "VOC voyage", 100, 100, 32, GOLD, 1, "display", "l"); text(c, "still sailing ⛵" if False else "still sailing", 100, 145, 30, IVORY, 1, "body", "l")
    sailship(c, 480 + math.sin(t) * 10, 150, 0.35, t)
    pill(c, W - 520, 60, 460, 70, RED, 1); text(c, "Amsterdam exchange", W - 290, 95, 34, "#FFFFFF", 1, "display")

def three(c, t, x):
    navy(c, t)
    ws = [("pooled", "Capital pooled", GOLD), ("spread", "Risk spread", SKY), ("separate", "Ownership ≠ management", CORAL)]
    for i, (wd, lab, col) in enumerate(ws):
        t0 = x.w(wd); g = ph(t, t0 - 0.2, t0 + 0.3)
        if g <= 0: continue
        cx = 360 + i * 600
        with at(c, cx, 520, 0.7 + 0.3 * back(g)):
            circle(c, 0, -40, 180, col, 0.15); circle(c, 0, -40, 140, col, 0.9)
            if i == 0:
                for k in range(6): item(c, "coin", -60 + (k % 3) * 60, -70 + (k // 3) * 60, 1.0, t)
            elif i == 1:
                for k in range(5): circle(c, -80 + k * 40, -40, 16, "#FFFFFF")
                line(c, -110, 0, 110, 0, "#FFFFFF", 6)
            else:
                person(c, -45, 40, 0.6, CAST["merchant"], "stand", t, 1); person(c, 45, 40, 0.6, CAST["suit"], "point", t, -1)
                line(c, 0, -120, 0, 60, "#FFFFFF", 4)
            text(c, lab, 0, 220, 40, IVORY, 1, "display")

def darker(c, t, x):
    rect(c, 0, 0, W, H, "#1B1B1D")
    sky(c, "#3D0C11", "#6A040F")
    hills(c, 700, 60, "#370617", 3); ground(c, 820, "#2B0A0E")
    for k in range(3):
        fx = 300 + k * 650; rect(c, fx - 120, 580, 240, 240, "#1B1B1D");
        for j in range(5): rect(c, fx - 120 + j * 50, 550, 30, 40, "#1B1B1D")
        rect(c, fx - 6, 420, 6, 160, "#1B1B1D"); rect(c, fx, 420, 80, 50, "#9D0208")
    for k in range(10): person(c, 100 + k * 190, 980, 0.8, CAST["official"], "walk", t * 0.5, 1, "spear", k, 1)
    ws = [("armies", "Raised armies"), ("governed", "Governed territory"), ("colonial", "Colonial exploitation"), ("slavery", "Coercion & slavery")]
    for i, (wd, lab) in enumerate(ws):
        t0 = x.w(wd); g = eout(ph(t, t0 - 0.2, t0 + 0.2))
        if g <= 0: continue
        card(c, 80 + (i % 2) * 900, 80 + (i // 2) * 110, 820, 90, "#000000", 0.75 * g, 20, False)
        rect(c, 80 + (i % 2) * 900, 80 + (i // 2) * 110, 12, 90, RED, g)
        text(c, lab, 120 + (i % 2) * 900, 125 + (i // 2) * 110, 40, IVORY, g, "display", "l")
    vignette(c, 0.6)

def power(c, t, x):
    navy(c, t, "#1D2D50", "#0B132B")
    qs = [("controls", "Who controls markets?", GOLD), ("benefits", "Who benefits?", TEAL), ("costs", "Who bears the costs?", CORAL)]
    # scale of power
    tilt = 10 * math.sin(t * 0.8)
    with at(c, W / 2, 380, 1, tilt): line(c, -380, 0, 380, 0, IVORY, 10)
    rect(c, W / 2 - 8, 380, 16, 300, IVORY); circle(c, W / 2, 380, 16, GOLD)
    r = math.radians(tilt)
    for s_ in (-1, 1):
        px, py = W / 2 + math.cos(r) * 380 * s_, 380 + math.sin(r) * 380 * s_
        line(c, px, py, px, py + 80, IVORY, 3); rect(c, px - 110, py + 80, 220, 14, IVORY, 1, 6)
        if s_ < 0:
            for k in range(5): oval(c, px, py + 72 - k * 14, 90, 24, GOLD)
        else:
            for k in range(4): person(c, px - 60 + k * 40, py + 80, 0.4, CASTL[k], "stand", t, -1)
    kicker(c, "A HISTORY OF POWER", t, 0.2, 90, RED)
    for i, (wd, q, col) in enumerate(qs):
        t0 = x.w(wd); g = eout(ph(t, t0 - 0.3, t0 + 0.1))
        if g > 0: text(c, q, 360 + i * 600, 820 + 20 * (1 - g), 44, col, g, "display")

def capmach(c, t, x):
    tc, tm = x.w("capital"), x.w("machines")
    g = ease(ph(t, tm - 0.4, tm + 0.6))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 0, W * (1 - g * 0.5), H)); era_scene(c, 4, t); c.restore()
    if g > 0:
        c.save(); c.clipRect(skia.Rect.MakeXYWH(W * (1 - g * 0.5), 0, W, H)); era_scene(c, 5, t); c.restore()
        rect(c, W * (1 - g * 0.5) - 4, 0, 8, H, IVORY)
    pill(c, 120, 60, 520, 70, CHAR, 0.85); text(c, "Capital → financed", 380, 95, 34, GOLD, 1, "display")
    if g > 0.3: pill(c, W - 640, 60, 520, 70, CHAR, 0.85); text(c, "Machines → produced", W - 380, 95, 34, CORAL, 1, "display")
    for k in range(6): pass

# ------------------------------------------------------------------ CHAPTER 5
def muscle(c, t, x):
    sky(c, "#FFD6A5", "#FDFFB6"); ground(c, 820, "#B5A886")
    ox(c, 560 + 30 * math.sin(t), 940, 1.6, t, 1)
    line(c, 690, 890, 900, 900, "#5C4033", 6)
    rect(c, 900, 860, 140, 30, "#6F4E37", 1, 4); line(c, 960, 890, 1000, 960, "#6F4E37", 10)
    person(c, 1120, 980, 1.4, CAST["farmer"], "work", t, -1, "hoe")
    for k in range(3): person(c, 1400 + k * 160, 980, 1.2, CASTL[k + 1], "carry", t + k, -1, "sack", k)
    for k in range(5):
        q = (t * 0.8 + k / 5) % 1; circle(c, 1110 + k * 10, 560 - q * 60, 6, "#8ECAE6", 1 - q)
    headline(c, "Human & animal muscle", t, 0.4, 120, 64, INK)
    rise_text(c, "for thousands of years", W / 2, 205, 40, 0.8, t, "#6C584C", "semi", shadow=False)

def mills(c, t, x):
    tm, ts, tf = x.w("textiles"), x.w("steam"), x.w("factories")
    sky(c, "#ADB5BD", "#DEE2E6")
    if t < tf - 0.3:
        rect(c, 0, 0, W, H, "#6C584C"); rect(c, 0, 840, W, 240, "#3E2723")
        # spinning machines
        for k in range(4):
            mx = 260 + k * 460; rect(c, mx - 150, 560, 300, 280, "#495057", 1, 10)
            for j in range(8):
                a_ = t * 8 + j; circle(c, mx - 110 + j * 32, 600, 12, "#ADB5BD"); line(c, mx - 110 + j * 32, 612, mx - 110 + j * 32, 700, "#F1FAEE", 3)
            with at(c, mx + 100, 760, 1, t * 200): line(c, -50, 0, 50, 0, GOLD, 8); line(c, 0, -50, 0, 50, GOLD, 8)
            rect(c, mx - 140, 700, 280 * ((t * 0.3 + k * 0.2) % 1), 40, ["#E63946", "#457B9D", "#E9C46A", "#2A9D8F"][k], 1, 6)
        if t > ts - 0.2:
            g = back(ph(t, ts - 0.2, ts + 0.4))
            with at(c, 1600, 380, g):
                card(c, -220, -140, 440, 280, "#FFFFFF", 0.95, 24); rect(c, -150, -40, 220, 110, "#264653", 1, 20); circle(c, 120, 10, 60, "#6C757D")
                with at(c, 120, 10, 1, t * 300): line(c, -50, 0, 50, 0, "#FFFFFF", 8)
                smoke(c, -100, -60, t, 4, "#CED4DA", 0.5)
                text(c, "Steam power", 0, 110, 34, INK, 1, "display")
        headline(c, "Machines transformed textiles", t, 0.3, 120, 60, IVORY)
    else:
        u = t - (tf - 0.3)
        sky(c, "#ADB5BD", "#E9ECEF"); ground(c, 820, "#6C757D")
        factory(c, W / 2, 820, u, 1.8)
        for k in range(10):
            q = ph(u, k * 0.12, k * 0.12 + 1.4); px = lerp(-100 + k * 30 if k < 5 else W + 100 - (k - 5) * 30, W / 2 + (k - 5) * 30, ease(q))
            if q < 1: person(c, px, 1000, 0.8, CASTL[k % len(CASTL)], "walk", u, 1 if k < 5 else -1, None, k)
        headline(c, "Everything under one roof", u, 0.2, 120, 60, INK)


def steam(c, t, x):
    t30 = x.w("1830")
    if t < t30 - 0.3:
        rect(c, 0, 0, W, H, "#F1E3C6")
        for k in range(0, W, 60): line(c, k, 0, k, H, "#E3D5B8", 2)
        cx, cy = 820, 560
        rect(c, cx - 300, cy - 60, 360, 160, "#495057", 1, 20); circle(c, cx + 220, cy, 150, "#6C757D", 1); circle(c, cx + 220, cy, 120, "#ADB5BD")
        with at(c, cx + 220, cy, 1, t * 180):
            for k in range(6): line(c, 0, 0, 115, 0, "#495057", 10); c.rotate(60)
        pst = 60 * math.sin(t * 6)
        rect(c, cx - 260 + pst, cy - 20, 160, 70, "#343A40", 1, 8); line(c, cx - 100 + pst, cy + 15, cx + 220 + math.cos(t * 6) * 80, cy + math.sin(t * 6) * 80, "#212529", 12)
        smoke(c, cx - 240, cy - 80, t, 6, "#CED4DA", 0.9)
        card(c, 1260, 300, 520, 300, "#FFFFFF", 1, 20); text(c, "PATENT", 1520, 360, 44, RED, 1, "black"); text(c, "James Watt · 1769", 1520, 430, 36, INK, 1, "display")
        text(c, "Separate condenser", 1520, 490, 30, GREY, 1, "body")
        circle(c, 1680, 540, 40, RED, 0.85 * back(ph(t, 1.2, 1.6)))
    else:
        u = t - (t30 - 0.3)
        sky(c, "#8ECAE6", "#F1FAEE"); hills(c, 700, 60, "#95D5B2", 3); ground(c, 800, "#74C69D")
        factory(c, 300, 820, u, 1.0);
        for k in range(3): townhouse(c, 1500 + k * 130, 820)
        rect(c, 0, 880, W, 16, "#6F4E37");
        for k in range(0, W, 40): rect(c, k, 870, 20, 36, "#6F4E37")
        train(c, -600 + u * 500, 880, u, 4, 1.0)
        headline(c, "By 1830: steam railways to distant markets", u, 0.1, 110, 52, INK)

def urban(c, t, x):
    tc, tw_, ti, th, tp, tn = x.w("cities"), x.w("wage"), x.w("industries"), x.w("harsh"), x.w("pollution"), x.w("inequalities")
    g = clamp(t / (x.dur * 0.6))
    sky(c, mix("#8ECAE6", "#6C757D", ph(t, th - 0.5, th + 1)), mix("#F1FAEE", "#ADB5BD", ph(t, th - 0.5, th + 1)))
    for k in range(int(4 + 10 * g)): brickblock(c, 100 + k * 130, 820, 110, 160 + (k * 53) % 180, "#9C6644", True, t, k)
    if t > tp - 0.2:
        for k in range(3): factory(c, 300 + k * 600, 820, t, 0.9)
    ground(c, 820, "#6C757D")
    for k in range(8):
        q = (t * 0.25 + k / 8) % 1; person(c, -60 + q * (W + 120), 980, 0.9, CASTL[k % len(CASTL)], "walk", t, 1, None, k)
    pros = [(tc, "Moved to cities"), (tw_, "Wage labour"), (ti, "New industries")]
    cons = [(th, "Harsh conditions"), (tp, "Pollution"), (tn, "New inequalities")]
    for i, (tq, s) in enumerate(pros):
        if t > tq - 0.2: gg = eout(ph(t, tq - 0.2, tq + 0.2)); pill(c, 60, 60 + i * 76, 440 * gg, 62, TEAL, 0.95); text(c, "+ " + s, 90, 91 + i * 76, 32, "#FFFFFF", gg, "display", "l")
    for i, (tq, s) in enumerate(cons):
        if t > tq - 0.2: gg = eout(ph(t, tq - 0.2, tq + 0.2)); pill(c, W - 500, 60 + i * 76, 440 * gg, 62, RED, 0.95); text(c, "– " + s, W - 470, 91 + i * 76, 32, "#FFFFFF", gg, "display", "l")

def limited(c, t, x):
    navy(c, t)
    tl, ti, tm = x.w("limit"), x.w("invested"), x.w("many")
    person(c, 960, 820, 1.8, CAST["suit"], "stand" if t < tl else "cheer", t, 1, mood="smile")
    # house + savings behind
    house(c, 1500, 820, 0.9); item(c, "coin", 1700, 780, 1.4, t)
    text(c, "Personal savings", 1600, 860, 28, IVORY, 1, "body")
    item(c, "coin", 600, 760, 2.0, t); text(c, "Investment", 600, 860, 28, IVORY, 1, "body")
    if t > tl - 0.3:
        g = back(ph(t, tl - 0.3, tl + 0.3))
        with at(c, 1260, 640, g):
            poly(c, [(-90, -140), (90, -140), (90, 20), (0, 120), (-90, 20)], TEAL); poly(c, [(-70, -120), (70, -120), (70, 10), (0, 95), (-70, 10)], "#3CC4B4")
            text(c, "LTD", 0, -20, 48, "#FFFFFF", 1, "black")
    # threats bounce off shield
    if t > tl:
        for k in range(4):
            q = ((t - tl) * 0.7 + k / 4) % 1; xx = lerp(300, 1180, q)
            item(c, "coin", xx, 500 + k * 60, 0.8, t, 1 - q * 0.5) if False else text(c, "DEBT", xx, 520 + k * 60, 28, RED, 1 - q * 0.3, "black")
    if t > tm - 0.2:
        for k in range(12): person(c, 120 + k * 150, 1000, 0.6, CASTL[k % len(CASTL)], "cheer", t, 1, ph0=k)
    pill(c, 60, 60, 520, 70, GOLD, 1); text(c, "LIMITED LIABILITY", 320, 95, 34, CHAR, 1, "black")

def ussteel(c, t, x):
    sky(c, "#343A40", "#6C757D")
    for k in range(4): factory(c, 200 + k * 500, 820, t, 1.2, "#5C4033")
    ground(c, 820, "#2B2D42")
    rect(c, 0, 900, W, 30, "#ADB5BD")
    for k in range(6):
        q = (t * 0.2 + k / 6) % 1; rect(c, q * W, 860, 180, 40, "#DEE2E6", 1, 4)
    tb = x.w("billion"); g = eout(ph(t, 0.6, tb + 0.6))
    card(c, W / 2 - 520, 220, 1040, 300, CHAR, 0.9, 30, False)
    text(c, "U.S. STEEL · 1901", W / 2, 290, 40, GOLD, 1, "display")
    text(c, f"${1_000_000_000 * g:,.0f}", W / 2, 400, 110, IVORY, 1, "black")
    if g >= 1: pop_text(c, "First billion-dollar corporation", W / 2, 480, 36, tb + 0.6, t, GOLD, "semi")

def manage(c, t, x):
    sky(c, "#E9ECEF", "#DEE2E6"); rect(c, 0, 820, W, 260, "#ADB5BD")
    for k in range(18):
        r = random.Random(k)
        person(c, r.uniform(80, W - 80), 840 + r.uniform(0, 180), 0.7, CASTL[k % len(CASTL)], ["work", "hammer", "carry", "walk"][k % 4], t + k, 1 if k % 2 else -1, None, k)
    for k in range(5): rect(c, 100 + k * 380, 600, 260, 200, "#6C757D", 1, 10)
    th = x.w("manage")
    person(c, W / 2, 560, 1.4, CAST["suit"], "shrug" if t > th - 0.3 else "point", t, 1, "briefcase" if False else None, mood="wow")
    for k in range(5):
        q = (t * 0.5 + k / 5) % 1
        text(c, "?", W / 2 + math.cos(k * 1.3) * 220, 300 - q * 120, 70, RED, 1 - q, "black")
    if t > th - 0.3: pop_text(c, "How do you manage it all?", W / 2, 120, 64, th - 0.3, t, INK, "display", shadow=False)
