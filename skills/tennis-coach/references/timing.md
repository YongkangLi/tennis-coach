# Working with recordings

For a new session, set D to the recording date folder, T to temporary storage and V to the input video. For example, to trim the player's rallies use the following setup. For the opponent, change both instances of `player` to `opponent`.

    python "$S/scripts/workspace.py" "$D" --prepare player
    R="$D/reports/player"

Record all edit points in seconds from the start of the named, untrimmed file. On variable frame rate sources use timestamps. Sync by the motion of the same racket or ball at distinctive contacts. Allow for the sound travel time across the court. For two continuous recordings try `python "$S/lib/ffmpeg/sync.py" "$V" "$B" --max-offset 600 --json`. Its positive offset means B started later, so subtract that offset to get B time. Opposite microphones can emphasize different players. Check the result visually. For matches (a1,b1) and (a2,b2) use b = b1 + (a-a1)*(b2-b1)/(a2-a1). If an intervening rally fails, split at edits or use separate verified starts per excerpt. For three or more views repeat relative to the same original.

For an accessible SwingVision session, inspect the type and the visible player for each side. Use shot times where available. A compatible local shot JSON contains a list or a data array of records with sid, pid, started_at (timezone included), player (host or guest), hit_type, hit_wing, optional hidden. Group IDs can skip numbers. The index omits isolated feeds, groups outside the primary footage and groups without a target hit by default. It includes serve attempts. Distinguish feeds, serves and returns when computing rates. Check tags manually. A net clearance tag alone cannot establish a ball landed in.

    python "$S/scripts/session.py" "$V" "$T/index.json" --shots "$T/shots.json" --origin "$UTC_START" --player guest --hand right

The origin is the local recording's frame zero as an ISO timestamp, for example from ffprobe creation_time if that marks recording start. This estimates residual offset and drift from the chosen player's impact sounds. Inspect the returned anchors. With a short or edited recording specify verified --offset in seconds added to (shot time minus origin) and --drift in seconds per hour. Use --all-players to include groups with just the partner. For ordinary videos without logs use the motion mode in SKILL.md. The index schema is source basename, duration and clips, each with a unique integer id, start, end and shots (possibly empty). A shot stores id, t in source seconds, focus boolean and kind. Overlap caused by padding may need adjustment. Always preserve contact and recovery.

For a synchronized two-panel edit, supply a JSON plan like this. Width, height, x and y are in input pixels. Omit crops to fit the entire image. Label source seconds consistently. Set mute to true for a silent primary recording. Speed from 0.5 to 2 applies to both views. Each segment has independent starts a and b. Use short segments with negligible internal drift.

    {"left":"SIDE","right":"BASELINE","segments":[
      {"a":10.2,"b":15.5,"length":4.0,"speed":0.5,"title":"Forehand recovery","tag":"Half speed","cue":"Watch the first step after contact."}
    ]}

    python "$S/scripts/angles.py" "$V" "$B" "$T/plan.json" "$R/Coaching.mp4"

Use a new output path. For a local targeted review, small excerpts are sufficient. Check the framing of moving subjects and the full toss.

## Gaps and multiple inputs

A motion search can miss a low forehand even if the person stays centered. Check some gaps against impact sounds and visible swings. Try a tighter normalized region, particularly on tracking cameras. When an event is known, step through it directly. Use the original PTS for the edit, since the video and audio streams can start at different times.

For excerpts from different sources, extract each interval separately, then concatenate compatible excerpts with independent audio trims. For example, change the times to the selected shots.

    python "$S/scripts/workspace.py" "$D" --prepare videos
    python "$S/lib/ffmpeg/cut.py" "$V" --start 6.2 --end 9.5 --accurate --no-keep-hevc -o "$T/a.mp4"
    python "$S/lib/ffmpeg/cut.py" "$OTHER" --start 7.0 --end 10.1 --accurate --no-keep-hevc -o "$T/b.mp4"
    python "$S/lib/ffmpeg/join.py" "$T/a.mp4" "$T/b.mp4" -o "$D/videos/Selection.mp4"

For the entire session or a favorites export use the same-source H.264 clips and index already produced by trim.py. These commands reuse the video stream and rebuild audio on one timeline. They also add a chapter per clip with the original start time. The optional selection file is a JSON array of clip IDs as saved by the viewer. Choose only the requested outputs.

    python "$S/scripts/continuous.py" "$R"
    python "$S/scripts/continuous.py" "$R" --ids "$T/favorites.json" --name "Favorites.mp4"

For a reviewed index and a new output directory R, render all intervals with

    python "$S/scripts/trim.py" "$V" "$T/index.json" "$R"
    python "$S/scripts/workspace.py" "$D"

To trim just selected rallies, supply --ids 4,12,8. For the side-by-side player detail and full court from a single recording, use the same recording twice with the same start in each panel. Label the crop clearly.
