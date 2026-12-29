PASS

Final review of episode 048, 2026-12-29, from the finished render: 12 review sheets (136 shots), 16 long frames, 9 Short frames, extra frames pulled from final.mp4 and the three Short renders, thumb_a.png and metadata.json. No P0 found.

QC: `ok`, no issues, `shotlist_checks` empty, -14.0 LUFS, -1.7 dBTP. **near_still 0.029** (20.4 s, nothing over 4 s). **`pace:` lines: 0** (`validate.txt` is "ok", 0 `retention:` lines).

## Rubric

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | The flash on the White House is up by 3.6 s under the "SIMULATION · NOT REAL EVENTS" banner, and rings and names arrive through 8.5 s (extra frames 3.6, 4.5, 5.5, 7, 8.5 s). Sheet 00 tiles 3 and 4 (`o-sub`, `o-burst`) are mostly dark map with one small marker or glow. |
| Story pacing | 4 | Minute zero is at about 3:12 (sheet 03 tile 2, "MINUTE ZERO", T+00:00). Chapters end on a question ("What does just one of them do?", "what is left on the map", script.md chapters 04 and 05), and the episode ends on the day after (sheets 09 to 11). The 1983 and 1979 history runs about 70 s before the trigger (sheets 01 and 02). |
| Map readability | 3 | Labels are plated and inside the frame, and the tag and clock stay clear (sheet 04 tile 7, "MINUTE 28 AND A HALF"; sheet 05 tile 2, Faslane rings). Small type on wide maps is hard to read on the sheet (sheet 00 tile 6; sheet 11 tile 1). Several globe plates sit on spots unrelated to their words (sheet 10 tile 2, "ONE 2019 STUDY" and "A DIFFERENT WAR"; sheet 10 tile 9, "MORE THAN 5 BILLION AT RISK"). |
| Subject and fidelity | 3 | City rings fill the frame at the right place (sheet 08 tile 10, Washington; sheet 05 tile 3, London). The first nuclear burst is a small glow on an empty grid (sheet 03 tile 6), and `s3-empty` is a small airfield on flat fill (sheet 06 tile 6). |
| Motion and pacing | 4 | 136 shots in 702 s, `pace:` 0, near_still 2.9%. The New York and Chicago flashes land hard (sheet 07 tiles 6 and 8). The number and bar cards are plain dark fields (sheet 10 tiles 3 and 8; extra frames 170 and 274.5 s). |
| Packaging | 3 | Title "What If Russia Nuked London Before Washington?" is a clear hypothetical with who and where, and shares no words with "450 SILOS / EMPTY YET?". thumb_a reads at small size, but it asks about American silos while the title asks about London, so the pair sells two different questions. |
| Accuracy and labelling | 4 | SIMULATION, REAL DATA and REAL HISTORY tags are present on the sheets, study figures are attributed on screen (extra frame 659.5 s, "one study's model", Nature Food 2022; sheet 09 tile 12, "ITS OWN SCENARIO, NOT OURS" at 620.8 s), and illustrative shapes are marked (sheet 09 tiles 4 to 8). The fireball shot carries two unqualified sizes (finding 1). |
| **Mean** | **3.6** | No score under 3. |

## Hook plan

| Video | Score | Beat and evidence |
|---|---|---|
| Long | 4 | Hook "Six fifty-two in the evening, Washington: a nuclear flash over the White House." (frame 3.6 s, flash). Loop "how much of what follows can anyone take back?" (sheet 00 tile 8, "? MIN" plates). Re-hook "Russia sees one ballistic missile coming" lands near 34% (sheet 03 tile 9). Reward "None of the launches" (sheet 11 tile 1 area, caption "A missile in flight cannot be recalled"). |
| s1 | 4 | Hook "London is hit before America's land missiles even leave." Frame 0 shows the tracks closing on Faslane and London. Reward "their warheads will reach Russia" (last frames: tracks toward St Petersburg and Moscow). |
| s2 | 4 | Hook "This simulation puts one warhead over the White House." Frame 0 is the flash. Reward "where windows still break" with the 16.7 km ring on screen. |
| s3 | 3 | Hook "a warhead at every American missile silo." Frame 0 shows three marked states and incoming tracks. The loop "Will the missiles still be inside?" is answered one sentence before the end ("empty for about five minutes"), so the closing sentence on fallout is not the answer. |

## Findings (none blocking)

1. Long video, 513 to 528 s (`s2-yield`, `s2-fireball`): "FIREBALL · 0.86 KM" (a radius, not marked as one) and "FIREBALL: ABOUT 1.7 KM" (the width) are on screen together. Both come from the same ring and the narration says "about one point seven kilometres across", but a viewer reading only the plates could take them for two sizes. The Short was fixed ("RADIUS", "ACROSS"); the long video was not. Use the Short's wording in the long video in future episodes.
2. Count-up cards show untrue intermediate values for a moment (sheet 01 tile 3, "1,016+"; sheet 10 tile 3, "73 Mt"; sheet 10 tile 8, "44%"; sheet 10 tile 11, "38"). The settled values checked are right (2,100+, 150 Mt, 90%, 83).
3. Sparse frames at the trigger and the silo section (sheet 00 tiles 3 and 4; sheet 03 tile 6; sheet 06 tile 6).
4. Comment plates pinned to arbitrary map points (sheet 10 tiles 2, 4, 5 and 9) would read better as captions.
5. Thumbnail and title ask different questions (see Packaging). The thumbnail's four missiles rising from one blast are an illustration, not how silo fields look.
6. metadata.json: title and description match the video, the simulation disclaimer and AI disclosure are present, no em-dashes. `{{CHAPTERS}}` is the expected placeholder.
7. End slate: blank "NEXT SCENARIO" area is by design; "A BALTIC CAPITAL" and its line match the spoken close and data/ideas.md, with no date promised.
