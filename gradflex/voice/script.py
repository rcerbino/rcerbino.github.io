# Voiceover script for the GRADFLEX animation (static/gradflex/animation.html).
# Each chapter: scene duration d (seconds, as drawn in the animation) and lines.
# Each line: anchor = scene time at which the caption appears and the voice starts,
# cap = caption shown on screen, say = text sent to the voice (spelled-out numbers,
# respellings for names). If say is missing, cap is spoken as is.

CHAPTERS = [
    {"name": "GRADFLEX", "d": 7, "lines": [
        {"a": 0.0,
         "cap": "GRADFLEX, the GRAdient-Driven FLuctuation EXperiment, flew on the Russian FOTON-M3 satellite in September 2007.",
         "say": "Gradflex, the Gradient-Driven Fluctuation Experiment, flew on the Russian Foton M3 satellite in September, two thousand seven."},
        {"a": 4.4,
         "cap": "Follow its 12-day journey to space and back.",
         "say": "Follow its twelve-day journey to space and back."},
    ]},
    {"name": "Why go to space?", "d": 14, "lines": [
        {"a": 0.0,
         "cap": "A thin liquid layer that is warmer on one side than the other is never calm: tiny fluctuations grow into giant ones."},
        {"a": 4.6,
         "cap": "On Earth, gravity stops the largest ones from growing."},
        {"a": 6.4,
         "cap": "How large do they get without gravity? GRADFLEX went into orbit to find out.",
         "say": "How large do they get without gravity? Gradflex went into orbit to find out."},
    ]},
    {"name": "Launch", "d": 16, "lines": [
        {"a": 0.0,
         "cap": "On 14 September 2007, a Soyuz-U rocket lifts off from the Baikonur Cosmodrome in Kazakhstan.",
         "say": "On the fourteenth of September, two thousand seven, a Soyuz U rocket lifts off from the Baikonur Cosmodrome, in Kazakhstan."},
        {"a": 9.0,
         "cap": "The four strap-on boosters fall away, then the nose fairing opens."},
        {"a": 12.6,
         "cap": "About 9 minutes after lift-off, FOTON-M3 separates from the rocket.",
         "say": "About nine minutes after lift-off, Foton M3 separates from the rocket."},
    ]},
    {"name": "In orbit", "d": 13, "lines": [
        {"a": 0.3,
         "cap": "For 12 days, FOTON-M3 circles the Earth about 300 km up, once every 90 minutes.",
         "say": "For twelve days, Foton M3 circles the Earth about three hundred kilometres up, once every ninety minutes."},
        {"a": 6.6,
         "cap": "GRADFLEX rides in the return capsule: a 55 kg box holding two experiments.",
         "say": "Gradflex rides in the return capsule: a fifty-five kilogram box, holding two experiments."},
    ]},
    {"name": "The experiment", "d": 18, "lines": [
        {"a": 0.3,
         "cap": "Each experiment holds a thin liquid layer between two windows, one warmer than the other."},
        {"a": 3.0,
         "cap": "One layer is pure carbon disulfide; the other, a polymer dissolved in toluene."},
        {"a": 5.6,
         "cap": "Red light shines through, and a camera records the shifting pattern of light and shade."},
        {"a": 10.0,
         "cap": "Without gravity, the fluctuations grow much larger and stronger: only the thickness of the layer limits them."},
    ]},
    {"name": "Live data", "d": 11, "lines": [
        {"a": 0.3,
         "cap": "Within a few orbits, the first images are radioed down to Esrange, in northern Sweden."},
        {"a": 6.2,
         "cap": "On 24 September, the European Space Agency announces that the first data confirm effects predicted ten years earlier.",
         "say": "On the twenty-fourth of September, the European Space Agency announces that the first data confirm effects predicted ten years earlier."},
    ]},
    {"name": "Return to Earth", "d": 16, "lines": [
        {"a": 0.3,
         "cap": "On 26 September, the return capsule separates from the rest of the spacecraft.",
         "say": "On the twenty-sixth of September, the return capsule separates from the rest of the spacecraft."},
        {"a": 4.6,
         "cap": "It dives into the atmosphere and brakes hard, at up to 8 or 9 g.",
         "say": "It dives into the atmosphere, and brakes hard: at up to eight or nine g."},
        {"a": 9.3,
         "cap": "Then a parachute opens, and retro-rockets fire just before touchdown."},
        {"a": 13.6,
         "cap": "It lands on the steppe of Kazakhstan."},
    ]},
    {"name": "Recovery", "d": 14, "lines": [
        {"a": 0.3,
         "cap": "Helicopters reach the landing site at once, and the recovery teams unload the experiments."},
        {"a": 7.4,
         "cap": "The next evening, the hardware is flown to ESA's technology centre in the Netherlands.",
         "say": "The next evening, the hardware is flown to Eesa's technology centre, in the Netherlands."},
        {"a": 10.6,
         "cap": "The flight images go to the science teams in Milan and Santa Barbara."},
    ]},
    {"name": "What GRADFLEX showed", "d": 17, "lines": [
        {"a": 0.5,
         "cap": "In orbit, the fluctuations looked alike at every scale, up to the thickness of the layer."},
        {"a": 6.0,
         "cap": "At the largest scales and strongest temperature differences, they were more than a hundred times stronger than on Earth."},
        {"a": 11.4,
         "cap": "GRADFLEX was an ESA experiment with NASA participation. The results were published in 2011.",
         "say": "Gradflex was an Eesa experiment, with NASA participation. The results were published in twenty eleven."},
    ]},
]

# Phoneme fixes: wrong espeak output -> wanted pronunciation (matched per word).
# Written with \u escapes so that the file stays ASCII.
FIX = {
    "f\u02c8\u0251\u02d0t\u0259n": "f\u02c8o\u028at\u0251\u02d0n",  # Foton: FOH-tahn
    "s\u02c8\u0254\u026a\u028cz": "s\u02c8\u0254\u026aju\u02d0z",  # Soyuz: SOY-yooz
    "b\u02c8e\u026ak\u0259n\u02cc\u025c\u02d0": "b\u02cca\u026ak\u0259n\u02c8\u028a\u0279",  # Baikonur: bye-kuh-NOOR
    "k\u02cc\u00e6z\u0250khst\u02c8\u0251\u02d0n": "k\u02cc\u00e6z\u0259kst\u02c8\u0251\u02d0n",  # Kazakhstan
    "k\u02c8\u0251\u02d0st\u0250n\u02cce\u026a": "k\u02cc\u0251\u02d0st\u0259n\u02c8a\u026a",  # Kostanay: kos-tuh-NYE
    "d\u02c8a\u026as\u0259lf\u02cca\u026ad": "da\u026as\u02c8\u028clfa\u026ad",  # disulfide: dye-SUL-fide
}
