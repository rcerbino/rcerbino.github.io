# Fit the animation timeline to the voice: each scene segment (anchor to anchor)
# gets at least the time its line needs; scenes are only ever slowed, never sped up.
import json, sys
from script import CHAPTERS

LINES = sys.argv[1] if len(sys.argv) > 1 else "lines"
info = {(x["c"], x["l"]): x for x in json.load(open(f"{LINES}/info.json"))}
FADE = 0.5        # fade through black at chapter starts and ends (real seconds)
LEAD = 0.15       # voice starts this long after its caption appears
GAP = 0.35        # silence after a line before the next caption
TAIL = 1.0        # silence after the last line of a chapter (includes the fade-out)

out, T = [], 0.0
for ci, ch in enumerate(CHAPTERS):
    d, L = ch["d"], ch["lines"]
    anchors = [ln["a"] for ln in L]
    knots = [(0.0, 0.0)] if anchors[0] > 0 else []
    r = anchors[0]  # real time of first anchor: no stretch before the first line
    caps, voice, segs = [], [], []
    for li, ln in enumerate(L):
        s0 = ln["a"]; s1 = L[li + 1]["a"] if li + 1 < len(L) else d
        dur = info[(ci, li)]["dur"]
        lead = max(LEAD, FADE + 0.1 - r) if (li == 0 and ci > 0) else (max(LEAD, 0.45 - r) if li == 0 else LEAD)
        need = lead + dur + (TAIL if li == len(L) - 1 else GAP)
        R = max(s1 - s0, need)
        knots.append((r, s0))
        caps.append([round(r, 3), ln["cap"]])
        voice.append([round(T + r + lead, 3), round(dur, 3), ci, li])
        segs.append((s1 - s0, R))
        r += R
    knots.append((r, d))
    D = r
    stretch = [round(R / S, 2) for S, R in segs]
    print(f"ch{ci} {ch['name'][:18]:18s} scene {d:5.1f}s -> real {D:6.2f}s  stretch per segment {stretch}")
    out.append({"name": ch["name"], "d": d, "D": round(D, 3), "knots": [[round(a, 3), round(b, 3)] for a, b in knots], "caps": caps, "voice": voice, "t0": round(T, 3)})
    T += D
print("TOTAL %.2f s (%d:%02d)" % (T, int(T) // 60, int(T) % 60))
json.dump({"total": round(T, 3), "chapters": out}, open(f"{LINES}/timeline.json", "w"), indent=1)
