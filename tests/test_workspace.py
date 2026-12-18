"""Exercise the session layout without using recordings or the user's workspace."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/tennis-coach/scripts/workspace.py"
sys.path.insert(0, str(SCRIPT.parent))
from workspace import workspace


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="tennis sessions ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.day = self.root / "20240229"

    def run_helper(self, folder, *args, ok=True):
        result = sp.run([sys.executable, SCRIPT, folder, *args],
                        cwd=self.root, capture_output=True, text=True)
        if ok is not None:
            self.assertEqual(result.returncode == 0, ok, result.stderr or result.stdout)

    def require_links(self):
        try:
            (self.root / "probe").symlink_to("target", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Directory symlinks unavailable")

    def test_prepare_only_requested_folders_and_keep_picker_buildable(self):
        self.run_helper(self.day, "--prepare", "highlights")
        self.run_helper(self.day)
        self.assertEqual(list(self.day.iterdir()), [self.day / "highlights"])
        self.assertEqual(list((self.day / "highlights").iterdir()), [])
        self.run_helper(self.day, "--prepare", "player", "opponent", "videos", "social", "rednote")
        for name in ("reports/player", "reports/opponent", "videos",
                     "social/platform-edits", "social/rednote"):
            self.assertTrue((self.day / name).is_dir(), name)
        self.assertFalse((self.day / "clips").exists())
        self.assertFalse((self.day / "frames").exists())

    def test_distinct_sessions_and_calendar_validation(self):
        for session in ("morning", "evening"):
            self.run_helper(self.day / session, "--prepare", "videos")
            self.assertTrue((self.day / session / "videos").is_dir())
        for name in ("20230229", "20241301", "undated"):
            self.run_helper(self.root / name, "--prepare", "videos", ok=False)
            self.assertFalse((self.root / name).exists())

    def test_refresh_twice_and_move_session(self):
        self.require_links()
        sources = {
            "clips/player": "reports/player/clips", "frames/player": "reports/player/frames",
            "clips/opponent": "reports/opponent/clips", "frames/opponent": "reports/opponent/frames",
            "clips/highlights": "highlights/Clips", "frames/highlights": "highlights/Previews",
        }
        for shortcut, path in sources.items():
            source = self.day / path
            source.mkdir(parents=True)
            (source / "sample").write_text(shortcut)
        self.run_helper(self.day)
        self.run_helper(self.day)
        moved = self.root / "archive" / self.day.name
        moved.parent.mkdir()
        self.day.rename(moved)
        for shortcut, path in sources.items():
            link = moved / shortcut
            self.assertTrue(link.is_symlink(), shortcut)
            self.assertFalse(link.readlink().is_absolute())
            self.assertTrue(link.samefile(moved / path))
            self.assertEqual((link / "sample").read_text(), shortcut)

    def test_keep_existing_file(self):
        (self.day / "reports/player/clips").mkdir(parents=True)
        (self.day / "clips").mkdir()
        occupied = self.day / "clips/player"
        occupied.write_text("keep")
        self.run_helper(self.day, ok=None)
        self.assertEqual(occupied.read_text(), "keep")

    def test_portable_fallback_when_directory_links_are_unavailable(self):
        target = self.day / "highlights/Previews"
        target.mkdir(parents=True)
        with patch.object(Path, "symlink_to", side_effect=PermissionError), patch("sys.stderr"):
            workspace(self.day)
            workspace(self.day)
        page = self.day / "frames/highlights.html"
        urls = []

        class Links(HTMLParser):
            def handle_starttag(self, tag, attrs):
                if tag == "a":
                    urls.append(dict(attrs)["href"])

        Links().feed(page.read_text(encoding="utf-8"))
        self.assertEqual(len(urls), 1)
        self.assertFalse(Path(urls[0]).is_absolute())
        self.assertTrue((page.parent / urls[0]).samefile(target))
        self.assertFalse((self.day / "clips").exists())

    def test_keep_unrelated_link_and_never_prepare_through_a_link(self):
        self.require_links()
        other = self.root / "elsewhere"
        other.mkdir()
        (self.day / "highlights/Clips").mkdir(parents=True)
        (self.day / "clips").mkdir()
        occupied = self.day / "clips/highlights"
        occupied.symlink_to(other, target_is_directory=True)
        self.run_helper(self.day, ok=None)
        self.assertTrue(occupied.samefile(other))
        (self.day / "reports").symlink_to(other, target_is_directory=True)
        self.run_helper(self.day, "--prepare", "player", ok=False)
        self.assertEqual(list(other.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
