import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, skia
from PIL import Image
from character import *
from motion import text, font, IVORY, INK, GREY
SW, SH = 2560, 1600
a = np.zeros((SH, SW, 4), np.uint8); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()
c.clear(skia.Color(243, 238, 226))
text(c, "SAI", 70, 70, 64, "#1B1B1D", 1, "black", "l")
text(c, "Mindematics host · character sheet v1", 200, 74, 34, "#6C757D", 1, "semi", "l")
c.drawRect(skia.Rect.MakeXYWH(0, 130, 640, SH - 130), P("#E6DFCF"))
draw_sai(c, 320, 1360, 1.15, "signature", "calm", "stand")
text(c, "SIGNATURE LOOK", 320, 1420, 30, "#1B1B1D", 1, "display")
text(c, "navy blazer · red pocket square · clear glasses on the shirt", 320, 1462, 20, "#6C757D", 1, "body")
for i, (nm, col) in enumerate([("Skin", SKIN), ("Hair", HAIR), ("Blazer", "#1E2A44"), ("Shirt", "#EEF2F7"), ("Mindematics red", RED)]):
    circ(c, 90 + i * 112, 1530, 26, col); text(c, nm, 90 + i * 112, 1574, 16, "#6C757D", 1, "body")
# expressions
text(c, "EXPRESSIONS", 720, 190, 30, "#1B1B1D", 1, "display", "l")
for i, ex in enumerate(["calm", "curious", "sceptical", "amazed", "explaining", "thinking"]):
    x = 830 + i * 290
    circ(c, x, 470, 140, "#FFFFFF", 0.6)
    draw_head(c, x, 480, 1.15, ex)
    if ex == "thinking": chin_hand(c, x + 34, 606, 1.15)
    text(c, ex.capitalize(), x, 690, 28, "#1B1B1D", 1, "display")
# outfits
text(c, "ONE CHARACTER, EVERY ERA", 720, 790, 30, "#1B1B1D", 1, "display", "l")
outs = [("signature", "Today", "explain"), ("farmer", "10,000 BCE", "stand"), ("merchant", "1500s", "explain"), ("industrial", "1850s", "stand"), ("midcentury", "1950s", "think"), ("casual", "On location", "wave")]
exs = ["explaining", "curious", "explaining", "calm", "thinking", "explaining"]
for i, (o, lab, po) in enumerate(outs):
    x = 830 + i * 290
    draw_sai(c, x, 1440, 0.6, o, exs[i], po, 1.0)
    text(c, lab, x, 1490, 26, "#1B1B1D", 1, "display"); text(c, o.capitalize() if o != "midcentury" else "Manager", x, 1526, 20, "#6C757D", 1, "body")
# thumbnail test
text(c, "THUMBNAIL SIZE", 2450, 815, 16, "#6C757D", 1, "semi", "c")
for i, (o, ex) in enumerate([("signature", "calm"), ("industrial", "curious")]):
    draw_sai(c, 2410 + i * 80, 790, 0.15, o, ex)
Image.fromarray(a).convert("RGB").save(sys.argv[1])
