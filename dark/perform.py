"""A piano piece written out for two hands and played as a pianist plays it.

compose.py arranges a tune over chords, its left hand from a pattern. A piece with a "perform" key is written
instead note by note, voice by voice (so no two passages need the same accompaniment), and this module plays it: the
tempo breathing with each phrase as long as the phrase is written, the top line sung over a much softer hand, bass
softest of all, chords spread by a few hundredths of a second, some rolled, small notes slipped in before the beat,
runs that start slowly, rush and settle, breaths, holds, a pedal changed just after each new harmony is struck.

    {"title": "...", "style": "nghe-si", "perform": {"seed": 3, "rubato": 1.0},
     "sections": [{"bars": 8, "beats": 3, "bpm": 56, "phrases": [4, 4], "dyn": "0:pp 5:p 8:pp",
                   "voices": {"S": "r:1 (G4,D5)G5:2 | ...", "T": "~C3+G3+D4:3 | _:3 | ...", "B": "..."}}]}

- voices: any names, each bar by bar (|), each bar's lengths adding up to its beats. A token is notes (C4 is
  middle C; + joins notes struck together), a colon and a length in beats (1.5, 1/3), then marks; r rests; _ holds
  the notes before it on. Before the notes: ~ rolls the chord slowly; (G4,D5) are small notes slipped in before the
  beat. <Eb3,Bb3,C4>:1 is a figure, its notes one after another in even shares of the length; {F6,Eb6,C6}:2 a run, its
  notes free within the length. Marks: ^ the phrase's high point (a hesitation before
  it, a little time on it), ' a breath after the note, ! a hold (each ! about a beat more), > leaned on, - lighter;
- roles: what each voice is: lead (the tune), inner (the chords), counter (a second tune), bass, bell (far, soft
  high notes). S is lead, A and T inner, B bass unless the section's roles say otherwise;
- phrases: how many bars each phrase lasts (the tempo and the touch arch over each);
- dyn: the loudness at bars from the section's start (ppp pp p mp mf f), moving evenly between them;
- bpm, or tempo ("0:72 6:78 9:66", at bars); rubato: how freely (1 as measured on good players); rit: [beats, by]
  the last beats slowing until each lasts that many times as long;
- voices named cello and viola are bowed, slurred and soft, behind the piano (the piece's "strings": {section name:
  {"cello": "..."}} adds them to a piece already written);
- weight: {"T": 6}, a voice touched so much harder in this section (velocity), where the chords carry it;
- pedal: the voices at whose notes the pedal is changed (the bass unless given); pedal_at: ["15.2"], bar.beat, places
  it is changed as well; roll_ms: how slowly ~ rolls.

Everything ends up in one MIDI file whose ticks are milliseconds, so what is written here is what is played.
"""

import math
import random
import re
from fractions import Fraction

# The tune's touch (velocity). On the user's reference it was 43-64, its loudest moments 71-77.
# The Salamander's layers: under 27 it drops 5 dB at once and turns dull, from 27 to 64 it grows 11 dB; above C6 it
# turns bright from 51 up. So the tune lives between 33 and 56, the chords under it between 27 and 45.
LEVELS = {"ppp": 32, "pp": 36, "p": 41, "mp": 46, "mf": 51, "f": 56, "ff": 64}
# How each role is touched against the tune, and how much of the tune's own swelling it follows. On the user's
# reference the top note of a chord was struck 14 harder than the notes inside it, and the bass 7 softer than those.
ROLES = {"lead": (0, 1.0), "counter": (-6, 0.7), "inner": (-11, 0.6), "bell": (-9, 0.5), "bass": (-12, 0.6)}
DEFAULT_ROLE = {"S": "lead", "A": "inner", "T": "inner", "B": "bass", "cello": "string", "viola": "string"}
GRID = 24  # the tempo is drawn this many times a beat
NOTE_CLASSES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
TOKEN = re.compile(r"(?P<grace>\([^)]*\))?(?P<roll>~)?(?P<notes>\{[^}]*\}|<[^>]*>|[^:]+):(?P<length>[\d./]+)(?P<marks>[\^'!>\-]*)")


def pitch(name: str) -> int:
    match = re.fullmatch(r"([A-G])([#b]?)(-?\d)", name.strip())
    if not match:
        raise ValueError(f"not a note: {name}")
    letter, accidental, octave = match.groups()
    return 12 * (int(octave) + 1) + NOTE_CLASSES[letter] + {"#": 1, "b": -1, "": 0}[accidental]


def curve(text: str, levels: dict = None) -> list:
    """"0:pp 5:p" as [(0.0, 31), (5.0, 38)]."""
    points = []
    for item in str(text).split():
        at, _, value = item.partition(":")
        points.append((float(at), float(levels[value]) if levels and value in levels else float(value)))
    return points


def at_curve(points: list, x: float) -> float:
    if x <= points[0][0]:
        return points[0][1]
    for (a, va), (b, vb) in zip(points, points[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return points[-1][1]


class Note:
    """One token: its notes, where it is written (beats from the start), how long, its marks."""

    def __init__(self, voice, role, section, start, length, pitches, marks="", grace=(), roll=False, run=False):
        self.voice, self.role, self.section, self.start, self.length = voice, role, section, start, length
        self.pitches, self.marks, self.grace, self.roll, self.run = pitches, marks, grace, roll, run
        self.end = start + length


class Performance:
    def __init__(self, score: dict):
        self.score, settings = score, score.get("perform") or {}
        self.settings = settings
        self.rng = random.Random(settings.get("seed", 3))
        self.notes, self.sections, self.strings = [], [], []
        at = Fraction(0)
        for number, section in enumerate(score["sections"]):
            beats, bars = section.get("beats", score.get("beats", 4)), section["bars"]
            info = {"start": float(at), "beats": beats, "bars": bars, "score": section, "number": number,
                    "dyn": curve(section.get("dyn", "0:p"), LEVELS),
                    "tempo": curve(section.get("tempo", f"0:{section.get('bpm', score.get('bpm', 70))}"))}
            phrases, begin = section.get("phrases", [bars]), float(at)
            if sum(phrases) != bars:
                raise ValueError(f"section {number}: phrases last {sum(phrases)} bars, not {bars}")
            info["phrases"] = []
            for length in phrases:
                info["phrases"].append((begin, begin + length * beats))
                begin += length * beats
            voices = section["voices"] | (score.get("strings") or {}).get(section.get("name"), {})
            for voice, text in voices.items():
                role = section.get("roles", {}).get(voice, DEFAULT_ROLE.get(voice, "inner"))
                self.read(voice, role, info, text, at, beats, bars, number)
            at += beats * bars
            info["end"] = float(at)
            self.sections.append(info)
        self.end = float(at)
        self.strings = [n for n in self.notes if n.role == "string"]  # the piano's playing does not know of them
        self.notes = [n for n in self.notes if n.role != "string"]
        self.notes.sort(key=lambda n: (n.start, min(n.pitches)))
        self.draw_time()

    def read(self, voice, role, info, text, at, beats, bars, number):
        written = text.split("|")
        if len(written) != bars:
            raise ValueError(f"section {number}, voice {voice}: {len(written)} bars, not {bars}")
        last = None
        for index, bar in enumerate(written):
            begin = at + index * beats
            now = begin
            for word in bar.split():
                match = TOKEN.fullmatch(word)
                if not match:
                    raise ValueError(f"section {number}, voice {voice}, bar {index + 1}: cannot read {word}")
                length = Fraction(match["length"])
                what = match["notes"]
                if what == "_":  # the notes before, held on
                    if last is None:
                        raise ValueError(f"section {number}, voice {voice}, bar {index + 1}: nothing to hold")
                    last.length = float(Fraction(last.length).limit_denominator(960) + length)
                    last.end = last.start + last.length
                    last.marks += match["marks"]
                elif what.startswith("<"):
                    names = what.strip("<>").split(",")
                    share = length / len(names)
                    for k, name in enumerate(names):
                        last = Note(voice, role, info, float(now + k * share), float(share), [pitch(name)], match["marks"])
                        self.notes.append(last)
                elif what != "r":
                    run = what.startswith("{")
                    names = what.strip("{}").split("," if run else "+")
                    grace = [pitch(n) for n in match["grace"].strip("()").split(",")] if match["grace"] else []
                    last = Note(voice, role, info, float(now), float(length), [pitch(n) for n in names],
                                match["marks"], grace, bool(match["roll"]), run)
                    self.notes.append(last)
                now += length
            if now != begin + beats:
                raise ValueError(f"section {number}, voice {voice}, bar {index + 1}: {float(now - begin)} beats, not {beats}")

    # --- time -------------------------------------------------------------------------------------------------

    def section_at(self, beat: float) -> dict:
        return next((s for s in self.sections if s["start"] <= beat < s["end"]), self.sections[-1])

    def phrase_at(self, section: dict, beat: float) -> tuple:
        """(where in its phrase a beat falls, 0-1; the phrase's length in beats)."""
        for begin, end in section["phrases"]:
            if begin <= beat < end:
                return (beat - begin) / (end - begin), end - begin
        begin, end = section["phrases"][-1]
        return 1.0, end - begin

    def draw_time(self) -> None:
        """The seconds each twenty-fourth of a beat lasts, as a player keeps time: each phrase starting a touch
        slowly, moving on, and broadening at its end (rubato 1: 4 % and 11 % there); the waltz's second beat a hair
        early; the pulse never quite even (a slow drift and a beat-to-beat one, about 1.5 % each); a hesitation before
        a high point and a little time on it; breaths and holds where they are written; the section's rit."""
        cells = round(self.end * GRID)
        freedom = self.settings.get("rubato", 1.0)
        phase = [self.rng.uniform(0, 2 * math.pi) for _ in range(3)]
        wander, drift = 0.0, []
        for _ in range(int(self.end) + 2):
            wander = 0.65 * wander + self.rng.gauss(0, 0.011)
            drift.append(wander)
        seconds = []
        for cell in range(cells):
            beat = cell / GRID
            section = self.section_at(beat)
            free = freedom * section["score"].get("rubato", 1.0)
            bar_position = (beat - section["start"]) / section["beats"]
            place, length = self.phrase_at(section, beat)
            weight = min(1.0, 0.55 + length / 24)  # a short phrase bends less
            arch = 0.045 * max(0.0, 1 - place / 0.25) ** 2 + 0.12 * max(0.0, (place - 0.6) / 0.4) ** 2 - 0.022
            within = beat - section["start"] - section["beats"] * int(bar_position)
            lilt = {0: 0.010, 1: -0.016, 2: 0.006}.get(int(within), 0.0) if section["beats"] == 3 else 0.0
            slow = 0.009 * math.sin(2 * math.pi * beat / 23 + phase[0]) + 0.006 * math.sin(2 * math.pi * beat / 9.7 + phase[1])
            k = int(beat)
            uneven = drift[k] + (drift[k + 1] - drift[k]) * (beat - k)
            stretch = 1 + free * (arch * weight + lilt + slow + uneven)
            rit = section["score"].get("rit")
            if rit:
                left = section["end"] - beat
                if left < rit[0]:
                    stretch *= 1 + (rit[1] - 1) * (1 - left / rit[0]) ** 1.5
            seconds.append(60 / at_curve(section["tempo"], bar_position) / GRID * stretch)
        for note in self.notes:
            if note.role not in ("lead", "counter", "bell") and "!" not in note.marks:
                continue
            beat_seconds = 60 / at_curve(note.section["tempo"], (note.start - note.section["start"]) / note.section["beats"])
            free = freedom * note.section["score"].get("rubato", 1.0)
            first, last = round(note.start * GRID), round(note.end * GRID)
            if "^" in note.marks:
                for cell in range(max(0, first - GRID // 4), first):  # the hesitation before it
                    seconds[cell] += free * 0.09 * beat_seconds / (GRID // 4)
                for cell in range(first, min(last, first + GRID)):  # and time on it
                    seconds[cell] *= 1 + 0.10 * free
            holds = note.marks.count("!")
            if holds:
                span = range(max(first, last - GRID), last)
                for cell in span:
                    seconds[cell] += holds * 0.95 * beat_seconds / len(span)
            if "'" in note.marks:
                span = range(max(first, last - GRID // 3), last)
                for cell in span:
                    seconds[cell] += free * 0.20 * beat_seconds / len(span)
        self.clock = [0.35]  # a moment's quiet before the first note
        for s in seconds:
            self.clock.append(self.clock[-1] + s)

    def time(self, beat: float) -> float:
        """When a place in the score comes, in seconds."""
        x = beat * GRID
        k = min(int(x), len(self.clock) - 2)
        return self.clock[k] + (self.clock[k + 1] - self.clock[k]) * (x - k)

    # --- touch ------------------------------------------------------------------------------------------------

    def touch(self, note: Note, line: list) -> float:
        """How hard a token is struck (velocity) before chance: the written loudness, the role, the phrase's arch,
        the tune's shape (a higher note more, a passing one less, one struck while a long note still rings softer, as
        its sound has died away), the bar's beat."""
        section = note.section
        base = at_curve(section["dyn"], (note.start - section["start"]) / section["beats"])
        offset, follows = ROLES[note.role]
        offset = self.settings.get(note.role, offset)
        level = LEVELS["pp"] + (base - LEVELS["pp"]) * (0.4 + 0.6 * follows) if note.role != "lead" else base
        place, _ = self.phrase_at(section, note.start)
        arch = 1 - ((place - 0.58) / 0.6) ** 2
        velocity = level + offset + 3.5 * follows * (arch - 0.35)
        within = (note.start - section["start"]) % section["beats"]
        velocity += 1.0 if within == 0 else (-1.0 if within % 1 else 0.0)
        if note.role in ("lead", "counter") and len(line) > 1:
            middle = sum(max(n.pitches) for n in line) / len(line)
            velocity += max(-5, min(4.5, 0.36 * (max(note.pitches) - middle)))
            k = line.index(note)
            if note.length <= 0.5:
                velocity -= 2.5
            elif note.length >= 2:
                velocity += 1.5
            if k and line[k - 1].length >= 2 and line[k - 1].end >= note.start - 0.01 and note.length < 2:
                velocity -= 2.0
        velocity += 5 * note.marks.count(">") - 5 * note.marks.count("-") + 2 * note.marks.count("^")
        return velocity + section["score"].get("weight", {}).get(note.voice, 0)

    def play(self, part) -> None:
        """Every note onto the part, in milliseconds."""
        rng = self.rng
        lines = {}
        for note in self.notes:
            place = (note.voice, note.section["number"], next((k for k, (a, b) in enumerate(note.section["phrases"])
                                                               if a <= note.start < b), 0))
            lines.setdefault(place, []).append(note)
        voices = {}
        for note in self.notes:
            voices.setdefault(note.voice, []).append(note)
        together = {}
        for note in self.notes:
            together.setdefault(round(note.start, 3), []).append(note)
        sway = {voice: 0.0 for voice in voices}  # a voice's touch wanders, it does not jump about
        for note in self.notes:
            place = (note.voice, note.section["number"], next((k for k, (a, b) in enumerate(note.section["phrases"])
                                                               if a <= note.start < b), 0))
            line = lines[place]
            sway[note.voice] = 0.55 * sway[note.voice] + rng.gauss(0, 1.5)
            velocity = self.touch(note, line) + sway[note.voice]
            now = self.time(note.start)
            others = together[round(note.start, 3)]
            with_lead = any(o.role == "lead" for o in others if o is not note)
            if note.role == "lead":
                now += rng.gauss(0.002, 0.005) + (rng.uniform(0.03, 0.055) if "^" in note.marks and len(others) > 1 else 0)
            elif note.role == "bass":
                now += (-abs(rng.gauss(0.014, 0.008)) if with_lead else rng.gauss(0, 0.007))
            else:
                now += abs(rng.gauss(0.010, 0.007)) if with_lead else rng.gauss(0.002, 0.008)
            follow = voices[note.voice]
            k = follow.index(note)
            after = follow[k + 1] if k + 1 < len(follow) else None
            until = self.time(note.end)
            joined = after is not None and abs(after.start - note.end) < 0.01
            if "'" in note.marks:
                until -= 0.10 + rng.uniform(0, 0.05)
            elif joined:
                until += rng.uniform(0.03, 0.09)  # each note into the next
            if note.run:
                self.run(note, part, now, until, velocity)
                continue
            for j, small in enumerate(note.grace):
                left = len(note.grace) - j
                pace = self.settings.get("grace_ms", 88) / 1000
                start = now - sum(pace + 0.012 * i for i in range(left)) + rng.gauss(0, 0.006)
                self.strike(part, start, small, velocity - 11 + 2.5 * j + rng.gauss(0, 1.2), now + 0.12 - start)
            chord = sorted(note.pitches)
            step = self.settings.get("roll_ms", 62) / 1000
            step = note.section["score"].get("roll_ms", 1000 * step) / 1000
            spread = step * (len(chord) - 1)
            for j, n in enumerate(chord):
                if note.roll:
                    start = now - 0.45 * spread + step * j * (1 + 0.12 * (len(chord) / 2 - j) / len(chord)) + rng.gauss(0, 0.006)
                else:
                    start = now + (0.0 if j == len(chord) - 1 and note.role == "lead" else
                                   rng.uniform(0.0, 0.011) * (len(chord) - j - (note.role != "lead")))
                own = velocity + rng.gauss(0, 1.1)
                if note.role == "lead" and j < len(chord) - 1:  # under the tune in the same hand
                    own -= 9
                elif note.role in ("inner", "bell") and len(chord) > 1:
                    own += 1.5 * (j == len(chord) - 1) - 0.7 * (j == 0)
                if note.roll:
                    own += 1.2 * j / max(1, len(chord) - 1)
                self.strike(part, start, n, own, until - start)
        self.pedal(part)

    def run(self, note: Note, part, now: float, until: float, velocity: float) -> None:
        """A run: its first notes lingered on, the middle rushing, the last settling; a falling run fading as it
        falls, a rising one growing a little; every third or fourth note leaned on."""
        n = len(note.pitches)
        weights = [1 + 1.1 * math.exp(-i / 1.3) + 1.3 * math.exp(-(n - 1 - i) / 1.6) for i in range(n)]
        total, at = sum(weights), now
        falling = note.pitches[-1] < note.pitches[0]
        for i, (p, w) in enumerate(zip(note.pitches, weights)):
            x = i / max(1, n - 1)
            own = velocity + (-11 * x if falling else 4 * x - 3) + (1.8 if i % 4 == 0 else 0) + self.rng.gauss(0, 1.3)
            span = (until - now) * w / total
            self.strike(part, at + self.rng.gauss(0, 0.004), p, own, span + 0.12)
            at += span

    def strike(self, part, start: float, note: int, velocity: float, length: float) -> None:
        """One key (one still down is let go just before it is struck again: arrange.write_part)."""
        velocity = min(velocity, 50 - 0.4 * (note - 84)) if note >= 84 else velocity  # the top keys stay round
        part.add(1000 * start, note, max(self.settings.get("softest", 27), velocity), 1000 * max(0.09, length))

    def bow(self, notes: list, part) -> None:
        """A bowed line behind the piano, slurred: each note begins a little before its beat, since it only swells in,
        and holds into the next (90-160 ms), swelling to its middle and easing off (expression); the line as a whole
        follows the piano's written loudness."""
        rng = random.Random(self.settings.get("seed", 3) * 101 + len(notes))
        for k, note in enumerate(notes):
            section = note.section
            start = self.time(note.start) - rng.uniform(0.05, 0.11)
            after = notes[k + 1] if k + 1 < len(notes) else None
            joined = after is not None and abs(after.start - note.end) < 0.01
            stop = self.time(note.end) + (rng.uniform(0.09, 0.16) if joined else -rng.uniform(0.05, 0.15))
            base = at_curve(section["dyn"], (note.start - section["start"]) / section["beats"])
            low, high = 62 + 0.6 * (base - LEVELS["p"]), 92 + 0.9 * (base - LEVELS["p"])
            for step in range(int((stop - start) / 0.05) + 1):
                x = min(1.0, step * 0.05 / (stop - start))
                shape = math.sin(math.pi * min(1.0, 0.12 + 0.88 * x)) ** 0.7
                part.expression.append((round(1000 * (start + 0.05 * step)), round(max(1, min(127, low + (high - low) * shape)))))
            for p in note.pitches:
                part.add(1000 * start, p, 58 + rng.gauss(0, 2), 1000 * (stop - start))

    def pedal(self, part) -> None:
        """The pedal, as players change it: down through a harmony, let up just as the next is struck (10-45 ms after
        its first note) and pressed again once it has cleared (130-190 ms after), so the new bass is caught and the
        old one gone; up for a moment at a breath in the whole texture."""
        changes = []
        for section in self.sections:
            wanted = section["score"].get("pedal")
            names = wanted.split() if isinstance(wanted, str) else None
            starts = set()
            for note in self.notes:
                if note.section is not section:
                    continue
                if (note.voice in names) if names else note.role == "bass":
                    starts.add(round(note.start, 3))
            for extra in section["score"].get("pedal_at", []):  # (bar.beat from 1): changed there too
                bar, _, beat = str(extra).partition(".")
                starts.add(round(section["start"] + (int(bar) - 1) * section["beats"] + float(beat or 1) - 1, 3))
            changes += sorted(starts)
        clears = self.clears(sorted(set(changes)))
        first = True
        for start in sorted(set(changes) | set(clears)):
            now = self.time(start)
            early = min([0.0] + [-0.45 * n.section["score"].get("roll_ms", self.settings.get("roll_ms", 62)) / 1000
                                 * (len(n.pitches) - 1) for n in self.notes if n.roll and abs(n.start - start) < 0.01])
            up, down = now + early + self.rng.uniform(0.010, 0.045), now + self.rng.uniform(0.13, 0.19)
            if first:
                part.pedal.append((round(1000 * max(0.0, now + 0.02)), 127))
                first = False
                continue
            part.pedal += [(round(1000 * up), 0), (round(1000 * down), 127)]
        part.pedal.append((round(1000 * (self.time(self.end) + self.settings.get("ring", 5.0))), 0))

    def clears(self, changes: list) -> list:
        """Where the pedal is cleared between its changes: a note coming in a semitone (or a minor ninth) from one
        whose key is already up but which the pedal still holds, both to sound half a beat or more; the hand keeps
        its bass and chord down through it, so only the old note goes."""
        places, ringing, k = [], [], 0
        for note in sorted(self.notes, key=lambda n: n.start):
            if note.run:
                continue
            while k < len(changes) and changes[k] <= note.start + 0.001:
                ringing = [n for n in ringing if n.end > changes[k] + 0.001]
                k += 1
            if places and places[-1] > note.start + 0.001:
                continue
            rub = [n for n in ringing if n.end <= note.start + 0.001
                   and any(abs(a - b) in (1, 13) for a in n.pitches for b in note.pitches)]
            if rub and note.length >= 0.5 and note.start not in places:
                places.append(note.start)
                ringing = [n for n in ringing if n.end > note.start + 0.001]
            ringing.append(note)
        return places


def play(score: dict, part) -> Performance:
    """The piece played onto a part (its ticks milliseconds: write it at 125 beats a minute, 480 ticks a beat)."""
    performance = Performance(score)
    performance.play(part)
    ring = performance.settings.get("ring", 5.0)
    end = 1000 * (performance.time(performance.end) + ring)
    last = max(n.end for n in performance.notes)
    final = {p for n in performance.notes if n.end >= last - 0.01 for p in n.pitches}
    held = []
    for start, note, velocity, length in part.notes:  # the last chord rings on
        if note in final and start + length >= 1000 * performance.time(last) - 400:
            length = int(end - start)
        held.append((start, note, velocity, length))
    part.notes = held
    return performance
