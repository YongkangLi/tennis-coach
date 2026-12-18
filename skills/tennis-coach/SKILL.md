---
name: tennis-coach
description: Trim tennis footage into rallies, coach a player or opponent, align multiple camera angles, and edit slow-motion highlights with an offline picker, shot-synced music and Instagram, Facebook, TikTok or RedNote (小红书) exports. Use for new recordings or follow-up edits from a tennis review.
---

# Tennis Coach

Use the relevant workflow below. Set S to this skill's directory. Work in a new output folder alongside the user's recording. Preserve the source. Keep credentials, private links, raw tracking data and working files out of deliverables. All scripts use local files.

## Setup and footage

Use Python 3.11+, FFmpeg and ffprobe on PATH. The Python dependencies are in requirements.txt. Use an existing compatible environment, or a virtual environment with the skill's requirements. The optional MediaPipe model is separate. For frame review without pose estimation use evidence.py --no-pose.

- Probe new recordings with `python "$S/lib/ffmpeg/probe.py" "$V" --compact`. Verify the intended player, handedness and any changes of ends using early, middle and late frames. An opponent review needs its own player label and progress file.
- For a second angle, shot logs or motion-based cuts, use [timing and clips](references/timing.md). Check alignment at separated contacts and again for each chosen excerpt. A side angle helps with spacing and recovery. A full court shows placement.
- Inspect boundaries for dead time, feeds and clipped serves. Confirm automated tags against nearby frames. Keep attempted returns separate from ordinary groundstrokes. State what was actually inspected.

## Highlights and personalized edits

Follow [highlights](references/highlights.md). Draft candidates from a shot index or mark them directly from video. Favor clear consecutive strokes, movement, placement and variety. Generate a first cut and local HTML picker with scripts/highlights.py. For a follow-up, reuse the existing Selection.json and numbered clips. Render the exact requested order from comma-separated IDs or an exported picks.json. Add an alternate replay or music when requested. Check the cuts, shot sounds, playback and final duration.

For a post-ready video, use the [social edit settings](references/highlights.md#5-edit-for-a-social-platform). Match the requested platform and language, check the actual framing and pace, and deliver local media. Do not post to an account.

## Coaching and opponent study

- Use the [stroke checkpoints](lib/strokes/references/checkpoints.md) and [scoring guide](lib/strokes/references/scoring.md) as coaching heuristics. Compare routine, strong and difficult shots across the session. For each grade use at least three readable actions. Show sample sizes and leave unsupported strokes ungraded. If estimating level, give a plausible range, confidence and limitations of practice footage. Never infer competitive results from technique.
- Log reviewed moments in CSV with side_seconds,stroke,observation. That time column means seconds in the primary video, including a baseline view when that is primary. Run `python "$S/scripts/evidence.py" "$V" "$T/observed.csv" "$T/evidence" --hand right --no-pose` with the correct hand. Crop to the player if needed. Inspect frame strips and recheck doubtful contacts. Validate any pose estimates visually.
- Compare two specific sequences, identify one useful cue and give a drill with a measurable goal. For an opponent, contrast return and rally patterns, consider the warm-up and difficulty of incoming balls, and suggest tactics the user can test. Distinguish platform tags from direct observations.
- Follow [the review format](references/review.md) to make the local report with video, drills and a progress snapshot. Use scripts/angles.py for paired views. Validate playback, links, chapter boundaries and the displayed clock.

See [sources and licenses](references/sources.md) for third-party components.
