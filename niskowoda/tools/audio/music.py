"""The harbour band: accordion, lute, plucked bass, low strings, hand bells, glass, a few people humming.

One tune runs through everything: A, up a fourth to D, on to E and F, and back ("the bell motif").
Menu plays it as a waltz in D minor, the match hides pieces of it, the last phase drives it, the win ends it in D major.
"""
from registry import track
from song import Song
from instruments import midi
from dsp import *
from textures import *
from voices import *
import instruments as I

#        bass     inner voices
CH = {
    "Dm": ("D2", "F3 A3 D4"), "Dm/C": ("C2", "F3 A3 D4"), "Dm/F": ("F2", "F3 A3 D4"), "Dm/A": ("A2", "F3 A3 D4"), "Dm9": ("D2", "F3 A3 E4"), "Dm7": ("D2", "F3 A3 C4"),
    "Bbmaj7": ("Bb1", "F3 A3 D4"), "Bb": ("Bb1", "F3 Bb3 D4"), "Bb/D": ("D2", "F3 Bb3 D4"), "Bblyd": ("Bb1", "F3 A3 E4"), "Bb7": ("Bb1", "F3 G#3 D4"),
    "F": ("F2", "F3 A3 C4"), "F/A": ("A1", "F3 A3 C4"), "Fmaj7": ("F2", "E3 A3 C4"),
    "Gm7": ("G2", "F3 Bb3 D4"), "Gm9": ("G2", "F3 A3 D4"), "Gm6": ("G2", "G3 Bb3 E4"), "Gm": ("G2", "G3 Bb3 D4"), "Gm/D": ("D2", "G3 Bb3 D4"), "G/D": ("D2", "G3 B3 D4"),
    "Em7b5": ("E2", "G3 Bb3 D4"), "A7": ("A1", "G3 C#4 E4"), "A7/E": ("E2", "G3 A3 C#4"), "A7sus": ("A1", "G3 D4 E4"), "A7b9": ("A1", "G3 Bb3 C#4"), "Am7": ("A1", "G3 C4 E4"),
    "C/E": ("E2", "G3 C4 E4"), "C": ("C2", "G3 C4 E4"), "C7": ("C2", "G3 Bb3 E4"), "C9sus": ("C2", "G3 Bb3 D4"), "C6": ("C2", "G3 A3 E4"), "C/D": ("D2", "G3 C4 E4"),
    "Eb": ("Eb2", "G3 Bb3 Eb4"), "Eb/D": ("D2", "G3 Bb3 Eb4"), "D": ("D2", "F#3 A3 D4"),
}


def voices_of(c):
    b, v = CH[c]
    return b, v.split()


def line(text):
    """'A4:2 D5:1 | E5 F5 E5' -> [(bar, beat, length, note)]; default length 1, '-' rests."""
    out = []
    for i, bar in enumerate(text.split("|")):
        b = 0.0
        for w in bar.split():
            n, _, l = w.partition(":")
            l = float(l) if l else 1.0
            if n != "-":
                out.append((i, b, l, n))
            b += l
    return out


def harmony_ok(chords, melody, beats):
    """Share of melody time that belongs to its chord; used by check_music."""
    good = all_ = 0
    for bar, beat, l, n in melody:
        b, v = voices_of(chords[bar])
        pcs = {midi(x) % 12 for x in v + [b]}
        all_ += l
        good += l * (midi(n) % 12 in pcs)
    return good / all_


# ================================================================ MENU: a waltz for a harbour without water

MENU = {
    "chords": ("Dm Dm/C Bbmaj7 F/A Gm7 Dm/F Em7b5 A7 " "Dm Dm/C Bbmaj7 F/A Gm7 Dm/A A7sus Dm " "F C/E Dm7 Bbmaj7 F/A Gm7 C9sus C7 "
               "F A7/E Dm Gm6 Dm/F Bb7 A7sus A7 " "Dm9 G/D Dm9 G/D Bbmaj7 C6 Am7 A7b9 " "Dm Dm/C Bbmaj7 F/A Gm9 A7 Dm9 A7sus").split(),
    "a": "A4:2 D5 | E5 F5 E5 | D5:2 A4 | C5:3 | Bb4 D5 G5 | F5:2 D5 | E5:1.5 D5:0.5 Bb4 | A4:2 C#5",
    "a2": "D5:2 A5 | G5 F5 E5 | F5:2 D5 | A4 C5 F5 | G5:1.5 F5:0.5 D5 | F5 E5 D5 | E5:2 C#5 | D5:3",
    "b": "C5 F5 A5 | G5:2 E5 | F5 E5 C5 | D5:3 | C5 F5 C6 | Bb5:2 G5 | G5 F5 D5 | E5:2 C5",
    "b2": "C5 F5 A5 | G5:2 E5 | F5 A5 D6 | D6 Bb5 G5 | A5:2 F5 | F5 D5 G#4 | A4:2 D5 | C#5 E5 G5",
    "c": "D5 A5 E5 | B4:2 D5 | F5 E5 A4 | B4:3 | D5 F5 A5 | G5:2 E5 | E5 C5 G4 | A4:2 Bb4",
    "a3": "A3:2 D4 | E4 F4 E4 | D4:2 A3 | C4:3 | Bb3 D4 G4 | G4 E4 C#4 | D4:3 | -:3",
    "alto2": "F4:2 F4 | E4 D4 C#4 | D4:2 Bb3 | F4 A4 C5 | Bb4:1.5 A4:0.5 F4 | A4 G4 F4 | A4:2 G4 | F4:3",
    "alto_b2": "A4 C5 F5 | E5:2 C#5 | D5 F5 A5 | G5 G5 E5 | F5:2 D5 | D5 G#4 F4 | G4:2 G4 | G4 C#5 E5",
    "glass": "- - A5 | -:3 | F5:3 | - - E5 | D5:3 | - E5 - | F5:2 E5 | D5:2 E5",
}


@track("music.menu", lufs=-20, q=2.5)
def f(r, v):
    s = Song("menu", 96, 3, 48, lilt=(0, -0.020, 0.008), breathe=0.055, phrase=24)
    ch = MENU["chords"]
    for b, c in enumerate(ch):
        bass, vs = voices_of(c)
        sec = b // 8
        last = b % 8 == 7
        full = sec in (1, 2, 3)
        # bass: one, sometimes a walking three
        s.play("bass_pizz", b, 0, bass, vel=0.9, gain=(0.20, 0.24, 0.25, 0.27, 0.17, 0.20)[sec], pan=-0.05, bus="low")
        if full and last:
            nb = voices_of(ch[(b + 1) % 48])[0]
            s.play("bass_pizz", b, 2, midi(nb) + (2 if midi(nb) < midi(bass) else -1), vel=0.6, gain=0.13, bus="low")
        if sec in (0, 1, 3, 5):  # oom-pah-pah on the lute
            for k, bt in enumerate((1, 2)):
                for i, n in enumerate(vs):
                    s.play("lute", b, bt + 0.018 * i, n, vel=0.55 if k == 0 else 0.45, d=1.3, bright=0.4, gain=(0.085, 0.095, 0, 0.10, 0, 0.075)[sec] * (1 - 0.12 * i), pan=-0.35 + 0.1 * i, human=0.004)
        else:  # harp in running quavers
            arp = [vs[0], vs[1], vs[2], midi(vs[0]) + 12, vs[2], vs[1]]
            for i, n in enumerate(arp):
                s.play("harp", b, i * 0.5, n, vel=0.6 - 0.05 * (i % 2), gain=(0.09 if sec == 2 else 0.075) * (1.15 if i == 0 else 1), pan=-0.4 + 0.12 * i)
        # low strings breathe under the second half
        if sec in (1, 3, 4, 5):
            for i, n in enumerate([midi(bass) + 12, vs[0], vs[1]] if sec != 4 else [midi(bass) + 12, vs[0], vs[1], vs[2]]):
                s.play("bow", b, 0, n, d=1.78, vel=0.5, box="cello" if i < 2 else "viola", players=3, att=0.45, rel=0.7, sul=0.6, gain=(0, 0.055, 0, 0.06, 0.075, 0.05)[sec], pan=(-0.25, 0.3, 0.1, -0.1)[i], bus="hall", human=0.0)
        if sec in (3, 4):  # hum
            for i, n in enumerate((vs[0], vs[2])):
                s.play("choir", b, 0, n, d=1.7, vel=0.5, vowel="m" if sec == 3 else "u", people=3, att=0.5, rel=0.7, gain=0.042 if sec == 3 else 0.06, pan=(-0.5, 0.5)[i], bus="hall", human=0.0)
        # small percussion: skin on one, sand on two and three
        if sec in (1, 2, 3):
            s.play("frame", b, 0, vel=0.7, slap=0.15, gain=0.085, pan=0.15)
            for bt, g in ((1, 0.030), (2, 0.024)):
                s.play("shaker", b, bt, vel=1, d=0.10, gain=g, pan=0.45)
        # the town's own bell keeps the long time
        if b % 8 == 0:
            s.play("tower", b, 0, "D3" if sec != 2 else "F3", vel=1, gain=(0.075, 0.06, 0.06, 0.06, 0.10, 0.075)[sec], pan=0.3, bus="far", bright=0.6)
        if b % 8 == 4 and sec in (0, 4, 5):
            s.play("tower", b, 0, "A3", vel=1, gain=0.05, pan=-0.35, bus="far", bright=0.6)

    def sing(text, sec, inst, gain, shift=0, legato=0.96, **kw):
        l = line(text)
        for i, (b, bt, d, n) in enumerate(l):
            top = midi(n) + shift
            shape_ = 0.85 + 0.15 * np.sin(np.pi * (b * 3 + bt) / 24) + 0.04 * (top - 72) / 12
            s.play(inst, sec * 8 + b, bt, top, d=d * s.spb * legato, gain=gain * shape_, human=0.008, **kw)

    sing(MENU["a"], 0, "accordion", 0.17, vel=0.62, reeds=2, swell_=0.18, pan=0.12, bus="band")
    sing(MENU["a2"], 1, "accordion", 0.165, vel=0.7, reeds=2, swell_=0.2, pan=0.12, bus="band")
    sing(MENU["alto2"], 1, "accordion", 0.075, vel=0.5, reeds=1, dark=0.4, pan=0.25, bus="band")
    sing(MENU["b"], 2, "accordion", 0.15, vel=0.66, reeds=3, spread=9, swell_=0.2, pan=0.1, bus="band")
    sing(MENU["b2"], 3, "accordion", 0.165, vel=0.78, reeds=3, spread=9, swell_=0.22, pan=0.1, bus="band")
    sing(MENU["alto_b2"], 3, "bow", 0.075, vel=0.6, box="viola", players=2, att=0.12, rel=0.3, sul=0.3, pan=-0.3, bus="hall")
    sing(MENU["a3"], 5, "bow", 0.17, vel=0.75, box="cello", players=1, att=0.14, rel=0.35, vib=17, legato=1.02, pan=0.05, bus="hall")
    for b, bt, d, n in line(MENU["b"]):  # bells touch the first note of every other bar
        if b % 2 == 0 and bt == 0:
            s.play("handbell", 16 + b, bt, midi(n) + 12, vel=1, gain=0.045, pan=-0.5, bus="hall")
    for b, bt, d, n in line(MENU["c"]):
        s.play("handbell", 32 + b, bt, n, vel=0.9, gain=0.125, pan=-0.35 + 0.2 * bt, bus="hall")
        if bt == 0:
            s.play("rub", 32 + b, bt, midi(n) + 12, d=1.2, vel=0.6, gain=0.035, pan=0.5, bus="hall")
    for b, bt, d, n in line(MENU["glass"]):
        s.play("rub", 40 + b, bt, n, d=d * s.spb * 0.9, vel=0.7, gain=0.075, pan=-0.45, bus="hall")
    for i, n in enumerate(("D3", "A3", "F4")):  # the accordion only breathes at the end
        s.play("accordion", 46, 0.03 * i, n, d=3.2, vel=0.4, dark=0.6, att=0.4, rel=0.6, gain=0.055, pan=0.2, bus="band")
    return s.mixdown({"near": (1, 0.22, "hall"), "band": (0.95, 0.28, "hall"), "low": (1, 0.10, "hall"), "hall": (0.75, 0.5, "hall"), "far": (0.4, 0.8, "far")}, low=36, width=1.15)


# ================================================================ MATCH: mostly air

MATCH = {
    "A": "Dm9 Dm9 G/D G/D Bbmaj7 C6 Am7 Dm9".split(),
    "B": "Fmaj7 C/E Gm9 Bbmaj7 F/A Bb C9sus A7sus".split(),
    "C": "Bblyd Bblyd Am7 Am7 Gm9 Gm9 A7sus A7sus".split(),
    "E": "Dm9 G/D Bblyd A7sus".split(),
}


@track("music.match", lufs=-24, q=1.6)
def f(r, v):
    s = Song("match", 96, 4, 60, breathe=0.04, phrase=32)
    form = [("A", 0), ("A", 1), ("B", 2), ("C", 3), ("A", 4), ("B", 5), ("C", 6), ("E", 7)]
    bar = 0
    pick = rng("match", "pattern")
    for part, sec in form:
        ch = MATCH[part]
        for k, c in enumerate(ch):
            b = bar + k
            bass, vs = voices_of(c)
            up = [vs[0], vs[1], vs[2], midi(vs[0]) + 12, midi(vs[1]) + 12]
            # strings: long, dark, changing only when the harmony does
            if k == 0 or ch[k - 1] != c:
                hold = 1
                while k + hold < len(ch) and ch[k + hold] == c:
                    hold += 1
                for i, n in enumerate([midi(bass) + 12, vs[0], vs[2]]):
                    s.play("bow", b, 0, n, d=2.5 * hold - 0.25, vel=0.42, box="cello", players=3, att=0.9, rel=1.0, sul=0.9, gain=0.075 if part != "C" else 0.095, pan=(-0.2, 0.4, -0.45)[i], bus="hall", human=0)
            # plucked figure 3+3+2, full of holes
            if part in "AB":
                fig = [(0, 0), (0.5, 2), (1.0, 3), (1.5, 1), (2.0, 2), (2.5, 4), (3.0, 1), (3.5, 3)]
                keep = {0: 0.45, 1: 0.7, 2: 0.8, 4: 0.75, 5: 0.85}[sec]
                for bt, i in fig:
                    strong = bt in (0, 1.5, 3.0)
                    if strong or pick.random() < keep - 0.15:
                        if sec in (2, 5):
                            s.play("lute", b, bt, up[i], vel=0.5 if strong else 0.38, d=1.4, bright=0.25, gain=0.085 if strong else 0.055, pan=-0.45 + 0.2 * (i % 3))
                        else:
                            s.play("tine", b, bt, up[i], vel=0.6 if strong else 0.45, gain=0.095 if strong else 0.06, pan=0.45 - 0.22 * (i % 4))
            # bass speaks on one and on the and-of-two
            if sec not in (0, 3, 6, 7):
                s.play("bass_pizz", b, 0, bass, vel=0.8, gain=0.17, bus="low")
                if k % 2 == 1:
                    s.play("bass_pizz", b, 2.5, midi(bass) + (7 if midi(bass) < 40 else 0), vel=0.5, gain=0.10, bus="low")
            elif k % 2 == 0:
                s.play("bass_pizz", b, 0, bass, vel=0.6, gain=0.13, bus="low", d=1.6)
            # hands on wood
            if sec in (1, 2, 4, 5):
                s.play("slit", b, 1.5, "D3", vel=0.5, d=0.5, t60=0.25, gain=0.045, pan=-0.25)
                s.play("slit", b, 3.0, "A2", vel=0.5, d=0.5, t60=0.25, gain=0.055, pan=-0.25)
                for bt in (0.5, 1.0, 2.0, 2.5, 3.5):
                    s.play("shaker", b, bt, vel=1, f=4200, gain=0.012 if bt % 1 else 0.017, pan=0.55)
            if sec in (4, 5) and k % 2 == 0:
                s.play("frame", b, 0, vel=0.6, slap=0.05, gain=0.07, pan=0.1)
            # bells far off
            if k in (0, 4) and part != "B":
                s.play("tower", b, 0, "D3" if k == 0 else "A3", vel=1, gain=0.06 if k == 0 else 0.04, pan=0.35 if k == 0 else -0.45, bus="far", bright=0.45)
        # pieces of the tune, never the whole of it
        frag = {
            1: ("lute", "- - - - | - - A4:1.5 D5:2.5 | - - - - | - - E5 F5 | E5:3 - | - - - - | - - C5 A4 | A4:3 -", 0.10, dict(d=2.2, vel=0.6, bright=0.35, t60=2.4)),
            2: ("accordion", "A4:3.5 - | G4:3.5 - | A4:2 Bb4:1.5 - | A4:3.5 - | C5:3.5 - | D5:3.5 - | D5:2 C5:1.5 - | D5:3.5", 0.062, dict(vel=0.42, reeds=2, spread=5, att=0.18, rel=0.4, dark=0.8)),
            3: ("handbell", "- - A4:2 | D5:4 | E5:2 C5:2 | - - - - | - - D5:2 | F5:4 | E5:2 D5:2 | -", 0.075, dict(vel=0.8, bright=0.5)),
            4: ("bow", "-:4 | -:2 A3:2 | D4:3 E4:1 | D4:3 - | F4:2 E4:2 | G4:2 E4:2 | E4:2 C4:2 | A3:3.5", 0.085, dict(vel=0.55, box="cello", players=1, att=0.25, rel=0.5, sul=0.4, vib=15)),
            5: ("handbell", "A4:1.5 C5:2.5 | - - G4:2 | A4:1.5 D5:2.5 | -:4 | F5:1.5 C5:2.5 | - - D5:2 | G4:2 D5:2 | E5:4", 0.06, dict(vel=0.8, bright=0.45)),
            6: ("rub", "E5:4 | D5:3.5 - | C5:4 | E5:3.5 - | D5:4 | A4:3.5 - | D5:4 | E5:3.5", 0.055, dict(vel=0.7, att=0.7, rel=1.2)),
            7: ("lute", "A4:1.5 D5:2.5 | - - - - | E5:1.5 D5:2.5 | -", 0.085, dict(d=2.4, vel=0.55, bright=0.3, t60=2.6)),
        }.get(sec)
        if frag:
            inst, text, g, kw = frag
            for b, bt, d, n in line(text):
                kk = dict(kw)
                if inst in ("accordion", "bow", "rub"):
                    kk["d"] = d * s.spb * 0.95
                elif inst == "handbell":
                    kk["d"] = 2.8
                s.play(inst, bar + b, bt, n, gain=g, pan={"lute": 0.2, "accordion": 0.25, "handbell": -0.4, "bow": 0.0, "rub": 0.4}[inst], bus="hall", **kk)
        bar += len(ch)
    # leave the band where shots and steps live (1.5-5 kHz) to the game
    return s.mixdown({"near": (0.9, 0.25, "hall"), "low": (0.9, 0.08, "hall"), "hall": (0.7, 0.5, "hall"), "far": (0.4, 0.8, "far")}, low=38, shelf_db=-4.5, shelf_hz=1700, width=1.25, drive=0.15)


# ================================================================ BATTLE: the sea is coming back

BATTLE = {
    1: "Dm Dm Bb/D C/D Dm Dm Eb/D A7".split(), 2: "Dm Dm/F Gm A7 Bb F/A Em7b5 A7".split(), 3: "Dm C Bb A7 Dm C/E F A7".split(),
    4: "Bb Bb Gm Gm Eb Eb A7sus A7".split(), 5: "F C Gm Dm Bb F/A Em7b5 A7".split(), 6: "Dm C/D Bb/D Gm/D Dm C/D Eb/D A7".split(),
    "horn": "A3:1.5 D4:2.5 | - - A3:0.5 D4:0.5 E4:1 | F4:1.5 E4:1.5 D4:1 | E4:2 C#4:2 | D4:1.5 F4:2.5 | - - F4:0.5 C4:0.5 A3:1 | Bb3:1.5 D4:1.5 G4:1 | E4:3.5",
    "tune": "A4:1.5 D5:1.5 E5:1 | E5:1.5 G5:1.5 E5:1 | F5:1.5 E5:1.5 D5:1 | E5:1.5 C#5:1.5 A4:1 | A4:1.5 D5:1.5 F5:1 | G5:1.5 E5:1.5 C5:1 | F5:1.5 A5:1.5 F5:1 | E5:2 C#5:2",
    "high": "C5:1.5 F5:1.5 A5:1 | G5:3 E5:1 | D5:1.5 G5:1.5 Bb5:1 | A5:3 F5:1 | D5:1.5 F5:1.5 Bb5:1 | A5:1.5 C6:1.5 A5:1 | G5:1.5 Bb5:1.5 G5:1 | E5:2 C#5:2",
}


@track("music.battle", lufs=-18, q=2.5)
def f(r, v):
    s = Song("battle", 128, 4, 48)
    for sec in range(1, 7):
        ch = BATTLE[sec]
        for k, c in enumerate(ch):
            b = (sec - 1) * 8 + k
            bass, vs = voices_of(c)
            root = midi(bass)
            low = root if root >= 38 else root + 12
            quiet = sec == 4
            # running quavers in the low strings, accents 3+3+2
            for i in range(8):
                acc = i in (0, 3, 6)
                if quiet and not acc:
                    continue
                n = low if acc or i in (1, 4) else (low + 12 if i in (2, 5) else low + 7)
                if c == "Em7b5" and n == low + 7:
                    n = low + 6
                s.play("bow", b, i * 0.5, n, d=0.10, vel=0.95 if acc else 0.6, box="cello", players=2, att=0.010, rel=0.16, gain=(0.13 if acc else 0.075) * (0.8 if quiet else 1), pan=-0.25 if i % 2 else 0.1, human=0.004)
            s.play("bow", b, 0, low - 12 if low >= 41 else low, d=1.6, vel=0.6, box="bass", players=2, att=0.06, rel=0.25, sul=0.4, gain=0.12 if not quiet else 0.15, bus="low", human=0.002)
            # casks, skins, buckets, chain
            hits = [(0, 1.0), (1.5, 0.75), (3.0, 0.85)] if not quiet else [(0, 0.9), (0.5, 0.5)]
            for bt, g in hits:
                s.play("barrel", b, bt, vel=1, f=58 if bt == 0 else 66, gain=0.24 * g, bus="low", human=0.003)
            if not quiet:
                for bt, g in ((1.0, 0.5), (2.0, 0.8), (2.5, 0.35), (3.5, 0.6)):
                    s.play("frame", b, bt, vel=0.9, f=150, slap=0.7, gain=0.085 * g, pan=0.35, human=0.005)
                for i in range(8):
                    s.play("shaker", b, i * 0.5, vel=1, d=0.07, gain=0.030 if i % 2 else 0.018, pan=0.55, human=0.004)
                if sec in (2, 3, 5, 6):
                    for bt, n in ((0.5, "D3"), (1.5, "A3"), (2.0, "D3"), (3.0, "F3"), (3.5, "D3")):
                        s.play("slit", b, bt, n, vel=0.8, d=0.4, t60=0.18, gain=0.06, pan=-0.5, human=0.004)
            else:
                for bt, n in ((1.5, "D2"), (2.0, "D2"), (3.0, "A2"), (3.5, "F2")):
                    s.play("slit", b, bt, n, vel=0.8, d=0.8, t60=0.5, gain=0.10, pan=-0.3 + 0.15 * bt)
            if k % 4 == 0:
                s.play("tower", b, 0, "D3" if sec != 5 else "F3", vel=1, gain=0.13, pan=0.0, bus="far", bright=0.9)
            if k == 6 and sec in (1, 3, 6):
                s.play("tower", b, 0, "Bb3", vel=1, gain=0.06, pan=-0.4, bus="far")
            # harmony: reeds pushing on the off-beats, strings holding
            if sec in (3, 5):
                for bt in (0.5, 2.0, 3.5):
                    for i, n in enumerate(vs):
                        s.play("accordion", b, bt, n, d=0.16, vel=0.8, reeds=2, att=0.02, rel=0.07, gain=0.040, pan=0.4, bus="band", human=0.004)
            if sec in (2, 4, 5, 6):
                for i, n in enumerate(vs):
                    s.play("bow", b, 0, n, d=1.75, vel=0.6, box="viola", players=2, att=0.25, rel=0.35, sul=0.3, gain=0.045 if sec != 4 else 0.055, pan=(-0.45, 0.45, 0.2)[i], bus="hall", human=0.0)
            if quiet:
                for i, n in enumerate((vs[0], vs[2])):
                    s.play("choir", b, 0, n, d=1.7, vel=0.7, vowel="o", people=4, att=0.35, rel=0.6, gain=0.085, pan=(-0.5, 0.5)[i], bus="hall", human=0.0)
    for b, bt, d, n in line(BATTLE["horn"]):
        s.play("horn", 8 + b, bt, n, d=d * s.spb * 0.9, vel=0.85, att=0.06, rel=0.25, gain=0.115, pan=-0.2, bus="hall")
        s.play("horn", 8 + b, bt, midi(n) - 12, d=d * s.spb * 0.9, vel=0.7, att=0.07, rel=0.25, gain=0.07, pan=0.3, bus="hall")
    for b, bt, d, n in line(BATTLE["tune"]):
        for shift, g in ((0, 0.12), (-12, 0.085)):
            s.play("accordion", 16 + b, bt, midi(n) + shift, d=d * s.spb * 0.88, vel=0.9, reeds=3, spread=9, att=0.025, rel=0.08, swell_=0.1, gain=g, pan=0.12, bus="band")
    for b, bt, d, n in line(BATTLE["high"]):
        s.play("bow", 32 + b, bt, n, d=d * s.spb * 0.95, vel=0.9, box="viola", players=3, att=0.05, rel=0.2, gain=0.10, pan=-0.2, bus="hall")
        s.play("accordion", 32 + b, bt, n, d=d * s.spb * 0.9, vel=0.8, reeds=2, att=0.025, rel=0.08, gain=0.07, pan=0.3, bus="band")
        s.play("horn", 32 + b, bt, midi(n) - 12, d=d * s.spb * 0.9, vel=0.8, att=0.05, rel=0.2, gain=0.065, pan=0.0, bus="hall")
        if bt == 0:
            s.play("handbell", 32 + b, bt, midi(n) + 12, vel=1, gain=0.035, pan=-0.55, bus="hall")
    # the tide: a wave under every eight bars, breaking on the next downbeat
    bar_s = s.spb * 4
    for k in range(6):
        for c in (0, 1):
            q = rng("tide", k, c)
            d = bar_s * 5
            top = bar_s * 4
            x = air(d, lambda F, t: cut(F, 160 + 1900 * np.clip(t / top, 0, 1) ** 3 - 1500 * np.clip((t - top) / bar_s, 0, 1), 1) * rise(F, 50, 2), q, 2048) * pts(d, [(0, 0), (top * 0.6, 0.3), (top, 1), (d, 0)])
            s.put(norm(x), (k * 8 + 4) * bar_s, 0.11, -0.8 if c == 0 else 0.8, "near")
    return s.mixdown({"near": (1, 0.14, "hall"), "band": (0.95, 0.2, "hall"), "low": (1, 0.06, "hall"), "hall": (0.8, 0.4, "hall"), "far": (0.55, 0.7, "far")}, low=36, width=1.15, drive=0.8)


# ================================================================ STINGERS

@track("match.win", lufs=-14, q=4, loop=False, stream=False, dist=16)
def f(r, v):
    """Bb, C, and home in D major, with every bell in town."""
    s = Song("win", 100, 4, 3, loop=False, tail=2.4)
    plan = [(0, "Bb", 1.2), (0, "C", 1.2), (1, "D", 4.2)]
    for (b, c, d), bt in zip(plan, (0, 2, 0)):
        bass, vs = voices_of(c)
        s.play("bass_pizz", b, bt, bass, vel=1, gain=0.3, d=2.0, bus="low")
        s.play("barrel", b, bt, vel=1, gain=0.25 if c != "D" else 0.4, bus="low")
        for i, n in enumerate(vs):
            s.play("accordion", b, bt, n, d=d if c == "D" else 1.05, vel=0.85, reeds=3, att=0.04, rel=0.5 if c == "D" else 0.08, swell_=0.15, gain=0.10, pan=0.2, bus="band")
            s.play("bow", b, bt, n, d=d if c == "D" else 1.1, vel=0.8, box="viola", att=0.08, rel=0.6, gain=0.07, pan=-0.3 + 0.2 * i, bus="hall")
        s.play("horn", b, bt, midi(bass) + 12, d=d * 0.9 if c == "D" else 1.0, vel=0.85, att=0.06, rel=0.5, gain=0.11, pan=-0.1, bus="hall")
    for b, bt, d, n in line("D5:0.5 F5:0.5 Bb5:1 E5:0.5 G5:0.5 C6:1 | A5:1.5 D6:2.5"):
        s.play("accordion", b, bt, n, d=d * s.spb * 0.92 if n != "D6" else 3.2, vel=0.9, reeds=3, spread=9, att=0.02, rel=0.1 if n != "D6" else 0.6, gain=0.15, pan=0.05, bus="band")
    for i, n in enumerate(("D4", "A4", "D5", "F#5", "A5", "D6")):
        s.play("lute", 1, 0.06 * i, n, vel=0.9, d=2.4, gain=0.12, pan=-0.4 + 0.15 * i)
    for i in range(14):  # the peal: not quite together, as it should be
        n = ("D3", "A3", "D4", "F#4", "A4")[(i * 2) % 5]
        s.play("tower", 1, 0.42 * i + 0.02 * (i % 3), n, vel=1, gain=0.12 * (0.93 ** i), pan=(-0.6, 0.5, 0.0, 0.7, -0.3)[(i * 2) % 5], bus="far", bright=0.9, human=0.02)
    for i, n in enumerate(("A5", "D6", "F#6")):
        s.play("handbell", 1, 1.5 + 0.5 * i, n, vel=1, gain=0.06, pan=0.4 - 0.4 * i, bus="hall")
    y = s.mixdown({"near": (1, 0.25, "hall"), "band": (1, 0.25, "hall"), "low": (1, 0.08, "hall"), "hall": (0.8, 0.45, "hall"), "far": (0.7, 0.7, "far")}, low=36, width=1.15, drive=0.5)
    return fade(y, 0.001, 1.6)


@track("match.lose", lufs=-17, q=4, loop=False, stream=False, dist=16)
def f(r, v):
    """The bell goes under. The accordion runs out of air."""
    s = Song("lose", 66, 4, 2, loop=False, tail=2.2)
    toll = bell(146.8, 6.5, rng("drown"), 10, 1.0, 1.0, 0.1)
    c = sweep_curve([(0, 5000), (0.8, 1500), (3.5, 220), (6.5, 140)])
    s.put(norm(tvf(toll, lambda F, t: cut(F, c(t), 2))), 0.02, 0.26, 0, "far")
    s.play("barrel", 0, 0, vel=1, f=50, gain=0.25, bus="low")
    for b, bt, d, n in line("F4:1 E4:1 D4:1 C#4:1 | D4:2.6"):
        s.play("bow", b, bt, n, d=d * s.spb * 1.02, vel=0.75, box="cello", players=2, att=0.14, rel=0.5, vib=16, gain=0.17, pan=0.05, bus="hall")
    for b, bt, c_, d in ((0, 0, "Bbmaj7", 1.75), (0, 2, "Gm6", 0.85), (0, 3, "A7b9", 0.85), (1, 0, "Dm", 2.6)):
        bass, vs = voices_of(c_)
        for i, n in enumerate([midi(bass) + 12] + vs[:2]):
            s.play("bow", b, bt, n, d=d, vel=0.5, box="cello", att=0.2, rel=0.6, sul=0.6, gain=0.065, pan=(-0.3, 0.35, -0.1)[i], bus="hall")
        s.play("bass_pizz", b, bt, bass, vel=0.8, gain=0.2, bus="low")
    # one last chord whose pitch sags as the bellows empty
    d = 2.6
    for n, g in (("D3", 0.07), ("A3", 0.06), ("F4", 0.055)):
        x = I.accordion(n, d, rng("sag", n), 0.7, 2, 8, 0.12, 0.6, dark=0.4)
        t = tt(len(x) / SR)[:len(x)]
        warp = t - 0.045 * np.clip(t - 0.8, 0, None) ** 2 / 2.0
        s.put(np.interp(warp, t, x) * np.interp(t, [0, 0.8, 3.2], [1, 1, 0]), s.time(1, 0), g, 0.25, "band")
    q = rng("lastair")
    s.put(bubbles(3.0, [(0, 4), (0.8, 40), (3, 3)], q, 150, 800, 0.4), s.time(1, 0.6), 0.09, -0.2, "band")
    s.play("rub", 1, 1.2, "E5", d=1.7, vel=0.7, att=0.5, rel=1.4, gain=0.05, pan=-0.4, bus="hall")
    y = s.mixdown({"near": (1, 0.25, "hall"), "band": (0.9, 0.3, "hall"), "low": (1, 0.08, "hall"), "hall": (0.75, 0.5, "hall"), "far": (0.8, 0.6, "far")}, low=34, width=1.15, drive=0.3)
    return fade(y, 0.001, 1.8)
