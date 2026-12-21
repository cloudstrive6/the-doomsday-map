PASS

QC: ok true, no issues, `shotlist_checks` empty (no "no banner", no retention lines). Loudness I -14.0, true peak -1.7 dBTP. `near_still`: 70.4 s, share 0.104 (five stretches over 4 s: 88.3 s/5.6, 101.3 s/9.4, 226.0 s/12.6, 660.0 s/6.3, 666.3 s/6.0; the last two are the end slate, which is allowed). `pace:` lines: 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | sheet_00 tile 001 (open-flash, 4.2 s): airburst rings on New York with the "SIMULATION · NOT REAL EVENTS" banner over moving footage, so the payoff lands inside 8 s. Tiles 000 to 011 change every 2.5 to 5 s (shots.txt) and the chapter card is 3.7 s. Deductions: c1-uzhur2 / c1-key and the 88.3 s and 101.3 s near-still stretches (5.6 s and 9.4 s) are slow, and the opening has several faint region frames with only a label. |
| Story pacing | 3 | Trigger (T+00:00 launch) is at about 12 s in the opening, then the ring-by-ring chapter at sheet_08 tile 002. The simulation is interrupted mid-episode by real-data history (sheet_03, sheet_11 "THE SHIELD AND THE TREATIES, ON PAPER", "$1.2 TRILLION"). It returns to the simulation to end at T+30:18 (sheet_11 last four tiles, "THIRTY MINUTES NOBODY CAN TAKE BACK"), so the ending rule is met. |
| Map readability | 4 | sheet_08 tiles 004 to 010: every ring label plated and legible, inside the frame, clear of the clock and tag. sheet_05 tiles 006 to 011: labels plated, but the BOSTON and NEW YORK city labels sit on top of the flash glow, with slightly reduced contrast. |
| Subject and fidelity | 3 | sheet_05 tiles 006 to 011: Boston, Detroit, New York, Cleveland, Pittsburgh and Philadelphia are each at the centre, at the right place. sheet_01 tiles 000 to 011: the Plesetsk and Uzhur frames are mostly empty brown land with a single marker. long_03_147s: "SARMAT REPLACES IT" is a tiny marker in an empty region. |
| Motion and pacing | 3 | Chapter cards, stamps ("NOT CONFIRMED", "1965 STUDY", "5 FEB 2026") and numbers ("18,000 KM", "UP TO 10") vary the rhythm. Zero `pace:` lines, but near_still is 10.4% and 9.4 s and 12.6 s stretches are listed. sheet_08 tile 010 ("AIRBURST" card) is mostly empty with a tiny dot. |
| Packaging | 4 | Title "What If Russia Nuked 10 US Cities at Once? Sarmat Simulated" is hypothetical and names who, where and what. Thumbnail thumb_a.png: "FLASH ONE OF TEN" over a big photoreal fireball, readable at small size. It repeats the "ten" idea but shares no exact wording. |
| Accuracy and labelling | 4 | Corner tags per chapter: SIMULATION (sheet_05, sheet_08, sheet_10), REAL DATA/REAL HISTORY (sheet_01, sheet_03, sheet_11). Assumptions are labelled ("300 KT AIRBURST (ASSUMED)", "NO PUBLISHED YIELD: ASSUMED", "BURST HEIGHT: OUR CHOICE", "NO CASUALTY FIGURE DRAWN"). Ring values come from the engine. metadata.json description has "This is a simulation. It has not happened." and no em-dashes. |

Mean: 3.6

Findings (none is a P0):
1. long_03_147s: the corner tag says REAL HISTORY while the top-right label says "REAL DATA / ONE ESTIMATE". The tag and the label disagree inside one chapter. Pick one.
2. sheet_01 tiles 000 to 011 and long_03_147s: the Plesetsk and Uzhur region shots have a single small marker and one label on an empty brown land mass. The subject is small and the frame is nearly empty. Use a tighter camera or an extra element.
3. sheet_05 tiles 006 to 011: city labels (BOSTON, NEW YORK, PITTSBURGH) are drawn over the fireball glow. Legible, but move them off the glow.
4. sheet_08 tile 010 (AIRBURST card) is mostly empty. The frame was taken 0.3 s after arrival and the card's text and bars are small. Consider enlarging the card.
5. near_still 10.4%: 88.3 s (5.6 s), 101.3 s (9.4 s) and 226.0 s (12.6 s) are slow stretches in the context chapters. The 660 s and 666 s stretches are the end slate and are allowed.
6. The aftermath is split by the real-data chapter "THE SHIELD AND THE TREATIES, ON PAPER". It does return to the simulation for the last four shots and ends there.
7. Shorts (s1 to s3 frames): subtitles are present and inside the safe area, and the two-line title bands are readable. The Short 3 band says "44 INTERCEPTORS VS 10 WARHEADS" over a real-data map, but the tag reads SIMULATION in the last frame (s3_silent_2). The tag change is fine.
