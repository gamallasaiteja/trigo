"""MINDematics S01E01 — vector motion-graphics renderer.

Every narration line gets its own animated shot (s_intro / s_mid / s_late). Narration, timing,
music and captions come from build.py; frames are drawn with Skia and piped to ffmpeg.

  python3 ep01.py                      # full episode
  python3 ep01.py --until 200          # preview of the first 200 s
  python3 ep01.py --sheet              # contact sheet of every shot (build_tmp/sheet_*.png)
"""
import os, sys, json, subprocess, re, bisect
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import numpy as np
import skia
import build
from motion import *
import s_intro as A, s_mid as B, s_late as L

FPS = 30
TMP, OUT = build.TMP, build.OUT

SEQ = {
    "prologue": [A.wake, A.vanish, A.alone, A.survive, A.idea, A.juggle, A.tript, A.grow, A.business],
    "world8@0": [A.delivery, A.split, A.rewind],
    "world1": [A.plant, A.domestic, A.surplus, A.trades],
    "specialise": [A.twovill, A.swap, A.division],
    "world2": [A.market, A.citygrow],
    "tablet": [A.scribe, A.accounts, A.sheet, A.measure],
    "barter": [B.wantshoes, B.shoemaker, B.chain, B.coincidence],
    "functions": [B.values, B.threefn],
    "coins": [B.lydia, B.wealth],
    "hammurabi": [B.stele, B.rules],
    "trademap": [B.networks, B.routes, B.goods],
    "world3": [B.storm, B.answers],
    "ledger": [B.pacioli, B.balance, B.limit],
    "world4": [B.charter, B.fleet],
    "jointstock": [B.pool, B.amsterdam, B.three],
    "power": [B.darker, B.power, B.capmach],
    "world5": [B.muscle, B.mills, B.steam, B.urban, B.limited],
    "billion": [B.ussteel, B.manage],
    "assembly": [L.taylor, L.assembly],
    "forddata": [L.fordchart, L.system, L.innovation],
    "world6": [L.office, L.expand],
    "world7": [L.metalbox, L.idealx, L.breakbulk],
    "supply": [L.supplychain, L.gattwto, L.packets],
    "network": [L.arpanet, L.companies],
    "platform": [L.platform, L.twosided, L.copies],
    "world8": [L.transforms, L.whatif],
    "ai": [L.chatui],
    "automation": [L.stages, L.capabilities],
    "aiquestions": [L.workers, L.capture, L.spiral],
    "recap": [L.recap1, L.recap2],
    "ages": [L.challenges, L.valueloop, L.familiar],
    "governance": [L.gov1, L.mirror, L.citizen, L.bridge],
    "questions": [L.q1, L.q2],
    "closing": [L.discuss, L.reasons, L.nexttime, L.signoff],
}
NO_CHIP = {("world1", 0), ("world4", 0), ("ledger", 0), ("assembly", 0), ("supply", 1), ("network", 0), ("network", 1), ("world7", 1)}  # shot already titles its own milestone
CHAP_ERA = {"CHAPTER 1": 1, "CHAPTER 2": 2, "CHAPTER 3": 3, "CHAPTER 4": 4, "CHAPTER 5": 5, "CHAPTER 6": 6,
            "CHAPTER 7": 7, "CHAPTER 8": 8, "CHAPTER 9": 8, "CHAPTER 10": 0, "EPILOGUE": 2}

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

class Ctx:
    def __init__(s, dur, words, text="", item=None, i=0):
        s.dur, s.words, s.text, s.item, s.i = dur, words, text, item, i
    def w(s, word, n=0, default=None):
        k = norm(word)
        hits = [t0 for wd, t0, t1 in s.words if norm(wd) == k] or [t0 for wd, t0, t1 in s.words if norm(wd).startswith(k)]
        if len(hits) > n: return hits[n]
        return s.dur * 0.4 if default is None else default

# ------------------------------------------------------------------ cards
def logo(c, x, y, size, a=1.0):
    w1 = tw("MIND", size, "black"); w2 = tw("ematics", size, "display"); x0 = x - (w1 + w2) / 2
    text(c, "MIND", x0, y, size, RED, a, "black", "l"); text(c, "ematics", x0 + w1, y, size, IVORY, a, "display", "l")

def title_card(c, t, x):
    era = min(8, int(t / x.dur * 9)); era_scene(c, era, t * 3, t * 60)
    rect(c, 0, 0, W, H, "#0B132B", 0.62 + 0.1 * ph(t, 0, 1)); vignette(c, 0.5)
    g = back(ph(t, 0.3, 1.0))
    with at(c, W / 2, 400, 0.6 + 0.4 * g): logo(c, 0, 0, 150, clamp(g))
    rise_text(c, "SEASON 1 · EPISODE 1", W / 2, 540, 34, 1.0, t, GOLD, "semi")
    pop_text(c, "The History of Business", W / 2, 640, 100, 1.5, t, IVORY, "display")
    if t > 2.0: line(c, W / 2 - 360 * eout(ph(t, 2.0, 2.8)), 720, W / 2 + 360 * eout(ph(t, 2.0, 2.8)), 720, RED, 8)
    rise_text(c, "From the first farms to artificial intelligence", W / 2, 790, 36, 2.6, t, "#D6CCC2", "body")

def chapter_card(c, t, x):
    it = x.item; era = CHAP_ERA.get(it["num"], 4)
    with camera(c, 1.08 - 0.08 * ease(t / x.dur), W / 2, H / 2): era_scene(c, era, t * 2, t * 40)
    rect(c, 0, 0, W, H, "#0B132B", 0.66); vignette(c, 0.5)
    num = it["num"].replace("CHAPTER ", "")
    big = num if num.isdigit() else "∞" if False else "E"
    g = back(ph(t, 0.1, 0.6))
    with at(c, 520, 540, g):
        circle(c, 0, 0, 190, RED); circle(c, 0, 0, 190 - 10, RED); arc(c, 0, 0, 210, -90, 360 * ease(ph(t, 0.2, 1.4)), GOLD, 8)
        text(c, big, 0, 6, 220 if len(big) == 1 else 170, IVORY, 1, "black")
    rise_text(c, it["num"], 800, 380, 40, 0.3, t, GOLD, "semi", align="l")
    lines = wrap(it["title"], 92, 1000, "display")
    for k, ln in enumerate(lines): rise_text(c, ln, 800, 480 + k * 104, 92, 0.45 + k * 0.1, t, IVORY, "display", align="l")
    if it.get("dates"): rise_text(c, it["dates"], 800, 500 + len(lines) * 104, 40, 0.8, t, "#D6CCC2", "body", align="l")

def end_card(c, t, x):
    sky(c, "#0B132B", "#1D2D50")
    for i in range(60):
        r = random.Random(i); circle(c, r.uniform(0, W), r.uniform(0, H), r.uniform(1, 2.5), "#FFFFFF", 0.2 + 0.15 * math.sin(t * 2 + i))
    g = back(ph(t, 0.2, 0.9))
    with at(c, W / 2, 330, 0.6 + 0.4 * g): logo(c, 0, 0, 130, clamp(g))
    for k, wd in enumerate(["Learn.", "Understand.", "Question."]):
        pop_text(c, wd, W / 2 - 520 + k * 520, 520, 80, 1.0 + k * 0.35, t, [IVORY, GOLD, CORAL][k], "black")
    card(c, W / 2 - 520, 680, 1040, 200, "#FFFFFF", 0.08 * clamp((t - 2.4) * 2), 30, False)
    rise_text(c, "NEXT EPISODE", W / 2, 730, 30, 2.4, t, GOLD, "semi")
    rise_text(c, "How does a business actually work?", W / 2, 810, 64, 2.6, t, IVORY, "display")
    rise_text(c, "Created by " + build.CREATOR if getattr(build, "CREATOR", "") else "", W / 2, 960, 30, 3.2, t, "#ADB5BD", "body")

def placeholder(c, t, x):
    sky(c, "#1D2D50", "#0B132B"); text(c, x.text[:60], W / 2, H / 2, 40, IVORY)

# ------------------------------------------------------------------ timeline -> shots
def make_shots(items):
    shots, seen = [], {}
    for it in items:
        if it["kind"] in ("title", "chapter", "end"):
            fn = dict(title=title_card, chapter=chapter_card, end=end_card)[it["kind"]]
            shots.append(dict(fn=fn, start=it["start"], end=it["start"] + it["dur"], words=[], text="", item=it, i=0, line=None))
            continue
        sc = it["scene"]; key = sc
        if sc in seen and f"{sc}@{seen[sc]}" in SEQ: key = f"{sc}@{seen[sc]}"
        elif sc == "world8" and sc not in seen: key = "world8@0"
        seen[sc] = seen.get(sc, 0) + 1
        fns = SEQ.get(key, [])
        n = len(it["lines"])
        for i, ln in enumerate(it["lines"]):
            s0 = it["start"] if i == 0 else ln["start"] - 0.3
            s1 = it["lines"][i + 1]["start"] - 0.3 if i + 1 < n else it["start"] + it["dur"]
            fn = fns[i] if i < len(fns) else placeholder
            shots.append(dict(fn=fn, start=s0, end=s1, words=[(w, a - s0, b - s0) for w, a, b in ln["words"]], text=ln["text"],
                              item=it, i=i, line=ln, scene=sc))
    return shots

XF = 0.45
def draw_shot(c, sh, T):
    t = T - sh["start"]
    x = Ctx(sh["end"] - sh["start"], sh["words"], sh["text"], sh["item"], sh["i"])
    random.seed(1234)
    c.save()
    try: sh["fn"](c, t, x)
    except Exception as e:
        c.restore(); c.save(); placeholder(c, t, x); print("shot error", sh["fn"].__name__, repr(e), file=sys.stderr)
    c.restore()

def caption_chunks(ln):
    ws = ln["text"].split(); chunks, cur = [], []
    for w_ in ws:
        if cur and len(" ".join(cur + [w_])) > 58: chunks.append(" ".join(cur)); cur = []
        cur.append(w_)
        if w_[-1] in ".?!:" and len(" ".join(cur)) > 25: chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    tot = sum(len(k) + 1 for k in chunks); acc = 0; out = []
    for k in chunks:
        out.append((ln["start"] + acc / tot * ln["dur"], k)); acc += len(k) + 1
    return out

def overlays(c, sh, T):
    ln = sh["line"]
    if ln is None: return
    # milestone chips
    st = sh["item"].get("stamps") or {}
    if sh["i"] in st and (sh["scene"], sh["i"]) not in NO_CHIP:
        for k, (date, lab) in enumerate(st[sh["i"]]):
            t0 = ln["start"] + k * 1.2; g = eout(ph(T, t0, t0 + 0.5)); out = ein(ph(T, sh["end"] - 0.5, sh["end"]))
            if g <= 0: continue
            wd = max(tw(date, 26, "display"), tw(lab, 24, "body")) + 70
            xx = W - 40 - wd + (1 - g + out) * (wd + 60); yy = 40 + k * 104
            card(c, xx, yy, wd, 88, CHAR, 0.88, 18, False); rect(c, xx, yy, 10, 88, RED, 1, 4)
            text(c, date, xx + 34, yy + 28, 26, GOLD, 1, "display", "l"); text(c, lab, xx + 34, yy + 62, 24, IVORY, 1, "body", "l")
    # captions
    if ln["start"] - 0.05 <= T < ln["start"] + ln["dur"] + 0.25:
        ch = caption_chunks(ln); cur = ch[0][1]
        for t0, k in ch:
            if T >= t0 - 0.05: cur = k
        w_ = tw(cur, 40, "semi") + 56
        pill(c, W / 2 - w_ / 2, 994, w_, 64, "#000000", 0.62); text(c, cur, W / 2, 1026, 40, "#FFFFFF", 1, "semi")

class Renderer:
    def __init__(s, shots):
        s.shots = shots; s.starts = [q["start"] for q in shots]
        s.arr = np.zeros((H, W, 4), np.uint8)
        s.surf = skia.Surface(s.arr, colorType=skia.kRGBA_8888_ColorType)
    def frame(s, T):
        c = s.surf.getCanvas(); c.clear(skia.Color(0, 0, 0))
        k = max(0, bisect.bisect_right(s.starts, T) - 1); sh = s.shots[k]
        if k > 0 and T - sh["start"] < XF:
            draw_shot(c, s.shots[k - 1], T)
            with layer(c, ease((T - sh["start"]) / XF)): draw_shot(c, sh, T)
        else: draw_shot(c, sh, T)
        overlays(c, sh, T)
        return s.arr

def render_chunk(args):
    shots, f0, f1, path = args
    r = Renderer(shots)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1", path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1): pr.stdin.write(r.frame(f / FPS).tobytes())
    pr.stdin.close(); pr.wait(); return path

def strip(shots):  # make picklable / light
    out = []
    for q in shots:
        d = dict(q); ln = d["line"]
        if ln is not None: d["line"] = {k: v for k, v in ln.items() if k != "audio"}
        it = d["item"]; d["item"] = {k: v for k, v in it.items() if k != "lines"}
        out.append(d)
    return out

def main():
    import multiprocessing as mp
    items, total = build.build_timeline()
    shots = strip(make_shots(items))
    print(f"total {total/60:.2f} min, {len(shots)} shots")
    if "--sheet" in sys.argv:
        r = Renderer(shots); from PIL import Image
        sel = shots if "--only" not in sys.argv else [q for q in shots if q["fn"].__name__ in sys.argv[sys.argv.index("--only") + 1].split(",")]
        fr = [float(v) for v in (sys.argv[sys.argv.index("--at") + 1].split(",") if "--at" in sys.argv else ["0.35", "0.8"])]
        tiles = []
        for q in sel:
            for f in fr:
                T = q["start"] + XF + (q["end"] - q["start"] - XF) * f
                tiles.append(Image.fromarray(r.frame(T)[:, :, :3].copy()).resize((640, 360)))
        cols = 4
        for p in range(0, len(tiles), 24):
            part = tiles[p:p + 24]; rows = (len(part) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * 640, rows * 360))
            for i, im in enumerate(part): sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
            sheet.save(os.path.join(TMP, f"sheet_{p // 24}.png"))
        print("sheets", (len(tiles) + 23) // 24); return
    if "--frame" in sys.argv:
        from PIL import Image
        r = Renderer(shots)
        for T in [float(v) for v in sys.argv[sys.argv.index("--frame") + 1].split(",")]:
            Image.fromarray(r.frame(T)[:, :, :3].copy()).save(os.path.join(TMP, f"f_{T:07.2f}.png"))
        return
    with open(os.path.join(OUT, "S01E01_captions.srt"), "w") as fh:
        n = 1
        for it in items:
            for ln in it["lines"]:
                fh.write(f"{n}\n{build.srt_time(ln['start'])} --> {build.srt_time(ln['start'] + ln['dur'])}\n{ln['text']}\n\n"); n += 1
    audio = build.make_audio(items, total)
    nf = int(total * FPS)
    if "--until" in sys.argv: nf = min(nf, int(float(sys.argv[sys.argv.index("--until") + 1]) * FPS))
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
    nch = workers * 3
    bounds = np.linspace(0, nf, nch + 1).astype(int)
    jobs = [(shots, int(bounds[k]), int(bounds[k + 1]), os.path.join(TMP, f"vchunk_{k:02d}.mp4")) for k in range(nch)]
    with mp.Pool(workers) as pool: parts = pool.map(render_chunk, jobs, chunksize=1)
    lst = os.path.join(TMP, "vchunks.txt")
    with open(lst, "w") as fh:
        for p_ in parts: fh.write(f"file '{p_}'\n")
    final = os.path.join(OUT, "MINDematics_S01E01_The_History_of_Business.mp4" if "--until" not in sys.argv else "MINDematics_S01E01_preview.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    print("wrote", final)

if __name__ == "__main__":
    main()
