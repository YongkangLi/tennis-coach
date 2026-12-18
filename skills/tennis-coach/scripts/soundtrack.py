"""Original, impact-timed instrumentals and local music beds for tennis reels.

All times are seconds in the *finished edit*, after slow motion and reordering.
The court and output WAVs are 48 kHz stereo signed 16-bit PCM. The music bed
uses a temporary disk-backed buffer (about 46 MB for two minutes). No samples,
model downloads or audio services are required.
"""
from bisect import bisect_left
from functools import lru_cache
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt


RATE = 48_000
TAU = 2 * np.pi
BLOCK = 2 * RATE
# Root notes and close voicings, in MIDI note numbers.
CHORDS = {
    "D": (26, (54, 57, 61, 64)),   # Dmaj9
    "F": (30, (52, 57, 61, 66)),   # F#m7
    "A": (33, (52, 57, 59, 61)),   # Aadd9
    "E": (28, (52, 56, 59, 66)),   # Eadd9
    "B": (35, (50, 54, 57, 61)),   # Bm9
}
FORM = "DDFE" "DDAE" "FFDE" "AABE" "BFDE" "FFDD" "AAEE" "FDAE"
MELODY = (
    [(0, 73), (.75, 71), (1.5, 69), (3.5, 64)],
    [(.5, 66), (2, 69), (3.5, 71)],
    [(0, 73), (1.5, 76), (3.5, 73)],
    [(0, 71), (1.5, 68), (2.5, 64)],
)


def _axis(length):
    return np.arange(round(length * RATE)) / RATE


def _unit(x):
    return (x / max(1e-9, np.abs(x).max())).astype("float32")


def _env(t, attack, hold, release):
    return -np.expm1(-t / attack) * np.exp(-np.maximum(t - hold, 0) / release)


@lru_cache(maxsize=1)
def _room():
    """Synthesize a small room impulse so the keys and clap share a space."""
    t = _axis(1.06)
    rng = np.random.default_rng(310)
    filt = butter(2, (540, 6000), btype="bandpass", fs=RATE, output="sos")
    ir = sosfilt(filt, rng.normal(size=len(t))) * _env(t, .025, 0, .16)
    ir[t < .019] = 0
    ir *= .24 / np.linalg.norm(ir)
    ir[round(.031 * RATE)] = .081
    ir[round(.057 * RATE)] = .068
    ir[0] = 1
    return ir


def _kit():
    """Short tuned kick, clap, hats and a quiet wood sound under contact."""
    rng = np.random.default_rng(472)
    t = _axis(.55)

    def noise(low, high):
        filt = butter(2, (low, high), btype="bandpass", fs=RATE, output="sos")
        n = sosfilt(filt, rng.normal(size=len(t)))
        return n / n.std()

    pitch = TAU * (50 * t + 2.95 * (1 - np.exp(-t / .02)))
    kick = np.tanh(1.7 * np.sin(pitch) * np.exp(-t / .114))
    kick *= _env(t, .0005, .18, .045)
    clap = sum(noise(930, 7300) * _env(np.maximum(t - d, 0), .0006, 0, r)
               for d, r in [(0, .008), (.012, .007), (.023, .036)])
    clap += 1.1 * np.sin(TAU * 192 * t) * _env(t, .002, 0, .048)
    hat = noise(6800, 14900) * _env(t, .001, .003, .025)
    open_hat = noise(6700, 13700) * _env(t, .003, .024, .067)
    tick = (np.sin(915 * TAU * t) + noise(800, 6500)) * _env(t, .0007, 0, .013)
    sweep = noise(4800, 13500) * _env(t, .004, .015, .121)
    clap = fftconvolve(np.tanh(clap), _room())
    return tuple(map(_unit, (kick, clap, hat, open_hat, tick, sweep)))


@lru_cache(maxsize=128)
def _tone(kind, note):
    """A small reusable palette of bass, pad, electric key and plucked notes."""
    t = _axis({"bass": .49, "pad": 2.7, "key": 1.5, "pluck": 1.05}[kind])
    w = TAU * 440 * 2 ** ((note - 69) / 12) * t
    if kind == "bass":
        y = np.sin(w) + .37 * np.sin(2 * w) + .24 * np.sin(3 * w)
        return _unit(np.tanh(1.36 * y) * _env(t, .004, .159, .044))
    if kind == "pad":
        y = sum(np.sin(w * detune + .12 * np.sin(3.7 * t))
                for detune in (.996, 1.001, 1.004))
        return _unit((y + .47 * np.sin(w * 2.001)) * _env(t, .152, 1.61, .18))
    bright = kind == "pluck"
    y = np.sin(w + .53 * np.sin(w * 2.002) * np.exp(-t / .12))
    y += .36 * np.sin(2.004 * w) * np.exp(-t / .31)
    if bright:
        for h in range(3, 10):
            y += np.sin(w * h * .998) / h * np.exp(-t * h * 2.2)
    y *= _env(t, .0018 if bright else .005, 0, .153 if bright else .236)
    return _unit(fftconvolve(y, _room()))


def _add(track, start, sound, level, pan=0):
    pos = round(start * RATE)
    first, last = max(0, pos), min(len(track), pos + len(sound))
    if first >= last:
        return
    part = sound[first - pos:last - pos] * level
    track[first:last, 0] += part * np.sqrt(1 - pan)
    track[first:last, 1] += part * np.sqrt(1 + pan)


def _clock(hits, duration):
    """Lock half-beat subdivisions to contacts without extreme tempo changes."""
    times = [hits[0] if hits else 0.]
    beats = [0.]
    period = 60 / 124
    for hit in hits[1:]:
        gap = hit - times[-1]
        steps = round(2 * gap / period) / 2
        # Very close taps can be accents without forcing a large tempo jump.
        if steps < 2 or not 115 <= steps * 60 / gap <= 134:
            continue
        times.append(hit)
        beats.append(beats[-1] + steps)
    # Start earlier on a long pre-roll, while keeping the first hit on beat one.
    lead = 4 * int(times[0] / (4 * period))
    beats = [-4., *(b + lead for b in beats),
             lead + beats[-1] + (duration - times[-1]) / period + 6]
    times = [times[0] - (4 + lead) * period, *times, duration + 6 * period]
    return lambda beat: float(np.interp(beat, beats, times))


def _compose(track, hits, kit):
    kick, clap, hat, open_hat, _, sweep = kit
    duration = len(track) / RATE
    clock = _clock(hits, duration)
    rng = np.random.default_rng(119)
    # Finish on the last meaningful racket accent when it is near the cut.
    ending = hits[-1] if hits and duration - 3.4 <= hits[-1] <= duration - .4 else None

    def play(b, sound, amount, pan=0):
        at = clock(b)
        if ending is None or at < ending - .07:
            _add(track, at, sound, amount, pan)

    for i, note in enumerate((57, 64, 69)):
        play(-2.5 + i * .75, _tone("pluck", note), .12, -.21)
    play(-1, sweep[::-1], .094)
    bar = 0
    while clock(bar * 4) < duration:
        b = bar * 4
        root, notes = CHORDS[FORM[bar % len(FORM)]]
        sparse = bar < 2 or bar % 16 in (12, 13)
        pickup = bar % 4 == 3
        # Slowly moving pad and syncopated electric piano chords.
        for i, n in enumerate(notes):
            pan = (-.34, .47, .24, -.55)[i]
            play(b, _tone("pad", n), .055, pan)
            for off in ((0, 2.5) if sparse else (.5, 2.5, 3.5)):
                play(b + off + .012 * i, _tone("key", n), .06, pan)
        bass_line = (0, .75, 1.5, 2, 2.75, 3.5) if bar % 2 == 0 else (0, 1, 1.5, 2.5, 3.25)
        for off in ((0, 2.5) if sparse else bass_line):
            n = root + (12 if off == 1.5 else 7 if off == 3.5 else 0)
            play(b + off + .05, _tone("bass", n), .195 if n == root else .132)
        for step in range(4):
            k = b + step
            at = clock(k)
            # Leave space for the kick centered exactly on each racket hit.
            i = bisect_left(hits, at)
            if not sparse or step % 2 == 0:
                if all(abs(t - at) > .26 for t in hits[max(i - 1, 0):i + 1]):
                    play(k, kick, .34 if step == 0 else .28)
            if step % 2 and (not sparse or step == 3):
                play(k + .012, clap, .14)
            play(k + .504, open_hat if step % 2 == 0 else hat, .087, -.18)
            if not sparse:
                play(k + .265, hat, rng.uniform(.023, .046), .4)
        if pickup:
            play(b + 2.86, sweep[::-1], .13, -.16)
            play(b + 3.75, clap, .052, .21)
        if bar % 4 == 0:
            play(b, sweep, .085)
        # Call and response. A quieter dotted eighth echo crosses the stereo field.
        line = MELODY[bar % 4]
        if bar % 8 >= 4:
            line = [(0, notes[1] + 12), (1.5, notes[-1] + 12), (3, notes[2] + 12)]
            if bar % 2:
                line = [(.5, notes[2] + 12), (2, notes[1] + 12), (3.5, notes[0] + 12)]
        for off, n in line:
            voice = _tone("pluck", n)
            play(b + off, voice, .154, .075)
            play(b + off + .75, voice, .041, -.49)
            play(b + off + 1.5, voice, .018, .55)
        bar += 1
    if ending is not None:
        for n in (*CHORDS["A"][1], 69):
            _add(track, ending, _tone("key", n), .094)
            _add(track, ending, _tone("pad", n), .036)
        _add(track, ending, _tone("bass", 33), .21)


def _local(track, path):
    """Decode at most the requested duration, crossfading short beds on repeat."""
    path = Path(path).expanduser().resolve(strict=True)
    if not path.is_file():
        raise ValueError("Music must be a local audio file")
    with tempfile.TemporaryFile() as pcm:
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file,pipe",
            "-i", str(path), "-map", "0:a:0", "-t", str(len(track) / RATE),
            "-ar", str(RATE), "-ac", "2", "-f", "f32le", "pipe:1",
        ], stdout=pcm, check=True)
        count = min(len(track), pcm.tell() // 8)
        if count < min(len(track), RATE // 10):
            raise ValueError("Music is empty or too short to loop")
        bed = np.memmap(pcm, mode="r", dtype="<f4", shape=(count, 2))
        track[:count] = bed
        blend = min(round(.025 * RATE), count // 5)
        ramp = np.linspace(0, 1, blend)[:, None]
        written = count
        while written < len(track):
            pos = written - blend
            end = min(len(track), pos + count)
            track[pos:written] *= 1 - ramp
            track[pos:written] += bed[:blend] * ramp
            track[written:end] = bed[blend:end - pos]
            written = end
        del bed


def mix(court: Path, output: Path, hits: list[float], music: str,
        volume: float = 1.0) -> None:
    """Mix 'auto' or a local song beneath court sound. Write a new WAV.

    The music gain is linear from 0 to 4. At zero the court signal passes through unchanged.
    Calls never overwrite existing output. The court track sets the exact length.
    """
    if Path(output).exists():
        raise FileExistsError(output)
    rate, dry = wavfile.read(court, mmap=True)
    if rate != RATE or dry.dtype != np.int16 or dry.ndim != 2 or dry.shape[1] != 2:
        raise ValueError("Expected 48 kHz 16-bit stereo PCM court WAV")
    duration = len(dry) / RATE
    if not len(dry) or not np.isfinite(volume) or not 0 <= volume <= 4:
        raise ValueError("Use nonempty court sound and a volume between 0 and 4")
    hits = sorted(set(map(float, hits)))
    if any(not 0 <= t < duration for t in hits):
        raise ValueError("Impact times must fall within the finished reel")
    blocks = range(0, len(dry), BLOCK)
    with tempfile.TemporaryFile() as buf:
        track = np.memmap(buf, mode="w+", dtype="<f4", shape=dry.shape)
        kit = _kit()
        auto = music == "auto"
        if volume:
            if auto:
                _compose(track, hits, kit)
            else:
                _local(track, music)
            energy = sum(np.sum(track[p:p + BLOCK] ** 2, dtype="float64") for p in blocks)
            if not np.isfinite(energy) or energy <= 0:
                raise ValueError("The music track contains no usable audio")
            gain = min(32, .106 / np.sqrt(energy / track.size))
            for p in blocks:
                track[p:p + BLOCK] *= gain
            for t in hits:
                _add(track, t, kit[0], .385 if auto else .16)
                _add(track, t, kit[4], .064)
        with Path(output).open("xb") as file, wave.open(file, "wb") as out:
            out.setparams((2, 2, RATE, len(dry), "NONE", ""))
            for p in blocks:
                samples = dry[p:p + BLOCK]
                if volume == 0:
                    out.writeframesraw(samples.tobytes())
                    continue
                t = (p + np.arange(len(samples))) / RATE
                distance = np.ones(len(t))
                for h in hits:
                    if t[0] - .25 <= h <= t[-1] + .07:
                        distance = np.minimum(distance, np.interp(
                            t, [h - .07, h - .006, h + .049, h + .25], [1, 0, 0, 1]))
                # Duck the bed while keeping low percussion audible at contact.
                envelope = .47 + .53 * np.sin(distance * np.pi / 2) ** 2
                fade = min(.78, duration / 4)
                envelope *= np.minimum(1., np.minimum(t / min(.14, fade), (duration - t) / fade))
                x = samples.astype("float32") / 32768
                x += track[p:p + BLOCK] * (envelope * volume)[:, None]
                # Soft knee with headroom for AAC encoding.
                side = np.abs(x) > .61
                x[side] = np.sign(x[side]) * (.61 + .12 * np.tanh((np.abs(x[side]) - .61) / .12))
                out.writeframesraw(np.rint(x * 32767).astype("<i2").tobytes())
        del track
