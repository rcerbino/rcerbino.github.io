# Voiceover script for the archer fish animation (static/archerfish/animation.html).
# Each chapter: scene duration d (seconds, as drawn in the animation) and lines.
# Each line: a = scene time at which the caption appears and the voice starts,
# cap = caption shown on screen, say = text sent to the voice (spelled-out numbers,
# respellings for names). If say is missing, cap is spoken as is.
# Sources for every statement are listed in ../README.md.

CHAPTERS = [
    {"name": "Archer fish", "fn": "sTitle", "d": 7.1, "lines": [
        {"a": 0,
         "cap": "Archer fish shoot down insects with a jet of water."},
        {"a": 3.83,
         "cap": "How can a fish this small hit so hard?"},
    ]},
    {"name": "A hunter that shoots water", "fn": "sHunt", "d": 16.6, "lines": [
        {"a": 0.3,
         "cap": "In the mangrove swamps where it lives, the archer fish hunts insects resting on the leaves above the water."},
        {"a": 6.84,
         "cap": "It squirts a precisely aimed jet from its mouth, then eats the prey when it falls."},
        {"a": 12.01,
         "cap": "In the lab, a fish fires shot after shot at a cricket."},
    ]},
    {"name": "A 250-year-old puzzle", "fn": "sPuzzle", "d": 22, "lines": [
        {"a": 0.3,
         "cap": "Insects hold on tight, with a grip of about ten times their own weight."},
        {"a": 4.92,
         "cap": "The shooting was first described in 1764, and its power has puzzled scientists ever since.",
         "say": "The shooting was first described in seventeen sixty-four, and its power has puzzled scientists ever since."},
        {"a": 11.58,
         "cap": "Many looked inside the fish for a spring, like the elastic catapult that launches a chameleon's tongue."},
        {"a": 18.04,
         "cap": "But studies of its anatomy and muscles found none."},
    ]},
    {"name": "Filming the jet", "fn": "sFilm", "d": 20.8, "lines": [
        {"a": 0.3,
         "cap": "In Milan, Alberto Vailati, Luca Zinnato and Roberto Cerbino filmed the jets of two fish with a high-speed camera.",
         "say": "In Milan, Alberto Vailati, Luca Zinnato and Roberto Cerbino filmed the jets of two fish, with a high-speed camera."},
        {"a": 8.91,
         "cap": "A narrow slit above the tank made each fish line up with the window, so every jet was filmed from the side."},
        {"a": 15.29,
         "cap": "Thirty shots were measured frame by frame, at 1000 frames per second.",
         "say": "Thirty shots were measured frame by frame, at one thousand frames per second."},
    ]},
    {"name": "What the camera saw", "fn": "sSaw", "d": 20.9, "lines": [
        {"a": 0.3,
         "cap": "The water leaves the mouth at about 2 metres per second, as a thin tail with a swelling head.",
         "say": "The water leaves the mouth at about two metres per second, as a thin tail with a swelling head."},
        {"a": 6.16,
         "cap": "The tail is faster than the head, so the head keeps growing and speeding up, to about 4 metres per second within 15 thousandths of a second.",
         "say": "The tail is faster than the head, so the head keeps growing and speeding up: to about four metres per second, within fifteen thousandths of a second."},
        {"a": 15.04,
         "cap": "Then the head flies on an almost straight line, while the tail breaks into small drops."},
    ]},
    {"name": "A straight shot", "fn": "sStraight", "d": 29.6, "lines": [
        {"a": 0.3,
         "cap": "Anything thrown is pulled down by gravity, so it should fly along a curve, a parabola."},
        {"a": 5.9,
         "cap": "Many such curves join the mouth to the prey: the slower the throw, the higher the aim, and the more the path bends."},
        {"a": 12.6,
         "cap": "The fish speeds up the water at its mouth and points straight at the prey, choosing the path that is almost a straight line."},
        {"a": 19.4,
         "cap": "Gravity shifts the head by only about half a millimetre, a tenth of its size."},
        {"a": 24.3,
         "cap": "With a straight path, aiming is quick: the fish just points at the prey."},
    ]},
    {"name": "Power from outside the fish", "fn": "sPower", "d": 24.7, "lines": [
        {"a": 0.3,
         "cap": "At impact, the head of the jet carries about 3000 watts per kilogram of the muscles that launched it.",
         "say": "At impact, the head of the jet carries about three thousand watts per kilogram of the muscles that launched it."},
        {"a": 7.18,
         "cap": "A vertebrate muscle can deliver at most about 500: six times less.",
         "say": "A vertebrate muscle can deliver at most about five hundred: six times less."},
        {"a": 12.16,
         "cap": "Yet the power fed into the head stays below what the muscles can give: the boost happens in the water, outside the fish."},
        {"a": 19.55,
         "cap": "The force of the blow is at least five times the grip of most insects."},
    ]},
    {"name": "How the water does it", "fn": "sHow", "d": 27, "lines": [
        {"a": 0.3,
         "cap": "Two effects work together."},
        {"a": 2.4,
         "cap": "Water that leaves the mouth later is faster: it catches up with the water ahead and piles up at the head."},
        {"a": 8.79,
         "cap": "Meanwhile, surface tension pulls the column of water into drops."},
        {"a": 13.17,
         "cap": "Alone, the first would spread the water into a sheet, the second into a spray of drops. Together, they make one big drop that strikes all at once."},
        {"a": 22.29,
         "cap": "The same physics shapes the drops fired by inkjet printers."},
    ]},
    {"name": "What came next", "fn": "sNext", "d": 31.7, "lines": [
        {"a": 0.3,
         "cap": "Other groups took the story further."},
        {"a": 2.74,
         "cap": "In 2014, Peggy Gerullis and Stefan Schuster showed that the fish tune the opening of their mouth, so that the water gathers just before it hits, near or far.",
         "say": "In twenty fourteen, Peggy Gerullis and Stefan Schuster showed that the fish tune the opening of their mouth, so that the water gathers just before it hits, near or far."},
        {"a": 13.14,
         "cap": "In 2015, Morgan Burnette and Miriam Ashley-Ross found that the force at the target barely drops, even nearly six body lengths away.",
         "say": "In twenty fifteen, Morgan Burnette and Miriam Ashley-Ross found that the force at the target barely drops, even nearly six body lengths away."},
        {"a": 22.3,
         "cap": "Today the work is cited in studies of jets and drops, of nozzles and water-jetting robots, and of other animals that squirt fluids."},
    ]},
    {"name": "An archer and its bow", "fn": "sBow", "d": 15.5, "lines": [
        {"a": 0.3,
         "cap": "Toxotes, the fish's scientific name, means archer in Greek."},
        {"a": 4.68,
         "cap": "Like an archer with a bow, the fish uses a tool outside its body: a jet of water shaped to hit hard."},
        {"a": 11.48,
         "cap": "The study was published in PLOS ONE in 2012.",
         "say": "The study was published in Plos One, in twenty twelve."},
    ]},
]

# Phoneme fixes: wrong espeak output -> wanted pronunciation (matched per word).
# Written with \u escapes so that the file stays ASCII. Filled in after listening checks.
FIX = {
    "ve\u026al\u02c8\u0251\u02d0\u027ei": "va\u026al\u02c8\u0251\u02d0ti",  # Vailati: vai-LAH-tee
    "z\u026an\u02c8\u0251\u02d0\u027eo\u028a": "dz\u026an\u02c8\u0251\u02d0to\u028a",  # Zinnato: dzin-NAH-toh
    "s\u025c\u02d0b\u02c8i\u02d0no\u028a": "t\u0283\u025b\u0279b\u02c8i\u02d0no\u028a",  # Cerbino: cher-BEE-noh
    "\u0279\u02c8\u0251\u02d0b\u025at\u02cco\u028a": "\u0279o\u028ab\u02c8\u025b\u0279to\u028a",  # Roberto: roh-BER-toh
    "\u00e6lb\u02c8\u025c\u02d0\u027eo\u028a": "\u00e6lb\u02c8\u025b\u0279to\u028a",  # Alberto: al-BER-toh
    "d\u0292\u02c8\u025b\u0279\u028cliz": "\u0261\u0259\u0279\u02c8\u028al\u026as",  # Gerullis: geh-RUL-is
    "\u0283\u02c8\u028cst\u025a": "\u0283\u02c8u\u02d0st\u025a",  # Schuster: SHOO-ster
    "t\u02c8\u0251\u02d0kso\u028ats": "t\u02c8\u0251\u02d0ks\u0259ti\u02d0z",  # Toxotes: TOX-uh-teez
    "pl\u02c8o\u028az": "pl\u02c8\u0251\u02d0s",  # PLOS: ploss
}
