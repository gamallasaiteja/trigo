# Mindematics season one launch video

`out/mindematics_season_one_launch.mp4`: 54 seconds, 1920x1080, 30 fps, stereo 48 kHz.

Order: the thought, the wheat and pot exchange, the world growing, seven thoughts, the seven episodes, then "Let's Get to Business" and "Coming soon".

- `launch.js`: the drawing. Shot times are in `C`, episode titles in `EPS`, and the closing words in `finale`.
- `sound.py`: music and effects, generated (numpy, scipy). Its times are written in seconds: change them with `C`.
- `world.py` and `iso.py`: the growing world. `iso.py` is a copy from the `claude/relaxed-hypatia-e8ljtu` branch.
- `art.js`: the hands and the drawn things. It also uses `../mindematics_intro`.
- To rebuild: `python3 world.py && python3 sound.py && node render.js` (Playwright, ffmpeg). For stills: `node render.js 1.9,24 stills.png`.
