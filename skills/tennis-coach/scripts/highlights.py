"""Draft tennis highlights, generate a local picker and render the selected reel."""

import argparse
import json
import math
import shutil
from pathlib import Path
import subprocess as sp
import tempfile

from reel_media import FF, FPS, info, pcm, render, write_audio, writer

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, allow_nan=False, indent=2)
        file.write("\n")


def draft(index, minimum=2, maximum=4, limit=18):
    """Suggest one contiguous sequence per rally. The editor verifies every pick."""
    candidates = []
    for rally in index["clips"]:
        shots = [s for s in rally.get("shots", []) if s["focus"] and
                 s["kind"] not in {"feed", "partner", "unknown"}]
        if len(shots) < minimum:
            continue
        choices = []
        size = min(maximum, len(shots))
        for i in range(len(shots) - size + 1):
            group = shots[i:i+size]
            hits = [float(s["t"]) for s in group]
            if min([b - a for a, b in zip(hits, hits[1:])] or [1]) < .35:
                continue
            kinds = [s["kind"].replace("_", " ") for s in group]
            category = ("Net play" if any(v in kinds for v in ("volley", "overhead"))
                        else "Serve" if kinds[0] == "serve"
                        else "Movement" if len(set(kinds)) > 1 else kinds[0].capitalize())
            # Prefer combinations, late finishes, and rallies with several exchanges.
            score = (len(set(kinds)) + 1.2 * (category in ("Net play", "Serve"))
                     + .25 * (size + (i + size == len(shots))))
            a = max(rally["start"], hits[0] - (1.9 if kinds[0] == "serve" else 1.3))
            b = min(rally["end"], hits[-1] + 1.5)
            if i:
                a = max(a, (hits[0] + shots[i-1]["t"]) / 2)
            if i + size < len(shots):
                b = min(b, (hits[-1] + shots[i+size]["t"]) / 2)
            choices.append((score, dict(rally=rally["id"], start=a, end=b, hits=hits,
                title=f"Rally {rally['id']} · {category}", category=category,
                detail=" → ".join(kinds).capitalize())))
        if choices:
            candidates.append(max(choices, key=lambda x: x[0]))
    if not candidates:
        raise ValueError("No eligible contacts. For motion-only indexes, mark hits in a manual plan.")
    picked, counts = [], {}
    while candidates and len(picked) < limit:
        s, row = max(candidates, key=lambda v: v[0] - counts.get(v[1]["category"], 0) * .85)
        candidates.remove((s, row))
        counts[row["category"]] = counts.get(row["category"], 0) + 1
        picked.append(dict(number=len(picked)+1, **row))
    return dict(title="Tennis highlights", clips=picked)


def by_id(clips):
    lookup = {}
    for c in clips:
        n = c["number"]
        if type(n) is not int or not 0 < n < 2**53 or n in lookup:
            raise ValueError("Clip numbers must be unique positive integers")
        lookup[n] = c
    if not lookup:
        raise ValueError("Empty clip list")
    return lookup


def selection(args, clips):
    lookup = by_id(clips)
    if args.ids is not None:
        ids = [int(i.strip()) for i in args.ids.split(",")]
    elif args.picks is not None:
        ids = load(args.picks)
    else:
        # Use the closest prefix so the editor can prioritize with plan order.
        ids, seconds = [], 0
        for c in clips:
            next_time = seconds + c["duration"]
            if ids and abs(args.target-next_time) >= abs(args.target-seconds):
                break
            ids.append(c["number"])
            seconds = next_time
    if not isinstance(ids, list) or not ids or any(type(i) is not int or i not in lookup for i in ids):
        raise ValueError("Picks must be a nonempty list of known clip numbers")
    if len(set(ids)) != len(ids):
        raise ValueError("Choose each clip only once")
    return [lookup[n] for n in ids]


def chapter(value):
    # FFmetadata reserves these characters, including literal newlines.
    text = " ".join(str(value).split())
    return "".join("\\"+ch if ch in "\\;#=" else ch for ch in text)


def assemble(folder, picks, output, music, volume):
    if output.suffix.lower() != ".mp4" or output.exists() or output.is_symlink():
        raise ValueError(f"Choose a new .mp4 output file: {output}")
    if not math.isfinite(volume) or not 0 <= volume <= 4:
        raise ValueError("Music volume must be between 0 and 4")
    by_id(picks)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        meta, seq = work/"chapters.txt", work/"video.ffconcat"
        court = work/"court.wav"
        hits, frames = [], 0
        with writer(court) as sound, meta.open("w", encoding="utf-8") as tags, \
                seq.open("w", encoding="utf-8") as videos:
            print(";FFMETADATA1", file=tags)
            print("ffconcat version 1.0", file=videos)
            for c in picks:
                number = c["number"]
                # Never use a path from imported JSON as an FFmpeg input.
                name = f"Clips/{number:02}.mp4"
                src = folder / name
                if src.is_symlink() or src.resolve().parent != folder / "Clips":
                    raise ValueError(f"Unsafe clip location: {name}")
                stream = info(src)
                count = stream["frames"]
                if count != c["frames"] or not count or abs(stream["duration"] - count/FPS) > .003:
                    raise ValueError(f"Rebuild {name} from the source plan. Its timing has changed.")
                print(f"file '../{name}'\nduration {count / FPS:.9f}", file=videos)
                title = chapter(c["title"])
                print(f"[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={frames}\nEND={frames+count}"
                      f"\ntitle={number:02}   {title}", file=tags)
                write_audio(sound, pcm(stream, 0, count))
                for t in c["keytimes"]:
                    if not 0 <= t < count / FPS:
                        raise ValueError(f"Check contact time in {name}")
                    hits.append(frames / FPS + t)
                frames += count
        audio = court
        if music != "none":
            from soundtrack import mix
            audio = work/"mix.wav"
            mix(court, audio, hits, music, volume)
        rendered = work/"edit.mp4"
        # AAC priming makes the concat input start before zero. Preserve the
        # original video PTS when replacing the audio with our fresh mix.
        sp.run(FF + ["-copyts", "-f", "concat", "-safe", "0", "-protocol_whitelist", "file",
                     "-i", str(seq), "-i", str(audio), "-f", "ffmetadata", "-i", str(meta),
                     "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "2", "-map_chapters", "2",
                     "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
                     str(rendered)], check=True)
        check = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams",
                            "-show_chapters", "-of", "json", str(rendered)]))
        if (len(check["chapters"]) != len(picks) or
                int(check["streams"][0]["nb_frames"]) != frames or
                any(abs(float(s["start_time"])) > .003 or
                    abs(float(s["duration"])-frames/FPS) > .035 for s in check["streams"][:2])):
            raise RuntimeError("Reel timing check failed")
        with output.open("xb") as dest, rendered.open("rb") as src:
            shutil.copyfileobj(src, dest)
    print(f"{output} · {frames/FPS:.2f} s · {len(picks)} chapters")


def build(args):
    folder = args.folder.resolve()
    plan = load(args.plan)
    primary = info(args.video)
    alternate = info(args.angle) if args.angle else None
    if not 0 < args.target < math.inf:
        raise ValueError("Target must be a positive number of seconds")
    by_id(plan["clips"])
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise ValueError("Build in an empty directory. Use reel for existing candidates.")
    for sub in ("Clips", "Previews"):
        (folder/sub).mkdir()
    clips = []
    for c in plan["clips"]:
        print(f"Rendering {c['number']:02}", flush=True)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            clips.append(render(c, primary, alternate, folder, Path(tmp)))
    picks = selection(args, clips)
    data = dict(title=str(plan.get("title") or "Tennis highlights"), target=args.target,
                first=[c["number"] for c in picks], film="Highlights.mp4", clips=clips)
    save(folder/"Selection.json", data)
    template = (ROOT/"assets/picker.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")
    html = template.replace("/*SESSION*/null", payload)
    assemble(folder, picks, folder/data["film"], args.music, args.volume)
    (folder/"Pick your clips.html").write_text(html, encoding="utf-8")
    print(folder/"Pick your clips.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    suggest = sub.add_parser("suggest", help="Propose a plan from a verified shot index")
    suggest.add_argument("index", type=Path)
    suggest.add_argument("out", type=Path)
    suggest.add_argument("--min-hits", type=int, default=2)
    suggest.add_argument("--max-hits", type=int, default=4)
    suggest.add_argument("--limit", type=int, default=18)
    gen = sub.add_parser("build", help="Render the candidates, first cut and offline picker")
    gen.add_argument("video", type=Path)
    gen.add_argument("plan", type=Path)
    gen.add_argument("--angle", type=Path, help="Second synchronized recording")
    gen.add_argument("--target", type=float, default=90, help="First-cut goal in seconds")
    reel = sub.add_parser("reel", help="Assemble an ordered selection from an existing picker")
    for p in (gen, reel):
        p.add_argument("folder", type=Path)
        pick = p.add_mutually_exclusive_group(required=p is reel)
        pick.add_argument("--ids", help="Ordered clip numbers, comma separated")
        pick.add_argument("--picks", type=Path, help="picks.json from the offline picker")
        p.add_argument("--music", default="none", help="none (court only), auto, or local music file")
        p.add_argument("--volume", type=float, default=1., help="Music gain")
    reel.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "suggest":
            if not 1 <= args.min_hits <= args.max_hits or args.limit < 1:
                raise ValueError("Expected 1 <= min-hits <= max-hits and a positive limit")
            save(args.out, draft(load(args.index), args.min_hits, args.max_hits, args.limit))
        elif args.mode == "build":
            build(args)
        else:
            folder = args.folder.resolve()
            data = load(folder/"Selection.json")
            clips = data if isinstance(data, list) else data["clips"]
            assemble(folder, selection(args, clips), args.output.absolute(), args.music, args.volume)
    except (KeyError, IndexError, OSError, ValueError, TypeError, sp.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
