# Archer fish animation (/archerfish/)

The page /archerfish/ shows a narrated animation of the 2012 study by Alberto
Vailati, Luca Zinnato and Roberto Cerbino on how archer fish hit insects so hard
with a jet of water (PLOS ONE 7(10): e47867, doi:10.1371/journal.pone.0047867),
and of the work that followed. The page text is in `content/archerfish.yaml`, the
template in `templates/archerfish.html`.

## The player

`static/archerfish/animation.html` holds the drawings (HTML5 canvas, no
libraries), the captions and the transcript with sources. Unlike the GRADFLEX
player it is not one file: the footage, the photos, the two drawings, the two
sprites and the voice are in `static/archerfish/media/` (2.9 MB in all). The page
fetches each of them whole and plays it from memory, so seeking works on any
host, even one that ignores range requests; opened from disk it falls back to the
plain files. It contacts no outside service.

- Chapters: a title, then 1 A hunter that shoots water, 2 A 250-year-old puzzle,
  3 Filming the jet, 4 What the camera saw, 5 A straight shot, 6 Power from
  outside the fish, 7 How the water does it, 8 What came next, 9 An archer and its
  bow (3 min 35 s).
- The scenes run on their own clock (`d` seconds per chapter); the voice sets how
  long each chapter really lasts (`D`), and `k` pairs real time with scene time at
  every caption start. The footage follows the same clock: `SCHED` in the player
  maps chapter time to clip time.
- The voice plays through an audio element; where a viewer blocks that, it
  switches to the Web Audio API; if both fail, a note on the picture says so.
- Address options: `?autoplay=1`, `?loop=1`, `?t=SECONDS`, `?voice=0`, and
  `?burn=1` (captions drawn into the picture, for a video export).
  `window.ARCHERFISH.renderAt(t)` draws a moment once its footage frames are ready
  (for checks and exports).
- The page tells the frame around it its height
  (`postMessage({archerfishHeight})`). Other sites can embed it from
  https://rcerbino.github.io/archerfish/animation.html with an iframe and the same
  few lines of script as `templates/archerfish.html`.
- `noindex, indexifembedded`: search engines index it as part of /archerfish/,
  not on its own.

## Footage, photos and drawings

From Roberto's Google Drive (arciere > bozze > press material), all from the 2012
work at the University of Milan:

- `hunt.mp4`: a fish shooting repeatedly at a cricket (machinegun movie, credited
  to Alberto Vailati as in the 2012 press release), cropped, H.264.
- `s1.mp4`: Video S1 of the paper (colour, 400 frames per second, CC BY), cropped.
- `jet_raw.mp4` and `jet_sub.mp4`: a jet filmed at 1000 frames per second, raw and
  with the background removed (jet_breakup2 and jet_breakup_sub2).
- `composite.mp4`: the head of the jet fitted with an ellipse frame by frame
  (Composite.avi, binarized), turned upright; the player uses its first 1.9 s.
- `photo_fish.webp` and `photo_pair.webp`: photos archer2 and robin&hood, credited
  to Luca Zinnato (from the file names).
- `setup.webp` and `mechanism.webp`: the experimental setup and the mechanism,
  drawn with the schematic-figure skill; vector copies in `archerfish/figures/`.
  Schematic, not to scale.
- `fish.webp` and `insect.webp`: the fish and insect sprites used in the drawn
  scenes.

## The voice

Computer-generated with Kokoro v1.0 (open model, Apache 2.0 licence), voice
`af_heart`, speed 1.0, through `kokoro-onnx`. The text, the scene time at which
each caption and line start, and the pronunciation fixes for names are in
`voice/script.py`. Captions are the spoken words (numbers may be written as
figures).

To change the narration, in `archerfish/voice/`:

```
pip install --break-system-packages kokoro-onnx soundfile
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
python3 gen.py af_heart 1.0 lines      # one WAV per line, with its length
python3 timeline.py lines              # real chapter lengths; scenes are only slowed, never sped up
python3 build_track.py lines voiceover # one MP3 (-16 LUFS, 48 kbit/s mono) and the chapter table
python3 update_player.py ../../static/archerfish/animation.html
```

`gen_update.py` renders only the lines whose text changed and reuses the others
(useful when a chapter is added). `check.py` (needs `faster-whisper`) transcribes
every line to catch garbled words. After a change, play the page through once and
listen: the checks are done by machine, not by ear. The Research page card gives
the running time (3 min 35 s): change it in `content/research.yaml` if the length
changes.

## Sources

Every number on screen and in the narration comes from the 2012 paper (Results,
Discussion, Methods and Supporting Information), except where a scene names
another source: the earlier studies it cites (Schlosser 1764; Elshoud and Koomen
1985; de Groot and van Leeuwen 2004; Mueller and Kranenbarg 2004; Weis-Fogh and
Alexander 1977; Frith and Blake 1995; Stork 1980; Gorb et al. 2001; Gorb and Gorb
2004; Castrejon-Pita et al. 2011), and the later work that cites it (Gerullis and
Schuster 2014; Burnette and Ashley-Ross 2015; and the works in the chapter 8 grid,
from OpenAlex, December 2026). Full references with DOIs are in the transcript
under the player.
