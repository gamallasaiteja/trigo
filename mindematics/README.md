# Mindematics website

Static site, no build step. Upload this folder to any static host.

- `index.html`: the whole site: opening scene, Ventures, Originals and About. Set `EMAIL` in the script to show the contact button.
- `scenes.js`: the pixel art, embedded as images: `SCENES` (head, exchange, mind), `EARTH` (land map) and `THINGS` (what each thought becomes, in order). Coastlines are simplified from Natural Earth (public domain).
- Timings are constants in `index.html`: `HOLD` (how long pictures stay), `FLY` (change between pictures), `GAP` (between thoughts), `TURN` (Earth's turning speed).
- Colours and fonts are the variables at the top of the styles.
