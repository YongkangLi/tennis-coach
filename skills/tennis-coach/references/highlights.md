# Highlights and custom reels

Use S for the skill directory and H for a new output folder. The commands below take local files. Keep the edit plan and recordings outside the skill. Working from one angle is enough.

## 1. Choose candidates

If the session or review index includes verified shot times, start with

    python "$S/scripts/highlights.py" suggest index.json plan.json --limit 18 --min-hits 2 --max-hits 4

The draft favors mixed strokes and includes one sequence per rally. It relies on shot labels. It cannot judge swing quality or confirm winners. Inspect each sequence, remove false contacts and re-order the list by editorial preference. With a motion-only index, review the candidate windows and write the plan directly. Do not count feeds as strokes or combine separate rallies as consecutive shots.

When no other preference is given, aim for two to four consecutive shots by the chosen player per candidate. Include enough lead for preparation and enough tail to see recovery or landing. Choose an appealing first shot, mix types of movement and end with a clear finish. Describe what is visible. Keep clip numbers stable after the user sees the picker.

## 2. Edit the plan

Times in start, end, hits and poster are seconds from the start of the primary recording. Include the chosen player's racket contacts, in rising order. The following is a complete single-camera example.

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

The required clip fields are number (unique positive integer), start, end and hits. Each highlight can cover up to 180 seconds. Use trim.py for longer rallies. Optional controls per clip follow.

- speed from 0.5 to 1 and window from 0 to 5 seconds. Defaults give half speed for 0.48 seconds centered on each hit, with gentler transitions on either side. Use speed 1 for real time. Overlapping windows share one clock. Audio slows with the footage. Output is 720p at 60 fps. Slow motion holds real source frames.
- crop as [width,height,x,y] in even pixels. Keep the whole player, toss, racket and feet in the frame. Without a crop the full view fits the canvas.
- angle as {"start": 55.1, "switch": 46.5} on clip 2. In this example the second recording at 55.1 seconds corresponds to primary time 41.1. The edit changes angle at primary time 46.5. The cameras must cover the same source interval.
- Alternatively use {"start": 55.1, "replay": true} as angle to append the entire rally at normal speed from the second view. Either mode accepts a separate crop inside angle. Court audio always comes from the primary recording, including during the replay. Verify sync on each excerpt. For additional views, use separate plans or the paired review tool.

## 3. Render candidates and the picker

    python "$S/scripts/highlights.py" build side.mp4 plan.json "$H" --target 90

Supply --angle court.mp4 if a clip specifies angle. Target is in seconds. The first cut uses the list prefix closest to that length, or the explicit order in --ids 2,1. Build in an empty directory. Inspect the exported cut and each poster before presenting the result.

Open Pick your clips.html in a browser. Keep it beside Clips/, Previews/, Selection.json and Highlights.mp4. The page runs offline. Select with +, move picks with arrows, and preview them in order. The preview queue plays individual clips with court sound. Download picks.json or copy the numbers into Codex. Browser storage is optional and may be unavailable for local files. A saved selection is a plain JSON array of unique integer IDs, for example [2,1].

## 4. Render the user's selection

    python "$S/scripts/highlights.py" reel "$H" --picks picks.json --music auto -o final.mp4
    python "$S/scripts/highlights.py" reel "$H" --ids 02,01 -o court-only.mp4

Use the picks with the matching folder. Respect the chosen order even if it differs from the target duration. To change a camera cut or slow-motion window, revise the original plan and build to a new directory retaining the same IDs. The reel command reuses the numbered clips without re-encoding their video. It also accepts the earlier list-style Selection.json paired with 60 fps Clips/NN.mp4 files and clip-relative keytimes.

Build and reel both accept --music none (default), --music auto or --music "/path/to/a song.wav". Auto generates an original instrumental, timing rhythmic accents to verified hits, including replays. A supplied track keeps its tempo, loops or trims to fit, and ducks under the impacts with percussion accents. Use audio the user can use. Adjust --volume from 0 to 4, default 1. Check the mix near the first and last contact and at each camera cut. Confirm audio and video finish together and chapters match the selection.
