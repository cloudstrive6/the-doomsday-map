PASS

# 037 final review (2026-12-22)

QC: `ok`, no issues, `shotlist_checks` empty. Loudness -14.0 LUFS, true peak -1.7 dBTP. near_still 38.9 s (5.6% of runtime; the two stretches over 4 s are on the end slate). `pace:` lines: 0 (`build/validate.txt` is "ok"). No P0 found in the frames checked.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | `open-flash` starts at 4.1 s, with the "SIMULATION · NOT REAL EVENTS" banner over the burst (4.6 s and 6.0 s frames). Missile track and Hsinchu label are on screen by 2.5 s. Rings and labels keep arriving (sheet 00 tiles 2 to 4). Held back from 5: sheet 00 tile 7 is a text-only chapter card at 28.7 s, and tiles 9 and 1 of the next sheet (7%, about 8%) are bare number cards. |
| Story pacing | 4 | "THE TRIGGER" card at 196.4 s (sheet 03 tile 9). Chapters end on a question (`script.md`: "what if the next shock is a war?", "So why would the world run short at all?"). Ends on the aftermath (sheet 10 tiles 5 and 6, "HOW IT ENDS: UNKNOWN", "TAINAN: STANDING"). The history chapters run about 100 s before the simulation returns. |
| Map readability | 4 | Labels are plated and inside the frame (433.7 s frame: "TSMC HQ", "FAB 20", clock clear; Short s3 frame 2). Small on the sheets: sheet 04 tile 2 pushes four labels to the far corners of a mostly empty sea, and sheet 02 tile 5 has faint route labels. |
| Subject and fidelity | 4 | Ring shots put the park at the right place and large (sheet 06 tiles 9 to 12; sheet 07 tiles 1 to 4). Correct places for the Netherlands, Austin and Dresden (sheet 09 tiles 5, 6 and 10). Weaker: many sentences are carried by number cards (sheet 09 tiles 3, 7 and 12) or a small globe (sheet 10 tile 1). |
| Motion and pacing | 4 | No `pace:` lines and near_still 5.6%. The flash lands with a white-out at 4.6 s. The mix of maps, globes, a split (481.0 s) and bars (92.0 s) varies the look. The many similar dark Taiwan region shots (sheets 08 and 09) flatten chapter 6. |
| Packaging | 4 | Title "What a Nuke Would Do to Hsinchu, Taiwan's Chip City" is hypothetical and names the place. `thumb_a.png` reads small: "62% / ONE ISLAND / MOST ADVANCED CHIPS" over a flash on north-west Taiwan. "Chip(s)" appears in both title and thumbnail. |
| Accuracy and labelling | 5 | Cards label choices: "8 KT ASSUMED YIELD ... our simulation choice" (303.0 s), "DAYS TO WEEKS ... our reading, not a published figure" (600.9 s). Maps say "NO SOURCE SAYS CHINA WOULD AIM AT CHIP PLANTS" (sheet 04 tile 12) and "A WHOLE WAR, NOT THIS STRIKE" (sheet 10 tile 2). Sources are on the data cards, and the description states the assumptions. No em-dashes in the metadata. |

Mean: 4.1

## Findings (none blocking)

1. Count-up cards settle late. `c3-620` (248.7 to 250.7 s) still reads "about 617" at 250.0 s and only reaches "about 620" for roughly the last half second. The review sheet caught it at "about 287". The narration and source line are correct, so nothing false is asserted for long, but short number shots should count faster or not at all. The same mid-count values appear on the sheets for 24, 7.7 million, $350 billion and $10.6 trillion; their settled frames are correct.
2. Chapter 6 leans on similar, sparse Taiwan and globe views with small labels. Closer framing would help on phones.
3. Title and thumbnail share the word "chips". This is minor.
4. The end slate, banner, corner tags and Shorts titles and subtitles are as intended. The Shorts frames checked show text inside the safe area.
