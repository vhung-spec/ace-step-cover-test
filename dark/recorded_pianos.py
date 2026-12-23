"""Real uprights, recorded note by note, made ready to be played softly:

    python dark/recorded_pianos.py <arrangements> <libs>

builds, in <libs>/recorded, every piano the arrangements' mix sheets name in
the library "recorded" (<name>.sfz and its samples), for the keys the pieces
play. Their recordings are fetched here, never kept in this repository:

- yamaha-upright: VCSL's Yamaha (Versilian Studios, CC0): two notes an
  octave, each struck six times, from barely touched to hard;
- meta-upright: Meta Open Sound's Meta Piano 1.0.1, "felt-damped upright
  piano" (CC0): all 88 keys at four strengths;
- fuchs-upright: a Fuchs & Moehr upright with a strip of felt before its
  strings, by Tom Guder (public domain, by the author's own word at
  polyphone.io): all 88 keys at two strengths.

What is done to them, and no more (no strike is softened, and on the whole the
highs are taken down, not up):

- a touch is answered by the recording struck about as hard. How hard each
  was struck is read from how loud it is (the keyboard's own trend taken
  out); a touch asks for a strength that rises as the note's loudness does
  (v squared: 12 dB from 25 to 51), and the nearest recording plays, unless
  it is far duller or brighter than the keys around. So a
  firmer touch is brighter because the piano was, not because of a filter;
- neighbours agree: each recording's loudness is made exact, and one brighter
  than the piano as a whole is at that key and strength is brought down
  toward it (a high shelf, at most `nudge` dB); a duller one is only helped by
  2 dB, a firmer strike chosen instead. Where a library has no gentle enough strike
  (the Yamaha has none between very soft and rather firm), the hammer's
  noise above 5 kHz is rounded by a low-pass as the touch gets softer (tame);
- the two microphones agree better: spaced microphones hear many partials the
  opposite way round, and on one small speaker those notes nearly vanish; the
  right side is turned, partial by partial, part of the way to the left's
  phase, each side's own strengths and decay kept;
- each sample starts 4 ms before its strike, eased in over 3 ms (before the
  strike, so the strike is as recorded), at the mixer's rate; what lies more
  than an octave under a note (up to 110 Hz) is cut: the case's own thud, 20-60
  Hz, nearly as loud as a softly struck high note; steady hiss is
  let down 12 dB once a note's highs have died into it, never cut away: a
  piano with silence behind it sounds made, not recorded.

The Fuchs & Moehr was recorded in a garden hut, each key tuned a little
differently (-40 to +20 cents), some 3-7 dB louder than their neighbours or
dying twice as fast: its keys are also tuned, and their colour and ring
brought near what the keys around do.
"""

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, find_peaks, get_window, lfilter, resample_poly, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fetch_samples import clean_hiss, fetch_library  # noqa: E402

RATE = 44100
NAMES = ("C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B")
HELP = 2.0  # the most a dull sample's highs are lifted (dB)
EVEN = 2.5  # what being too dull or too bright for its neighbours costs a take (a dB), against being struck too softly or
# too hard for the touch (1 a dB): at 0.8 one note in ten of the piece was 6 dB duller than the keys around it (Yamaha)
LEVEL = -24.0  # the loudness (dB) every sample is written at: its first second, as loudness meters hear it
UNDAMPED = 89  # F6 up: no dampers
PARTIALS = 12

YAMAHA = "Chordophones/Zithers/Upright Piano, Yamaha.sfz"
META = ("https://github.com/facebookincubator/Meta-open-sound/releases/download/meta-piano-v1.0.1/"
        "meta-open-sound-meta-piano-wav.zip", "c477e7e538c78a8fdfab16b3604d7df91ce5500d1b6a6cfee292cab88d68931d")
# The author's own files, trimmed, as the CueHarbor project keeps them, at one commit.
FUCHS = ("https://huggingface.co/datasets/cueharbor/starter-instruments/resolve/"
         "0b2c26e132a14c4e593201b4e6705483f7d1eb89/felt-piano/samples/")

# low: the strength (dB, as recorded, against the keyboard's trend) touch 25 asks for; nudge: the most a shelf may take
# from a bright sample (dB); tame: the hammer's noise (5-10 kHz over the strike, dB against the note) allowed at touches 25
# and 51, and the lowest corner of the low-pass that sees to it (Hz); phase: how far the right side is turned (1:
# fully); hush: how far steady hiss is let down (dB); release: the dampers (s).
PIANOS = {
    "yamaha-upright": {"low": -15.0, "nudge": 7.0, "tame": (-62.0, -50.0, 2800.0), "phase": 0.3, "hush": 0.0,
                       "release": 0.5},
    "meta-upright": {"low": -3.0, "nudge": 4.0, "tame": None, "phase": 0.3, "hush": 12.0, "release": 0.6},
}


# --- one recorded note, measured ------------------------------------------------------------------------------------

def hertz(key: float) -> float:
    return 440 * 2 ** ((key - 69) / 12)


def load(path: Path) -> tuple[np.ndarray, int]:
    """A sample (2 x n) from 4 ms before its strike (30 dB under its loudest 5 ms), eased in over 3 ms."""
    audio, rate = sf.read(path, always_2d=True, dtype="float64")
    if audio.shape[1] == 1:
        audio = np.repeat(audio, 2, axis=1)
    audio = audio - audio[-rate // 2:].mean(axis=0)
    power = np.convolve((audio ** 2).sum(axis=1), np.ones(rate // 200), "same")
    strike = int(np.argmax(power > power[: int(0.8 * rate)].max() * 1e-3))
    audio = audio[max(0, strike - int(0.004 * rate)):]
    ease = int(0.003 * rate)
    audio[:ease] *= np.linspace(0, 1, ease)[:, None]
    return audio.T, rate


def heard(audio: np.ndarray, rate: int) -> np.ndarray:
    """A note as loudness meters hear it (ITU-R BS.1770's K-weighting)."""
    def biquad(kind, freq, q, db=0.0):
        a, w = 10 ** (db / 40), 2 * np.pi * freq / rate
        cos, alpha = np.cos(w), np.sin(w) / (2 * q)
        if kind == "shelf":
            r = 2 * np.sqrt(a) * alpha
            b = a * np.array([(a + 1) + (a - 1) * cos + r, -2 * ((a - 1) + (a + 1) * cos), (a + 1) + (a - 1) * cos - r])
            d = np.array([(a + 1) - (a - 1) * cos + r, 2 * ((a - 1) - (a + 1) * cos), (a + 1) - (a - 1) * cos - r])
        else:
            b, d = np.array([1 + cos, -2 * (1 + cos), 1 + cos]) / 2, np.array([1 + alpha, -2 * cos, 1 - alpha])
        return b / d[0], d / d[0]
    audio = lfilter(*biquad("shelf", 1500.0, 0.7071, 4.0), audio, axis=-1)
    return lfilter(*biquad("highpass", 38.0, 0.5), audio, axis=-1)


def loudness(audio: np.ndarray, rate: int) -> float:
    """How loud its first second is (dB)."""
    return float(10 * np.log10((heard(audio[:, : rate], rate) ** 2).mean() * 2 + 1e-14))


def tuning(audio: np.ndarray, rate: int, key: int) -> tuple[float, float]:
    """How sharp the key is (cents): each partial's lines (its strings') averaged by their energy, then a stiff
    string's stretch fitted; the first partial's pitch, and the stretch."""
    n = min(audio.shape[1], int((3.0 if key < 84 else 1.2) * rate))
    part = audio[:, int(0.05 * rate): n] * get_window(("kaiser", 8), n - int(0.05 * rate))
    size = 1 << int(np.ceil(np.log2(part.shape[1] * 4)))
    spectrum = np.sqrt((np.abs(np.fft.rfft(part, size, axis=1)) ** 2).sum(axis=0))
    step, at, off, weight = rate / size, [], [], []
    for p in range(1, 11 if key < 72 else 5):
        guess = p * hertz(key) * (1 + 0.0002 * p * p)
        low, high = int(guess * 2 ** (-60 / 1200) / step), int(guess * 2 ** (70 / 1200) / step) + 2
        if high >= len(spectrum):
            break
        band = spectrum[low:high]
        lines, _ = find_peaks(band, height=band.max() * 0.3)
        if not len(lines):
            continue
        energy = band[lines] ** 2
        cents = 1200 * np.log2((low + lines) * step / (p * hertz(key)))
        near = np.abs(cents - cents[np.argmax(energy)]) < 20
        at.append(p), off.append(float(np.average(cents[near], weights=energy[near]))), weight.append(band.max())
    at, off, weight = np.array(at, float), np.array(off), np.sqrt(np.array(weight) / max(weight))
    if len(at) < 3:
        return float(np.average(off, weights=weight)), 0.0
    keep = np.ones(len(at), bool)
    for _ in range(3):  # partials out of line with the rest are left out
        a = np.stack([np.ones(len(at)), at ** 2], axis=1) * weight[:, None]
        fit, *_ = np.linalg.lstsq(a[keep], (off * weight)[keep], rcond=None)
        rest = np.abs(off - fit[0] - fit[1] * at ** 2)
        if (rest < max(6.0, 2.5 * np.median(rest))).sum() < 3:
            break
        keep = rest < max(6.0, 2.5 * np.median(rest))
    return float(fit[0] + fit[1]), float(fit[1])


def partials(audio: np.ndarray, rate: int, key: int, cents: float, stretch: float) -> tuple:
    """Each partial's frequency, level (dB, both sides' energy, over the first second) and how far the right side's
    phase is from the left's."""
    n = min(audio.shape[1], int(1.05 * rate))
    part = audio[:, int(0.01 * rate): n] * np.hanning(n - int(0.01 * rate))
    spectra = np.fft.rfft(part, 2 * part.shape[1], axis=1)
    step, freqs, levels, turns = rate / (2 * part.shape[1]), [], [], []
    for p in range(1, PARTIALS + 1):
        freq = p * hertz(key) * 2 ** ((cents + stretch * (p * p - 1)) / 1200)
        if freq > min(9000, 0.45 * rate):
            break
        half = max(4, int(freq * 0.03 / step))
        low = max(1, int(freq / step) - half)
        left, right = spectra[:, low: int(freq / step) + half + 1]
        freqs.append(freq)
        levels.append(10 * np.log10((np.abs(left) ** 2 + np.abs(right) ** 2).sum() / part.shape[1] ** 2 + 1e-20))
        turns.append(float(np.angle((left * np.conj(right)).sum())))
    return np.array(freqs), np.array(levels), np.array(turns)


def in_phase(audio: np.ndarray, rate: int, freqs: np.ndarray, turns: np.ndarray) -> np.ndarray:
    """The right side turned by `turns` at every partial, smoothly in between, its strengths untouched."""
    path = np.concatenate([[turns[0]], turns[0] + np.cumsum((np.diff(turns) + np.pi) % (2 * np.pi) - np.pi)])
    n = audio.shape[1] + rate // 10
    grid = np.fft.rfftfreq(n, 1 / rate)
    turned = np.fft.irfft(np.fft.rfft(audio[1], n) * np.exp(1j * np.interp(grid, freqs, path)), n)
    return np.stack([audio[0], turned[: audio.shape[1]]])


def balance(key: int) -> float:
    """How loud each key is, struck alike (dB against D4): the bass a little fuller, the top softer, as the Salamander
    grand's own samples and the piece as the user approved it (V2B) have it."""
    return 0.16 * (62 - key) if key < 62 else -0.015 * (key - 62) ** 2


def finished(audio: np.ndarray, rate: int, key: int, cents: float, hush: float) -> np.ndarray:
    """Without the case's thud under it, at the mixer's rate, `cents` flatter, its steady hiss let down, at LEVEL."""
    audio = sosfilt(butter(2, float(np.clip(hertz(key) / 2, 30, 110)), "high", fs=rate, output="sos"), audio, axis=-1)
    ratio = Fraction(RATE / rate * 2 ** (cents / 1200)).limit_denominator(1200)
    if ratio != 1:
        audio = resample_poly(audio, ratio.numerator, ratio.denominator, axis=1, window=("kaiser", 10.0))
    if hush:
        audio = clean_hiss(audio.T, RATE, most_db=hush).T
    return audio * 10 ** ((LEVEL - loudness(audio, RATE)) / 20)


# --- pianos with several strengths a key: a touch is answered by the recording struck about as hard -----------------

def study(take: dict) -> dict:
    """A take with how loud it is, how bright (1.5-5 kHz against the whole, dB, its first second), its hammer's noise
    (5-10 kHz over the first 60 ms, against its loudness) and its partials' phases."""
    audio, rate = load(take["path"])
    loud = loudness(audio, rate)
    cents, stretch = tuning(audio, rate, take["key"])
    freqs, _, turns = partials(audio, rate, take["key"], cents, stretch)
    n = min(rate, audio.shape[1])
    power = (np.abs(np.fft.rfft(audio[:, :n] * np.hanning(n))) ** 2).sum(axis=0)
    at = np.fft.rfftfreq(n, 1 / rate)
    bright = 10 * np.log10(power[(at >= 1500) & (at <= 5000)].sum() / power[at > 30].sum() + 1e-12)
    strike = sosfilt(butter(4, [5000, 10000], "band", fs=rate, output="sos"), audio[:, : int(0.06 * rate)], axis=-1)
    return take | {"loud": loud, "bright": float(bright), "freqs": freqs, "turns": turns,
                   "hammer": float(10 * np.log10((strike ** 2).mean() * 2 + 1e-14) - loud)}


class Touch:
    """Which take answers a touch, and how it is nudged."""

    def __init__(self, takes: list, settings: dict):
        self.settings, self.takes = settings, {}
        for take in takes:
            self.takes.setdefault(take["key"], []).append(take)
        keys, loud, bright = (np.array([t[k] for t in takes], float) for k in ("key", "loud", "bright"))
        middle = (keys >= 36) & (keys <= 88)
        self.trend = np.polyfit(self.place(keys[middle]), loud[middle], 2)  # how loud the keyboard was recorded
        strength = loud - np.polyval(self.trend, self.place(keys))
        weight = np.ones(middle.sum())
        for _ in range(8):  # how bright the piano is at each key and strength, odd takes counting less
            terms = self.terms(self.place(keys[middle]), strength[middle])
            self.fit, *_ = np.linalg.lstsq(terms * weight[:, None], bright[middle] * weight, rcond=None)
            weight = 1 / np.sqrt(1 + ((bright[middle] - terms @ self.fit) / 4) ** 2)

    @staticmethod
    def place(key):
        return (key - 62) / 24

    @staticmethod
    def terms(place, strength):
        return np.stack([np.ones_like(place), place, place ** 2, strength, strength ** 2, place * strength], axis=-1)

    def answer(self, key: int, touch: int) -> tuple:
        """The take, its shelf (dB) and its low-pass (Hz, or none)."""
        s = self.settings
        wanted = s["low"] + 40 * np.log10(touch / 25)
        near = min((k for k, t in self.takes.items() if t[0]["low"] <= key <= t[0]["high"]), key=lambda k: abs(k - key))
        bright = float(self.terms(np.array(self.place(key)), np.array(wanted)) @ self.fit)
        level = np.polyval(self.trend, self.place(near))
        take = min(self.takes[near], key=lambda t: abs(t["loud"] - level - wanted) + (6 if t["loud"] < -44 else 0)
                   + EVEN * max(0.0, bright - t["bright"] - HELP, t["bright"] - bright - s["nudge"]))
        corner = None
        if s["tame"]:
            soft, firm, lowest = s["tame"]
            over = take["hammer"] - soft - (firm - soft) * np.log2(touch / 25) / np.log2(51 / 25)
            if over > 1:
                corner = max(lowest, 6000 / (10 ** (over / 10) - 1) ** 0.25)
        return take, float(np.clip(bright - take["bright"], -s["nudge"], HELP)), corner

    def zones(self, key: int) -> list:
        """The touches 1-127 as zones: (lowest, highest, take, shelf, corner), a new one when the take changes or its
        nudge has moved 1 dB (its corner 12 %)."""
        out = []
        for touch in range(1, 128):
            take, shelf, corner = self.answer(key, touch)
            if out and out[-1][0][2] is take and abs(shelf - out[-1][0][3]) <= 1 and \
                    abs(np.log((corner or 2e4) / (out[-1][0][4] or 2e4))) <= 0.12:
                out[-1].append((touch, touch, take, shelf, corner))
            else:
                out.append([(touch, touch, take, shelf, corner)])
        return [(z[0][0], z[-1][0], z[0][2], *z[len(z) // 2][3:]) for z in out]


def write_take(job: tuple) -> float:
    take, settings, to = job
    audio, rate = load(take["path"])
    audio = in_phase(audio, rate, take["freqs"], settings["phase"] * take["turns"])
    audio = finished(audio[:, : 16 * rate], rate, take["key"], 0.0, settings["hush"])
    sf.write(to, audio.T, RATE, subtype="PCM_24")
    return float(np.abs(audio).max())


def build(name: str, takes: list, out: Path, keys: list, about: str) -> Path:
    settings = PIANOS[name]
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor() as pool:
        piano = Touch(list(pool.map(study, takes, chunksize=4)), settings)
        zones = {key: piano.zones(key) for key in keys}
        used = {t["path"]: t for z in zones.values() for _, _, t, _, _ in z}
        files = {path: folder / f"{Path(path).stem}.wav" for path in used}
        peak = max(pool.map(write_take, [(t, settings, files[p]) for p, t in used.items()], chunksize=2))
    lines = [f"// {about}; made ready by dark/recorded_pianos.py", "<global>", f"ampeg_release={settings['release']}",
             "note_polyphony=1", "off_mode=normal", "eq1_type=hshelf eq1_freq=1500 eq1_bw=2"]
    for key, parts in zones.items():
        for low, high, take, shelf, corner in parts:
            lines.append(f"<region> sample={name}/{files[take['path']].name} lokey={key} hikey={key} "
                         f"pitch_keycenter={take['key']} lovel={low} hivel={high} volume={balance(key):.2f}"
                         + (f" tune={take['tune']:g}" if take["tune"] else "")
                         + (f" eq1_gain={shelf:.2f}" if abs(shelf) >= 0.05 else "")
                         + (f" fil_type=lpf_2p cutoff={corner:.0f}" if corner and corner < 15000 else "")
                         + (" ampeg_release=4" if key >= UNDAMPED else ""))
    sfz = out / f"{name}.sfz"
    sfz.write_text("\n".join(lines) + "\n")
    print(f"{name}: {len(keys)} keys, {len(used)} of {len(takes)} recordings, {len(lines) - 6} zones, peaks up to "
          f"{20 * np.log10(peak):.1f} dBFS", flush=True)
    return sfz


def yamaha(libs: Path, out: Path, keys: list) -> Path:
    root = libs / "vcsl"
    if not (root / YAMAHA).exists():
        fetch_library("vcsl", {YAMAHA}, libs)
    text = re.sub(r"//[^\n]*", "", (root / YAMAHA).read_text(errors="replace"))
    takes = []
    for block in text.split("<region>")[1:]:
        op = {k: v.strip() for k, v in re.findall(r"^(\w+)=(.*)$", block, flags=re.M)}
        if "/Sustains/" in op["sample"]:
            takes.append({"path": str((root / YAMAHA).parent / op["sample"]), "key": int(op["pitch_keycenter"]),
                          "low": int(op["lokey"]), "high": int(op["hikey"]), "tune": float(op.get("tune", 0))})
    return build("yamaha-upright", takes, out, keys, "Yamaha upright, Versilian Community Sample Library, CC0")


def meta(libs: Path, out: Path, keys: list) -> Path:
    folder = libs / "meta-piano"
    if not folder.exists():
        url, digest = META
        package = libs / "meta-piano.zip"
        with urllib.request.urlopen(url, timeout=300) as answer, package.open("wb") as to:
            sha = hashlib.sha256()
            while block := answer.read(1 << 20):
                sha.update(block)
                to.write(block)
        if sha.hexdigest() != digest:
            raise ValueError(f"{url}: not the file expected ({sha.hexdigest()})")
        folder.mkdir()
        with zipfile.ZipFile(package) as z:
            for name in z.namelist():
                if re.fullmatch(r"INSPiano_Vel0\d_[A-G]s?\d_01\.wav", name):
                    z.extract(name, folder)
        package.unlink()
    takes = []
    for path in sorted(folder.glob("INSPiano_*.wav")):
        _, name, octave = re.fullmatch(r"INSPiano_Vel0(\d)_([A-G]s?)(\d)_01", path.stem).groups()
        key = NAMES.index(name) + 12 * (int(octave) + 1)
        takes.append({"path": str(path), "key": key, "low": key, "high": key, "tune": 0.0})
    return build("meta-upright", takes, out, keys, "Meta Piano 1.0.1 (felt-damped upright), Meta Open Sound, CC0")


# --- the Fuchs & Moehr: its rough edges evened ----------------------------------------------------------------------

KEYS = range(21, 109)
MEASURED = range(28, 101)  # the keys whose neighbours are asked: the very ends are left as they are
RECORDINGS = {"soft": 2, "firm": 3}  # their layer 1 is layer 2 through an equaliser, so it is not needed
TOP_SOFT = 63  # the highest touch the soft recording plays
FALL_AT = np.arange(0, 6.01, 0.05)  # where a note's loudness is followed (s after its strike)
COLOUR, MOST_LIFT, SING, HUSH = 0.7, 6.0, 0.88, 12.0  # how far a key's colour goes to its neighbours'; the most its ring
# is held up (dB), toward a course falling 12 % slower than the keys around do; its hiss let down (dB)


def fetch_fuchs(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)

    def one(name: str) -> int:
        to = folder / name
        if not to.exists():
            for attempt in range(5):
                try:
                    with urllib.request.urlopen(FUCHS + name, timeout=120) as answer:
                        to.with_suffix(".part").write_bytes(answer.read())
                    break
                except OSError:
                    if attempt == 4:
                        raise
                    time.sleep(2 ** attempt)
            to.with_suffix(".part").rename(to)
        return to.stat().st_size

    with ThreadPoolExecutor(8) as pool:
        size = sum(pool.map(one, [fuchs_name(k, t) for k in KEYS for t in RECORDINGS.values()]))
    print(f"fuchs-upright: {2 * len(KEYS)} samples, {size / 1e6:.0f} MB", flush=True)


def fuchs_name(key: int, layer: int) -> str:
    return f"{NAMES[key % 12]}{key // 12 - 1}_{key:03d}_v{layer}_rr1.wav"


def equalise(audio: np.ndarray, rate: int, freqs: np.ndarray, db: np.ndarray) -> np.ndarray:
    """A zero-phase equaliser through (Hz, dB) points, joined on a log-frequency scale, held beyond them."""
    n = audio.shape[-1] + rate // 10
    grid = np.log2(np.maximum(np.fft.rfftfreq(n, 1 / rate), 1))
    gain = 10 ** (np.interp(grid, np.log2(freqs), db) / 20)
    return np.fft.irfft(np.fft.rfft(audio, n, axis=-1) * gain, n, axis=-1)[..., : audio.shape[-1]]


def course(audio: np.ndarray, rate: int) -> np.ndarray:
    """A note's loudness (dB) at each of FALL_AT after its strike (80 ms windows)."""
    total = np.concatenate([[0.0], np.cumsum((heard(audio, rate) ** 2).sum(axis=0))])
    width = int(0.08 * rate)
    start = np.minimum((FALL_AT * rate).astype(int), audio.shape[1] - width - 1)
    return 10 * np.log10((total[start + width] - total[start]) / width + 1e-14)


def around(values: np.ndarray, width: float = 2.5) -> np.ndarray:
    """What the keys around have: a running median (9 keys), smoothed; missing values (nan) passed over."""
    n = len(values)
    middle = np.array([np.nanmedian(values[max(0, i - 4): i + 5]) if np.isfinite(values[max(0, i - 4): i + 5]).any()
                       else np.nan for i in range(n)])
    known = np.isfinite(middle)
    if known.sum() < 2:
        return middle
    filled = np.interp(np.arange(n), np.nonzero(known)[0], middle[known])
    return gaussian_filter1d(filled, width, mode="nearest")


def measure_fuchs(job: tuple) -> dict:
    path, key = job
    audio, rate = load(path)
    cents, stretch = tuning(audio, rate, key)
    freqs, levels, turns = partials(audio, rate, key, cents, stretch)
    return {"cents": cents, "freqs": freqs, "levels": levels, "turns": turns}


def fuchs_course(job: tuple) -> np.ndarray:
    path, found, colour = job
    audio, rate = load(path)
    return course(equalise(in_phase(audio, rate, found["freqs"], found["turns"]), rate, found["freqs"], colour), rate)


def write_fuchs(job: tuple) -> float:
    """One key, one recording, from the raw sample to its finished one."""
    path, key, found, colour, ring, to = job
    audio, rate = load(path)
    audio = equalise(in_phase(audio, rate, found["freqs"], found["turns"]), rate, found["freqs"], colour)
    # the two sides set where the keyboard has the note: low ones a little left, high ones a little right
    first = np.sqrt((heard(audio, rate)[:, : rate] ** 2).mean(axis=1))
    side = (float(np.clip((62 - key) * 0.06, -1.5, 1.5)) - 20 * np.log10(first[0] / first[1])) / 2
    audio *= 10 ** (np.array([[side], [-side]]) / 20)
    # its ring brought near the course the keys around share
    now = course(audio, rate)
    lift = gaussian_filter1d(np.clip(ring - now + now[:2].max(), -5, MOST_LIFT), 2.0, mode="nearest")
    lift[0] = 0.0
    audio *= 10 ** (np.interp(np.arange(audio.shape[1]) / rate, FALL_AT + 0.04, lift) / 20)
    # its octaves eased apart a little at both ends, as piano tuners do
    audio = finished(audio, rate, key, found["cents"] + 0.3 * max(0, 45 - key) - 0.35 * max(0, key - 76), HUSH)
    fade = int(3.0 * RATE)
    audio[:, -fade:] *= np.linspace(1, 0, fade) ** 2
    sf.write(to, audio.T, RATE, subtype="PCM_24")
    return float(np.abs(audio).max())


def fuchs(libs: Path, out: Path, keys: list) -> Path:
    raw, name = libs / "fuchs-raw", "fuchs-upright"
    fetch_fuchs(raw)
    (out / name).mkdir(parents=True, exist_ok=True)
    order = [(t, k) for t in RECORDINGS for k in KEYS]
    where = {(t, k): raw / fuchs_name(k, RECORDINGS[t]) for t, k in order}
    with ProcessPoolExecutor() as pool:
        found = dict(zip(order, pool.map(measure_fuchs, [(where[o], o[1]) for o in order], chunksize=4)))
        for k in KEYS:  # one piano, one tuning: both recordings of a key are asked
            both = [found[t, k] for t in RECORDINGS]
            if abs(both[0]["cents"] - both[1]["cents"]) < 8:
                both[0]["cents"] = both[1]["cents"] = float(np.mean([f["cents"] for f in both]))
        colours, rings = {}, {}
        for t in RECORDINGS:
            table = np.full((len(KEYS), PARTIALS), np.nan)
            for i, k in enumerate(KEYS):
                levels = found[t, k]["levels"]
                table[i, : len(levels)] = levels - 10 * np.log10((10 ** (levels / 10)).sum())
            smooth = np.stack([around(table[:, p]) for p in range(PARTIALS)], axis=1)
            for i, k in enumerate(KEYS):
                n = len(found[t, k]["levels"])
                wanted = np.clip(COLOUR * (smooth[i, :n] - table[i, :n]), -7, 7)
                colours[t, k] = wanted if k in MEASURED else 0 * wanted
        courses = dict(zip(order, pool.map(fuchs_course, [(where[o], found[o], colours[o]) for o in order], chunksize=4)))
        for t in RECORDINGS:
            table = np.stack([courses[t, k] - courses[t, k][:2].max() for k in KEYS])
            smooth = np.stack([around(table[:, j], 4.0) for j in range(table.shape[1])], axis=1) * SING
            for i, k in enumerate(KEYS):
                rings[t, k] = np.minimum.accumulate(smooth[i])
        peak = max(pool.map(write_fuchs, [(where[t, k], k, found[t, k], colours[t, k], rings[t, k],
                                           out / name / f"k{k:03d}_{t}.wav") for t in RECORDINGS for k in keys], chunksize=2))
    lines = ["// Fuchs & Moehr upright with felt, recorded by Tom Guder, public domain; tuned and evened by "
             "dark/recorded_pianos.py", "<global>", "ampeg_release=0.45", "note_polyphony=1", "off_mode=normal"]
    for t, (low, high) in {"soft": (1, TOP_SOFT), "firm": (TOP_SOFT + 1, 127)}.items():
        # within a recording a softer touch is darker: nothing changed at 45 (soft) and 95 (firm)
        lines += ["<group>", f"lovel={low} hivel={high}", "eq1_type=hshelf eq1_freq=1100 eq1_bw=2",
                  "eq1_gain=-7.1 eq1_vel2gain=20" if t == "soft" else "eq1_gain=-10.5 eq1_vel2gain=14"]
        lines += [f"<region> sample={name}/k{k:03d}_{t}.wav lokey={k} hikey={k} pitch_keycenter={k} volume={balance(k):.2f}"
                  + (" ampeg_release=4" if k >= UNDAMPED else "") for k in keys]
    sfz = out / f"{name}.sfz"
    sfz.write_text("\n".join(lines) + "\n")
    off = [f["cents"] for (t, k), f in found.items() if k in MEASURED]
    print(f"{name}: {len(keys)} keys at two strengths, tuned (they were {min(off):+.0f} to {max(off):+.0f} cents off), "
          f"peaks up to {20 * np.log10(peak):.1f} dBFS", flush=True)
    return sfz


MAKERS = {"yamaha-upright": yamaha, "meta-upright": meta, "fuchs-upright": fuchs}


def wanted(arrangements: Path) -> dict:
    """The keys the pieces play on each of these pianos."""
    keys = {}
    for sheet in arrangements.glob("*/mix.json"):
        for entry in json.loads(sheet.read_text())["parts"]:
            if entry["library"] == "recorded":
                midi = mido.MidiFile(sheet.parent / f"{entry['part']}.mid")
                keys.setdefault(Path(entry["sfz"]).stem, set()).update(m.note for m in midi if m.type == "note_on")
    return {name: sorted(k) for name, k in keys.items()}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("arrangements", type=Path)
    parser.add_argument("libs", type=Path)
    args = parser.parse_args()
    for name, keys in sorted(wanted(args.arrangements).items()):
        started = time.time()
        (args.libs / "recorded").mkdir(parents=True, exist_ok=True)
        MAKERS[name](args.libs, args.libs / "recorded", keys)
        print(f"  {time.time() - started:.0f} s", flush=True)


if __name__ == "__main__":
    main()
