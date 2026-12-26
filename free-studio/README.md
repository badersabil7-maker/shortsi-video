# Free studio

Makes story Shorts with free tools only: Kokoro voice, canvas drawing in Chromium, ffmpeg.

1. Install: `pip install kokoro-onnx soundfile scipy`; have Playwright and ffmpeg available.
2. Put `kokoro-v1.0.onnx` as `models/k.onnx` and `voices-v1.0.bin` as `models/v.bin`
   (from the `model-files-v1.0` release of github.com/thewh1teagle/kokoro-onnx).
3. In the story folder run `python voice.py`, `python mix.py`, `node render.js`. The video is `out.mp4`.
   `node render.js t` makes still previews only. bell_part2.mp4 also had its audio set to -14 LUFS with ffmpeg loudnorm.
