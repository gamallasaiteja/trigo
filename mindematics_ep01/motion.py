"""MINDematics motion kit: flat vector characters, sets, props, camera and typography on Skia."""
import math, random
from contextlib import contextmanager
import numpy as np
import skia

W, H = 1920, 1080

# ------------------------------------------------------------------ colour + maths
def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def C(c, a=1.0):
    if isinstance(c, str): c = hexc(c)
    return skia.ColorSetARGB(int(255 * max(0, min(1, a))), int(c[0]), int(c[1]), int(c[2]))
def mix(c1, c2, a):
    if isinstance(c1, str): c1 = hexc(c1)
    if isinstance(c2, str): c2 = hexc(c2)
    a = max(0.0, min(1.0, a)); return tuple(c1[i] + (c2[i] - c1[i]) * a for i in range(3))
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ph(t, a, b): return clamp((t - a) / max(1e-6, b - a))
def lerp(a, b, t): return a + (b - a) * t

# Brand + story palette
CHAR = "#1B1B1D"; IVORY = "#F3EEE2"; RED = "#B3202E"; GOLD = "#E3B23C"; NAVY = "#14213D"
TEAL = "#2A9D8F"; SAND = "#E9C46A"; ORANGE = "#F4A261"; CORAL = "#E76F51"; SKY = "#8ECAE6"; BLUE = "#219EBC"
GREEN = "#6A994E"; DGREEN = "#386641"; BROWN = "#7F5539"; GREY = "#8D99AE"; INK = "#2B2D42"

# ------------------------------------------------------------------ paints + primitives
def P(c, a=1.0, stroke=0, cap=True):
    p = skia.Paint(AntiAlias=True, Color=C(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def rect(c, x, y, w, h, col, a=1.0, r=0):
    if r: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), P(col, a))
    else: c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(col, a))
def circle(c, x, y, r, col, a=1.0): c.drawCircle(x, y, max(0.1, r), P(col, a))
def oval(c, x, y, w, h, col, a=1.0): c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), P(col, a))
def line(c, x0, y0, x1, y1, col, w=4, a=1.0): c.drawLine(x0, y0, x1, y1, P(col, a, w))
def poly(c, pts, col, a=1.0):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); c.drawPath(p, P(col, a))
def polyline(c, pts, col, w=4, a=1.0):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, P(col, a, w))
def grad_rect(c, x, y, w, h, top, bot, a=1.0):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y + h)], [C(top, a), C(bot, a)]))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
def glow(c, x, y, r, col, a=0.6):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [C(col, a), C(col, 0)]))
    c.drawCircle(x, y, r, p)
def shadow_oval(c, x, y, w, a=0.18): oval(c, x, y, w, w * 0.18, "#000000", a)
def arc(c, x, y, r, start, sweep, col, w=4, a=1.0):
    c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), start, sweep, False, P(col, a, w))

@contextmanager
def at(c, x=0, y=0, s=1.0, rot=0.0, sx=None):
    c.save(); c.translate(x, y)
    if rot: c.rotate(rot)
    c.scale(s if sx is None else sx, s)
    try: yield
    finally: c.restore()

@contextmanager
def layer(c, a):
    c.saveLayerAlpha(None, int(255 * clamp(a)))
    try: yield
    finally: c.restore()

@contextmanager
def camera(c, z=1.0, cx=W / 2, cy=H / 2):
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
    try: yield
    finally: c.restore()

# ------------------------------------------------------------------ typography
FONTFILES = {
    "display": "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",
    "black": "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
    "semi": "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf",
    "body": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
    "reg": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "mono": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf",
    "serif": "/usr/share/fonts/type1/gsfonts/c059016l.pfb",
}
_tf, _fonts = {}, {}
def font(kind, size):
    k = (kind, int(size))
    if k not in _fonts:
        if kind not in _tf:
            import os
            path = FONTFILES.get(kind)
            tf = skia.Typeface.MakeFromFile(path) if path and os.path.exists(path) else None
            if tf is None:
                import glob
                cand = {"serif": glob.glob("/usr/share/fonts/**/*harter*Bold*.*", recursive=True) + glob.glob("/usr/share/fonts/**/DejaVuSerif-Bold.ttf", recursive=True),
                        "mono": glob.glob("/usr/share/fonts/**/JetBrainsMono-Bold.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/DejaVuSansMono.ttf", recursive=True)}.get(kind, [])
                tf = skia.Typeface.MakeFromFile(cand[0]) if cand else skia.Typeface.MakeFromFile(FONTFILES["display"])
            _tf[kind] = tf
        f = skia.Font(_tf[kind], int(size)); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
        _fonts[k] = f
    return _fonts[k]

def tw(s, size, kind="display"): return font(kind, size).measureText(s)

def text(c, s, x, y, size, col=IVORY, a=1.0, kind="display", align="c", shadow=False):
    """y is the baseline-ish middle: text is vertically centred on y."""
    f = font(kind, size); w = f.measureText(s)
    dx = {"c": -w / 2, "l": 0, "r": -w}[align]
    yy = y + size * 0.36
    if shadow:
        sp = P("#000000", a * 0.45); sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * 0.06))
        c.drawString(s, x + dx + size * 0.03, yy + size * 0.05, f, sp)
    c.drawString(s, x + dx, yy, f, P(col, a))
    return w

def pop_text(c, s, x, y, size, t0, t, col=IVORY, kind="display", a=1.0, shadow=True, align="c"):
    if t < t0: return
    g = ph(t, t0, t0 + 0.35); sc = 0.6 + 0.4 * back(g)
    with at(c, x, y, sc): text(c, s, 0, 0, size, col, a * clamp(g * 2.5), kind, align, shadow)

def rise_text(c, s, x, y, size, t0, t, col=IVORY, kind="display", a=1.0, align="c", shadow=True):
    if t < t0: return
    g = eout(ph(t, t0, t0 + 0.5))
    text(c, s, x, y + 30 * (1 - g), size, col, a * g, kind, align, shadow)

def wrap(s, size, maxw, kind="body"):
    out, cur = [], ""
    for w_ in s.split():
        tt = (cur + " " + w_).strip()
        if tw(tt, size, kind) <= maxw: cur = tt
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out

def pill(c, x, y, w, h, col, a=1.0): rect(c, x, y, w, h, col, a, h / 2)

def card(c, x, y, w, h, col="#FFFFFF", a=1.0, r=22, shade=True):
    if shade:
        sp = P("#000000", 0.25 * a); sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 10, w, h), r, r), sp)
    rect(c, x, y, w, h, col, a, r)

def vignette(c, a=0.35):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), W * 0.72, [C("#000000", 0), C("#000000", a)], [0.55, 1.0]))
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), p)

# ------------------------------------------------------------------ characters
SKINS = ["#F1C27D", "#E0AC69", "#C68642", "#8D5524", "#5C3A21", "#FFDBAC"]
CAST = {
    "farmer": dict(skin=SKINS[1], hair="#3B2A1A", shirt="#D4A373", pants="#6B4F3A", style="short"),
    "maker": dict(skin=SKINS[3], hair="#1E1E1E", shirt="#457B9D", pants="#3D3D3D", style="short"),
    "weaver": dict(skin=SKINS[0], hair="#8B3A1A", shirt="#C1121F", pants="#6D597A", style="long"),
    "potter": dict(skin=SKINS[4], hair="#111111", shirt="#E07A5F", pants="#5E503F", style="bun"),
    "builder": dict(skin=SKINS[2], hair="#2B1D14", shirt="#90A955", pants="#5C4D3C", style="short"),
    "scribe": dict(skin=SKINS[2], hair="#111111", shirt="#F2E8CF", pants="#E9DCC0", style="bald"),
    "modern": dict(skin=SKINS[0], hair="#4A3022", shirt="#3A86FF", pants="#22223B", style="short"),
    "modern2": dict(skin=SKINS[3], hair="#1A1A1A", shirt="#FF006E", pants="#2B2D42", style="long"),
    "merchant": dict(skin=SKINS[2], hair="#2B1D14", shirt="#7B2CBF", pants="#3C1642", style="short", hat="#E3B23C"),
    "sailor": dict(skin=SKINS[1], hair="#5A3E2B", shirt="#E9ECEF", pants="#1D3557", style="short", hat="#1D3557"),
    "worker": dict(skin=SKINS[1], hair="#3B2A1A", shirt="#6C757D", pants="#343A40", style="short", hat="#495057"),
    "suit": dict(skin=SKINS[0], hair="#2B2B2B", shirt="#343A40", pants="#212529", style="short", tie="#B3202E"),
    "suit2": dict(skin=SKINS[3], hair="#111111", shirt="#264653", pants="#1B262C", style="bun", tie="#E9C46A"),
    "official": dict(skin=SKINS[2], hair="#555555", shirt="#1D3557", pants="#1D3557", style="short", tie="#F3EEE2"),
    "hunter": dict(skin=SKINS[2], hair="#2B1D14", shirt="#A68A64", pants="#7F5539", style="long"),
}
CASTL = list(CAST.values())

def pose_angles(pose, t, ph0=0.0):
    """Angles in degrees, 0 = straight down, positive = forward. Returns dict + vertical bob."""
    s = math.sin(t * 7 + ph0)
    A = dict(lt=3, ls=0, rt=-3, rs=0, la=10, le=10, ra=-8, re=10, bob=0, lean=0)
    if pose == "walk":
        sw = math.sin(t * 8 + ph0) * 28
        A.update(lt=sw, ls=max(0, -sw) * 0.9, rt=-sw, rs=max(0, sw) * 0.9, la=-sw * 0.8, le=15, ra=sw * 0.8, re=15, bob=abs(math.cos(t * 8 + ph0)) * 3)
    elif pose == "run":
        sw = math.sin(t * 12 + ph0) * 45
        A.update(lt=sw, ls=max(0, -sw) * 1.5 + 10, rt=-sw, rs=max(0, sw) * 1.5 + 10, la=-sw, le=80, ra=sw, re=80, bob=abs(math.cos(t * 12)) * 6, lean=10)
    elif pose == "work":
        u = (math.sin(t * 6 + ph0) + 1) / 2
        A.update(la=lerp(60, 170, u), le=lerp(10, 30, u), ra=25, re=40, lean=lerp(12, 0, u))
    elif pose == "hammer":
        u = abs(math.sin(t * 5 + ph0))
        A.update(la=lerp(50, 150, u), le=lerp(60, 10, u), ra=40, re=50, lean=6)
    elif pose == "give":
        A.update(la=82, le=0, ra=10, re=15)
    elif pose == "take":
        A.update(la=70, le=20, ra=70, re=20)
    elif pose == "cheer":
        b = abs(math.sin(t * 6 + ph0))
        A.update(la=140, le=-10, ra=-140, re=10, bob=-b * 10)
    elif pose == "carry":
        A.update(la=150, le=25, ra=-150, re=-25)
    elif pose == "point":
        A.update(la=100, le=-5, ra=10, re=10)
    elif pose == "think":
        A.update(la=35, le=150, ra=15, re=40)
    elif pose == "shrug":
        A.update(la=35, le=95, ra=35, re=95, bob=-abs(math.sin(t * 3)) * 3)
    elif pose == "sad":
        A.update(la=5, le=5, ra=-5, re=5, lean=14)
    elif pose == "sit":
        A.update(lt=88, ls=-88, rt=84, rs=-84, la=45, le=50, ra=40, re=50, bob=38)
    elif pose == "type":
        u = math.sin(t * 14 + ph0)
        A.update(lt=88, ls=-88, rt=84, rs=-84, la=70 + u * 4, le=40, ra=65 - u * 4, re=40, bob=38)
    elif pose == "juggle":
        u = math.sin(t * 9 + ph0)
        A.update(la=110 + u * 25, le=30, ra=110 - u * 25, re=30)
    elif pose == "wave":
        A.update(la=150 + math.sin(t * 10) * 18, le=30, ra=10, re=10)
    elif pose == "stopwatch":
        A.update(la=85, le=60, ra=10, re=10)
    return A

def _limb(c, x, y, a1, l1, a2, l2, col, w, face):
    r1 = math.radians(a1) * face; x1 = x + math.sin(r1) * l1; y1 = y + math.cos(r1) * l1
    r2 = math.radians(a1 + a2) * face; x2 = x1 + math.sin(r2) * l2; y2 = y1 + math.cos(r2) * l2
    p = P(col, 1, w); path = skia.Path(); path.moveTo(x, y); path.lineTo(x1, y1); path.lineTo(x2, y2)
    c.drawPath(path, p)
    return x2, y2, a1 + a2

def person(c, x, y, s=1.0, look=None, pose="stand", t=0.0, face=1, prop=None, ph0=0.0, a=1.0, mood="smile", blink=True):
    """Flat vector person, feet at (x, y). Height ~ 190*s px. Returns hand position (world)."""
    L = look or CAST["farmer"]
    A = pose_angles(pose, t, ph0)
    with layer(c, a) if a < 1 else _null():
        c.save(); c.translate(x, y + A["bob"] * s); c.scale(s, s)
        shadow_oval(c, 0, 0, 70)
        hip = (0, -78); sh = (0, -140)
        c.save(); c.rotate(-A["lean"] * face * 0.5)
        lw, aw = 15, 11
        pants = L["pants"]; shirt = L["shirt"]; skin = L["skin"]; dark = mix(pants, "#000000", 0.35)
        # legs (back then front)
        for th, sh_ in ((A["rt"], A["rs"]), (A["lt"], A["ls"])):
            ex, ey, _ = _limb(c, hip[0], hip[1], th, 38, sh_, 38, pants, lw, face)
            oval(c, ex + 5 * face, ey + 2, 22, 9, dark)
        # back arm
        bx, by, ba = _limb(c, sh[0] - 4 * face, sh[1] + 6, A["ra"], 30, A["re"], 28, mix(shirt, "#000000", 0.2), aw, face)
        circle(c, bx, by, 6.5, skin)
        # torso
        rect(c, -19, sh[1] - 4, 38, hip[1] - sh[1] + 12, shirt, 1, 15)
        if L.get("tie"): poly(c, [(-4, sh[1] + 2), (4, sh[1] + 2), (3, sh[1] + 36), (0, sh[1] + 42), (-3, sh[1] + 36)], L["tie"])
        # head
        hx, hy = 0, sh[1] - 30
        rect(c, -6, sh[1] - 12, 12, 12, skin)
        circle(c, hx, hy, 23, skin)
        st = L.get("style", "short"); hair = L["hair"]
        if st != "bald":
            path = skia.Path(); path.addArc(skia.Rect.MakeXYWH(hx - 24, hy - 25, 48, 46), 180, 180); path.close()
            c.drawPath(path, P(hair))
            rect(c, hx - 24 if face == 1 else hx + 10, hy - 8, 14, 12, hair, 1, 4)
            if st == "long": rect(c, hx - 25 if face == 1 else hx + 9, hy - 6, 16, 34, hair, 1, 7)
            if st == "bun": circle(c, hx - 18 * face, hy - 18, 10, hair)
        if L.get("hat"): rect(c, -27, hy - 26, 54, 9, L["hat"], 1, 4); rect(c, -18, hy - 40, 36, 16, L["hat"], 1, 6)
        ex_ = hx + 10 * face
        bl = blink and (int(t * 10 + ph0 * 7) % 37 == 0)
        if bl: line(c, ex_ - 3, hy - 3, ex_ + 3, hy - 3, INK, 2)
        else: circle(c, ex_, hy - 3, 3.2, INK)
        if mood == "smile": arc(c, hx + 9 * face, hy + 7, 6, 20 if face == 1 else 100, 60, INK, 2.2)
        elif mood == "sad": arc(c, hx + 9 * face, hy + 13, 6, 200 if face == 1 else 280, 60, INK, 2.2)
        elif mood == "wow": circle(c, hx + 11 * face, hy + 9, 3.5, INK)
        # front arm
        fx, fy, fa = _limb(c, sh[0] + 4 * face, sh[1] + 6, A["la"], 30, A["le"], 28, shirt, aw, face)
        circle(c, fx, fy, 6.5, skin)
        if prop: draw_prop(c, prop, fx, fy, fa, face, t)
        c.restore(); c.restore()
    # world-space hand estimate
    return x + fx * s, y + (fy + A["bob"]) * s

@contextmanager
def _null():
    yield

def draw_prop(c, prop, hx, hy, ang, face, t=0):
    with at(c, hx, hy, 1.0, -ang * face + (0 if face == 1 else 0)):
        if prop == "hoe":
            line(c, 0, -30, 0, 70, BROWN, 6); poly(c, [(-4, 66), (22 * face, 70), (22 * face, 80), (-4, 76)], "#9AA0A6")
        elif prop == "hammer":
            line(c, 0, 10, 0, -40, BROWN, 6); rect(c, -16, -54, 32, 16, "#6C757D", 1, 3)
        elif prop == "tool":
            line(c, 0, 10, 0, -40, BROWN, 6); poly(c, [(0, -48), (24 * face, -56), (24 * face, -30), (0, -34)], "#ADB5BD")
        elif prop == "spear":
            line(c, 0, 40, 0, -90, BROWN, 5); poly(c, [(-6, -88), (6, -88), (0, -110)], "#ADB5BD")
        elif prop == "stylus":
            line(c, 0, 0, 0, 26, "#B08968", 4)
        elif prop == "stopwatch":
            circle(c, 0, 18, 16, "#DEE2E6"); circle(c, 0, 18, 12, "#FFFFFF"); line(c, 0, 18, 6 * math.sin(t * 6), 18 - 9 * math.cos(t * 6), RED, 2)
        elif prop == "phone":
            rect(c, -9, -4, 18, 30, INK, 1, 4); rect(c, -6, 0, 12, 22, "#8ECAE6", 1, 2)
    if prop in ("sack", "wheat", "pot", "parcel", "coin", "briefcase", "scroll", "shoes", "tablet", "certificate", "laptop", "fish", "basket"):
        item(c, prop, hx, hy + 10, 1.0, t)

def item(c, kind, x, y, s=1.0, t=0.0, a=1.0):
    """Stand-alone objects, centred at (x, y)."""
    with layer(c, a) if a < 1 else _null():
        with at(c, x, y, s):
            if kind == "sack":
                path = skia.Path(); path.moveTo(-24, 26); path.cubicTo(-34, -4, -18, -22, -8, -24); path.lineTo(8, -24)
                path.cubicTo(18, -22, 34, -4, 24, 26); path.close(); c.drawPath(path, P("#D9C29A"))
                rect(c, -10, -30, 20, 8, "#B08968", 1, 3); text(c, "≡", 0, 4, 18, "#B08968", 1, "display")
            elif kind == "wheat":
                for i in range(5):
                    ang = (i - 2) * 9
                    with at(c, 0, 20, 1, ang):
                        line(c, 0, 0, 0, -48, "#C9A227", 3)
                        for k in range(4): oval(c, -4, -50 + k * 7, 7, 11, GOLD); oval(c, 4, -50 + k * 7, 7, 11, GOLD)
            elif kind == "pot":
                path = skia.Path(); path.moveTo(-12, -26); path.lineTo(12, -26); path.cubicTo(30, -10, 30, 20, 14, 26)
                path.lineTo(-14, 26); path.cubicTo(-30, 20, -30, -10, -12, -26); path.close(); c.drawPath(path, P("#C8553D"))
                rect(c, -16, -30, 32, 8, "#A44A3F", 1, 3); line(c, -20, 2, 20, 2, "#E9C46A", 3)
            elif kind == "parcel":
                rect(c, -26, -20, 52, 40, "#C69C6D", 1, 4); line(c, 0, -20, 0, 20, "#8D6E4F", 4); line(c, -26, -4, 26, -4, "#8D6E4F", 3)
            elif kind == "coin":
                w = abs(math.cos(t * 3)) * 26 + 4
                oval(c, 0, 0, w, 30, "#C9A227"); oval(c, 0, 0, w * 0.75, 22, GOLD)
            elif kind == "briefcase":
                rect(c, -24, -16, 48, 34, "#6F4518", 1, 5); rect(c, -8, -24, 16, 10, "#6F4518", 1, 3)
            elif kind == "scroll":
                rect(c, -26, -30, 52, 60, "#F1E3C6", 1, 4); rect(c, -30, -34, 60, 10, "#D9C29A", 1, 5); rect(c, -30, 26, 60, 10, "#D9C29A", 1, 5)
                for k in range(4): line(c, -16, -14 + k * 10, 16, -14 + k * 10, "#A68A64", 2)
            elif kind == "shoes":
                for dx in (-14, 14):
                    path = skia.Path(); path.moveTo(dx - 12, 10); path.lineTo(dx - 12, -6); path.lineTo(dx, -6); path.lineTo(dx + 14, 6); path.lineTo(dx + 14, 10); path.close()
                    c.drawPath(path, P("#6F1D1B"))
            elif kind == "tablet":
                rect(c, -26, -32, 52, 64, "#C9A27E", 1, 8)
                for k in range(3):
                    for j in range(3): line(c, -14 + j * 14, -18 + k * 18, -14 + j * 14, -8 + k * 18, "#8D6E4F", 3)
            elif kind == "certificate":
                rect(c, -30, -22, 60, 44, "#FDF6E3", 1, 3); rect(c, -30, -22, 60, 44, "#C9A227", 0) ; circle(c, 18, 10, 7, RED)
                for k in range(3): line(c, -20, -10 + k * 8, 8, -10 + k * 8, "#A68A64", 2)
            elif kind == "laptop":
                rect(c, -30, -24, 60, 38, "#343A40", 1, 4); rect(c, -26, -20, 52, 30, "#8ECAE6", 1, 2); rect(c, -38, 14, 76, 6, "#6C757D", 1, 3)
            elif kind == "fish":
                oval(c, 0, 0, 44, 18, "#8ECAE6"); poly(c, [(20, 0), (32, -10), (32, 10)], "#8ECAE6"); circle(c, -12, -2, 2, INK)
            elif kind == "basket":
                rect(c, -24, -10, 48, 26, "#B08968", 1, 8); arc(c, 0, -8, 18, 180, 180, "#8D6E4F", 4)
                circle(c, -8, -12, 7, CORAL); circle(c, 6, -14, 7, GOLD)
            elif kind == "silver":
                poly(c, [(-24, 10), (24, 10), (16, -8), (-16, -8)], "#CED4DA"); poly(c, [(-16, -8), (16, -8), (10, -18), (-10, -18)], "#E9ECEF")
            elif kind == "shell":
                path = skia.Path(); path.moveTo(0, 18); path.cubicTo(-26, 0, -14, -22, 0, -22); path.cubicTo(14, -22, 26, 0, 0, 18); path.close()
                c.drawPath(path, P("#FFE5D9"));
                for k in (-8, 0, 8): line(c, 0, 14, k, -16, "#F4A261", 2)
            elif kind == "gold":
                poly(c, [(-26, 12), (26, 12), (18, -8), (-18, -8)], GOLD); poly(c, [(-18, -8), (18, -8), (12, -16), (-12, -16)], "#F6D365")
            elif kind == "chip":
                rect(c, -30, -30, 60, 60, "#1B263B", 1, 8)
                for k in range(-2, 3):
                    line(c, k * 11, -30, k * 11, -40, "#ADB5BD", 3); line(c, k * 11, 30, k * 11, 40, "#ADB5BD", 3)
                    line(c, -30, k * 11, -40, k * 11, "#ADB5BD", 3); line(c, 30, k * 11, 40, k * 11, "#ADB5BD", 3)
                rect(c, -16, -16, 32, 32, "#3A86FF", 1, 5)
            elif kind == "box":
                rect(c, -40, -26, 80, 52, "#C1121F", 1, 3)
                for k in range(-30, 40, 10): line(c, k, -22, k, 22, "#9B0D18", 3)

def sheep(c, x, y, s=1.0, t=0.0, face=1, col="#F8F9FA", walking=True):
    with at(c, x, y, s, 0, s * face):
        shadow_oval(c, 0, 0, 70)
        ph_ = math.sin(t * 9) * (6 if walking else 0)
        for lx, o in ((-18, ph_), (-8, -ph_), (10, ph_), (20, -ph_)): line(c, lx, -16, lx + o * 0.4, 0, "#343A40", 6)
        for bx, by, r in ((-16, -28, 16), (0, -34, 18), (16, -28, 16), (0, -22, 18)): circle(c, bx, by, r, col)
        oval(c, 30, -32, 22, 26, "#343A40"); circle(c, 34, -36, 2.5, "#FFFFFF")

def goat(c, x, y, s=1.0, t=0.0, face=1): sheep(c, x, y, s, t, face, "#C9A27E")

def ox(c, x, y, s=1.0, t=0.0, face=1):
    with at(c, x, y, s, 0, s * face):
        shadow_oval(c, 0, 0, 120)
        ph_ = math.sin(t * 6) * 6
        for lx, o in ((-36, ph_), (-24, -ph_), (24, ph_), (36, -ph_)): line(c, lx, -30, lx + o * 0.3, 0, "#5E3B26", 9)
        rect(c, -50, -70, 100, 44, "#7F5539", 1, 20); oval(c, 58, -58, 36, 30, "#7F5539")
        line(c, 52, -74, 44, -86, "#F1E3C6", 4); line(c, 66, -74, 74, -86, "#F1E3C6", 4); circle(c, 64, -60, 2.5, INK)

def camel(c, x, y, s=1.0, t=0.0, face=1):
    with at(c, x, y, s, 0, s * face):
        shadow_oval(c, 0, 0, 120)
        ph_ = math.sin(t * 6) * 8
        for lx, o in ((-30, ph_), (-20, -ph_), (22, ph_), (32, -ph_)): line(c, lx, -40, lx + o * 0.4, 0, "#B08968", 8)
        oval(c, 0, -56, 100, 40, "#C9A27E"); circle(c, -12, -76, 18, "#C9A27E"); circle(c, 14, -76, 16, "#C9A27E")
        line(c, 44, -60, 58, -96, "#C9A27E", 14); oval(c, 66, -98, 30, 16, "#C9A27E"); circle(c, 70, -101, 2.2, INK)
        rect(c, -26, -92, 52, 14, CORAL, 1, 5)

# ------------------------------------------------------------------ sets
def sky(c, top, bot, h=H): grad_rect(c, 0, 0, W, h, top, bot)
def sun(c, x, y, r=60, col="#FFE8A3"): glow(c, x, y, r * 3.2, col, 0.45); circle(c, x, y, r, col)
def moon(c, x, y, r=40):
    glow(c, x, y, r * 3, "#E0E1DD", 0.25); circle(c, x, y, r, "#F1F1F1")
    circle(c, x - r * 0.3, y - r * 0.2, r * 0.18, "#DDE1E4"); circle(c, x + r * 0.25, y + r * 0.3, r * 0.12, "#DDE1E4")

def hills(c, base, amp, col, seed=0, freq=0.004, off=0.0, step=24):
    path = skia.Path(); path.moveTo(0, H)
    for x in range(0, W + step, step):
        wx = x + off
        y = base - amp * (0.6 * math.sin(wx * freq + seed) + 0.4 * math.sin(wx * freq * 2.3 + seed * 1.7))
        path.lineTo(x, y)
    path.lineTo(W, H); path.close(); c.drawPath(path, P(col))

def ground(c, y, col, col2=None):
    if col2: grad_rect(c, 0, y, W, H - y, col, col2)
    else: rect(c, 0, y, W, H - y, col)

def cloud(c, x, y, s=1.0, a=0.9, col="#FFFFFF"):
    with at(c, x, y, s):
        for dx, dy, r in ((-50, 6, 34), (-10, -10, 46), (40, 2, 38), (75, 12, 26)): circle(c, dx, dy, r, col, a)
        rect(c, -80, 10, 180, 34, col, a, 17)

def clouds(c, t, n=4, y0=140, speed=12, seed=3, a=0.85, col="#FFFFFF"):
    r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(0, W + 400) + t * speed * r.uniform(0.6, 1.4)) % (W + 400) - 200
        cloud(c, x, y0 + r.uniform(-60, 90), r.uniform(0.6, 1.2), a, col)

def tree(c, x, y, s=1.0, col="#52796F", sway=0.0):
    with at(c, x, y, s):
        rect(c, -7, -60, 14, 60, "#6F4E37", 1, 4)
        with at(c, 0, -70, 1, sway):
            circle(c, 0, -30, 44, col); circle(c, -26, -8, 30, mix(col, "#000000", 0.1)); circle(c, 28, -10, 30, mix(col, "#FFFFFF", 0.08))

def palm(c, x, y, s=1.0, t=0.0):
    with at(c, x, y, s):
        line(c, 0, 0, 10, -120, "#8D6E4F", 12)
        for k in range(6):
            a_ = -150 + k * 25 + math.sin(t + k) * 3
            with at(c, 10, -120, 1, a_): oval(c, 40, 0, 90, 22, "#2D6A4F")

def hut(c, x, y, s=1.0, wall="#C8A27A", roof="#8C6A3F"):
    with at(c, x, y, s):
        shadow_oval(c, 0, 0, 150, 0.15)
        rect(c, -55, -70, 110, 70, wall, 1, 6)
        poly(c, [(-75, -62), (0, -125), (75, -62)], roof)
        rect(c, -14, -44, 28, 44, "#5C4033", 1, 10)

def mudhouse(c, x, y, w=120, h=90, col="#D4B483"):
    rect(c, x, y - h, w, h, col, 1, 4); rect(c, x, y - h, w, 10, mix(col, "#FFFFFF", 0.2), 1, 3)
    rect(c, x + w / 2 - 14, y - 44, 28, 44, "#6F4E37", 1, 12)
    rect(c, x + 14, y - h + 26, 18, 16, "#6F4E37", 1, 3)

def ziggurat(c, x, y, s=1.0):
    with at(c, x, y, s):
        for i in range(4):
            w = 360 - i * 80; rect(c, -w / 2, -(i + 1) * 60, w, 62, mix("#C9A27E", "#E9D8A6", i / 4), 1, 4)
        rect(c, -24, -240, 48, 240, "#B08968", 1, 4)

def stall(c, x, y, col=RED, s=1.0, goods=("pot", "basket")):
    with at(c, x, y, s):
        rect(c, -70, -56, 140, 56, "#9C6644", 1, 4)
        for k in range(7): rect(c, -80 + k * 23, -100, 23, 30, col if k % 2 else IVORY)
        line(c, -76, -70, -76, 0, "#6F4518", 6); line(c, 76, -70, 76, 0, "#6F4518", 6)
        for i, g in enumerate(goods): item(c, g, -30 + i * 60, -70, 0.8)

def townhouse(c, x, y, w=110, h=160, wall="#F1E3C6", roof="#9D0208", win="#5C677D"):
    rect(c, x, y - h, w, h, wall, 1, 3)
    poly(c, [(x - 8, y - h), (x + w / 2, y - h - 60), (x + w + 8, y - h)], roof)
    for r_ in range(int((h - 50) // 50)):
        for k in range(2): rect(c, x + 18 + k * (w - 54), y - h + 24 + r_ * 50, 18, 26, win, 1, 3)
    rect(c, x + w / 2 - 14, y - 46, 28, 46, "#6F4518", 1, 12)

def gablehouse(c, x, y, col, w=70, h=190):
    path = skia.Path(); path.moveTo(x, y); path.lineTo(x, y - h); path.lineTo(x + 10, y - h)
    path.lineTo(x + 10, y - h - 16); path.lineTo(x + w / 2, y - h - 50); path.lineTo(x + w - 10, y - h - 16)
    path.lineTo(x + w - 10, y - h); path.lineTo(x + w, y - h); path.lineTo(x + w, y); path.close(); c.drawPath(path, P(col))
    for r_ in range(3):
        for k in range(2): rect(c, x + 12 + k * 28, y - h + 14 + r_ * 54, 18, 30, "#FDF6E3", 1, 2)

def sailship(c, x, y, s=1.0, t=0.0, flag=None, sails="#FDF6E3", hull="#7F5539"):
    bob = math.sin(t * 1.6 + x * 0.01) * 6; rock = math.sin(t * 1.3 + x * 0.01) * 2.5
    with at(c, x, y + bob, s, rock):
        path = skia.Path(); path.moveTo(-170, -40); path.lineTo(170, -40); path.cubicTo(150, 10, 120, 20, 90, 22)
        path.lineTo(-110, 22); path.cubicTo(-150, 10, -170, -10, -170, -40); path.close(); c.drawPath(path, P(hull))
        rect(c, -170, -46, 340, 10, mix(hull, "#000000", 0.25), 1, 3)
        for k in range(4): circle(c, -90 + k * 60, -16, 6, mix(hull, "#000000", 0.4))
        for mx_, mh in ((-80, 230), (20, 280), (110, 200)):
            line(c, mx_, -40, mx_, -40 - mh, "#5C4033", 7)
            for j, (wd, yy) in enumerate(((110, mh - 30), (90, mh - 110))):
                if yy < 40: continue
                path = skia.Path(); top = -40 - yy; bl = math.sin(t * 2 + mx_) * 6
                path.moveTo(mx_ - wd / 2, top); path.lineTo(mx_ + wd / 2, top)
                path.quadTo(mx_ + wd / 2 + 14 + bl, top + 35, mx_ + wd / 2, top + 70); path.lineTo(mx_ - wd / 2, top + 70)
                path.quadTo(mx_ - wd / 2 + 14 + bl, top + 35, mx_ - wd / 2, top); c.drawPath(path, P(sails))
        if flag: rect(c, 20, -40 - 300, 50, 30, flag, 1, 3); line(c, 20, -40 - 280, 20, -40 - 310, "#5C4033", 5)

def dhow(c, x, y, s=1.0, t=0.0):
    bob = math.sin(t * 1.8 + x * 0.01) * 5
    with at(c, x, y + bob, s):
        path = skia.Path(); path.moveTo(-110, -20); path.lineTo(120, -30); path.cubicTo(90, 14, 40, 18, 0, 18); path.lineTo(-80, 14); path.close(); c.drawPath(path, P("#9C6644"))
        line(c, 0, -20, 0, -190, "#5C4033", 6)
        poly(c, [(-90, -40), (10, -200), (60, -40)], "#FDF6E3")

def water(c, y, t, col="#1D6996", col2="#0B3954", waves=True):
    grad_rect(c, 0, y, W, H - y, col, col2)
    if waves:
        for i in range(26):
            x = (i * 157 + t * 40 * (1 + (i % 3) * 0.3)) % (W + 100) - 50; yy = y + 30 + (i * 53) % max(20, int(H - y - 30))
            line(c, x, yy, x + 46, yy, "#FFFFFF", 4, 0.25)

def smoke(c, x, y, t, n=6, col="#9AA0A6", scale=1.0, a=0.75):
    for k in range(n):
        q = (t * 0.25 + k / n) % 1
        circle(c, x + q * 90 * scale + math.sin(q * 6 + k) * 10, y - q * 220 * scale, (14 + q * 46) * scale, col, a * (1 - q))

def factory(c, x, y, t, s=1.0, col="#9D4E3D"):
    with at(c, x, y, s):
        smoke(c, 100, -330, t); smoke(c, 160, -290, t + 1.7)
        rect(c, 90, -330, 30, 330, "#6D3A2E", 1, 3); rect(c, 150, -290, 28, 290, "#6D3A2E", 1, 3)
        rect(c, -160, -170, 360, 170, col, 1, 4)
        for i in range(5): poly(c, [(-160 + i * 72, -170), (-160 + i * 72 + 72, -230), (-160 + i * 72 + 72, -170)], mix(col, "#000000", 0.2))
        for i in range(6): rect(c, -140 + i * 56, -120, 34, 50, "#FFD166", 0.9, 3)
        rect(c, 20, -70, 50, 70, "#4A2C24", 1, 4)

def brickblock(c, x, y, w, h, col="#B5651D", lit=False, t=0.0, seed=0):
    rect(c, x, y - h, w, h, col, 1, 3)
    r = random.Random(seed)
    for wy in range(int(y - h + 20), int(y - 30), 44):
        for wx in range(int(x + 16), int(x + w - 30), 40):
            on = lit and r.random() < 0.6
            rect(c, wx, wy, 22, 28, "#FFD166" if on else mix(col, "#1B263B", 0.55), 1, 2)

def skyscraper(c, x, y, w, h, col="#415A77", lit=True, t=0.0, seed=0, night=True):
    rect(c, x, y - h, w, h, col, 1, 4)
    rect(c, x, y - h, w * 0.18, h, mix(col, "#FFFFFF", 0.12), 1, 4)
    r = random.Random(seed)
    for wy in range(int(y - h + 14), int(y - 14), 26):
        for wx in range(int(x + 10), int(x + w - 14), 20):
            on = night and lit and r.random() < 0.55 and math.sin(t * 0.3 + wx * 1.7 + wy) > -0.95
            rect(c, wx, wy, 10, 14, "#FFE29A" if on else (mix(col, "#0D1B2A", 0.5) if night else mix(col, "#CAF0F8", 0.45)), 1, 2)
    if h > 420: line(c, x + w / 2, y - h, x + w / 2, y - h - 40, mix(col, "#FFFFFF", 0.3), 4); circle(c, x + w / 2, y - h - 40, 5, RED, 0.5 + 0.5 * math.sin(t * 4))

def skyline(c, base, t, night=True, seed=7, scale=1.0, col="#415A77", n=14):
    r = random.Random(seed)
    x = -40
    while x < W + 40:
        w = r.randint(90, 170) * scale; h = r.randint(260, 620) * scale
        skyscraper(c, x, base, w, h, mix(col, "#000000", r.uniform(0, 0.25)), True, t, int(x), night)
        x += w + r.randint(6, 30)

def train(c, x, y, t, cars=4, s=1.0, col="#2B2D42"):
    with at(c, x, y, s):
        smoke(c, 60, -170, t * 2, 7, "#DEE2E6", 0.7)
        rect(c, 0, -110, 170, 90, col, 1, 10); rect(c, 110, -170, 60, 70, col, 1, 6); rect(c, 30, -170, 30, 60, mix(col, "#000000", 0.3), 1, 4)
        rect(c, 120, -158, 40, 30, "#FFD166", 1, 4); rect(c, 0, -36, 175, 10, RED, 1, 3)
        for wx in (30, 85, 140):
            circle(c, wx, -18, 22, "#1B1B1D"); circle(c, wx, -18, 9, "#6C757D")
        for k in range(cars):
            cx = -190 * (k + 1)
            rect(c, cx, -100, 175, 78, [CORAL, TEAL, "#6D597A"][k % 3], 1, 8)
            for wx in (cx + 34, cx + 140): circle(c, wx, -18, 20, "#1B1B1D"); circle(c, wx, -18, 8, "#6C757D")
            line(c, cx + 175, -40, cx + 190, -40, INK, 6)

def car(c, x, y, col=BLUE, s=1.0, t=0.0, old=False, lights=False):
    with at(c, x, y, s):
        if old:
            rect(c, -60, -50, 120, 34, col, 1, 6); rect(c, -30, -86, 56, 40, col, 1, 6); rect(c, -22, -80, 40, 26, "#ADB5BD", 1, 3)
        else:
            rect(c, -70, -46, 140, 34, col, 1, 12); path = skia.Path(); path.moveTo(-40, -46); path.lineTo(-22, -76); path.lineTo(30, -76); path.lineTo(50, -46); path.close(); c.drawPath(path, P(col))
            poly(c, [(-30, -50), (-18, -70), (2, -70), (2, -50)], "#CAF0F8"); poly(c, [(8, -50), (8, -70), (26, -70), (40, -50)], "#CAF0F8")
            if lights: glow(c, 74, -32, 60, "#FFE29A", 0.4)
        for wx in (-40, 40): circle(c, wx, -12, 15, "#1B1B1D"); circle(c, wx, -12, 6, "#ADB5BD")

def truck(c, x, y, col=TEAL, s=1.0, cargo=True):
    with at(c, x, y, s):
        if cargo: rect(c, -170, -120, 230, 100, col, 1, 6)
        rect(c, 66, -96, 76, 76, "#E9ECEF", 1, 10); rect(c, 92, -86, 40, 30, "#8ECAE6", 1, 4)
        for wx in (-130, -70, 110): circle(c, wx, -16, 20, "#1B1B1D"); circle(c, wx, -16, 8, "#ADB5BD")

CONT_COLS = ["#C1121F", "#1D6996", "#E9C46A", "#2A9D8F", "#6D597A", "#F4A261"]
def container(c, x, y, w=120, h=56, col="#C1121F"):
    rect(c, x, y, w, h, col, 1, 3)
    for k in range(int(x + 8), int(x + w - 4), 12): line(c, k, y + 6, k, y + h - 6, mix(col, "#000000", 0.2), 3)

def containership(c, x, y, t, s=1.0, n=None):
    bob = math.sin(t * 1.2) * 4
    with at(c, x, y + bob, s):
        path = skia.Path(); path.moveTo(-420, -60); path.lineTo(420, -60); path.lineTo(380, 20); path.lineTo(-390, 20); path.close(); c.drawPath(path, P("#22333B"))
        rect(c, -420, -14, 820, 10, RED)
        rect(c, 300, -170, 80, 110, IVORY, 1, 4); rect(c, 310, -160, 60, 20, "#8ECAE6", 1, 3)
        r = random.Random(5); k = 0
        for cx in range(-390, 280, 62):
            for row in range(r.randint(2, 4)):
                if n is not None and k >= n: continue
                container(c, cx, -60 - (row + 1) * 30, 60, 30, CONT_COLS[r.randint(0, 5)]); k += 1

def crane(c, x, y, t, s=1.0, lift=None):
    with at(c, x, y, s):
        col = "#F4A261"
        for dx in (-60, 60): line(c, dx, 0, dx, -420, col, 14)
        line(c, -60, -200, 60, -300, col, 6); line(c, 60, -200, -60, -300, col, 6)
        rect(c, -260, -440, 520, 24, col, 1, 4)
        tx = -200 + (math.sin(t * 0.5) + 1) * 170 if lift is None else lift[0]
        ly = -380 + (math.sin(t) + 1) * 80 if lift is None else lift[1]
        line(c, tx, -420, tx, ly, INK, 3); container(c, tx - 60, ly, 120, 50, "#1D6996")

def house(c, x, y, s=1.0, wall="#E5989B", roof="#6D597A", door_open=0.0):
    with at(c, x, y, s):
        rect(c, -150, -200, 300, 200, wall, 1, 4); poly(c, [(-175, -190), (0, -320), (175, -190)], roof)
        for k in (-100, 60): rect(c, k, -150, 50, 50, "#CAF0F8", 1, 4)
        rect(c, -30, -110, 60, 110, "#FFF3B0", 1, 4)
        rect(c, -30, -110, 60 * (1 - door_open), 110, "#6D4C41", 1, 4)

def datacentre(c, x, y, t, s=1.0):
    with at(c, x, y, s):
        rect(c, -260, -200, 520, 200, "#2B2D42", 1, 8)
        for r_ in range(8):
            rx = -240 + r_ * 60; rect(c, rx, -180, 44, 168, "#14213D", 1, 4)
            for k in range(8):
                on = math.sin(t * 5 + r_ * 3.1 + k * 1.7) > 0.1
                circle(c, rx + 12 + (k % 2) * 18, -165 + k * 20, 3.2, "#72EFDD" if on else "#264653")

def gov_building(c, x, y, s=1.0, col="#F1E3C6"):
    with at(c, x, y, s):
        rect(c, -260, -40, 520, 40, mix(col, "#000000", 0.08), 1, 2)
        rect(c, -240, -240, 480, 200, col, 1, 2)
        poly(c, [(-270, -240), (0, -330), (270, -240)], mix(col, "#000000", 0.05))
        for k in range(8): rect(c, -215 + k * 60, -225, 26, 185, "#FFFFFF", 1, 4)
        circle(c, 0, -360, 70, mix(col, "#000000", 0.06)); rect(c, -70, -360, 140, 40, mix(col, "#000000", 0.06))
        line(c, 0, -430, 0, -480, INK, 4); rect(c, 0, -480, 46, 28, RED, 1, 2)

def tower(c, x, y, s=1.0, col="#264653", t=0.0):
    with at(c, x, y, s):
        rect(c, -110, -620, 220, 620, col, 1, 6)
        for wy in range(-600, -30, 36):
            for wx in range(-90, 80, 34): rect(c, wx, wy, 20, 22, "#A8DADC", 0.9, 2)
        rect(c, -60, -660, 120, 40, mix(col, "#FFFFFF", 0.1), 1, 4)

# ------------------------------------------------------------------ world eras (one evolving civilisation)
ERA_NAMES = ["Wilderness", "First villages", "First cities", "Merchant age", "Corporate age", "Industrial age", "Management age", "Global age", "Digital age"]

def era_scene(c, era, t, cam_x=0.0):
    """A full-frame establishing scene for each era of the story."""
    off = cam_x
    if era == 8:
        sky(c, "#0B132B", "#3A506B");
        for i in range(60):
            r = random.Random(i); circle(c, r.uniform(0, W), r.uniform(0, 500), r.uniform(1, 2.5), "#FFFFFF", 0.5 + 0.5 * math.sin(t * 2 + i))
        moon(c, 1500, 180)
        hills(c, 840, 40, "#1C2541", 2, off=off * 0.2)
        skyline(c, 900, t, True, 11, 1.0, "#3A506B")
        ground(c, 900, "#1C2541")
        rect(c, 0, 950, W, 50, "#0B132B")
        for k in range(5): car(c, (k * 420 + t * 160) % (W + 300) - 150, 1000, [CORAL, BLUE, SAND, TEAL, "#FFFFFF"][k], 0.8, t, False, True)
        return
    pal = {0: ("#89C2D9", "#E9F5DB", "#95D5B2", "#74C69D", "#52B788"),
           1: ("#8ECAE6", "#FFF3D6", "#A7C957", "#6A994E", "#7AA95C"),
           2: ("#90E0EF", "#FFE8C2", "#E9C46A", "#D4A373", "#E3C08D"),
           3: ("#8ECAE6", "#FDF0D5", "#A3B18A", "#588157", "#C2A878"),
           4: ("#A2D2FF", "#FDF0D5", "#84A98C", "#52796F", "#B08968"),
           5: ("#ADB5BD", "#E9D8C4", "#8D99AE", "#6C757D", "#5C4D3C"),
           6: ("#BDE0FE", "#F1FAEE", "#A8DADC", "#8D99AE", "#6C757D"),
           7: ("#90E0EF", "#F1FAEE", "#A8DADC", "#7D8597", "#6C757D")}[era]
    sky(c, pal[0], pal[1]); sun(c, 1500, 220, 70, "#FFE8A3" if era != 5 else "#F1DCC6")
    clouds(c, t, 4, 170, 10, era, 0.8 if era != 5 else 0.6, "#FFFFFF" if era != 5 else "#CED4DA")
    hills(c, 640, 70, pal[2], era, 0.003, off * 0.15)
    hills(c, 740, 50, pal[3], era + 4, 0.005, off * 0.35)
    ground(c, 820, pal[4])
    r = random.Random(era * 7)
    if era == 0:
        for k in range(14): tree(c, (k * 160 - off * 0.8) % (W + 200) - 100, 830 + (k % 3) * 20, 1.0 + (k % 3) * 0.2, ["#2D6A4F", "#40916C", "#52B788"][k % 3], math.sin(t + k) * 2)
        for k in range(3): person(c, (k * 90 + t * 60) % (W + 200) - 100, 960, 0.9, CAST["hunter"], "walk", t, 1, "spear", k)
        goat(c, (1400 - t * 30) % W, 950, 0.9, t, -1)
    elif era == 1:
        for k in range(6): hut(c, 160 + k * 300 - off * 0.8, 860, 0.9 + (k % 2) * 0.1)
        for k in range(3):
            fx = 300 + k * 560 - off * 0.8
            for rr in range(4):
                for j in range(14): line(c, fx + j * 14, 930 + rr * 22, fx + j * 14 + 2, 912 + rr * 22, "#C9A227", 4)
        for k in range(5): person(c, (k * 380 + t * 40 * (1 if k % 2 else -1)) % (W + 200) - 100, 1000, 0.85, CASTL[k], "walk", t, 1 if k % 2 else -1, None, k)
        sheep(c, (300 + t * 25) % W, 990, 0.8, t, 1)
    elif era == 2:
        ziggurat(c, 960 - off * 0.5, 830, 1.0)
        for k in range(12): mudhouse(c, k * 170 - 60 - off * 0.8, 860, 130, r.randint(80, 140))
        for k in range(7): person(c, (k * 300 + t * 50 * (1 if k % 2 else -1)) % (W + 200) - 100, 1000, 0.85, CASTL[k % len(CASTL)], "walk", t, 1 if k % 2 else -1, ["sack", None, "pot", None][k % 4], k)
    elif era == 3:
        for k in range(10): townhouse(c, k * 200 - 40 - off * 0.8, 820, 140, r.randint(150, 230), "#F1E3C6", ["#9D0208", "#BC6C25", "#6A4C93"][k % 3])
        water(c, 880, t, "#2E86AB", "#1B4965")
        for k in range(2): dhow(c, (k * 900 + t * 40) % (W + 400) - 200, 960, 0.9, t)
        for k in range(4): stall(c, 200 + k * 460 - off * 0.8, 870, [RED, TEAL, GOLD, "#6A4C93"][k], 0.8)
    elif era == 4:
        cols = ["#9D4E3D", "#BC6C25", "#6F4518", "#A44A3F", "#7F5539", "#B08968"]
        for k in range(26): gablehouse(c, k * 76 - off * 0.8, 820, cols[k % 6], 70, 170 + (k % 3) * 20)
        water(c, 860, t, "#2E86AB", "#14213D")
        for k in range(3): sailship(c, (k * 700 + t * 30) % (W + 600) - 300, 980, 0.75, t, RED if k == 1 else None)
    elif era == 5:
        for k in range(4): factory(c, 160 + k * 480 - off * 0.8, 830, t + k, 0.9)
        rect(c, 0, 900, W, 10, "#495057")
        for x in range(0, W, 40): rect(c, x, 910, 24, 8, "#6C584C")
        train(c, (t * 220) % (W + 1200) - 200, 900, t, 4, 0.8)
    elif era == 6:
        for k in range(12): brickblock(c, k * 170 - 40 - off * 0.8, 830, 150, r.randint(260, 460), ["#B5651D", "#9D4E3D", "#A0522D"][k % 3], False, t, k)
        rect(c, 0, 920, W, 80, "#495057")
        for k in range(4): car(c, (k * 500 + t * 120) % (W + 300) - 150, 990, "#1B1B1D", 0.8, t, True)
    elif era == 7:
        skyline(c, 830, t, False, 21, 0.8, "#8D99AE")
        water(c, 880, t, "#219EBC", "#023047")
        containership(c, (t * 50) % (W + 900) - 450, 1010, t, 0.8)
        crane(c, 1700, 900, t, 0.7)

def era_frame(c, era, t, cam_x=0.0, z=1.0, cx=W / 2, cy=H / 2):
    with camera(c, z, cx, cy): era_scene(c, era, t, cam_x)

# ------------------------------------------------------------------ data helpers
def counter(v, fmt="{:,.0f}"): return fmt.format(v)

def bar(c, x, y, w, h, col, g=1.0, r=8):
    if w * g > 1: rect(c, x, y, w * g, h, col, 1, r)

def arrow(c, x0, y0, x1, y1, col=IVORY, w=8, a=1.0, head=26):
    line(c, x0, y0, x1, y1, col, w, a)
    ang = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1, y1), (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45)), (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))]
    poly(c, pts, col, a)

def curve_arrow(c, x0, y0, x1, y1, bend, g, col=IVORY, w=7, a=1.0):
    mx_, my = (x0 + x1) / 2, (y0 + y1) / 2 - bend
    pts = []
    for i in range(41):
        q = i / 40 * g
        pts.append(((1 - q) ** 2 * x0 + 2 * (1 - q) * q * mx_ + q * q * x1, (1 - q) ** 2 * y0 + 2 * (1 - q) * q * my + q * q * y1))
    if len(pts) > 1:
        polyline(c, pts, col, w, a)
        if g > 0.95: arrow(c, pts[-3][0], pts[-3][1], pts[-1][0], pts[-1][1], col, w, a, 24)

def bubble(c, x, y, w, h, a=1.0, col="#FFFFFF", tail=(-40, 60)):
    with layer(c, a) if a < 1 else _null():
        card(c, x - w / 2, y - h / 2, w, h, col, 1, h / 2.2)
        circle(c, x + tail[0] * 0.5, y + h / 2 + tail[1] * 0.3, 12, col); circle(c, x + tail[0], y + h / 2 + tail[1] * 0.75, 7, col)

def burst(c, x, y, t0, t, col=GOLD, n=12, r=120):
    g = ph(t, t0, t0 + 0.7)
    if 0 < g < 1:
        for i in range(n):
            a_ = i / n * 6.283
            r0, r1 = r * eout(g) * 0.6, r * eout(g)
            line(c, x + math.cos(a_) * r0, y + math.sin(a_) * r0, x + math.cos(a_) * r1, y + math.sin(a_) * r1, col, 6, 1 - g)

def poof(c, x, y, t0, t, r=80, col="#FFFFFF"):
    g = ph(t, t0, t0 + 0.8)
    if 0 < g < 1:
        for i in range(9):
            a_ = i / 9 * 6.283 + 0.3
            circle(c, x + math.cos(a_) * r * eout(g), y + math.sin(a_) * r * 0.6 * eout(g), r * 0.4 * (1 - g) + 4, col, 0.9 * (1 - g))

def sparkle(c, x, y, t, r=60, col="#FFE29A", a=1.0):
    glow(c, x, y, r * 2.2, col, 0.5 * a)
    for i in range(10):
        a_ = i / 10 * 6.283 + t * 0.8
        r0, r1 = r * 0.55, r * (1 + 0.18 * math.sin(t * 6 + i))
        line(c, x + math.cos(a_) * r0, y + math.sin(a_) * r0, x + math.cos(a_) * r1, y + math.sin(a_) * r1, col, 6, a)
    circle(c, x, y, r * 0.38, "#FFFBEA", a)

def bulb(c, x, y, s, t, on=1.0):
    with at(c, x, y, s):
        if on > 0: sparkle(c, 0, -10, t, 70 * on, "#FFE29A", on)
        circle(c, 0, -10, 34, "#FFF3B0" if on > 0.5 else "#E9ECEF"); rect(c, -16, 20, 32, 26, "#ADB5BD", 1, 6)

# ------------------------------------------------------------------ maps (simplified, illustrative)
OLD_WORLD = {
    "Europe": [(700, 250), (820, 220), (930, 240), (960, 300), (900, 360), (820, 380), (760, 360), (720, 320)],
    "Africa": [(760, 420), (900, 410), (980, 470), (1010, 560), (980, 700), (920, 820), (860, 830), (830, 720), (800, 600), (740, 520)],
    "Arabia": [(990, 420), (1090, 440), (1110, 520), (1060, 560), (1010, 500)],
    "Asia": [(940, 210), (1200, 160), (1500, 190), (1640, 260), (1650, 360), (1560, 440), (1460, 470), (1380, 560), (1300, 520), (1200, 460), (1120, 420), (1000, 400), (960, 330)],
    "India": [(1180, 460), (1290, 460), (1260, 600), (1220, 610)],
    "SEAsia": [(1380, 560), (1440, 580), (1430, 680), (1400, 660)],
    "Islands": [(1450, 700), (1560, 720), (1540, 750), (1440, 735)],
}
CITIES = {"Venice": (860, 300), "Constantinople": (960, 330), "Baghdad": (1060, 380), "Samarkand": (1180, 300), "Xi'an": (1500, 330),
          "Kilwa": (980, 700), "Aden": (1080, 540), "Calicut": (1230, 560), "Malacca": (1420, 650), "Guangzhou": (1530, 450)}
SILK = ["Venice", "Constantinople", "Baghdad", "Samarkand", "Xi'an"]
OCEAN = ["Kilwa", "Aden", "Calicut", "Malacca", "Guangzhou"]

def smooth_poly(c, pts, col, a=1.0):
    path = skia.Path(); n = len(pts)
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    path.moveTo(*mids[-1])
    for i in range(n): path.quadTo(pts[i][0], pts[i][1], mids[i][0], mids[i][1])
    path.close(); c.drawPath(path, P(col, a))

def old_world_map(c, land="#E9D8A6", sea="#1D3557", a=1.0):
    rect(c, 0, 0, W, H, sea, a)
    for k in range(0, W, 60): line(c, k, 0, k, H, "#FFFFFF", 1, 0.04 * a)
    for k in range(0, H, 60): line(c, 0, k, W, k, "#FFFFFF", 1, 0.04 * a)
    for nm, pts in OLD_WORLD.items(): smooth_poly(c, pts, land, a)

def route_pts(names, n=60):
    pts = [CITIES[k] for k in names]
    out = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for j in range(n // (len(pts) - 1)):
            q = j / (n // (len(pts) - 1))
            out.append((x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - math.sin(q * math.pi) * 18))
    out.append(pts[-1]); return out

def along(pts, g):
    if g <= 0: return pts[0]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(seg); tg = g * tot
    for i, l in enumerate(seg):
        if tg <= l: q = tg / max(1e-6, l); return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * q, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * q)
        tg -= l
    return pts[-1]

def draw_route(c, pts, g, col, w=6, dash=True, a=1.0):
    n = max(2, int(len(pts) * g))
    sub = pts[:n] + [along(pts, g)]
    p = P(col, a, w)
    if dash: p.setPathEffect(skia.DashPathEffect.Make([18, 12], 0))
    path = skia.Path(); path.moveTo(*sub[0])
    for q in sub[1:]: path.lineTo(*q)
    c.drawPath(path, p)

WORLD = {
    "NAmerica": [(140, 220), (420, 170), (560, 240), (520, 380), (420, 450), (330, 470), (260, 420), (170, 330)],
    "SAmerica": [(420, 520), (520, 540), (560, 640), (500, 800), (450, 860), (420, 760), (390, 610)],
    "Europe": [(860, 210), (1000, 190), (1060, 250), (1000, 320), (900, 320), (850, 270)],
    "Africa": [(880, 380), (1040, 370), (1110, 460), (1080, 640), (1000, 760), (950, 700), (900, 520)],
    "Asia": [(1060, 180), (1400, 140), (1700, 200), (1760, 320), (1660, 420), (1520, 470), (1400, 520), (1260, 440), (1120, 380), (1070, 290)],
    "Australia": [(1540, 640), (1700, 630), (1740, 720), (1640, 780), (1540, 740)],
}
WCITY = {"USA": (360, 330), "Brazil": (480, 640), "Europe": (950, 260), "Africa": (1000, 560), "India": (1350, 430), "China": (1520, 340),
         "Japan": (1690, 300), "Korea": (1620, 300), "Taiwan": (1600, 410), "Vietnam": (1520, 460), "Australia": (1650, 700), "Newark": (430, 300), "Houston": (330, 400)}

def world_map(c, land="#3A506B", sea="#0B132B", a=1.0, grid=True):
    rect(c, 0, 0, W, H, sea, a)
    if grid:
        for k in range(0, W, 80): line(c, k, 0, k, H, "#FFFFFF", 1, 0.05 * a)
        for k in range(0, H, 80): line(c, 0, k, W, k, "#FFFFFF", 1, 0.05 * a)
    for nm, pts in WORLD.items(): smooth_poly(c, pts, land, a)

def pin(c, x, y, col=RED, s=1.0, a=1.0):
    with at(c, x, y, s):
        path = skia.Path(); path.moveTo(0, 0); path.cubicTo(-26, -30, -20, -56, 0, -56); path.cubicTo(20, -56, 26, -30, 0, 0); path.close()
        c.drawPath(path, P(col, a)); circle(c, 0, -36, 8, "#FFFFFF", a)
