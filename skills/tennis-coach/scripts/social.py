"""Local portrait edits from numbered clips. All times here are in clip frames at 60 fps."""

from dataclasses import dataclass
import math
import subprocess as sp
import unicodedata

from PIL import Image, ImageDraw, ImageFont

from reel_media import FF, FPS


@dataclass(frozen=True)
class Format:
    height: int
    before: float | None = None
    after: float | None = None


# Editorial choices, independent of changing platform upload rules.
FORMATS = {
    "instagram": Format(1920, 1.15, 1.55),
    "facebook": Format(1920),
    "facebook-feed": Format(1350),
    "tiktok": Format(1920, .60, 1.00),
    "rednote": Format(1440),
}
PLATFORMS = ("original", *FORMATS)
WIDTH = 1080


def bounds(clip, platform, keep=False):
    """Keep one continuous interval per pick, including all replay contacts."""
    count, times = clip["frames"], clip["keytimes"]
    if not isinstance(times, list) or any(type(t) not in (int, float)
            or not 0 <= t < count / FPS for t in times):
        raise ValueError("Check clip-relative contact times")
    fmt = FORMATS.get(platform)
    if keep or not times or not fmt or fmt.before is None:
        return 0, count
    # keytimes are saved to five decimal seconds. Snap the tiny serialization
    # error back to the frame grid before rounding the handles outward.
    first = max(0, math.floor(round((min(times) - fmt.before) * FPS, 3)))
    last = min(count, math.ceil(round((max(times) + fmt.after) * FPS, 3)))
    # A camera switch often follows the final hit to show the bounce. Preserve the payoff.
    return first, count if clip.get("wide") else last


def _font(role, size, text, custom=None):
    """Use local fonts. Never interpret plan fields as font paths or FFmpeg expressions."""
    if custom:
        return ImageFont.truetype(str(custom), size)
    cjk = any(unicodedata.east_asian_width(c) in ("W", "F") and ord(c) < 0x1F000
              for c in text)
    names = {
        "cjk": ["STHeiti Medium.ttc", "msyhbd.ttc", "NotoSansCJK-Bold.ttc",
                "NotoSansSC-Bold.ttf", "wqy-zenhei.ttc", "Arial Unicode.ttf"],
        "serif": ["Georgia Italic.ttf", "georgiai.ttf", "LiberationSerif-Italic.ttf", "DejaVuSerif-Italic.ttf"],
        "heavy": ["Impact.ttf", "impact.ttf", "DejaVuSansCondensed-Bold.ttf"],
        "bold": ["Arial Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
        "body": ["Arial.ttf", "arial.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
    }
    for name in (names["cjk"] if cjk else names[role] + names["bold"]):
        try:
            return ImageFont.truetype(name, size, index=int(name == "STHeiti Medium.ttc"))
        except OSError:
            continue
    if cjk:
        raise ValueError("Install a CJK font or specify a local --font file for these titles")
    return ImageFont.load_default(size=size)


def _block(draw, text, role, size, box, color, font_path, align="left", max_lines=2, shadow=False):
    """Fit a headline or note to its safe area, including scripts without word spaces."""
    text = " ".join(str(text).split())[:240]
    if not text:
        return
    x, y, w, h = box
    face = _font(role, size, text, font_path)
    for scale in (1, .88, .76, .64, .55):
        pt = round(size * scale)
        font = face.font_variant(size=pt)
        lines, line = [], ""
        for word in text.split():
            joined = (line + " " + word).lstrip()
            if font.getlength(joined) <= w:
                line = joined
                continue
            if line:
                lines.append(line)
            line = ""
            for ch in word:
                if font.getlength(line + ch) > w:
                    lines.append(line)
                    line = ""
                line += ch
        if line:
            lines.append(line)
        step = round(pt * 1.16)
        if len(lines) <= max_lines and len(lines) * step <= h:
            break
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines[-1] and font.getlength(lines[-1] + "…") > w:
            lines[-1] = lines[-1][:-1]
        lines[-1] += "…"
    top = y + (h - len(lines) * step) // 2
    for line in lines:
        left = x if align == "left" else x + (w - font.getlength(line)) / 2
        if shadow:
            draw.text((left + 5, top + 5), line, "#f44062", font, anchor="lt")
            draw.text((left - 4, top - 3), line, "#00d8d5", font, anchor="lt")
        draw.text((left, top), line, color, font, anchor="lt")
        top += step


def _strip(image, src, frames, top):
    """A three-frame contact sheet taken from the shot, never synthesized."""
    for i, frame in enumerate(frames):
        data = sp.check_output(FF + [
            "-protocol_whitelist", "file", "-ss", str(frame / FPS), "-i", str(src),
            "-frames:v", "1", "-vf", "scale=288:162,hue=s=0.24", "-pix_fmt", "rgb24",
            "-f", "rawvideo", "-"])
        image.paste(Image.frombytes("RGB", (288, 162), data), (81 + i*306, top))


def _art(clip, order, total, args, top, bottom, file, src, strip):
    """One transparent title layer. Keep text off the action and away from phone controls."""
    p = args.platform
    h = FORMATS[p].height
    image = Image.new("RGBA", (WIDTH, h))
    draw = ImageDraw.Draw(image)
    head = args.headline if order == 1 and args.headline else clip["title"]
    note = clip.get("detail", "")
    category = str(clip.get("category") or "").strip()
    seq = f"{order:02} / {total:02}"
    crop = top < (355 if h == 1920 else 285)
    if crop:
        top = round(h * .32)
        # A short top scrim makes titles readable against a moving sky or bright roof.
        for y in range(top):
            draw.line((0, y, WIDTH, y), fill=(5, 14, 25, int(192 * min(1, (top-y)/130))))
    def label(text, role, size, box, color="white", **kw):
        _block(draw, text, role, size, box, color, args.font, **kw)

    if p == "instagram":
        # Magazine typography, citrus rules and the original rally at full width.
        y = top - 276
        draw.line((88, y, 152, y), "#daff73", 6)
        label(category.upper(), "bold", 30, (175, y-21, 510, 46), "#daff73", max_lines=1)
        if total > 1:
            label(seq, "body", 30, (760, y-21, 170, 46), "#e6eedc", max_lines=1)
        label(head, "serif", 99, (80, y+40, 826, 212), "#fffdf3")
        if not crop:
            draw.line((0, bottom, WIDTH, bottom), "#daff73", 5)
            if strip:
                _strip(image, src, strip, bottom + 58)
    elif p == "tiktok":
        label(str(head).upper(), "heavy", 107, (110, top-305, 814, 268),
              align="center", shadow=True)
        if not crop and total > 1:
            label(seq, "bold", 36, (117, bottom+51, 796, 56), align="center", max_lines=1)
    elif p == "rednote":
        ink = "white" if crop else "#222d28"
        coral = "#ff8264" if crop else "#bc3821"
        label(seq, "bold", 31, (82, top-245, 165, 50), coral, max_lines=1)
        draw.line((245, top-224, 307, top-224), coral, 3)
        label(category, "body", 33, (330, top-245, 540, 50), ink, max_lines=1)
        label(head, "bold", 79, (76, top-183, 842, 174), ink)
        if not crop:
            draw.line([(80, bottom+69), (172, bottom+61), (255, bottom+65)], coral, 7)
            label(note, "body", 43, (79, bottom+91, 821, 145), ink, max_lines=3)
    else:
        # Facebook. Leave the point intact and give the viewer a little context.
        y = top - 211
        draw.rounded_rectangle((81, y, 94, top-52), radius=6, fill="#6ae1ef")
        label(head, "bold", 77, (127, y-8, 784, 184))
        if not crop:
            label(note, "body", 42, (83, bottom+38, 820, 155), "#f0f6fc", max_lines=3)
    image.save(file)


def render_social(src, dest, clip, order, total, first, last, times, args):
    """Encode video only. The assembler rebuilds audio and chapters on this same clock."""
    p = args.platform
    h = FORMATS[p].height
    frames = last - first
    # All input clips have already been rendered at 1280x720 and 60 fps.
    base = f"[0:v]trim=start_frame={first}:end_frame={last},setpts=PTS-STARTPTS,setsar=1"
    cmd = FF + ["-filter_complex_threads", "2", "-protocol_whitelist", "file", "-i", str(src)]
    # Keep the full, uncropped recording unless an editor chooses a tighter view.
    focus = args.focus_x if args.focus_x is not None else .5
    zoom = args.zoom or (3.2 if args.focus_x is not None else 1)
    # One fixed crop seldom works for both cameras. Require a deliberate focal point.
    if clip.get("wide") and args.focus_x is None:
        zoom = 1
    cw = 2 * round(max(720 * WIDTH / h, 1280 / zoom) / 2)
    x = max(0, min(1280-cw, 2 * round((1280*focus - cw/2)/2)))
    if cw != 1280:
        base += f",crop={cw}:720:{x}:0"
    w = 960 if p == "rednote" and zoom == 1 else WIDTH
    vh = min(h, 2 * round(360 * w / cw))
    top = (h - vh) // 2
    bottom = top + vh
    if top <= 2:
        graph = f"{base},scale={WIDTH}:{h}"
    elif p == "rednote":
        graph = f"{base},scale={w}:{vh},pad={WIDTH}:{h}:(ow-iw)/2:{top}:color=0xFAF4E9"
    else:
        tint = {"tiktok":"0x0c071e", "instagram":"0x061f23"}.get(p, "0x061733")
        graph = (f"{base},split[main][bg];[bg]scale=200:112,crop=62:110,"
                 f"gblur=sigma=3,scale={WIDTH}:{h},drawbox=c={tint}@0.64:t=fill[wash];"
                 f"[main]scale={WIDTH}:{vh}[play];[wash][play]overlay=x=0:y={top}:shortest=1")
    if not args.no_text:
        layer = dest.with_suffix(".png")
        strip = []
        if p == "instagram" and zoom == 1 and times and frames >= 3:
            contact = first + round(min(times)*FPS)
            strip = [max(first, min(last-1, contact+d)) for d in (-18, 0, 18)]
        _art(clip, order, total, args, top, bottom, layer, src, strip)
        cmd += ["-i", str(layer)]
        graph += "[canvas];[canvas][1:v]overlay=0:0"
        if p == "tiktok" and times:
            # A bar for each verified contact. Light it on the actual cut timeline.
            n = min(16, len(times))
            y = bottom + 16 if top >= 355 else int(h * .73)
            step = 824 // n
            for k, t in enumerate(times[:n]):
                f = round(t * FPS)
                color = "0x46fff3" if k % 2 == 0 else "0xff416c"
                bar = f",drawbox=x={96+k*step}:y={y}:w={step-12}:h=10:t=fill"
                graph += bar + ":c=white@0.3"
                graph += bar + f":c={color}:enable='gte(n,{f})'"
                graph += bar + f":c=white:enable='between(n,{f},{f+4})'"
    graph += ",setsar=1,format=yuv420p[out]"
    sp.run(cmd + ["-filter_complex", graph, "-map", "[out]", "-an", "-frames:v", str(frames),
                  "-c:v", "libx264", "-threads", "4", "-preset", "veryfast", "-crf", "18",
                  "-r", str(FPS), str(dest)], check=True)
