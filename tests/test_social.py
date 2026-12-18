"""End-to-end checks on generated contacts and platform exports."""

import json
import subprocess as sp
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "skills/tennis-coach/scripts/highlights.py"
sys.path.insert(0, str(SCRIPT.parent))
from social import bounds


class TimingTests(unittest.TestCase):
    def test_serialized_frame_edges(self):
        clip = dict(frames=300, keytimes=[round(65/60, 5), round(130/60, 5)])
        self.assertEqual(bounds(clip, "tiktok"), (65-36, 130+60))
        self.assertEqual(bounds(dict(clip, wide=True), "tiktok"), (65-36, 300))
        self.assertEqual(bounds(clip, "instagram", keep=True), (0, 300))


def probe(path):
    return json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-show_chapters", "-show_streams", "-of", "json", path]))


def decode(path, *options):
    return sp.check_output(["ffmpeg", "-v", "error", "-i", path, *options, "-"])


class SocialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix="social clips ")
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        cls.folder = cls.root / "Picker"
        source, plan = cls.root / "court.mp4", cls.root / "plan.json"
        # A white flash and a short tone coincide at every contact.
        pulse = "between(t,0.4,0.46)+between(t,2.3,2.36)+between(t,2.9,2.96)"
        sp.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                f"color=c=navy:s=256x144:r=60:d=4.4,drawbox=c=white:t=fill:enable='{pulse}'",
                "-f", "lavfi", "-i", f"aevalsrc='0.3*sin(2*PI*660*t)*({pulse})':s=48000:d=4.4",
                "-c:v", "libx264", "-c:a", "aac", source], check=True)
        plan.write_text(json.dumps(dict(clips=[
            dict(number=1, title="Serve", start=0, end=.8, hits=[.4], speed=1),
            dict(number=2, title="Rally", start=.8, end=4.4, hits=[2.3, 2.9], window=.2)
        ])))
        sp.run([sys.executable, SCRIPT, "build", source, plan, cls.folder,
                "--platform", "instagram", "--keep-timing", "--headline", "Match point"],
               check=True, stdout=sp.DEVNULL)
        cls.meta = json.loads((cls.folder / "Selection.json").read_text())
        cls.frames = [c["frames"] for c in cls.meta["clips"]]

    def reel(self, name, *args, picks=None, ok=True):
        output = self.root / (name + ".mp4")
        if picks is not None:
            path = self.root / (name + ".json")
            path.write_text(json.dumps(picks))
            args = (*args, "--picks", path)
        result = sp.run([sys.executable, SCRIPT, "reel", self.folder, *args, "-o", output],
                        capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr or result.stdout)
        self.assertEqual(output.exists(), ok)
        return output

    def check_video(self, path, size, titles=()):
        doc = probe(path)
        video, audio = doc["streams"][:2]
        self.assertEqual((video["width"], video["height"]), size)
        self.assertEqual((video["codec_name"], audio["codec_name"]), ("h264", "aac"))
        self.assertEqual(Fraction(video["avg_frame_rate"]), 60)
        frames = int(video["nb_frames"])
        for stream in (video, audio):
            self.assertAlmostEqual(float(stream["start_time"]), 0, delta=.003)
            self.assertAlmostEqual(float(stream["duration"]), frames / 60, delta=.003)
        if not titles:
            return frames
        chapters = doc["chapters"]
        self.assertEqual([c["tags"]["title"] for c in chapters], titles)
        starts = [round(float(c["start_time"]) * 60) for c in chapters]
        ends = [round(float(c["end_time"]) * 60) for c in chapters]
        self.assertEqual(starts + [frames], [0] + ends)
        return [end - start for start, end in zip(starts, ends)]

    def test_build_and_original(self):
        self.assertEqual(self.meta["platform"], "instagram")
        self.assertEqual(self.frames[0], 48)
        self.assertGreater(self.frames[1], 3.6 * 60)
        titles = ["01   Serve", "02   Rally"]
        first = self.folder / self.meta["film"]
        self.assertEqual(self.check_video(first, (1080, 1920), titles), self.frames)
        for clip in self.meta["clips"]:
            self.assertEqual(self.check_video(self.folder / clip["video"], (1280, 720)),
                             clip["frames"])
        for path in (self.reel("ids", "--ids", "2,1"),
                     self.reel("legacy", picks=[2, 1]),
                     self.reel("override", "--platform", "original",
                               picks=dict(ids=[2, 1], platform="instagram"))):
            self.assertEqual(self.check_video(path, (1280, 720), titles[::-1]), self.frames[::-1])

    def test_title_switches(self):
        # The court and background are solid colors before the first flash.
        def image(path):
            data = decode(path, "-frames:v", "1", "-vf", "scale=360:640", "-pix_fmt", "gray",
                          "-f", "rawvideo")
            return np.frombuffer(data, np.uint8).reshape(640, 360).astype(float)

        args = ("--ids", "1", "--platform", "instagram")
        headline = image(self.folder / self.meta["film"])
        default = image(self.reel("title", *args))
        clean = image(self.reel("clean", *args, "--no-text"))
        self.assertLess(clean.std(axis=1).max(), 3)
        self.assertGreater(np.count_nonzero(abs(default - clean) > 30), 100)
        self.assertGreater(np.count_nonzero(abs(headline - default) > 30), 100)

    def test_timing_and_contacts(self):
        instagram = self.reel("ig", picks=dict(ids=[2, 1], platform="instagram"))
        tiktok = self.reel("tt", "--ids", "2,1", "--platform", "tiktok", "--no-text")
        titles = ["02   Rally", "01   Serve"]
        ig = self.check_video(instagram, (1080, 1920), titles)
        tt = self.check_video(tiktok, (1080, 1920), titles)
        self.assertLess(tt[0], ig[0])
        self.assertLess(ig[0], self.frames[1])
        # Compare contact onsets in the picture and sound after reordering and trimming.
        light = decode(tiktok, "-vf", "crop=16:16,scale=1:1", "-pix_fmt", "gray", "-f", "rawvideo")
        sound = decode(tiktok, "-ac", "1", "-ar", "6000", "-f", "f32le")
        samples = np.frombuffer(sound, "<f4")[:sum(tt)*100].reshape(-1, 100)
        flashes = np.flatnonzero(np.diff(np.frombuffer(light, np.uint8) > 200, prepend=False))[::2]
        tones = np.flatnonzero(np.diff(np.max(abs(samples), axis=1) > .05, prepend=False))[::2]
        np.testing.assert_allclose(tones, flashes, atol=2)
        self.assertEqual(len(flashes), 3)
        self.assertLess(flashes[1], tt[0])
        self.assertGreater(flashes[2], tt[0])
        hits = self.meta["clips"][1]["keytimes"]
        self.assertAlmostEqual((flashes[1] - flashes[0]) / 60, hits[1] - hits[0], delta=.04)
        self.assertLess(flashes[0], hits[0] * 60)
        self.assertLess(tt[0] - flashes[1], self.frames[1] - hits[1] * 60)

    def test_other_formats(self):
        for platform, height in (("facebook", 1920), ("rednote", 1440), ("facebook-feed", 1350)):
            with self.subTest(platform=platform):
                path = self.reel(platform, "--ids", "2", "--platform", platform)
                self.assertEqual(self.check_video(path, (1080, height)), self.frames[1])

    def test_full_width_protection_and_cover(self):
        clip = dict(self.meta["clips"][1], number=2, wide=True)
        root = self.root / "previous"
        root.mkdir()
        (root/"Clips").mkdir()
        (root/"Clips/02.mp4").write_bytes((self.folder/"Clips/02.mp4").read_bytes())
        clip.update(reelStart=0, title="Return </script>")
        (root/"Selection.json").write_text(json.dumps([clip]))
        sp.run([sys.executable, SCRIPT, "picker", root], check=True, stdout=sp.DEVNULL)
        html = (root/"Choose export style.html").read_text()
        self.assertNotIn("Return </script>", html)
        self.assertIn('"first": [2]', html)
        # A wide finish can include the bounce after the last hit.
        cover, output = root/"shot.jpg", root/"wide.mp4"
        sp.run([sys.executable, SCRIPT, "reel", root, "--ids", "02", "--platform", "tiktok",
                "--zoom", "1.5", "--cover", cover, "-o", output], check=True, stdout=sp.DEVNULL)
        start = int(np.floor(round((clip["keytimes"][0] - .60) * 60, 3)))
        self.assertEqual(self.check_video(output, (1080, 1920)), clip["frames"] - start)
        photo = probe(cover)["streams"][0]
        self.assertEqual((photo["width"], photo["height"]), (1080, 1920))
        self.reel("existing_cover", "--ids", "1", "--cover", cover, ok=False)

    def test_framing_and_alias(self):
        path = self.reel("crop", "--ids", "1", "--platform", "小红书", "--focus-x", "0.5",
                         "--no-text")
        self.assertEqual(self.check_video(path, (1080, 1440)), self.frames[0])
        for i, arg in enumerate((("--focus-x", "-1"), ("--zoom", "nan"), ("--zoom", "0"))):
            self.reel(f"badcrop{i}", "--ids", "1", "--platform", "instagram", *arg, ok=False)

    def test_invalid_picks(self):
        for index, picks in enumerate([dict(ids=[1], platform="unknown"),
                                       dict(ids=[1, 1], platform="instagram"),
                                       dict(ids=[True], platform="facebook"),
                                       dict(platform="tiktok")]):
            with self.subTest(picks=picks):
                self.reel(f"bad{index}", picks=picks, ok=False)


if __name__ == "__main__":
    unittest.main()
