"""Prepare a dated tennis session and refresh shortcuts to its local media."""

import argparse
from datetime import date
import os
from pathlib import Path
import re
import sys


FOLDERS = {
    "player": "reports/player",
    "opponent": "reports/opponent",
    "highlights": "highlights",
    "videos": "videos",
    "social": "social/platform-edits",
    "rednote": "social/rednote",
}


def directory(path, create=False):
    """Never follow a linked directory when preparing or indexing a session."""
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError(f"Expected a real directory: {path}")
    if create:
        path.mkdir(exist_ok=True)
    if path.exists() and not path.is_dir():
        raise NotADirectoryError(path)
    return path.is_dir()


def session_root(folder, create):
    root = Path(os.path.abspath(folder))
    day = root
    if not re.fullmatch(r"[0-9]{8}", root.name):
        day = root.parent
        if (not re.fullmatch(r"[0-9]{8}", day.name) or
                root.name.casefold() in {"clips", "frames", "reports", "highlights", "videos", "social"}):
            raise ValueError("Use a YYYYMMDD folder or YYYYMMDD/session-name")
    date.fromisoformat(day.name)  # Reject impossible dates before writing anything.
    if create:
        day.parent.mkdir(parents=True, exist_ok=True)
    if not directory(day, create) or not directory(root, create):
        raise ValueError("No existing session. Use --prepare to start one.")
    return root


def shortcut(link, target):
    relative = os.path.relpath(target, link.parent)
    fallback = link.with_suffix(".html")
    if link.is_symlink() and os.readlink(link) == relative:
        return
    if os.path.lexists(link) or os.path.lexists(fallback):
        print(f"Kept existing {link.name} entry in {link.parent}. Media: {target}", file=sys.stderr)
        return
    try:
        link.symlink_to(relative, target_is_directory=True)
    except (OSError, NotImplementedError):
        # Windows and some shared drives disallow links. The relative URL uses
        # only the fixed directory names from FOLDERS and the media mapping.
        url = Path(relative).as_posix() + "/"
        with fallback.open("x", encoding="utf-8") as page:
            page.write(f'<!doctype html><meta charset="utf-8"><title>{link.name}</title>'
                       f'<a href="{url}">{url}</a>\n')
        print(f"Directory links unavailable. Open {fallback}", file=sys.stderr)


def workspace(folder, prepare=()):
    root = session_root(folder, bool(prepare))
    for name in prepare:
        path = root
        for part in Path(FOLDERS[name]).parts:
            path = path / part
            directory(path, create=True)

    # The viewers and renderers need the actual files inside their own bundles.
    # Only the navigation entries at the session level are shortcuts.
    for label in ("player", "opponent", "highlights"):
        bundle = root / FOLDERS[label]
        if not directory(bundle.parent) or not directory(bundle):
            continue
        sources = ("Clips", "Previews") if label == "highlights" else ("clips", "frames")
        for group, source in zip(("clips", "frames"), sources):
            target = bundle / source
            if directory(target):
                directory(root / group, create=True)
                shortcut(root / group / label, target)
    return root


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="YYYYMMDD or YYYYMMDD/session-name")
    parser.add_argument("--prepare", nargs="+", choices=FOLDERS,
                        help="Create only the output folders needed for this request")
    args = parser.parse_args()
    try:
        print(workspace(args.folder, args.prepare or ()))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
