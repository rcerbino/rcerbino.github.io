# Put a new voice into the player: the chapter table (timing and captions) in the page,
# and the MP3 next to it in media/voice.mp3.
#   python3 update_player.py ../../static/archerfish/animation.html
# Reads voiceover_ch.js and voiceover.mp3 written by build_track.py in this folder.
import os, shutil, sys

P = sys.argv[1]
s = open(P, encoding="ascii").read()
ch = open("voiceover_ch.js", encoding="ascii").read().strip()
a, b = s.index("var CH = ["), s.index("var TOT = 0;")
s = s[:a] + ch + "\n" + s[b:]
assert all(ord(c) < 128 for c in s), "the player must stay ASCII"
open(P, "w", encoding="ascii").write(s)
shutil.copyfile("voiceover.mp3", os.path.join(os.path.dirname(os.path.abspath(P)), "media", "voice.mp3"))
print("updated", P)
