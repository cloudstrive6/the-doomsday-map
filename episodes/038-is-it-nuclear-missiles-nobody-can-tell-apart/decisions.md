# Decisions 038 (2026-12-22)

- Director: 136 shots, 712.3 s. `pace:` lines left: 0. `retention:` lines: 0. End slate on the spoken next-scenario line (696.3 s), 10 s past the last word (16 s on screen). Air burst: no crater, no fallout plume.
- Oreshnik-notice shots (p27) are tagged REAL HISTORY; the Kinzhal range shots (p14) are tagged REAL DATA.
- Fireball is drawn as a traced circle (city `outlines`), because rings under about 0.2 km are not drawn.
- BLOCKING, narration (not fixed by the director): the voice reads citation codes aloud in p38, p40, p43, p44 and p45 ("C, C1e, A28", about 541 to 544 s, and after 581, 624, 641, 658 s). Cause: `REF` in studio/narrate.py does not match lettered ids (C1b to C1e), so they are not stripped. Fix the pattern (`[A-DS][0-9]*[a-z]?`), re-run narrate, align and shotlist (the shot list is keyed to paragraphs and words, so it retimes itself), then re-check `LATE` lines and `pace:`.

## Visual review round 1 fixes (director, 2026-12-22)

- 1, 2: reference cities are kept only if inside the frame (|dx| < 0.44 width, |dy| < 0.25 width) at every camera key; none on c6-article and c6-planners. BRUSSELS and WARSAW kept by widening c3-watch and c4-see. Off-frame LEADERS marker in c3-choose removed; a few cameras and labels nudged to the same rule.
- 3: red Scandinavia marker removed; "NOW EVERYONE KNOWS" then "PLACE, TIME, YIELD" on the target.
- 4: arcs removed in c1-west, c1-congress, c6-each and the Moscow to Washington arc in c4-notice. The Kapustin Yar to Dnipro arc (the real strike) stays.
- 5 to 7: alert polygon removed; c2-close widened; open-in starts wide on Poland and Kaliningrad with the track already drawn at frame 0.
- 8 to 10: near-empty and clipped maps widened (c2-coming too); c1-minutes, c4-patriot and c6-shelter show both sides; India and Pakistan named. Lodz maps end at 720 to 750 km so the border shows.
- 11 to 14: Norway label moved south-west; "THRESHOLD NOT CROSSED" arrives 0.8 s earlier (no LATE lines); satellite over open ocean, example launch Kapustin Yar to a Kazakhstan landing; c3-storage gets Poland tint and Gdansk, Kaliningrad, Vilnius, and "APART FROM THEIR MISSILES" moved.
- After the rebuild: 0 `retention:` lines, 0 `pace:` lines, end slate 682.34 to 698.34 s.

## Packaging (packager, 2026-12-22)

- Title lint (title.py, alone / with the A thumbnail text): 1) "What If Russia Nuked Poland? No One Could Tell Until Impact" 76 / 80 (shipped: "Russia Nuked Poland" inside 40 characters, 59 total, no duplicate); 2) "What If Russia Nuked Poland? Nobody Could Tell" 76 / 80; 3) "What If Russia Fired a Kinzhal Nuke at Poland?" 80 alone (scores higher, but drops the can't-tell angle). All ten flag mobile cut and no-number. "Is It Nuclear? A Russian Missile Heads for Poland" rejected: "Poland" falls outside the first 40 characters.
- Search queries for tags: "is it a nuclear missile", "what if russia nuked poland", "dual capable missiles".
- Thumbnails: A weapon / dawn-gold (previous A: 037 map / map, 036 daylight-flash / daylight), B control-room / radar-green, C scale / daylight. Reviewer: round 1 FAIL, round 2 PASS (A 15 of 20, B 14, C 15). Open, non-blocking: A glow 16% against an 18% target, missile has small mid-body fins that a Kinzhal lacks.
- Shorts: s1 route (cold open, p01 to p04; labelled route, not strike, because its flash lands at 4.4 s, past the 3 s strike rule), s2 question (p29 to p30; ends on the flash, p31 ends on a question so it is left out), s3 clock (p23 to p26). No strike Short. s1 ends on "Only one ends in that flash", which loops to the flash.

## Shorts fixes after visual screening, round 1 (director, 2026-12-22)

- All changes are per-shot `short={...}` overrides (block "Shorts only" at the end of shotlist.py) and shorts.json. episode.json without the `short` keys is identical to the approved long video.
- 1: s3 opens with LASK AIR BASE and RELEASE marked. The zoom ends at 650 km, not the suggested 340, which pushed Lask off the frame.
- 2: s2 opens on a map of the named target (e1-card is a region shot in the Short).
- 3: s3 radar card is a map with the track, "SENSORS: A MISSILE" and "WARHEAD: UNKNOWN".
- 4, 5: open-same camera lifts the target clear of the subtitle; VILNIUS and KALININGRAD dropped from open-south and c4-distance (VILNIUS also from e2-rewind).
- 6: s2 now ends at 452.5 (43.3 s) on "the answer arrives with the explosion"; the cliffhanger label is removed.
- Non-blocking: e1-know starts at 700 km with the words on the Lask marker; larger impact marker in ending one; no rings in e2-flash; e2-track is a map in s2 (the track was invisible on the globe); GDANSK dropped under the closing pill in open-same.
- Left: the legend chip position (engine layout).
- Lengths: s1 33.9 s, s2 43.3 s, s3 43.4 s.

## Showrunner summary (2026-12-22)

- Rounds per gate: research 1, scenario 1, script 2 (FAIL on 6 items, then PASS), long-video visual 3 (14 findings, then 1, then PASS), thumbnails PASS on round 2, Shorts 3 (6 findings, then 1, then PASS).
- `pace:` lines left: 0. `retention:` lines: 0. Narration about 11.5 min.
- Engine fixes: studio/narrate.py now strips lettered refs such as [C1e] (they were being read aloud); studio/shorts.py drops subtitle cues that start after the Short ends.
- Thumbnail A checklist score: 15 of 20 (the minimum). Glow 16% against an 18% target; the drawn missile has mid-body fins a real Kinzhal does not.
- Titles by lint score: "What If Russia Fired a Kinzhal Nuke at Poland?" 80 (drops the identification question), shipped "What If Russia Nuked Poland? No One Could Tell Until Impact" 76, "What If Russia Nuked Poland? Nobody Could Tell" 76.
- Risks: 4.2 min flight time is the engine's generic short-range fit; Kaliningrad release point and 10 kt yield are assumptions; no public sign of a deployed nuclear Kinzhal (the script says "can carry"). Re-check Russia and Poland news on upload day. The legend chip in Shorts may sit under YouTube's overlay.
- Hard craft rules: pace rule (136 shots against the 55 to 70 guide); keeping maps from placing off-frame cities inside the frame.
