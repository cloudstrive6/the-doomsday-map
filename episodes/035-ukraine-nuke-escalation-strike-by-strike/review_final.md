PASS

QC (`build/qc.json`): ok true, no issues. Loudness -14.0 LUFS, true peak -1.6 dBTP. `shotlist_checks` is empty, so there are no `retention:` lines and the banner is present (sheet_00 tile 001, "SIMULATION · NOT REAL EVENTS" over moving footage at 4.0 to 7.6 s). `near_still` = 13.3% of runtime (90.6 s). `pace:` lines = 0 (`build/validate.txt` says "ok"). Near-still stretches over 4 s: 166.4 s (4.9), 184.8 s (10.0), 503.1 s (5.2), 514.6 s (6.9), 582.7 s (4.0), 670.2 s (5.3), 675.5 s (5.2). All are under the QC freeze limit or on the end slate.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | sheet_00 tile 000 (open-run): region with the Iskander flying, T+02:13. Tile 001 (open-flash, 4.0 s): the burst with the 20 psi ring at Kharkiv region and the banner on top. Tiles 002 to 009 bring something new every 3 to 6 s. One 9 s shot (open-fire, 16.8 to 25.8 s) and one 6.6 s shot (open-four) are a little over the 4 s and 8 s ideals. No static disclaimer card. |
| Story pacing | 3 | The flash comes at 4 s, but the main simulation chain (chapter 3 card, sheet_04 tile 2) only starts at about 277 s, around 4:37, after two real-data/history chapters. Chapters end on a pointer, e.g. sheet_02 "NOT A FORECAST" into "FIRST STRIKE: LANDED" (sheet_03 tile 9). The ending is the day after (sheet_09 tiles 2, 3, 5, 6), so it does not end on history. |
| Map readability | 4 | Labels are plated and inside the frame on nearly every tile, e.g. sheet_06 tiles 1 to 12 and sheet_01 tiles 1 to 12. Some labels sit close to the right edge or the scale bar: sheet_00 tile 007 "AMERICAN, 5 KT" and sheet_08 tile 9. Dense stacked labels in sheet_06 tile 10 are readable. |
| Subject and fidelity | 3 | Rings fill the frame at burst (sheet_08 tile 1, sheet_00 tile 002). Several Belarus and Poland tiles (sheet_00 tiles 011 and 012, sheet_01 tiles 1 to 4) show a small dot on a large map. The Oreshnik tile at Rzeszow (sheet_06 tile 5) shows the right place. |
| Motion and pacing | 4 | There are no `pace:` lines, straight cuts and varied camera. The flash lands in sheet_00 tile 001. A few text-only or near-empty cards run long: sheet_03 tile 11 ("RUSSIAN NUCLEAR USE: EXPERT ESTIMATES, 2022") and the near-still stretches listed above. |
| Packaging | 4 | The title "What If Russia Nuked Ukraine? The Next 24 Hours" is a hypothetical for a real, ongoing conflict, so it does not read as news. The thumbnail "3 MIN TO IMPACT" (`thumb_a.png`) shares no words with the title and is readable small. It shows a photoreal launcher, with no people or gore. |
| Accuracy and labelling | 4 | Corner tags match their sections: SIMULATION on the T+ clock tiles, REAL DATA with a source line (sheet_01), REAL HISTORY on the 1983, 2022 and Ankara tiles (sheet_03). Simulation choices are marked "(SIM)", "OUR CHOICE", "ASSUMED" and "NOT A FORECAST" (sheet_00 tile 002, sheet_03 tile 12). The description states "This is a simulation. It has not happened.", with no date. "THIS CHAIN: NO DEATH TOLL" (sheet_08) is compliant. |

Mean: 3.7. No P0 found. No em-dashes in `metadata.json` or `script.md`.

Findings:
1. Short s3 opens on an almost empty black frame with only the title band and the subtitle "Hour 5." (`s3_silent_0.png`). It is brief but weak as a Shorts opening. No SIMULATION tag is visible in that first frame; it appears in frames 1 and 2.
2. Short s2, third frame (`s2_silent_2.png`): the label "OPEN WATER, AWAY FROM PEOPLE" renders very dim and sits behind the label stack. It is legible but faint.
3. Sheet_03 tile 11 and sheet_08 tile 2 are mostly empty cards (a title with a blank blue field; a "10 KT AIRBURST" card with one dot). They were sampled only 0.3 s after arrival, so they may be mid-animation. No frozen-stretch issue is reported by QC.
4. The simulation proper starts at about 4:37. This is later than the 3:30 target for a 5 on pacing, though the cold open shows the first strike at 4 s.
5. The Princeton "90M+ dead and injured" figure is tagged REAL DATA (sheet_09 tile 4) and sourced to Princeton 2019. It is a published study, so it is allowed, and it is separate from the simulated chain.
6. The real-history Ankara and 2022 tiles appear again late in the day-after chapter (sheet_08 tile 12, sheet_09 tile 1) before returning to the simulation. The ending is still on the simulation aftermath.
