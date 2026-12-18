# Tennis Coach for Codex

**English** · [简体中文](docs/zh-CN/README.md) · [Français](docs/fr/README.md) · [Español](docs/es/README.md)

Turn a practice recording into a rally library, an evidence-based coaching review or a highlight reel you can edit in a browser.

**Pick the clips yourself.** Codex can propose consecutive shots, slow down the swings and make a first cut. Open the local picker to preview, filter, add and reorder clips. Export your picks or paste the numbers back into Codex. The final MP4 has chapters in your chosen order.

| Task | What you get |
| --- | --- |
| Trim a practice session | Numbered rally clips, timestamps, a searchable local viewer and optional continuous playback |
| Review a player or opponent | Frame sequences, coaching observations, informal stroke grades and drills |
| Combine cameras | Synchronized coaching panels, a mid-rally camera switch or a real-time replay |
| Build highlights | Individual slow-motion MP4s, poster frames, a first cut and an offline picker |
| Score the reel | Court sound alone, an original instrumental timed to contacts or a local music track mixed under the impacts |

## Install

Ask Codex to install the [skill folder](skills/tennis-coach) with this prompt.

> Use $skill-installer to install tennis-coach from https://github.com/YongkangLi/tennis-coach/tree/main/skills/tennis-coach

For manual installation, clone this repository and copy `skills/tennis-coach` into your Codex skills directory. Keep its subdirectories together. Restart Codex to load the skill.

Use Python 3.11 or newer. Install FFmpeg and ffprobe on your `PATH` with support for H.264 encoding through libx264 and AAC audio. If you installed just the skill, ask Codex to set up a Python environment using the skill’s `requirements.txt`.

For the demo, clone the full repository to get the `examples/` folder. Skip this step if you already have a copy.

```sh
git clone https://github.com/YongkangLi/tennis-coach.git
cd tennis-coach
```

From the repository root in a macOS or Linux terminal, create an environment and install the Python dependencies.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r skills/tennis-coach/requirements.txt
```

Tell Codex which Python environment to use if needed. Optional MediaPipe pose analysis requires a separate model. The default visual workflow works without it.

## Example prompts

> $tennis-coach Review the player in blue in practice.mp4. Compare a balanced forehand with a rushed one. Give me two drills and clips I can replay.

> $tennis-coach Compare my opponent's returns and rally shots. Separate warm-up drills from open play. Show which patterns are worth testing next time.

> $tennis-coach Use side.mp4 and baseline.mp4. Find rallies with at least two of my shots, especially good movement or a clean finish. Make a 90-second first cut and an interactive picker.

> $tennis-coach Render my picks 04, 02, 09 in that order. Replay the last rally from the second camera and add original music synchronized with the shots.

## Try the picker without a recording

From the repository root with the environment activated, run the demo in a new folder.

```sh
python examples/demo.py demo-output
```

Open `demo-output/Picker/Pick your clips.html`. The demo generates simple court diagrams and synthetic hits locally. Add clips with `+`, move them with the arrows and choose a platform under **Export style**. **Play picks** always previews the individual clips with court sound. Styling and music come at export.

Use **Copy numbers** for the original edit or **Copy request** for a social edit, then paste into Codex. **Save picks** downloads `picks.json` with your clip numbers in order and the platform if you chose one.

Ask Codex to render your picks or try this example with clips 03 and 01.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --music auto -o demo-output/final.mp4
```

Replace `--ids 03,01` with `--picks /path/to/picks.json` to use a saved selection. Pick a new output filename for every edit.

## Export the same points for social media

> $tennis-coach Turn clips 03 and 01 from demo-output/Picker into an Instagram Reel, in that order. Put “Side to side” over the first clip and sync the music to the shots.

```sh
python skills/tennis-coach/scripts/highlights.py reel demo-output/Picker \
  --ids 03,01 --platform instagram --headline "Side to side" \
  --music auto -o demo-output/instagram.mp4
```

| `--platform` | Format | Edit |
| --- | --- | --- |
| `instagram` | 9:16 | Clean titles and tighter cuts |
| `facebook` | 9:16 | Full points with titles for Reels |
| `facebook-feed` | 4:5 | The same points and titles for the feed |
| `tiktok` | 9:16 | Quick cuts with accents on contact |
| `rednote` | 3:4 | A practice journal for Xiaohongshu |

The default is the original 16:9 edit. For social edits, replace `--headline "Side to side"` with `--no-text` to skip titles. Add `--keep-timing` to keep each clip intact. Omit `--music auto` for court sound alone. The MP4 stays on your computer. Nothing gets posted.

## Working with real footage

**One folder per practice.** Codex keeps each session under its recording date, such as `20250412/`. Return to that folder for follow-up edits. Your original recordings stay where they are unless you ask to move them.

| Inside the date folder | What to open |
| --- | --- |
| `videos/` | Finished reels and standalone edits |
| `reports/player/`, `reports/opponent/` | Each player's `Review.html`, supporting clips and progress |
| `highlights/` | `Pick your clips.html` and the first cut |
| `clips/`, `frames/` | Shortcuts to rally clips, swing sequences and highlight previews |
| `social/platform-edits/`, `social/rednote/` | Platform videos and covers, or a RedNote post package |

Only the folders you need appear. Keep the session together when moving it. The [folder helper](skills/tennis-coach/scripts/workspace.py) can recreate missing shortcuts without copying the footage.

- [Recording and camera alignment](skills/tennis-coach/references/timing.md) covers motion detection, local shot logs, synchronized views and trimming.
- [Highlight plan format and commands](skills/tennis-coach/references/highlights.md) explains contact timing, speed, cropping, alternate angles, selection and music.
- [Coaching review format](skills/tennis-coach/references/review.md) describes reports, video chapters and player progress.

Motion detection finds candidate intervals. Check actual swings before scoring or timing music. Use a compatible shot log or mark contact times from video. A practice-based level estimate is informal. Opponent patterns depend on the sample, incoming shots and type of practice.

The processing scripts and HTML viewers work locally. Use authorized footage and music. Keep recordings, generated reviews and match links outside the repository. The software includes no recordings, credentials or model weights.

## Test and license

Run `python -m unittest discover -s tests -v` to test on temporary synthetic media.

The new code is [MIT licensed](LICENSE). The three bundled community components retain their own license files and notices. See [credits and optional model details](skills/tennis-coach/references/sources.md). This is an independent community skill.
