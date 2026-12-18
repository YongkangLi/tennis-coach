# Highlights and custom reels

**English** · [简体中文](highlights.zh-CN.md) · [Français](highlights.fr.md) · [Español](highlights.es.md)

One camera is enough. Use local files and keep the recordings and edit plan outside the skill folder.

In a macOS or Linux terminal, activate your Python environment and open the folder containing `side.mp4`. Set `S` to the installed skill and replace `20250412` with the recording date or the path to the existing session. Keep the same terminal open. The last command prints the path to your temporary plan. If you already built the picker, go straight to section 4 with the same `D` and `H`.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/tennis-coach"
D=20250412
H="$D/highlights"
T=$(mktemp -d)
python "$S/scripts/workspace.py" "$D" --prepare highlights
printf '%s\n' "$T/plan.json"
```

## 1. Choose candidates

If the session or review index includes verified shot times, start with this command.

```sh
python "$S/scripts/highlights.py" suggest "$D/reports/player/index.json" \
  "$T/plan.json" --limit 18 --min-hits 2 --max-hits 4
```

The draft favors mixed strokes and includes one sequence per rally. It relies on shot labels. It cannot judge swing quality or confirm winners. Inspect each sequence, remove false contacts and re-order the list by editorial preference. With a motion-only index, review the candidate windows and write the plan directly. Do not count feeds as strokes or combine separate rallies as consecutive shots.

When no other preference is given, aim for two to four consecutive shots by the chosen player per candidate. Include enough lead for preparation and enough tail to see recovery or landing. Choose an appealing first shot, mix types of movement and end with a clear finish. Describe what is visible. Keep clip numbers stable after the user sees the picker.

## 2. Edit the plan

Times in `start`, `end`, `hits` and `poster` are seconds from the start of the primary recording. In `hits`, list the chosen player's racket contacts in chronological order. The following is a complete single-camera example.

Save your edits at the printed path `$T/plan.json`. If you have no shot index, adapt the example below to your footage.

```json
{
  "title": "Baseline practice",
  "clips": [
    {
      "number": 1,
      "title": "Backhand on the run",
      "category": "Movement",
      "detail": "Two backhands with a change of direction.",
      "start": 12.5,
      "end": 19.1,
      "hits": [13.8, 17.6],
      "poster": 17.7
    },
    {
      "number": 2,
      "title": "Serve and forehand",
      "category": "Serve",
      "start": 41.1,
      "end": 47.8,
      "hits": [43.0, 46.2]
    }
  ]
}
```

The required clip fields are `number` (a unique positive integer), `start`, `end` and `hits`. Each highlight can cover up to 180 seconds. Use `trim.py` for longer rallies. You can adjust these settings for each clip.

- **Slow motion.** Set `speed` from 0.5 to 1 and `window` from 0 to 5 seconds. Defaults give half speed for 0.48 seconds centered on each hit, with gentler transitions on either side. Set `speed` to `1` for real time. Overlapping windows share one clock. Audio slows with the footage. Output is 720p at 60 fps. Slow motion holds real source frames.
- **Framing.** Set `crop` to `[width,height,x,y]` in even pixels. Keep the whole player, toss, racket and feet in the frame. Without a crop the full view fits the canvas.
- **Camera switch.** Try setting `angle` to `{"start": 55.1, "switch": 46.5}` on clip 2. In this example the second recording at 55.1 seconds corresponds to primary time 41.1. The edit changes angle at primary time 46.5. The cameras must cover the same source interval.
- **Alternate replay.** Set `angle` to `{"start": 55.1, "replay": true}` to append the entire rally at normal speed from the second view. Either mode accepts a separate `crop` inside `angle`. Court audio always comes from the primary recording, including during the replay. Verify sync on each excerpt. For additional views, use separate plans or the paired review tool.

## 3. Render candidates and the picker

```sh
python "$S/scripts/highlights.py" build side.mp4 "$T/plan.json" "$H" --target 90
python "$S/scripts/workspace.py" "$D"
```

Supply `--angle court.mp4` if a clip specifies `angle`. Set `--target` in seconds. The first cut takes clips from the start of the list until the duration is as close as possible to the target. You can also specify an order with `--ids 2,1`. Build in an empty directory. Inspect the exported cut and each poster before presenting the result.

Open `highlights/Pick your clips.html` in a browser. Keep it beside `Clips/`, `Previews/`, `Selection.json` and `Highlights.mp4`. The page runs offline. Add clips with `+`, reorder them with the arrows and click **Play picks** to preview them with court sound.

The second command makes shortcuts under `clips/` and `frames/` so you can browse those files without copying them. On systems that block directory shortcuts, open `highlights.html` in either folder and follow the link.

Choose **Export style**. **Play picks** and the selection timer use the full, unstyled clips. **First cut** plays the already rendered file. Choosing a different style changes the next export.

- **Save picks** downloads `picks.json`. Original saves a list of unique clip numbers such as `[2,1]`. A social edit saves the order and platform together, for example `{"ids":[2,1],"platform":"instagram"}`. Save before closing the page because some browsers forget selections in local files.
- **Copy numbers** or **Copy request** puts the order or a social editing request on the clipboard for Codex.

For an earlier build, `python "$S/scripts/highlights.py" picker "$H"` adds `Choose export style.html` alongside the original page. Keep the original files together. Older list-style selections need `reelStart` markers to reconstruct the first cut in the new page.

## 4. Render the user's selection

For a landscape reel, save the downloaded `picks.json` beside the picker or substitute its full path. The second command uses clip numbers directly. For a platform edit, save the video and its cover under `social/platform-edits/` as in section 5.

```sh
python "$S/scripts/highlights.py" reel "$H" --picks "$H/picks.json" \
  --music auto -o "$D/videos/final.mp4"
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o "$D/videos/court-only.mp4"
```

Use the picks with the matching folder. Respect the chosen order even if it differs from the target duration. To change a camera cut or slow-motion window, revise the original plan and build to a new directory retaining the same IDs. Original mode reuses the numbered clips without re-encoding their video. Social edits encode a new MP4 and leave those clips untouched. It also accepts the earlier list-style `Selection.json` paired with 60 fps `Clips/NN.mp4` files and clip-relative `keytimes`.

## 5. Edit for a social platform

Use the name of the destination in a request, or specify `--platform` on `build` or `reel`. An explicit platform overrides the saved choice. Without a choice, the original stays at 1280×720. Keep the order of explicit picks. If you are choosing the clips yourself, pick the clearest opening exchange before you build the first cut.

| Platform | Picture | Edit the viewer will see |
| --- | --- | --- |
| `instagram` | 1080×1920 | Lead with a fluid swing. A serif headline and three frames around the first contact sit outside the full-width shot. Keep up to 1.15 s before the first contact and 1.55 s after the last. |
| `facebook` | 1080×1920 | Let the point develop from setup to recovery. Put a short title above it and one sentence of context from `detail` below it. |
| `facebook-feed` | 1080×1350 | The same full point and context in a 4:5 frame. |
| `tiktok` | 1080×1920 | Open on a question the point answers. Use hard cuts, punchy titles and colored marks on contact. Keep up to 0.6 s before the first hit and 1 s after the last. |
| `rednote` | 1080×1440 | A practice journal for Xiaohongshu (小红书). Keep the entire clip. Pair a concrete observation with a brief `detail` about what to try next. |

Try the same two points as a TikTok with a cover and an original soundtrack.

```sh
python "$S/scripts/highlights.py" reel "$H" --ids 02,01 --platform tiktok \
  --headline "Where does the serve leave space?" --music auto \
  --cover "$D/social/platform-edits/tiktok.jpg" -o "$D/social/platform-edits/tiktok.mp4"
```

- **Timing.** The cuts use the marked contacts, including any replays. They keep the intervening footage intact. Clips marked as having a second camera keep their entire tail so the viewer can see the bounce. Check the toss and landing. Use `--keep-timing` to preserve the full clips. The first-cut target considers the edited lengths. An explicit order always includes every pick.
- **Framing.** The default preserves the entire clip on a portrait canvas. Try `--zoom 1.4` for a closer view. `--focus-x 0.5` alone fills the canvas with a fixed crop at the horizontal midpoint. Use both for a custom crop. On two-angle clips, `--zoom` alone leaves the full width intact because a single crop rarely fits both views. Check the ball, feet, racket and both camera angles throughout. Revert to the full view if a player leaves frame.
- **Words.** Write short, verified clip titles, categories and notes in the audience’s language. They can appear on screen. Keep private names and links out of these fields. `--headline` changes only the first title on screen. `--no-text` hides the new graphics. It leaves any labels already in the footage intact. `--font` takes a local font file if needed for the script. Tight framing may omit detail text or the Instagram strip.
- **Delivery.** Use fresh filenames. Inspect the JPEG from the first contact and check the exported video on a portrait display. For a post-ready request, deliver the local MP4, a cover and a short suggested caption. Nothing uploads. Render each destination separately from the same numbered clips.

These are creative presets. For platform guidance see [Meta on Reels](https://www.facebook.com/business/learn/lessons/create-fb-ig-reels) and [TikTok’s creator tips](https://newsroom.tiktok.com/5-tips-for-tiktok-creators?lang=en). Check current upload limits separately when a post depends on them.

## 6. Choose the sound

Both `build` and `reel` accept three music options. The mix uses the final edit’s timing.

- `--music none` keeps only the court sound. This is the default.
- `--music auto` generates an original instrumental, timing rhythmic accents to verified hits, including replays.
- `--music "/path/to/a song.wav"` keeps the track's tempo, loops or trims it to fit and lowers the volume at impacts while adding percussion accents. Use a track you have permission to use.

Adjust `--volume` from 0 to 4. The default is 1. Check the mix near the first and last contact and at each camera cut. Confirm audio and video finish together and chapters match the selection.
