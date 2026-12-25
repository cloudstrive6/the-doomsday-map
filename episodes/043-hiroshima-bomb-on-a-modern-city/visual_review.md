PASS

Round 3 (final), 2026-12-25. All stills re-rendered from the current episode.json (saved 05:59:44, unchanged during the render): one near the end of each shot, the cold open and extra frames on the map shots. The round 2 fix frames were checked at half size, the rest on the contact sheet and in the earlier sweep of this round. build/validate.txt says ok, with no retention: lines and no pace: lines (count 0). Shorts and thumbnails do not exist yet and were not reviewed. Frame names are fNNNNN.png (frame number at 60 fps).

## Round 2 findings

1. Fixed. "TOKYO" is gone from c1-japan (f02100, f02172, f02209) and c2-2017 (f09960, f10260). It stays in c2-goal, on its own dot in the right place (f11815).
2. Fixed. The 4.5 km windows ring is whole from arrival to the end of the cold open (f00516, f00552, f00583, f00594). The banner has gone before the ring appears, and every ring label is clear.
3. Fixed. The yellow plate reads "SAME EDGE: 15 KT WINDOWS · 4.5 KM" (f29580, f29582).
4. Fixed. The teal dot is named "SHAREO" (f12054, f12060).

## Checked and fine

- Frame 0 is a finished map. The flash lands on the target just after 4 s under a readable banner that is clear of the tag and clock.
- Corner tags are present and match their sections.
- No label is cut off at a frame edge or printed over the tag, clock, caption or other text in the frames checked.
- No attacker or delivery is shown, which is correct for this script.
- The end slate keeps its half-empty layout.

## Shorts review, 2026-12-25: FAIL

The PASS above covers the long video only. This section covers the three Shorts and blocks them. Stills of every shot in s1, s2 and s3 were rendered at 1080x1920 from the staged episode.json files (20 per Short, frame numbers are on each Short's own 60 fps timeline). Thumbnails were not reviewed here. `python -m studio shotlist 043` ran clean (build/validate.txt: ok).

Passes: all three start on a paragraph (p39, p30, p43) and end on a complete sentence; lengths are 37.8, 31.9 and 32.8 s; kinds are question, question, clock; the title bands are clear of the top edge and understandable on their own; corner tags match.

### Blocking

1. s3 f00060, f00236, f00354 (c6-air, 0 to 6 s): the split card headings "BURST IN THE AIR" and "ON THE GROUND", and their sub-lines, are printed under the title band. Only "BURST ... ROUND" can be read.
2. s3 f00000 (c6-air): the first frame is an empty blue field with a title and a tag, with no city and no subject.
   - Fix for 1 and 2 (preferred): in shorts.json, set s3 `start` 544.034 (p44, "Around the centre, help stops at a line") and `end` 576.773 (end of p45). That is 32.7 s, drops the split card and ends on the intensive care bed line. Render the p45 shots in 9:16 before approving; they were not checked here. Also give c6-line a `short` override with a label on the red dot at t 0: "HIROSHIMA · SIM TARGET".
3. s3 f01219 to f01465 (c6-500): the line "STUDY: NO RESCUERS THIS CLOSE FOR AN HOUR OR MORE" runs from one edge of the frame to the other, with the first and last letters touching the edges. Fix: c6-500 `short` override, `label`: "No rescuers this close for 1 hour+" (check that it wraps with a margin on both sides).
4. s1 f02005 to f02258 (c5-stands, last 3 s): the "FULL SIMULATION ON THE CHANNEL" pill covers the ring label, leaving only "1.7 KM". Fix: c5-stands `short` override of `rings` with `label` "" (the ring was named earlier), or move `angle` to the lower half and re-render to check it clears the subtitles.
5. s2 f00000 to f00310 (c4-count): the Short opens on a dim street map with no target. The only marks are a small dot "SHAREO" and "BY OUR COUNT", which mean nothing to a stranger. Only s1 opens on the named target or its rings; at least two of the three must. Fix: c4-count `short` override: add a red site at gz [132.4548, 34.3946] labelled "HIROSHIMA · SIM TARGET" at t 0, rename the teal label "SHAREO UNDERGROUND MALL", and replace "BY OUR COUNT" with "WHERE ARE THE SHELTERS?".
6. s1 f01268 to f01540 (c5-bars): the three row labels and the sub-line are unreadable at phone size (about 5 px high on a 360 px wide screen), so the bars do not say what they compare. Fix: c5-bars `short` override to a card with large type, for example a `number` with `value` "4.5 KM" and `label` "300 kt: homes collapse. 15 kt: windows break", keeping the source. Re-render to check the edges.

### Not blocking, fix in the same pass

7. s1 f00334 to f00574 (c5-larger): "ARE TODAY'S NOT LARGER?" does not read as English without the narration. Use "ARE BOMBS BIGGER NOW?".
8. s2 f00575, f00662, f00731 and s3 f00555 (two-line subtitle over a two-line source credit): the two plates overlap slightly, although the letters do not collide. Shorten the `source` in the `short` overrides so it fits on one line.
9. s1 c5-size and s2 c4-bunkers (4 to 6 s each): in 9:16 the stamp sits in a mostly black frame. A `short` override onto a city shot with the same words as a label would keep the map on screen.

The `short` overrides go on the named shots in shotlist.py; then run `python -m studio shotlist 043` again and re-render the Shorts stills.

## Shorts round 2, 2026-12-25: PASS

Fresh 1080x1920 stills from the staged episode.json files written at 06:20:38 (s1 33 frames, s2 33, s3 32: around the start, middle and end of every shot and the last 3 s). The files did not change during the render. Frame numbers are on each Short's own 60 fps timeline. Thumbnails were not reviewed.

Round 1 findings:

1. Fixed. The split card is gone: s3 now runs 544.034 to 576.773 (32.7 s), from "Around the centre" to "burns in all of Japan."
2. Fixed. s3 f00000 is a street map with "HIROSHIMA · SIM TARGET".
3. Fixed. "NO RESCUERS THIS CLOSE FOR 1 HOUR+" (s3 c6-500) has a margin on both sides.
4. Fixed. The pill in s1 c5-stands covers no label; "HOMES COLLAPSE · 1.7 KM" sits low and clear of the subtitles.
5. Fixed. s2 f00000 shows "WHERE ARE THE SHELTERS?", "SHAREO UNDERGROUND MALL" and "HIROSHIMA · SIM TARGET". All three Shorts now open on the target or its rings.
6. Fixed. s1 c5-bars is now a "4.5 KM" card with a readable two-line label.
7. Fixed. "ARE BOMBS BIGGER NOW?".
8. Fixed. Source credits in s2 and s3 are one line or clear of the subtitle plate.
9. Fixed. s1 c5-size and s2 c4-bunkers are city maps.

New p45 footage in s3 (c6-cityhosp, c6-beds, c6-far, c6-burnbeds): hospital labels sit inside the frame, clear of the title, tag, clock and subtitles. The closing card's label, which was clipped at both edges in an intermediate build ("SEVERE BURN ICU BEDS IN JAPAN, ONE SURVEY"), now reads "SEVERE BURN ICU BEDS IN JAPAN" in full.

Long video: not regressed. build/validate.txt says ok (no retention: lines, no pace: lines), and episode.json matches the approved commit apart from the Shorts-only `short` keys.

Not blocking:

1. The small card sub-lines (s2 c4-few "Our count of the official list", s3 c6-500 "Estimate for a 16 kiloton burst", c6-burnbeds "One survey") are hard to read on a phone. The main labels and the narration carry the point.
2. s2 c4-count shows the red "SIM TARGET" marker under a REAL DATA tag. The label itself says it is simulated.
