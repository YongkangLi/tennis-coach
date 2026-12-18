"""Frame and audio timing shared by the clip builder and the final edit."""

import json
import math
import subprocess as sp
import wave
from pathlib import Path

import numpy as np

FPS = 60
RATE = 48000
SAMPLES = RATE // FPS
FF = ["ffmpeg", "-nostdin", "-v", "error", "-n"]


def info(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError(f"Expected a local recording: {path}")
    probe = json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_streams",
        "-show_format", "-of", "json", str(path)]))
    videos = [s for s in probe["streams"] if s["codec_type"] == "video"]
    if not videos:
        raise ValueError(f"No video in {path}")
    video = videos[0]
    d = float(video.get("duration", probe["format"].get("duration", 0)))
    if not math.isfinite(d) or d <= 0:
        raise ValueError(f"Unknown video duration in {path}")
    return dict(duration=d, audio=any(s["codec_type"] == "audio" for s in probe["streams"]),
                path=path, frames=int(video.get("nb_frames", 0)))


def pcm(source, start, frames):
    """Read exactly the requested number of samples, including any silent tail."""
    out = np.zeros((frames * SAMPLES, 2), np.float32)
    if source["audio"]:
        raw = sp.check_output(FF + [
            "-protocol_whitelist", "file", "-ss", str(start), "-t", str(frames / FPS),
            "-i", str(source["path"]), "-map", "0:a:0", "-vn", "-af",
            "aresample=48000:async=1:first_pts=0", "-ac", "2", "-ar", str(RATE),
            "-f", "f32le", "-"])
        samples = np.frombuffer(raw, np.float32).reshape(-1, 2)
        length = min(len(out), len(samples))
        out[:length] = samples[:length]
    return out


def writer(path):
    stream = wave.open(str(path), "wb")
    stream.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
    return stream


def write_audio(stream, audio):
    fade = min(len(audio) // 3, round(.028 * RATE))
    if fade:
        ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
        audio[:fade] *= ramp
        audio[-fade:] *= ramp[::-1]
    stream.writeframes((np.clip(audio, -.99, .99) * 32767).astype("<i2").tobytes())


def speed_map(n, hits, speed, window):
    """Source tick boundaries mapped to presentation ticks. Overlaps slow only once."""
    if not .5 <= speed <= 1 or not 0 <= window <= 5:
        raise ValueError("speed must be 0.5–1 and window 0–5 seconds")
    step = np.ones(n)
    if speed < 1 and window:
        for hit in hits:
            for scale, factor in [(1.8, (1 + 1 / speed) / 2), (1, 1 / speed)]:
                half = scale * window * FPS / 2
                a, b = max(0, round(hit - half)), min(n, round(hit + half))
                step[a:b] = np.maximum(step[a:b], factor)
    return np.r_[0., np.cumsum(step)]


def warped_audio(raw, pts):
    # Interpolate the identical presentation map used for video. This deliberately
    # slows the original racket sound along with the motion.
    ticks = np.arange(len(pts)) * SAMPLES
    index = np.interp(np.arange(round(pts[-1]) * SAMPLES), pts * SAMPLES, ticks)
    a = np.minimum(index.astype(int), len(raw) - 1)
    b = np.minimum(a + 1, len(raw) - 1)
    return raw[a] + (raw[b] - raw[a]) * (index - a)[:, None]


def pts_expression(pts):
    """Compact FFmpeg expression for a piecewise-linear clock."""
    slope = np.round(np.diff(pts), 8)
    breaks = np.r_[0, np.flatnonzero(np.diff(slope)) + 1, len(slope)]
    terms = ["N"]
    for a, b in zip(breaks, breaks[1:]):
        if slope[a] != 1:
            terms.append(f"{slope[a]-1:.10f}*clip(N-{a},0,{b-a})")
    return "round(" + "+".join(terms) + ")"


def video_part(i, pts, crop):
    filt = f"[{i}:v:0]fps={FPS},"
    if crop is not None:
        if (not isinstance(crop, list) or len(crop) != 4 or
                any(type(v) != int or v < 0 or v % 2 for v in crop) or not all(crop[:2])):
            raise ValueError("crop must be [width,height,x,y] in even pixels")
        filt += "crop=" + ":".join(map(str, crop)) + ","
    return (filt + "scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            "pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,"
            f"settb=1/{FPS},setpts='{pts_expression(pts)}',fps={FPS},"
            f"tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame={round(pts[-1])},"
            f"settb=1/{FPS},setpts=N[v{i}]")


def render(c, primary, alternate, folder, tmp):
    """A single rally with an optional switch or full-speed alternate replay."""
    t0, end = float(c["start"]), float(c["end"])
    hits = [float(h) for h in c["hits"]]
    if not 0 <= t0 < end <= primary["duration"] + .001 or end - t0 > 180:
        raise ValueError("Use a valid interval of up to 180 seconds per highlight")
    if (not hits or any(not t0 <= h < end for h in hits)
            or any(b <= a for a, b in zip(hits, hits[1:]))):
        raise ValueError("Provide increasing contact times inside the clip")
    n = round((end - t0) * FPS)
    if n < 3:
        raise ValueError("Clip is too short")
    local = [(h - t0) * FPS for h in hits]
    pts = speed_map(n, local, float(c.get("speed", .5)), float(c.get("window", .48)))
    duration = round(pts[-1])
    raw = pcm(primary, t0, n)
    sound = warped_audio(raw, pts)
    times = list(np.interp(local, np.arange(n + 1), pts) / FPS)
    crop = c.get("crop")
    parts = [(primary, t0, pts, crop)]
    angle = c.get("angle")
    if angle is not None:
        if alternate is None:
            raise ValueError("A clip requests a second camera. Supply --angle FILE")
        origin = float(angle["start"])
        if not 0 <= origin <= alternate["duration"] - n / FPS + .018:
            raise ValueError("Check the alternate camera start and duration")
        if angle.get("replay") is True and "switch" not in angle:
            parts.append((alternate, origin, np.arange(n + 1), angle.get("crop")))
            times.extend(duration / FPS + (h - t0) for h in hits)
            with writer(tmp / "court.wav") as stream:
                write_audio(stream, sound)
                write_audio(stream, raw)
            duration += n
        elif "switch" in angle and not angle.get("replay"):
            split = round((float(angle["switch"]) - t0) * FPS)
            if not 2 <= split <= n - 2:
                raise ValueError("angle.switch must be inside the primary interval")
            tail = pts[split:] - pts[split]
            # One rounded boundary for both sides protects against fractional ticks.
            tail[-1] = duration - round(pts[split])
            parts = [(primary, t0, pts[:split + 1], crop),
                     (alternate, origin + split / FPS, tail, angle.get("crop"))]
        else:
            raise ValueError("Choose angle.replay or angle.switch")
    wav = tmp / "court.wav"
    if not wav.exists():
        with writer(wav) as stream:
            write_audio(stream, sound)
    label = f"{c['number']:02}"
    clip = folder / "Clips" / (label + ".mp4")
    thumb = folder / "Previews" / (label + ".jpg")
    cmd = FF + ["-filter_complex_threads", "2"]
    filters = []
    for i, (source, start, mapping, box) in enumerate(parts):
        cmd.extend(["-threads", "3", "-protocol_whitelist", "file", "-ss", str(start),
                    "-t", str((len(mapping) - 1) / FPS + .10), "-i", str(source["path"])])
        filters.append(video_part(i, mapping, box))
    final = "v0"
    if len(parts) > 1:
        filters.append(f"[v0][v1]concat=n=2:v=1:a=0,settb=1/{FPS},setpts=N[joined]")
        final = "joined"
    sp.run(cmd + ["-i", str(wav), "-filter_complex", ";".join(filters),
                  "-map", f"[{final}]", "-map", f"{len(parts)}:a", "-map_metadata", "-1",
                  "-map_chapters", "-1", "-r", str(FPS), "-c:v", "libx264", "-threads", "4",
                  "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                  "-b:a", "192k", "-movflags", "+faststart", str(clip)], check=True)
    if info(clip)["frames"] != duration:
        raise RuntimeError(f"Unexpected frame count for {label}. Check the source window.")
    post = float(c.get("poster", hits[-1]))
    if not t0 <= post < end:
        raise ValueError("poster must be a primary-camera time in the interval")
    cover = min(float(np.interp((post-t0)*FPS, np.arange(n+1), pts)), round(pts[-1])-2) / FPS
    sp.run(FF + ["-ss", str(cover), "-i", str(clip), "-frames:v", "1", "-vf",
                 "scale=768:432", "-q:v", "2", str(thumb)], check=True)
    if not thumb.is_file():
        raise RuntimeError("Poster frame is missing")
    return dict(number=c["number"], title=str(c.get("title") or f"Clip {label}"),
                category=str(c.get("category") or "Rally"), detail=str(c.get("detail") or ""),
                hits=hits, keytimes=[min(round(float(t), 5), (duration-1) / FPS) for t in times], wide=angle is not None,
                frames=duration, duration=duration/FPS, video=f"Clips/{label}.mp4",
                thumb=f"Previews/{label}.jpg")
