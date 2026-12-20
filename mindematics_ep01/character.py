"""SAI: the Mindematics host character (flat vector, Skia).

draw_sai(c, x, y, s, outfit="signature", expr="calm", pose="stand", t=0.0)
  (x, y) = point between the feet; at s=1 the character is ~900 px tall.
draw_head(c, x, y, s, expr) draws the head only, centred on the face.
"""
import math
import skia
from motion import hexc

SKIN = "#9A6444"; SKIN_D = "#7E4F34"; SKIN_L = "#B07756"
HAIR = "#1A1212"; HAIR_L = "#3B2B28"; BEARD = "#221816"
LIP = "#9E5F55"; EYE = "#3A2416"; RED = "#C8243A"

def P(col, a=1.0, stroke=0.0, cap=skia.Paint.kRound_Cap):
    r, g, b = hexc(col)
    p = skia.Paint(AntiAlias=True, Color=skia.Color(r, g, b, int(255 * a)))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def path(cmds):
    p = skia.Path()
    for cm in cmds:
        op, *v = cm
        getattr(p, {"M": "moveTo", "L": "lineTo", "Q": "quadTo", "C": "cubicTo"}[op])(*v)
    p.close(); return p

def oval(c, x, y, w, h, col, a=1.0): c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), P(col, a))
def circ(c, x, y, r, col, a=1.0): c.drawCircle(x, y, r, P(col, a))
def rrect(c, x, y, w, h, r, col, a=1.0): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), P(col, a))
def seg(c, x0, y0, x1, y1, col, w): c.drawLine(x0, y0, x1, y1, P(col, 1, w))

OUTFITS = {
    "signature": dict(top="#1E2A44", top2="#172036", shirt="#EEF2F7", legs="#1A2236", shoes="#2B1D16", style="blazer", accent="pocket", sleeve="#1E2A44"),
    "casual": dict(top="#1F1F22", top2="#151517", shirt="#2A2A2E", legs="#2B2F3A", shoes="#151517", style="jacket", accent="none", sleeve="#1F1F22"),
    "farmer": dict(top="#C9A66B", top2="#A9864E", shirt="#C9A66B", legs=None, shoes="#7A5230", style="tunic", accent="sash", sleeve="short"),
    "merchant": dict(top="#5B2A3E", top2="#45202F", shirt="#E9D8A6", legs="#45202F", shoes="#3B2416", style="robe", accent="beret", sleeve="#5B2A3E"),
    "industrial": dict(top="#3D5A80", top2="#2F4766", shirt="#E9E4D8", legs="#3D5A80", shoes="#2B1D16", style="overalls", accent="neckerchief", sleeve="rolled"),
    "midcentury": dict(top="#6C757D", top2="#565E66", shirt="#F4F4F0", legs="#5A6168", shoes="#1E1E1E", style="suit", accent="tie", sleeve="#6C757D"),
}

EXPR = {  # brow dy, brow tilt (deg, + = inner end up), eye open, mouth
    "calm": dict(bl=0, br=0, tl=0, tr=0, eye=0.62, mouth="neutral"),
    "curious": dict(bl=-10, br=-2, tl=8, tr=2, eye=0.85, mouth="small"),
    "sceptical": dict(bl=4, br=-14, tl=-6, tr=6, eye=0.55, mouth="smirk"),
    "amazed": dict(bl=-16, br=-16, tl=6, tr=6, eye=1.0, mouth="open"),
    "explaining": dict(bl=-4, br=-4, tl=0, tr=0, eye=0.75, mouth="smile"),
    "thinking": dict(bl=2, br=-8, tl=-4, tr=4, eye=0.5, mouth="neutral", look=(6, -3)),
}

# ------------------------------------------------------------------ head (local coords: face centre = 0,0)
def hair_back(c):
    """Smooth, voluminous wavy hair swept up and back, falling past the ears with soft curled ends."""
    c.drawPath(path([("M", -84, 46), ("C", -112, 40, -126, 10, -120, -20), ("C", -138, -50, -130, -100, -110, -122),
                     ("C", -100, -172, -40, -198, 10, -194), ("C", 72, -198, 120, -170, 126, -120), ("C", 138, -90, 136, -40, 122, -10),
                     ("C", 132, 14, 124, 40, 100, 52), ("C", 118, 66, 116, 88, 96, 90), ("C", 94, 74, 88, 62, 82, 56), ("L", 84, 0),
                     ("L", -84, 0), ("L", -86, 40), ("C", -96, 70, -124, 82, -130, 60), ("C", -124, 50, -102, 52, -84, 46)]), P(HAIR))

def hair_front(c, t=0.0):
    c.drawPath(path([("M", -92, 0), ("C", -110, -100, -50, -178, 10, -172), ("C", 80, -178, 126, -120, 100, -14),
                     ("C", 90, -50, 66, -70, 36, -66), ("C", 14, -94, -28, -88, -54, -70), ("C", -72, -58, -86, -36, -92, 0)]), P(HAIR))
    # forelock wave dropping onto the forehead
    c.drawPath(path([("M", -6, -78), ("C", 30, -96, 60, -66, 50, -34), ("C", 44, -54, 28, -64, 8, -62)]), P(HAIR))
    # soft sheen following the sweep
    for (x0, y0, x1, y1, x2, y2, w) in [(-84, -60, -80, -150, 0, -170, 7), (-40, -90, 0, -150, 70, -150, 6), (40, -120, 104, -130, 116, -60, 6)]:
        q = skia.Path(); q.moveTo(x0, y0); q.quadTo(x1, y1, x2, y2); c.drawPath(q, P("#33262A", 0.9, w))

def draw_head(c, x, y, s=1.0, expr="calm", t=0.0, hat=None, blink=False):
    e = EXPR.get(expr, EXPR["calm"])
    c.save(); c.translate(x, y); c.scale(s, s)
    hair_back(c)
    oval(c, -84, 4, 26, 46, SKIN_D); oval(c, 84, 4, 26, 46, SKIN_D)  # ears
    c.drawPath(path([("M", -84, -30), ("C", -86, 60, -40, 102, 0, 104), ("C", 40, 102, 86, 60, 84, -30), ("C", 80, -88, -80, -88, -84, -30)]), P(SKIN))
    # beard
    c.drawPath(path([("M", -86, -6), ("C", -90, 76, -46, 116, 0, 118), ("C", 46, 116, 90, 76, 86, -6), ("L", 70, 4),
                     ("C", 66, 50, 34, 60, 0, 60), ("C", -34, 60, -66, 50, -70, 4)]), P(BEARD))
    # eyes
    lx, ly = e.get("look", (0, 0)); op = 0.08 if blink else e["eye"]
    for sx in (-1, 1):
        ex, ey = 36 * sx, -8
        oval(c, ex, ey, 30, 18 * op + 2, "#F6F1EA")
        c.save(); c.clipRect(skia.Rect.MakeXYWH(ex - 16, ey - 9 * op - 1, 32, 18 * op + 2))
        circ(c, ex + lx, ey + ly, 8, EYE); circ(c, ex + lx, ey + ly, 3.5, "#0E0907"); circ(c, ex + lx + 2.5, ey + ly - 2.5, 2, "#FFFFFF")
        c.restore()
        # heavy upper lid
        c.drawPath(path([("M", ex - 18, ey - 2), ("C", ex - 10, ey - 9 * op - 6, ex + 10, ey - 9 * op - 6, ex + 18, ey - 2), ("L", ex + 18, ey - 3 - 9 * op),
                         ("L", ex - 18, ey - 3 - 9 * op)]), P(SKIN_D, 0.0))
        q = skia.Path(); q.moveTo(ex - 17, ey - 1); q.quadTo(ex, ey - 9 * op - 7, ex + 17, ey - 1); c.drawPath(q, P("#2A1A12", 1, 4))
    # brows
    for sx, dy, tilt in ((-1, e["bl"], e["tl"]), (1, e["br"], e["tr"])):
        c.save(); c.translate(36 * sx, -36 + dy); c.rotate(-tilt * sx)
        c.drawPath(path([("M", -24, 4), ("C", -16, -6, 14, -8, 26, -2), ("L", 26, 6), ("C", 12, 2, -12, 4, -24, 10)]), P(HAIR))
        c.restore()
    # nose
    oval(c, 0, 36, 34, 18, SKIN_L, 0.5)
    q = skia.Path(); q.moveTo(-17, 36); q.quadTo(0, 50, 17, 36); c.drawPath(q, P(SKIN_D, 1, 4))
    circ(c, -10, 39, 3.5, "#4A2A1C", 0.8); circ(c, 10, 39, 3.5, "#4A2A1C", 0.8)
    # moustache + mouth
    m = e["mouth"]
    if m == "open":
        oval(c, 0, 72, 30, 26, "#3A1C18"); oval(c, 0, 80, 18, 8, "#B0605A")
    elif m == "smile":
        c.drawPath(path([("M", -22, 66), ("C", -10, 82, 10, 82, 22, 66), ("C", 10, 72, -10, 72, -22, 66)]), P("#F6F1EA"))
        q = skia.Path(); q.moveTo(-24, 64); q.quadTo(0, 86, 24, 64); c.drawPath(q, P(LIP, 1, 5))
    elif m == "smirk":
        q = skia.Path(); q.moveTo(-18, 72); q.quadTo(6, 74, 22, 64); c.drawPath(q, P(LIP, 1, 6))
    elif m == "small":
        oval(c, 0, 72, 16, 12, LIP)
    else:
        oval(c, 0, 71, 40, 11, LIP)
    c.drawPath(path([("M", -36, 62), ("C", -24, 46, -8, 48, 0, 54), ("C", 8, 48, 24, 46, 36, 62), ("C", 20, 56, 8, 58, 0, 62), ("C", -8, 58, -20, 56, -36, 62)]), P(BEARD))
    hair_front(c, t)
    if hat == "beret":
        c.drawPath(path([("M", -100, -76), ("C", -96, -170, 110, -176, 108, -70), ("C", 60, -96, -60, -98, -100, -76)]), P(RED)); circ(c, 4, -150, 8, RED)
    elif hat == "flatcap":
        c.drawPath(path([("M", -96, -66), ("C", -92, -160, 100, -160, 100, -70), ("L", 128, -60), ("C", 80, -88, -40, -96, -96, -66)]), P("#5C5C5C"))
        q = skia.Path(); q.moveTo(-80, -90); q.quadTo(0, -140, 90, -96); c.drawPath(q, P("#4A4A4A", 1, 4))
    c.restore()

# ------------------------------------------------------------------ body
POSES = {  # (upper-arm, forearm) angles in degrees: 0 = straight down, +90 = towards viewer-right, 180 = up
    "stand": ((-7, -3), (7, 3)),
    "explain": ((-7, -3), (28, 135)),
    "point": ((-7, -3), (75, 88)),
    "think": ((-7, -3), (-30, -168)),
    "shrug": ((-35, -105), (35, 105)),
    "wave": ((-7, -3), (150, 172)),
}

def limb(c, x, y, a1, l1, a2, l2, col, w, hand=True, forearm_col=None):
    x1 = x + math.sin(math.radians(a1)) * l1; y1 = y + math.cos(math.radians(a1)) * l1
    x2 = x1 + math.sin(math.radians(a2)) * l2; y2 = y1 + math.cos(math.radians(a2)) * l2
    seg(c, x, y, x1, y1, col, w); seg(c, x1, y1, x2, y2, forearm_col or col, w * 0.9)
    if hand: circ(c, x2, y2, w * 0.42, SKIN)
    return x2, y2

def glasses(c, x, y, s=1.0):
    """The signature clear-frame glasses, hooked on the shirt."""
    c.save(); c.translate(x, y); c.scale(s, s)
    seg(c, 0, -8, 0, 4, "#D6E2EA", 4)
    for dy in (0, 40):
        rrect(c, -18, dy + 4, 36, 30, 7, "#DDEAF3", 0.35)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-18, dy + 4, 36, 30), 7, 7), P("#E8F0F5", 1, 4))
    c.restore()

def draw_sai(c, x, y, s=1.0, outfit="signature", expr="calm", pose="stand", t=0.0, blink=False):
    o = OUTFITS[outfit]
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-140, -16, 280, 32), P("#000000", 0.12))
    # legs
    if o["legs"]:
        seg(c, -46, -330, -50, -46, o["legs"], 64); seg(c, 46, -330, 50, -46, o["legs"], 64)
    else:
        seg(c, -44, -230, -48, -46, SKIN, 46); seg(c, 44, -230, 48, -46, SKIN, 46)
    for sx in (-1, 1): oval(c, 56 * sx, -26, 96, 40, o["shoes"])
    if outfit == "farmer":
        for sx in (-1, 1): seg(c, 30 * sx, -40, 70 * sx, -40, "#5A3A20", 6)
    # neck
    rrect(c, -36, -650, 72, 70, 20, SKIN_D)
    # torso
    hem = {"tunic": -200, "robe": -60}.get(o["style"], -310)
    flare = 150 if o["style"] in ("tunic", "robe") else 130
    flare = flare - 14
    c.drawPath(path([("M", -60, -632), ("C", -110, -628, -138, -612, -142, -576), ("L", -flare, hem), ("L", flare, hem), ("L", 142, -576),
                     ("C", 138, -612, 110, -628, 60, -632)]), P(o["top"] if o["style"] != "overalls" else o["shirt"]))
    st = o["style"]
    if st in ("blazer", "suit", "jacket"):
        c.drawPath(path([("M", -40, -608), ("L", 40, -608), ("L", 0, -450)]), P(o["shirt"]))
        c.drawPath(path([("M", -40, -608), ("L", -18, -560), ("L", -46, -548)]), P(o["shirt"])); c.drawPath(path([("M", 40, -608), ("L", 18, -560), ("L", 46, -548)]), P(o["shirt"]))
        c.drawPath(path([("M", -40, -606), ("L", -70, -540), ("L", -46, -526), ("L", 0, -430), ("L", -6, -450)]), P(o["top2"]))
        c.drawPath(path([("M", 40, -606), ("L", 70, -540), ("L", 46, -526), ("L", 0, -430), ("L", 6, -450)]), P(o["top2"]))
        for k in range(2): circ(c, -6, -400 + k * 44, 6, o["top2"])
        if o["accent"] == "pocket":
            c.drawPath(path([("M", 62, -508), ("L", 112, -508), ("L", 108, -494), ("L", 66, -494)]), P(o["top2"]))
            c.drawPath(path([("M", 66, -510), ("L", 80, -528), ("L", 92, -514), ("L", 104, -530), ("L", 110, -510)]), P(RED))
        if o["accent"] == "tie":
            c.drawPath(path([("M", -10, -600), ("L", 10, -600), ("L", 14, -470), ("L", 0, -450), ("L", -14, -470)]), P(RED))
        if st == "jacket":
            seg(c, 0, -600, 0, -330, "#2E2E33", 4); seg(c, -86, -560, -62, -470, "#2E2E33", 10)
    elif st == "overalls":
        c.drawPath(path([("M", -100, -500), ("L", 100, -500), ("L", 130, -310), ("L", -130, -310)]), P(o["top"]))
        seg(c, -80, -500, -100, -604, o["top"], 18); seg(c, 80, -500, 100, -604, o["top"], 18)
        rrect(c, -40, -470, 80, 60, 8, o["top2"]); circ(c, -80, -494, 7, "#D9D9D9"); circ(c, 80, -494, 7, "#D9D9D9")
    elif st == "tunic":
        seg(c, -140, -370, 140, -370, "#8B5A2B", 14)
        c.drawPath(path([("M", -110, -610), ("L", -70, -610), ("L", 120, -380), ("L", 90, -370)]), P(RED))
    elif st == "robe":
        seg(c, 0, -600, 0, -60, "#C9A227", 8); seg(c, -150, -66, 150, -66, "#C9A227", 10)
        seg(c, -130, -380, 130, -380, "#C9A227", 10)
    if o["accent"] == "neckerchief":
        c.drawPath(path([("M", -44, -612), ("L", 44, -612), ("L", 0, -560)]), P(RED))
    # arms
    (a1, a2), (b1, b2) = POSES.get(pose, POSES["stand"])
    if pose == "explain": b2 += 10 * math.sin(t * 3)
    if pose == "wave": b2 += 20 * math.sin(t * 8)
    sl = o["sleeve"]
    if sl == "short": up, fo = o["top"], SKIN
    elif sl == "rolled": up, fo = o["shirt"], SKIN
    else: up, fo = sl, sl
    limb(c, -122, -578, a1, 140, a2, 130, up, 48, True, fo)
    hx, hy = limb(c, 122, -578, b1, 140, b2, 130, up, 48, True, fo)
    if st in ("blazer", "suit", "jacket", "robe") and sl not in ("short", "rolled"):
        pass
    # signature glasses on the shirt
    glasses(c, -4, -526 if st in ("blazer", "suit", "jacket") else -560, 0.9)
    hat = "beret" if o["accent"] == "beret" else "flatcap" if outfit == "industrial" else None
    c.restore()
    draw_head(c, x, y - 760 * s, s, expr, t, hat, blink)
    if pose == "think":  # hand at the chin, drawn over the beard
        chin_hand(c, x + 30 * s, y - 652 * s, s)

def chin_hand(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    oval(c, 0, 0, 46, 40, SKIN); seg(c, -6, -8, -14, -44, SKIN, 13); oval(c, 6, 6, 30, 14, SKIN_D, 0.35)
    c.restore()
