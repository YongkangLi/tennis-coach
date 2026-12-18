"""Integration tests use generated video and an isolated output directory."""

import json
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/tennis-coach/scripts"
sys.path.insert(0, str(SCRIPTS))
from highlights import draft, by_id
from reel_media import speed_map


def probe(src):
    return json.loads(sp.check_output([
        "ffprobe", "-v", "error", "-show_chapters", "-show_streams", "-of", "json", src]))


class PlanTests(unittest.TestCase):
    def test_contacts(self):
        shots = [dict(focus=True, kind="feed", t=.1),
                 dict(focus=True, kind="serve", t=1),
                 dict(focus=False, kind="partner", t=1.6),
                 dict(focus=True, kind="forehand", t=2.3)]
        data = dict(clips=[dict(id=5, start=0, end=3, shots=shots)])
        self.assertEqual(draft(data)["clips"][0]["hits"], [1, 2.3])
        with self.assertRaises(ValueError):
            draft(data, minimum=3)
        with self.assertRaises(ValueError):
            by_id([dict(number=2),dict(number=2)])

    def test_overlapping_windows(self):
        clock = speed_map(180, [50, 57, 90], .5, .5)
        self.assertEqual(clock[1], 1)
        self.assertEqual(clock[51]-clock[50], 2)
        self.assertLessEqual(max(np.diff(clock)), 2)
        self.assertTrue(np.all(np.diff(clock) >= 1))


class ReelTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(prefix="court demo ")
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.folder = self.root / "My picks"
        self.src = self.root / "test.mp4"
        self.second = self.root / "alternate.mp4"
        for video, color, sound in [(self.src, "red", True), (self.second, "blue", False)]:
            cmd = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                   f"color=c={color}:s=256x144:r=30:d=5"]
            if sound:
                cmd += ["-f", "lavfi", "-i", "sine=frequency=560:duration=5", "-c:a", "aac"]
            sp.run(cmd+["-c:v", "libx264", "-pix_fmt", "yuv420p", video], check=True)

    def run_script(self, name, *args, ok=True):
        p = sp.run([sys.executable, SCRIPTS / name, *args], capture_output=True, text=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr or p.stdout)

    def test_playback_and_reorder(self):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps(dict(title="Demo </script>", clips=[
            dict(number=8, title="First #1", start=0, end=2, hits=[.4,1.23],
                 angle=dict(start=.2, switch=1.6)),
            dict(number=2, title="Finish", start=2, end=4.65, hits=[2.37,3.61],
                 angle=dict(start=0, replay=True))
        ])))
        self.run_script("highlights.py", "build", self.src, plan, self.folder,
                        "--angle", self.second, "--target", "5")
        meta = json.loads((self.folder/"Selection.json").read_text())
        self.assertEqual(meta["first"], [8])
        self.assertNotIn("Demo </script>", (self.folder/"Pick your clips.html").read_text())
        a, b = meta["clips"]
        self.assertEqual(len(b["keytimes"]), 4)
        self.assertAlmostEqual(b["keytimes"][-1], b["duration"] - 1.04, places=4)
        for c in (a, b):
            self.assertTrue((self.folder/c["thumb"]).is_file())
            # Last frame must come from the alternate (blue) recording.
            last = sp.check_output(["ffmpeg", "-v", "error", "-sseof", "-0.15", "-i",
                                    self.folder/c["video"], "-frames:v", "1", "-vf", "scale=1:1",
                                    "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
            self.assertGreater(last[2], last[0])
        picks = self.root / "picks.json"
        picks.write_text("[2,8]")
        output = self.root/"final.mp4"
        self.run_script("highlights.py", "reel", self.folder, "--picks", picks,
                        "--music", "auto", "-o", output)
        doc = probe(output)
        self.assertEqual([ch["tags"]["title"] for ch in doc["chapters"]],
                         ["02   Finish", "08   First #1"])
        self.assertAlmostEqual(float(doc["chapters"][1]["start_time"]), b["duration"], delta=.001)
        for stream in doc["streams"][:2]:
            self.assertAlmostEqual(float(stream["start_time"]), 0, delta=.002)
            self.assertAlmostEqual(float(stream["duration"]), a["duration"]+b["duration"], delta=.003)
        sp.run(["ffmpeg", "-v", "error", "-xerror", "-i", output, "-f", "null", "-"], check=True)
        for ids in ("2,2", "99"):
            self.run_script("highlights.py", "reel", self.folder, "--ids", ids, "-o",
                            self.root/"invalid.mp4", ok=False)
        self.run_script("highlights.py", "reel", self.folder, "--ids", "8", "-o", output, ok=False)

    def test_silent_source_and_local_score(self):
        plan = self.root/"silent.json"
        plan.write_text(json.dumps(dict(clips=[
            dict(number=1, start=.16, end=2.03, hits=[.67], speed=1)])))
        self.run_script("highlights.py", "build", self.second, plan, self.folder)
        audio = self.root/"song.wav"
        sp.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                "sine=frequency=320:duration=0.7", audio], check=True)
        self.run_script("highlights.py", "reel", self.folder, "--music", audio,
                        "--ids", "01", "-o", self.root/"with music.mp4")
        data = sp.check_output(["ffmpeg", "-v", "error", "-i", self.root/"with music.mp4",
                                "-vn", "-f", "f32le", "-"])
        self.assertGreater(np.std(np.frombuffer(data, np.float32)), .005)

    def test_review(self):
        day = self.root/"20250101"
        self.run_script("workspace.py", day, "--prepare", "player")
        folder = day/"reports/player"
        clip = dict(id=42, start=.2, end=4, shots=[dict(focus=True, kind="forehand", t=1.9)])
        index = self.root/"index.json"
        index.write_text(json.dumps(dict(source=self.src.name, duration=5, clips=[clip])))
        self.run_script("trim.py", self.src, index, folder)
        notes = folder/"notes.json"
        notes.write_text(json.dumps(dict(date="2025-01-01", player="Player", camera="Baseline",
            context="Demo", title="Test")))
        self.run_script("review.py", folder, notes)
        self.run_script("workspace.py", day)
        self.assertTrue((folder/"Review.html").is_file())
        progress = json.loads((folder/"tennis-progress.json").read_text())
        self.assertEqual(progress["player"], "Player")
        self.assertEqual(progress["scores"], {})
        self.assertEqual(progress["drills"], [])
        self.assertTrue((folder/"clips/042.mp4").is_file())
        self.assertTrue((day/"clips/player/042.mp4").is_file() or (day/"clips/player.html").is_file())
        self.run_script("continuous.py", folder)
        self.assertEqual(len(probe(folder/"All clips.mp4")["chapters"]),1)


if __name__ == "__main__":
    unittest.main()
