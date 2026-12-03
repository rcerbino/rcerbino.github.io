# Transcribe each rendered line with a speech recognizer and compare with the script,
# to catch garbled or mispronounced words (names are expected to differ a little).
import json, re, sys
from difflib import SequenceMatcher
from faster_whisper import WhisperModel
import subprocess, numpy as np
def load16k(fn):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", fn, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)

LINES = sys.argv[1] if len(sys.argv) > 1 else "lines"
model = WhisperModel(sys.argv[2] if len(sys.argv) > 2 else "small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " "))
for x in json.load(open(f"{LINES}/info.json")):
    segs, _ = model.transcribe(load16k(x["file"]), beam_size=5, language="en")
    heard = " ".join(s.text.strip() for s in segs)
    r = SequenceMatcher(None, norm(x["say"]).split(), norm(heard).split()).ratio()
    flag = "  <-- CHECK" if r < 0.9 else ""
    print(f"c{x['c']} l{x['l']} match {r:.2f}{flag}\n   said : {x['say']}\n   heard: {heard}")
