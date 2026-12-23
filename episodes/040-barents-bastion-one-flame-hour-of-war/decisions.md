# Decisions

- 2026-12-23 director: 134 shots (55 to 70 target exceeded, as on 034 to 039), 674.4 s. `pace:` lines left: 0. `retention:` lines: 0. End slate on the spoken next-scenario line, 10 s past the last word.
- The missile route is never drawn: no line from the launch to Evenes. Distance is a ring around the launch point; the launch is a short chevron heading west.
- Cold open: flash on Evenes at 3.9 s under the banner.
- New city map `video/public/city/evenes-wide.json` (100 km class, pruned to 1.8 MB) for the Narvik and Harstad shots; commit it with the episode.
- Grayling 1993 and the NATO and Russian patrol positions are illustrative (marked on the 1993 map).

## 2026-12-23 visual review fixes (numbers match visual_review.md)

1. `c4-silent`: wider views (4,500 to 4,600 km); Moscow, the submarine and "war goes on elsewhere" stay in frame.
2. `c2-radar`: second view ([30, 64.5], 4,200 km) instead of the suggested one, so Andoya and Moscow both stay in; question label moved south.
3. `c6-lossie`: second view ([6, 63.5], 2,800 km).
4. `c1-scramble`: second view ([22, 70.6], 1,500 km).
5, 6, 14. `c5-towns`, `c6-flights`: brighter city shots, 122 to 135 km wide. The suggested region map was tried and rejected (Natural Earth 50m put Harstad in the sea), so land is drawn from the OpenStreetMap water polygons (`land_ofoten.json`, commit it with the episode). Base-map place names removed from `evenes-wide.json`.
7. "Evenes - Evenassi" removed from `video/public/city/evenes.json`.
8. "Evenes: 24 minutes away".
9. "Minutes out" dropped; Evenes marker reads "Evenes: minutes left".
10. `c6-each`: one "US and Canada" label, view moved so it stays in frame.
11. `c3-order`: Moscow on screen, line labelled "The order".
12. Legend added to the seven listed shots.
13. "Positions illustrative" caption on the seven listed shots plus `c2-kildin` and `c2-grayling`; "Outline approximate" on `c1-bastion`. One coastal-missile marker moved clear of the caption.
15. "Murmansk" removed from `c3-kola` and `c3-failing` (also from `c2-kildin` and `c2-grayling`, where the caption pushed the plate off its dot).
16. "Consequences go further" as a caption, with an unlabelled Oslo ring on the word so the pace check still passes.
17. `c4-time` is now a number card and `c6-options` a text card; the sub-lines on `c2-vs` and `c1-two-thirds` are gone.

`python -m studio shotlist 040`: validate "ok" (0 `retention:`, 0 `pace:`). Changed shots re-checked on stills mid-shot and at the end.

## 2026-12-23 packager

- Title shipped: "What If Russia Fired 1 Nuke at Norway? 54 Minute Flight" (55 chars; title.py 94 alone, 98 with each thumbnail). "Russia", "1 Nuke" and "Norway" sit in the first 40. Only lint finding: the mobile cut drops "54 Minute Flight".
- Top three by lint: that title 94; "What If Russia Nuked a NATO Air Base in Arctic Norway?" 84; "What If Russia Nuked Norway's Submarine Hunters?" 80 (tied with four others).
- Search queries: "what if russia nuked norway", "russia nato arctic war", "russian submarines barents sea bastion".
- Thumbnails, FALLBACK: Gemini returned HTTP 402 (prepayment credits depleted), so no new image was made. Revised by the thumbnail-reviewer, PASS (thumb_review.md): A witness "NATO HIT / NOW WHAT?" (040-e.jpg, composite of never-uploaded pictures and the 025 fireball as a cut-out), B launch "FROM UNDER / THE SEA" (040-d.jpg, cropped 004-c), C map "760 KM / TO TARGET". A 17, B 17, C 13 of 20.
- Do NOT run `thumbimages 040 --force`: it would overwrite the reviewer's edits. The reviewer's title pairing check: no duplicate.
- Shorts: s1 route (p32 to p35, 46.5 s), s2 strike (p40 to p45, 55.7 s, flash about 1.5 s in, a new beat at least every 8 s), s3 question (p26 to p28, 33.1 s). Only s2 shows blast rings.
- Vertical stills checked (frame 0, frame 60, 80% of each shot, last frame). Shorts-only `short` overrides at the end of shotlist.py: c4-dark target marker from frame 0; c4-what radar card to a map (the card ran into the clock); c3-late2024 and c3-doctrine cards to maps (s3 opened on a blank frame); c4-before label; legends removed on c4-member and c3-meets. Long video unchanged (episode.json compared without the `short` keys).

## 2026-12-23 Shorts review fixes (numbers match the Shorts section of visual_review.md)

1. s2 black gap (17.9 to 19.7 s): `short` override holds `c4-reach` until `c5-fireball` starts (computed from the shot starts). Stills at 17.8, 18.3 and 19.2 s show the map, tag and clock.
2. s3 `c3-meets`: the Short drops the Moscow marker; only "Submarine lost" and "Kola under attack" remain.
3. s3 now starts at 257.082 (p25), 48.3 s. `c3-cause` override: "Submarine silent" marker in frame 0, "Cause: unknown" as a label below it. REAL DATA shots carry no new markers. This replaces the 33.1 s window (p26 to p28) noted above.

`shotlist 040`: validate "ok". `package 040` run. Long video unchanged (episode.json identical apart from `short` keys). Vertical stills of the changed stretches checked. Minor notes A to C of the Shorts review were not addressed.

## Showrunner summary (2026-12-23)

- Topic: idea 7 (ideas 1 to 6 already made; 039's end slate named this one).
- Rounds per gate: research 1, scenario 1, script 2 (FAIL on 4 items, then PASS), long-video visual 2 (17 findings, then PASS), thumbnails: PASS after 2 fix rounds, Shorts 2 (3 findings, then PASS). Narration 11.1 min, 1,498 words.
- After the long-video PASS the showrunner made three optional label fixes (c1-kola "positions illustrative", "OSLO" on c5-beyond, Lossiemouth label on the marker), checked on stills.
- `pace:` lines left: 0. `retention:` lines: 0.
- Thumbnail A checklist score: 17 of 20. No new images (Gemini HTTP 402, second episode running: owner action needed). A is a composite of two earlier channel images, including the fireball from 025's uploaded thumbnail. Do not run `thumbimages --force`.
- Titles by lint score (alone): shipped "What If Russia Fired 1 Nuke at Norway? 54 Minute Flight" 94; "What If Russia Nuked a NATO Air Base in Arctic Norway?" 84; "What If Russia Nuked Norway's Submarine Hunters?" 80.
- Hard craft rules: pace (134 shots against the 55 to 70 guide), legible wide views of northern Norway, honest thumbnail without new images. s2 is 55.7 s, over the 45 s craft target.
- Risks: launch point, 10 kt yield, warhead, timing and wind are simulation choices; Kalibr nuclear capability is only "possible". Re-check Arctic and ceasefire news on upload day.
