PASS

Final review of 042, 2026-12-24. No P0. `qc.json`: ok, 0 issues, 0 `shotlist_checks`, -14.0 LUFS, true peak -1.7 dBTP. `near_still`: 0.168 (114.0 s). `pace:` lines: 0 (`build/validate.txt` reads "ok").

Seen: all 10 contact sheets, the 16 `long_*` and 9 Short frames, `thumb_a.png`, extra frames pulled from `build/final.mp4` (opening, c4 split and clock, lithium cards, end slate) and the last seconds of the three Short renders. Audio was not listened to; speech timing is from `narration/words.json`.

## Rubric

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | Flash on the port at about 3.4 s with the banner over it (`final.mp4` 3.6 s, whiteout and "SIMULATION · NOT REAL EVENTS"); fireball and 13 km ring by 6 s. Against it: 0 to 3.3 s is a quiet dark map with few labels (sheet_00 tile 1, `final.mp4` 0 s and 1 s). |
| Story pacing | 3 | Chapter cards end on questions that carry forward (sheet_05 tile 3, "WHY WAS BRAVO SO MUCH BIGGER?"), and the episode ends on the day after (sheet_09 tile 2, "WAITS AT SEA"). The Rotterdam scenario only resumes at 3:05 (`chapters.txt`), and the lithium chapter (5:44 to 6:43) interrupts it between the first hour and the rings. |
| Map readability | 3 | Main labels are plated and inside the frame (sheet_06 tile 7, five town names; sheet_07 tile 12, legend and caption clear). Unplated town names are very faint on the dark base (sheet_00 tile 1, "BRIELLE", "DE LIER"; `long_04`), and Pacific frames are small shapes in a large dark field (sheet_01 tiles 7 and 8). |
| Subject and fidelity | 3 | Rings and footprint fill the frame at the right place as spoken (sheet_06 tile 5; sheet_07 tile 10). The Lucky Dragon is a tiny icon (sheet_01 tile 12) and the airburst/surface split is two small dots and a bar (`final.mp4` 278 s). |
| Motion and pacing | 3 | No `pace:` lines and the flash lands hard (`final.mp4` 3.6 s). `qc.json` shows near-still stretches of 11.8 s at 83.6 s and 11.1 s at 110.3 s; several cards are plain text on black (sheet_05 tiles 3, 5, 7, 8). |
| Packaging | 4 | Title names yield, place and test as a hypothetical ("What If a 15 Megaton Nuke Hit Rotterdam? Castle Bravo"); thumbnail gives a different number and stake ("32 KM OF BURNS", "THE HAGUE TOO") and reads small. The thumbnail has a soft, hazy seam down the middle where water meets quay (`thumb_a.png`). |
| Accuracy and labelling | 4 | Simulation tag, sim clock and "1954 ... NOT A FORECAST" caption (sheet_07 tiles 9 to 12); "ROUTES ILLUSTRATIVE, STOPPAGE ASSUMED" (sheet_08 tile 12); no death toll (`long_12`). Against it: the clock runs backwards once (finding 1). |

**Mean: 3.4**

## Findings (none blocking)

1. Sim clock jumps back in the first-hour chapter: T+00:55 at 286 s (`c4-heavy`), then T+00:20 at 287.5 s (`c4-channels`), then forward again (sheet_04 tiles 6 to 8). The narration returns to the blast wave after describing the cloud, but the red clock makes it look like an error. Next time, keep the clock monotonic or hide it on the replay.
2. REAL DATA shelter-advice shots carry the simulation clock "ROTTERDAM (SIM) T+02:06" to "T+05:09" (sheet_04 tiles 9 to 12). The clock is labelled SIM, so it does not mislead, but the tag and clock mix two layers. "Near ground zero, we do not assume any of that still works" is our choice and falls within the `c4-dutch` REAL DATA shot.
3. Near-still stretches (16.8% of runtime), mostly the Marshall Islands region shots at 84 to 121 s and the airport-to-shelter section.
4. The airburst/surface split (`c4-surface`, 275 to 281 s) opens almost empty (275.5 s shows one faded title) and its graphic is very small.
5. Thumbnail composite seam (see Packaging).
6. Metadata: the simulation disclaimer, AI narration and thumbnail disclosure are present, no em-dashes seen, and the description matches the video.
7. For the showrunner: `research.md` A27 records a real hydrogen pipeline fire on the Maasvlakte on 2026-12-06, with sabotage under investigation, and asks for a re-check on upload day. The video and packaging do not mention or depict it. I did not check for newer reports.

Shorts: titles, tags and subtitles are present and inside the safe area, and all three end with the channel pill on a completed sentence.
End slate: blank "NEXT SCENARIO" area and hold are as designed.
