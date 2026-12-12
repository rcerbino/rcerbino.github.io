# Render every voiceover line to its own WAV file and record its length.
import json, os, re, sys, time
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from script import CHAPTERS, FIX

VOICE = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
OUT = sys.argv[3] if len(sys.argv) > 3 else "lines"
LANG = "en-gb" if VOICE.startswith("b") else "en-us"
os.makedirs(OUT, exist_ok=True)
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")

def fix_phonemes(ph):
    out, used = [], []
    for tok in ph.split(" "):
        m = re.match(r"^(.*?)([,.:;!?]*)$", tok)
        core, punct = m.group(1), m.group(2)
        if core in FIX:
            used.append(core); core = FIX[core]
        out.append(core + punct)
    return " ".join(out), used

info = []
t0 = time.time()
for ci, ch in enumerate(CHAPTERS):
    for li, ln in enumerate(ch["lines"]):
        say = ln.get("say", ln["cap"])
        ph = k.tokenizer.phonemize(say, LANG)
        ph2, used = fix_phonemes(ph)
        audio, sr = k.create(ph2, voice=VOICE, speed=SPEED, lang=LANG, is_phonemes=True)
        audio = np.asarray(audio, dtype=np.float32)
        fn = f"{OUT}/c{ci}_l{li}.wav"
        sf.write(fn, audio, sr)
        dur = len(audio) / sr
        info.append({"c": ci, "l": li, "file": fn, "dur": round(dur, 3), "sr": sr, "fixes": used, "say": say})
        print(f"c{ci} l{li} {dur:5.2f}s  {len(say.split())/dur:4.2f} w/s  fixes={used}")
json.dump(info, open(f"{OUT}/info.json", "w"), indent=1)
print("total speech %.1f s, synth %.0f s" % (sum(x["dur"] for x in info), time.time() - t0))
