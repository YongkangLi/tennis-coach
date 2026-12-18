# Creating a review

Use `R="$D/reports/player"` for the player or `R="$D/reports/opponent"` for the opponent. Place the selected frame strips in `$R/frames/` and use paths like `frames/example.jpg` in the report. Keep supporting videos in R so the viewer still works when the session moves.

Run trim.py first. Set camera to the primary view name if different from Side camera. Write a UTF-8 notes.json in the same output folder. The skill does not assign grades from statistics. Base findings on the actual clips and specify the rubric, evidence and uncertainty. For an edit-only request, the clips, index, CSV or reel may be enough. Do not invent a coaching assessment to fill a page.

    python "$S/scripts/review.py" "$R" "$R/notes.json"
    python "$S/scripts/workspace.py" "$D"

This writes Review.html and tennis-progress.json. Keep them beside clips/, index.json, rallies.csv and any referenced media. Pass --previous with the path to another compatible tennis-progress.json for a prior score comparison. Match the player's identity, recording context and rubric before drawing a trend. A different shirt alone should not change an established player key. Summarize progress from comparable sessions, not from a change of camera.

Use the following fields in notes.json. A clip browser can omit scores and drills when no coaching was requested.

- date (YYYY-MM-DD), player (stable local label), context, title (main takeaway), focus (brief cue and what to watch).
- level, confidence and limit are strings. If there is no supporting match evidence, describe technique only. A video estimate is informal. Avoid automatic NTRP to UTR conversions.
- scores is an object of stroke names to numeric scores out of 100. scoreNotes uses the same keys with a brief reason. dimensions is an object of movement labels to numbers out of 10. Omit unsupported dimensions. sample explains the selection, readable counts and bias.
- metrics is an optional array of objects with label, n and total for rates with known positive denominators. finding explains their source, potential confounders and implications. summary describes which clips were retained. method explains source clocks, limitations and validation. source can link to the user's ordinary SwingVision share page.
- drills is a list of four-string arrays containing a duration, title, steps and measurable goal. Give a dose that suits the practice context.
- Optional features is a list of videos, e.g. `[{"name":"Forehand comparison","file":"Coaching.mp4","poster":"frames/example.jpg","chapters":[[0,"First swing"],[7.4,"Second swing"]]}]`. Chapter values are playback seconds in that file after speed changes. Poster and chapters are optional. Set continuous to "All clips.mp4" if you created it.
- Optional images is a list of frame sequences with file, title, text, and optional id (clip ID) and t (original seconds) for jumping to the clip. Set frameTitle to the specific comparison. Select only useful strips from evidence.py. Its frame labels are in seconds. Check near-contact identification and resample a few frames either way if needed.

Keep media paths local and relative to the review. Leave out raw exports, locations, identifying account fields and signed links. Check the page offline. Test a video, chapter button, filter and source-time link. The viewer works from the file system and does not require a service.
