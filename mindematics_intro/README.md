# Mindematics video intro

`out/mindematics_intro.mp4`: 13.1 seconds, 1920x1080, 30 fps, stereo 48 kHz. It ends on solid navy (#021e35) so it can cut into an episode.

- `intro.html`: open in a browser to watch it without sound.
- `intro.js`: the drawing. Every moment is timed in `T` at the top.
- `sound.py`: the music and effects, generated from the same times (needs numpy and scipy).
- `render.js`: makes the video (needs Playwright and ffmpeg). Run `python3 sound.py && node render.js`.
- `scenes.js`: the pixel pictures.
