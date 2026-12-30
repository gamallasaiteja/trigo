# Mindematics season one launch video

`out/mindematics_season_one_launch.mp4`: 58.5 seconds, 1920x1080, 30 fps, stereo 48 kHz. `out/mindematics_season_one_launch_vertical.mp4` is the same video laid out for phones, 1080x1920.

Order: the thought becoming a world (the logo animation), the wheat and pot exchange, the world growing (trade, civilisations, money, machines, intelligence: `WORDS`), seven thoughts, the seven episodes, then "Let's Get to Business" and the date on white, and the Mindematics Originals logo.

- `launch.js`: the drawing. Shot times are in `C`, episode titles in `EPS`, the launch date in `DATE`, and the closing words in `finale`.
- `sound.py`: the score of the first season trailer (same instruments and notes), re-timed to this video and made softer (`SOFT`). Generated (numpy, scipy). Its times are written in seconds: change them with `C`.
- `voice.py`: cleans a phone recording and cuts one take. The two cleaned lines go in `voice/` (`thought.wav`, `business.wav`), which is kept out of git because this repository is public; the videos in `out/` have no voice. `VOICE` in `sound.py` says where they go.
- `world.py` and `iso.py`: the growing world. `iso.py` is a copy from the `claude/relaxed-hypatia-e8ljtu` branch.
- `art.js`: the hands and the drawn things. It also uses `../mindematics_intro`.
- The logo at the end comes from `../mindematics_logo/animation.html#originals` (`LOGO` in `render.js`).
- Pictures are pixels, words are drawn smooth on top. `node render.js` also makes a 4K copy in `build/` for YouTube.
- `mind.js`: turns the logo into pixels, so the mind, bulb and world are the same in every scene as in the logo.
- `episode_intro.js` and `episode_intro.py`: the 3 second intro for every episode, `out/episode_intro*.mp4`. It replaces `../mindematics_intro` (older mind, cream page).
- `banner.js` makes `out/youtube_banner.png`.
- To rebuild (leave out `novoice` only for private copies with the voice): `python3 world.py && node mind.js && python3 sound.py novoice && node render.js && node render.js tall` (Playwright, ffmpeg). For stills: `node render.js 1.9,24 stills.png`.
