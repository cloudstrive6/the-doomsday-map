FAIL

QC: `qc.json` ok, no issues, shotlist_checks empty (banner present, sheet_00 tile 002 "SIMULATION · NOT REAL EVENTS" over the moving flash city shot). Loudness -14.0 LUFS, TP -1.8. `near_still` = 0.144 (90.8 s; 7 stretches of 4.2 to 5.7 s: 123.0, 216.1, 417.0, 433.8, 556.9, 615.8, 621.3 start times), `pace:` lines = 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | shots.txt: open-flash at 5.3 s (sheet_00 tile 002, fireball over London, "FIREBALL · 4.618 KM", banner on it); arrivals every 2 to 5 s through 31 s, no card over 4 s. Opening shot open-run is 5.3 s, a little long. |
| Story pacing | 4 | Simulation flash for London at 287 s (c4-lon-flash, sheet_05 tile 010), after a 4:47 setup, later than the 3:30 target. Ends on the simulation's "how far" map (sheet_10 tile 009), not history. |
| Map readability | 3 | Labels plated and inside the frame (sheet_09 tile 012 stacks five labels but all legible). But sheet_05 tile 006 (c3-choice) floats three "ASSUMPTION" labels over open Atlantic and Caspian with no point beneath them. |
| Subject and fidelity | 3 | Right places throughout (Kola/Novaya Zemlya, Charing Cross, Times Square, Tokyo Station). Many shots are the same NY ring map for 30+ s (sheets 07 to 10); "Same ground zero" card (sheet_07 tile 007) is a near-empty blue card. |
| Motion and pacing | 3 | Flash lands hard (sheet_05 tile 010, 012). 7 near-still stretches of 4 to 6 s, 14% near-still. |
| Packaging | 3 | Title names the bomb and city; thumbnail "3000X HIROSHIMA" (thumb_a.png) readable small, but the two skyline clouds are generic AI imagery and the description's second paragraph opens "Noon over London" for a New York title. No hypothetical framing issue (not a real conflict). |
| Accuracy and labelling | 3 | metadata.json states "simulation. It has not happened" and the no-casualty line. But sheet_05 tile 005 card "THE WEAPON: REAL HISTORY" carries the SIMULATION tag (shotlist.py:458), and the "assumption" labels are unanchored. |

Mean: 3.3

Findings
1. Wrong corner tag: `c3-real` text card (shotlist.py:458, sheet_05 tile 005 / shots.txt tile 064) says "The weapon: real history" but is tagged SIMULATION. Tag it REAL HISTORY, or reword the card.
2. `c3-choice` (shotlist.py:460, sheet_05 tile 006) pins three "ASSUMPTION" labels at arbitrary lon/lat (-30,58), (-60,33), (50,40) in the Atlantic and near the Caspian, over no object. A viewer reads them as places. Anchor them to the London, Tokyo and New York release points or remove.
3. Runtime is 629.7 s (10:30), under the 11 to 14 min target in CLAUDE.md.
4. Near-still 14.4% with seven 4.2 to 5.7 s stretches (see qc.json); the 4 s frozen rule is not tripped by QC but 556.9 to 561.5 and 615.8 to 627 are the long ones (the latter is the end slate, allowed).
5. "Same ground zero" card (sheet_07 tile 007) is a near-empty blue card with a small left-aligned title and a tiny source line; weak.
6. Thumbnail shows two clouds on one skyline with no label; fine for CTR but "3000X HIROSHIMA" repeats the first-paragraph hook of the description. Minor.
7. No em-dashes in metadata.json or script.md.
