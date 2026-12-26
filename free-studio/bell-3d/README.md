# The Bell in 3D (current version)

Use these videos. The flat 2D versions in `bell-part1`, `bell-part2` and `bell-part3` are old.

1. `npm install`
2. `mouth.py` reads each part's `voice.wav` (made by `voice.py` in the 2D folders) and adds mouth movement to `t1.json`, `t2.json`, `t3.json`.
3. `node run.js 1 t 3 9.5` saves test pictures of Part 1 at 3 s and 9.5 s.
4. `node run.js 1 r 0 960` draws all frames into `f1/`. Join them with that part's `mix.wav` using ffmpeg.

`lib.js` holds characters and buildings. `shots.js` holds every scene.
