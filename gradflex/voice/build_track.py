# Place every line on one timeline, normalise loudness, encode MP3, and write the
# JavaScript chapter table for the player.
import json, subprocess, sys
import numpy as np, soundfile as sf

LINES = sys.argv[1] if len(sys.argv) > 1 else "lines"
OUT = sys.argv[2] if len(sys.argv) > 2 else "voiceover"
TL = json.load(open(f"{LINES}/timeline.json"))
info = {(x["c"], x["l"]): x for x in json.load(open(f"{LINES}/info.json"))}
SR = 24000
total = TL["total"]
buf = np.zeros(int(round(total * SR)) + SR // 10, dtype=np.float32)
fade = int(0.008 * SR)
ramp = np.linspace(0, 1, fade, dtype=np.float32)
last_end = 0.0
for ch in TL["chapters"]:
    for start, dur, ci, li in ch["voice"]:
        a, sr = sf.read(info[(ci, li)]["file"], dtype="float32")
        assert sr == SR
        a = a.copy(); a[:fade] *= ramp; a[-fade:] *= ramp[::-1]
        i0 = int(round(start * SR))
        assert start >= last_end - 1e-6, ("overlap", ci, li)
        buf[i0:i0 + len(a)] += a
        last_end = start + len(a) / SR
buf = buf[:int(round(total * SR))]
print("last voice ends at %.2f of %.2f s" % (last_end, total))
sf.write(f"{OUT}_raw.wav", buf, SR, subtype="FLOAT")

# Two-pass loudness normalisation to -16 LUFS, true peak -1.5 dB (usual for speech on the web)
p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{OUT}_raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
af = ("loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:"
      "measured_thresh={input_thresh}:offset={target_offset}:linear=true,aresample=24000").format(**m)
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"{OUT}_raw.wav", "-af", af, "-ac", "1", "-ar", "24000",
                "-c:a", "libmp3lame", "-b:a", "48k", f"{OUT}.mp3"], check=True)
print("measured before: I=%s LUFS, TP=%s dB" % (m["input_i"], m["input_tp"]))

# JavaScript chapter table
FN = ["sTitle", "sWhy", "sLaunch", "sOrbit", "sExp", "sData", "sReturn", "sRecovery", "sResults"]
def js(s): return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"
rows = []
for i, ch in enumerate(TL["chapters"]):
    k = ", ".join("[%g, %g]" % (a, b) for a, b in ch["knots"])
    c = ", ".join("[%g, %s]" % (a, js(s)) for a, s in ch["caps"])
    rows.append("  { name: %s, f: %s, d: %g, D: %g, k: [%s],\n    c: [%s] }" % (js(ch["name"]), FN[i], ch["d"], ch["D"], k, c))
open(f"{OUT}_ch.js", "w").write("var CH = [\n" + ",\n".join(rows) + "\n];\n")
print(open(f"{OUT}_ch.js").read()[:600])
