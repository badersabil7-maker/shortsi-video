# Emotion kit (free)

- `act.py`: acted voices. Kokoro speaks, then the free WORLD vocoder changes pitch, melody, trembling and whisper. Each line has a speaker and a mood (`fear`, `cry`, `scream`, `whisper`, `angry`, `joy`, `cold` and more).
- `cues.py`: sound under the feelings: heartbeat, silence before a scare, risers, gasps, sobs, sad piano, warm chords. The mix scripts run it.
- `hear.py`: speech check. A free speech recognizer listens to each line and prints the ones it hears differently from the script.
- In each story, `lib.js` has the crying, shaking, sad and angry faces (`cry`, `trem`, `sad`, `angry`, `loud` in `pose`), and `shots.js` has a `FEEL` table with the feeling, close-up and camera move for each line.

Python packages: `kokoro-onnx pyworld "setuptools<81" scipy soundfile sherpa-onnx`. The scripts expect `act.py` and `cues.py` one folder above the story folder.
