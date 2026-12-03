# GRADFLEX animation (/gradflex/)

The page /gradflex/ shows an animation of the GRADFLEX experiment on the FOTON-M3
satellite (September 2007): why go to space, launch, orbit, the experiment, live
data, return, recovery and results. The page text is in `content/gradflex.yaml`,
the template in `templates/gradflex.html`.

## The player

`static/gradflex/animation.html` is one self-contained file: the drawings (HTML5
canvas, no libraries), the captions, the transcript with sources and the voice (an
MP3 stored in the file as base64). It contacts no outside service. Edit it
directly for changes to the pictures or the player.

- The scenes are drawn on their own clock (`d` seconds per chapter). The voice sets
  how long each chapter really lasts (`D`); `k` pairs real time with scene time at
  every caption start, and a smooth monotone curve through those pairs drives the
  scene, so pictures and words stay together.
- The voice plays through an audio element; where a viewer blocks that, it switches
  to the Web Audio API; if both fail, a note on the picture says so.
- Address options: `?autoplay=1`, `?loop=1`, `?t=SECONDS`, `?voice=0`, and
  `?burn=1` (captions drawn into the picture, for a video export).
- The page tells the frame around it its height (`postMessage({gradflexHeight})`).
  Other sites can embed it from https://rcerbino.github.io/gradflex/animation.html
  with an iframe and the same few lines of script as `templates/gradflex.html`.
- `noindex, indexifembedded`: search engines index it as part of /gradflex/, not
  on its own.

## The voice

Computer-generated with Kokoro v1.0 (open model, Apache 2.0 licence), voice
`af_heart`, speed 1.0, through `kokoro-onnx`. The text, the scene time at which
each caption and line start, and the pronunciation fixes for names are in
`voice/script.py`. Captions are the spoken words (numbers may be written as
figures).

To change the narration, in `gradflex/voice/`:

```
pip install --break-system-packages kokoro-onnx soundfile
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
python3 gen.py af_heart 1.0 lines      # one WAV per line, with its length
python3 timeline.py lines              # real chapter lengths; scenes are only slowed, never sped up
python3 build_track.py lines voiceover # one MP3 (-16 LUFS, 48 kbit/s mono) and the chapter table
python3 update_player.py ../../static/gradflex/animation.html
```

`check.py` (needs `faster-whisper`) transcribes every line to catch garbled words.
After a change, play the page through once and listen: the checks are done by
machine, not by ear. The Research page card gives the running time (2 min 43 s):
change it in `content/research.yaml` if the length changes.
