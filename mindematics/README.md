# Mindematics website

Static site, no build step. Upload this folder to any static host.

- `index.html`: the whole site: opening scene, Ventures, Originals and About. Set `EMAIL` in the script to show the contact button.
- `scenes.js`: seven 480x300 pixel-art pictures, embedded as images: the head, the exchange, and the world through five ages. The world was rendered with the MINDematics trailer engine (`mindematics_trailer/iso.py`).
- In `index.html`, `HOLD` sets how long each picture stays and `FLY` / `AGE` how long the changes take, in milliseconds.
- Colours and fonts are the variables at the top of the styles.
