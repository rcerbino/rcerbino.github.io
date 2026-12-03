# Put a new voice into the player: the chapter table (timing and captions) and the MP3.
#   python3 update_player.py ../../static/gradflex/animation.html
# Reads voiceover_ch.js and voiceover.mp3 written by build_track.py in this folder.
import base64, sys

P = sys.argv[1]
s = open(P, encoding="ascii").read()

ch = open("voiceover_ch.js", encoding="ascii").read().strip()
a, b = s.index("var CH = ["), s.index("var TOT = 0;")
s = s[:a] + ch + "\n" + s[b:]

tag = '<script type="application/octet-stream" id="gx-voice">'
a = s.index(tag) + len(tag)
b = s.index("</script>", a)
b64 = base64.b64encode(open("voiceover.mp3", "rb").read()).decode("ascii")
s = s[:a] + "\n" + "\n".join(b64[i:i + 120] for i in range(0, len(b64), 120)) + "\n" + s[b:]

assert all(ord(c) < 128 for c in s), "the player must stay ASCII"
open(P, "w", encoding="ascii").write(s)
print("updated", P)
