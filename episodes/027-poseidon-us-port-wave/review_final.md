PASS

QC: `qc.json` ok, issues [], loudness I -14.0 LUFS, TP -1.7 dBTP. `shotlist_checks` empty (no "retention: no banner", no `pace:` lines, so pace lines = 0). `near_still` = 59.2 s, share 0.095 (9.5%); the three over-4 s stretches (602.6, 608.6, 614.7 s) are the end slate, allowed. Banner present: sheet_00 tile 2 ("SIMULATION · NOT REAL EVENTS" over the flash at 6.7 s).

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | sheet_00 tile 1 (open-flash, 4.1 to 6.9 s): fireball glow on Upper New York Bay with banner over it, payoff inside 5 s. Tiles 0 to 9 change every 2 to 6 s, no card over 4 s; but tile 2 (open-notreal) holds 5.6 s and tile 3 (globe) 5.7 s. |
| Story pacing | 3 | Flash opens the episode, but the simulated strike proper lands at c4-zero/c4-flash 300 to 304 s (sheet_06 tiles 4 to 5), about 5:00. Chapters end pointing forward (c4 "How far does each reach?", sheet_07 tile 8). Last chapter ends on DAY 01 aftermath (sheet_12 tile 6, "A busy American harbour"). |
| Map readability | 3 | Corner tags and clocks clear throughout. Ring labels collide: sheet_08 tiles 6 to 8 stack "20 PSI · 1.39 KM" against "5 PSI · 6.825 KM" and "FIREBALL" on the same line; sheet_09 tile 1 to 2 labels crowd the rings and Newark, and "BURNS · 14.199 KM" sits on the bottom edge (sheet_08 tile 10). |
| Subject and fidelity | 3 | Right places (Upper New York Bay, Narrows, Bikini lagoon sheet_09 tile 8). But several frames show a bare map with the subject absent: sheet_07 tile 3 ("THE GLASS GOES FIRST", no ring) and sheet_07 tile 8 (dim map, small 20 PSI ring); sheet_08 tile 2 shows a flat grey disc with no detail. |
| Motion and pacing | 3 | Flash with glow lands (sheet_06 tile 5, sheet_00 tile 1). Bars cards sampled near-empty: sheet_04 tile 6 ("DEPTH IN METRES") and tile 10 ("AIR BURST") show a title and almost nothing else. Long run of ring-by-ring city shots in c5 looks alike. |
| Packaging | 4 | Title "What If Poseidon Nuked New York? The 500 m Wave Tested" is hypothetical and names who and where; thumb_a.png "2 MEGATONS / NO WARNING" with a photoreal burst on the harbour is readable small and shares no words with the title. |
| Accuracy and labelling | 4 | SIMULATION tag on every sim tile and REAL HISTORY/REAL DATA on Bikini and Sevmash tiles (sheet_00 tile 11, sheet_09 tile 8). Honest hedges on screen: "ENGINE DOES NOT MODEL WATER", "NO STUDY SCALES TO A HARBOUR" (sheet_09 tile 4). metadata.json states "This is a simulation. It has not happened." and has no em-dashes. |

Mean: 3.43

Findings
1. Ring label collisions in c5 (sheet_08 tiles 6 to 8): "20 PSI" and "5 PSI" plates touch or overlap each other and the fireball label. Not cut off or over the tag/clock, so not a P0, but a viewer will notice.
2. Several frames carry no subject (sheet_07 tile 3, sheet_07 tile 8): bare dark map with one label while the narration is about the damage. Add the ring or zone being discussed.
3. Bars cards (sheet_04 tiles 6 and 10) are nearly empty at 0.3 s after arrival; check they fill quickly.
4. Short 1 (s1_silent_1): "BAKER: MEASURED 300 M OUT" label runs close to the right edge (about 337 of 360 px) and the subtitle "300 m from a" sits on top of the source caption. Inside the frame, but cramped.
5. The simulated strike starts around 5:00, later than the 4:30 target for a 3 score, although the flash opens the video.
6. Opening shots open-notreal and open-sub-a hold 5.6 and 5.7 s, over the 4 s arrival target before 90 s (not flagged by the engine).
