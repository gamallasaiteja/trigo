"""The world growing from forest to future city: one 480x270 picture (w) and one 270x480 picture (t) per video frame, into build/. Times match C in launch.js."""
import os, re, sys
from concurrent.futures import ProcessPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import iso
for k, v in dict(mud='#D9C6A2', mud2='#BBA680', mud3='#978364', lit2='#FFD77A').items(): iso.PAL[k] = iso.hx(v)
A, B = (float(x) for x in re.search(r'world:\[([\d.]+),([\d.]+)\]', open(here + '/launch.js').read()).groups()); N = round((B - A) * 30) + 12
def one(i):
    u = min(1, i / (N - 1)); era = 9.2 * min(1, max(0, (u - .03) / .84)); dl = .85 if u < .8 else .85 - .78 * iso.ease((u - .8) / .17)
    x, y = 455 + 30 * u, 345 - 20 * u; x, y = int(x - 240), int(y - 135)
    w = iso.render_world(era, i / 30, dl).convert('RGB'); w.crop((x, y, x + 480, y + 270)).save(f'{here}/build/w{i:03d}.png')
    x, y = int(330 + 30 * u), int(100 - 25 * u); w.crop((x, y, x + 270, y + 480)).save(f'{here}/build/t{i:03d}.png')
if __name__ == '__main__':
    os.makedirs(here + '/build', exist_ok=True)
    with ProcessPoolExecutor(4) as p: list(p.map(one, range(N), chunksize=16))
    print(N, 'world frames')
