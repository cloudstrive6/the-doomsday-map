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
