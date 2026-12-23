# Decisions

- 2026-12-23 director: 131 shots (55 to 70 target exceeded, as on 034 to 038), 707.9 s. `pace:` lines left: 0. `retention:` lines: 0. End slate on the spoken next-scenario line, 10 s past the last word.
- The as-designed flash on Lielvarde lands at 3.75 s under the banner with the caption "AS DESIGNED: DOES NOT HAPPEN"; every chapter 05 map carries the same caption. The dud has no flash or rings. The October 2026 drone wreck shot is tagged REAL DATA.
- words.json has no ref codes read aloud. Shorts have no per-shot overrides yet (shorts.json not written).

## 2026-12-23 director: fixes for visual_review.md round 1

1. `c5-town`: both "OUTSIDE" labels moved 0.6 km north, clear of the map name and the dot.
2. `c1-weak`, `c1-dud`, `c4-accuracy` tagged SIMULATION (source chips kept, clocks added). `c3-brigade`, `c3-range` and also `c3-either` (truck marker at the simulated launch point) tagged SIMULATION. The two launcher labels in `c3-brigade` moved inside Kaliningrad.
3. Polygon labelled "SMALL BOG"; the crater label sits on the centre dot ("IMPACT HOLE" in `c2-walk` and `c5-crater`, "04:45: CRATER FOUND" in `c4-crater`).
4. Story clock carries on between shots that share a minute (post-pass in shotlist.py); T+ values only increase.
5. "A DRONE WRECK" is now "ONE DRONE WRECK IN LATVIA", stacked with the date and "6 DAYS" labels northwest of the country, no marker.
6. `c5-split` left sub: "as designed only: does not happen".
7. Frame 0: first missile leg already drawn. "LATVIA" label moved off the border.
8. Bog close-ups widened to 6 to 13 km with the runway, Rembate and the roads in frame, "THE BASE" and "REMBATE" labelled; framing differs between neighbouring shots.
9. Palomares views: "SPAIN", "MEDITERRANEAN SEA", "PALOMARES" labels, land fill, wider end views.
10. Six Latvia views widened to 600 to 750 km with the Russian border and Gulf coast, Russia label and legend.
11. `c4-npg`: NATO members filled blue, France muted.
12. `c4-heat`: satellite marker (drawing position only) with orbit arcs, kept in frame.

Rebuilt: 131 shots, `retention:` 0, `pace:` 0, end slate and music end 10.0 s past the last word (707.94 s).

## 2026-12-23 packager

- Title shipped: "What If a Russian Nuke Hit Latvia and Did Not Explode?" (54 chars, title.py 80; 84 paired with each thumbnail). Higher scorers passed over: "What If a Russian Nuke Misfired in Latvia? NATO's 1st Hour" (94; "misfired" suggests a failed launch) and "Russia Fires 1 Nuke at Latvia and It Fails (Simulated)" (94; reads as news).
- Search queries: "what if russia nuked latvia", "nuclear warhead that does not explode", "dud nuclear warhead".
- Thumbnails, FALLBACK: Gemini returned HTTP 402 (prepayment credits depleted), so no new image was made. The episode-002 `globe` variant measured brightness 74 (gate 100) and a map A would repeat 037's concept, so, beyond the written fallback, A reuses the never-uploaded 012-b launcher photo (copied to video/public/thumbs/039-a.jpg) and B the never-uploaded 038-b radar image (039-b.jpg). C is the engine `map` variant. Their `image_prompt` fields are the original prompts; `thumbimages --force` would overwrite both once credits return.
- Hindcast's thumbnail for its rival video shows a missile in a bog with "IT DIDN'T EXPLODE"; ours deliberately differs.
- thumbcheck ok. thumbnail-reviewer not yet run.
- Shorts: s1 question (first-hour verdict), s2 route (track to the bog), s3 question (REAL DATA, one number: 20,000 km). No strike window, so no Short shows a simulated flash. shotlist.py adds Shorts-only label overrides on c1-looks, c1-weak and c4-noflash; the long video's shots are unchanged.

## 2026-12-23 thumbnail-reviewer

- PASS, marginal (A 15/20, B 14, C 13); order kept. Two rounds. A is now "10 KILOTONS / IN MUD" with tag "STILL AN ATTACK?" on the reused launcher photo.
- Accepted limits, no image credits: A glow 9.1% (checklist target 18%), daylight rather than fire on deep blue, launcher tubes not an exact Iskander-M erector, daylight against a 04:12 story launch. Details in thumb_review.md.

## 2026-12-23 packager: fixes for visual_review.md "Shorts" FAIL

All in shorts.json and per-shot `short` overrides (end of shotlist.py); episode.json is identical apart from `short` keys. Checked on vertical stills (frame 0, frame 60, 75% of each shot, last frame).

1. `c4-ends`: cities are the track-end marker and RIGA only; Panevezys and the other reference places are gone.
2. `c4-radar`, `c4-sameline`: base cities reduced to RIGA (plus the LAUNCH marker); LATVIA and RUSSIA labelled from frame 0.
3. `c4-radar`, `c4-sameline`, `c4-ends`, `c4-alike`, `c4-attempt`: legend removed; RUSSIA (on Kaliningrad, on the mainland in `c4-alike`) and LATVIA labelled in the middle band.
4. `c1-flashcard`: now a globe with a two-pulse flash over unnamed ocean, visible on frame 0, "A NUCLEAR BURST" and "TWO FLASHES OF LIGHT".
5. Radar cards replaced in vertical: `c4-verdict` and `c4-two` are bog maps, `c1-flashcard` and `c1-ims` are globes, with the card words as large labels (the engine's vertical radar layout is unchanged).
6. `c4-questions`: no longer inside any Short (s1 now ends before it, see 9), so no override.
7. `c4-road`: camera moved south; "TO LIELVARDE: CLOSED" sits below the cordon by a Lielvarde town dot.
8. `c4-crater`, `c4-noblast`: cameras centred on the bog with the whole 2 km ring in frame and "SMALL BOG" from the start of the shot.
9. s1 now starts at p32 (363.138, "Four thirty. Latvian police and soldiers...") and ends after p35 (414.316, "Nobody can yet say."): 51.2 s. Ending at p36 as before would be 61.5 s. Title line 1 is "A WARHEAD FAILS IN LATVIA"; `c4-police` shows "SMALL BOG" and the police label on frame 0; `c4-drone` keeps only RIGA as a reference place.
10. `c1-hide`: "HARD TO HIDE" is a label with no marker dot. `c1-gps`: all labels are dot-free; "20,000 KM UP" sits at the top of the Earth under a lofted orbit line (globe markers cannot be placed at altitude).

Lengths: s1 51.2 s, s2 44.6 s, s3 43.4 s. `shotlist` and `package` re-run; no thumbnails regenerated.

## Showrunner summary (2026-12-23)

- Topic: idea 6 (the insights memo of 2026-12-20 named topics already made, and 038's end slate named this one).
- Rounds per gate: research 1, scenario 1, script 2 (FAIL on 5 items, then PASS), long-video visual 2 (12 findings, then PASS), thumbnails 2 (PASS), Shorts 2 (10 findings, then PASS). Narration 11.7 min, 1,566 words.
- After the Shorts PASS the showrunner made the screener's optional fix: the s3 opening flash is now labelled "ILLUSTRATION: A BURST" (one still checked).
- `pace:` lines left: 0. `retention:` lines: 0.
- Thumbnail A checklist score: 15 of 20 (the minimum). No new images: Gemini returned HTTP 402 (prepayment credits depleted). Owner action needed before the next episode.
- Titles by lint score (title.py, alone): "What If a Russian Nuke Misfired in Latvia? NATO's 1st Hour" 94, "Russia Fires 1 Nuke at Latvia and It Fails (Simulated)" 94, shipped "What If a Russian Nuke Hit Latvia and Did Not Explode?" 80 (the two higher ones suggest a failed launch or read as news).
- Hard craft rules: pace (131 shots against the 55 to 70 guide), variety in the many bog close-ups, honest thumbnail without new images.
- Risks: 10 kt yield, the miss of about 4 km, detection times, cordon and wind are simulation choices; the bog rests on OpenStreetMap alone and is unnamed. Re-check Kaliningrad and Latvia news on upload day. s1 is 51.2 s, over the 45 s craft target.
