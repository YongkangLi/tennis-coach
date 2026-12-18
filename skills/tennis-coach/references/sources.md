# Included components

Local upstream copies are under lib. Each folder includes its MIT license. No model weights ship here. The upstream NOTICE and Apache 2.0 text describe the optional MediaPipe pose model.

- [Tennis Video Coach Report](https://github.com/Vivixiao980/tennis-video-coach-report), main, tennis-video-coach-report/scripts/split_rallies.py. Motion smoothing, modes, thresholds, interval logic and metadata. The wrapper decodes timestamped low-resolution frames and adjusts for background movement.
- [Rate My Tennis](https://github.com/dukesky/rate-my-tennis-skill), master, plugins/rate-my-tennis/skills/rate-my-tennis. Pose backend, phase measurements, coaching references, and scoring. The wrapper restricts the model pass to manually verified windows.
- [FFmpeg Skill](https://github.com/kajisho5/ffmpeg-skill), plugin distribution 4.40.24. Probe, cut, join, sync and supporting modules. The local scripts add shot timing, court-aware review, synchronized panels, captions and a practice log.

Third-party copies are included for local execution. Local video processing works offline after installation. For optional pose analysis, install a compatible MediaPipe package and put the official Pose Landmarker Full task file in lib/strokes/assets/pose_landmarker_full.task. Use the model source in lib/strokes/NOTICE.
