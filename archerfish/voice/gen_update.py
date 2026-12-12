# Render only the lines whose text is new; reuse the WAV of any line already rendered
# with the same text (chapters may have been inserted, so file names shift).
import json, os, re, shutil, sys, time
import numpy as np, soundfile as sf
from script import CHAPTERS, FIX

VOICE, SPEED, OUT = "af_heart", 1.0, "lines"
OLD = OUT + "_old"
if os.path.exists(OLD): shutil.rmtree(OLD)
shutil.copytree(OUT, OLD)
old = {x["say"]: x for x in json.load(open(f"{OLD}/info.json"))}
k = None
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
for ci, ch in enumerate(CHAPTERS):
    for li, ln in enumerate(ch["lines"]):
        say = ln.get("say", ln["cap"]); fn = f"{OUT}/c{ci}_l{li}.wav"
        if say in old:
            o = old[say]; shutil.copyfile(os.path.join(OLD, os.path.basename(o["file"])), fn)
            info.append({**o, "c": ci, "l": li, "file": fn}); continue
        if k is None:
            from kokoro_onnx import Kokoro
            k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
        ph2, used = fix_phonemes(k.tokenizer.phonemize(say, "en-us"))
        audio, sr = k.create(ph2, voice=VOICE, speed=SPEED, lang="en-us", is_phonemes=True)
        audio = np.asarray(audio, dtype=np.float32); sf.write(fn, audio, sr)
        dur = len(audio) / sr
        info.append({"c": ci, "l": li, "file": fn, "dur": round(dur, 3), "sr": sr, "fixes": used, "say": say})
        print(f"NEW c{ci} l{li} {dur:5.2f}s  {len(say.split())/dur:4.2f} w/s  {say}")
# remove stale files beyond the new set
keep = {os.path.basename(x["file"]) for x in info}
for f in os.listdir(OUT):
    if f.endswith(".wav") and f not in keep: os.remove(os.path.join(OUT, f))
json.dump(info, open(f"{OUT}/info.json", "w"), indent=1)
print("lines:", len(info))
