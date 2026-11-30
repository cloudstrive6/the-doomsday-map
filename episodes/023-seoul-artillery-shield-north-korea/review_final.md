PASS

QC: ok, no issues, loudness -14.0 LUFS, TP -1.8 dBTP, `shotlist_checks` empty (banner present). `near_still` 0.037 (23.7 s; over-4 s stretches at 621.6 s and 627.3 s are inside the end slate, allowed). `pace:` lines: see validate.txt (not counted as blocking).

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | sheet_00 tile 001 (7.1 s): flash and fireball on Yongsan with "SIMULATION · NOT REAL EVENTS" banner over moving city map; tile 000 shows the missile moving at T-00:56. New shot every 4 to 6 s through 35 s (tiles 002 to 006). |
| Story pacing | 3 | Trigger is the opening flash, but the in-sim launch is at about 6:16 (c4-launch, shots.txt tile 060) after long REAL chapters (sheet_01 to sheet_03, about 4.5 min). Ends on Day 03 aftermath (sheet_07, sheet_08), as required. |
| Map readability | 3 | Labels plated and tagged, mostly legible (sheet_05 tile 062 "10 KILOTONS" over the coastline). Tile 078 "20 PSI AT 300 M" sits tight against the clock; sheet_06 ring labels (tiles 079, 080) crowd the bottom edge and overlap each other. |
| Subject and fidelity | 3 | Right places throughout (Yongsan, Sondok, Seoul, Han River). Many REAL chapter shots (sheet_01 tiles 012 to 017) are mostly empty coast with a small marker. |
| Motion and pacing | 3 | Varied scales from region to city, flash lands in tile 001; but several 8 to 12 s region shots with little change (c1-count 12 s, c2-return 12 s). |
| Packaging | 4 | Title "What If North Korea Nuked Seoul After 40 Minutes of Shells?" is hypothetical, names who and where; thumb_a "162 GUNS AIMED SOUTH" is readable small and shares no words with the title. |
| Accuracy and labelling | 4 | SIMULATION tag on every sim shot (sheet_05 to sheet_08), REAL DATA / REAL HISTORY tags with source plates (sheet_01 bottom-left). metadata.json states "This is a simulation. It has not happened.", gives no death toll ("We give no death toll" also on screen, sheet_06 tile 083), no em-dashes. |

Mean: 3.4

Findings:
1. Short 3 (s3_silent_2) titled "40 MINUTES OF SHELLS ON SEOUL" sits under a REAL HISTORY tag showing the 2010 Yeonpyeong record; the band reads as a real event. Not a P0 because the tag and "THE REAL RECORD OF 2010" are on screen, but retitle it.
2. Ring labels in the city blast shots (sheet_06 tiles 079 to 082) stack tightly near the bottom and left edges; inside the frame but crowded.
3. Long REAL-DATA run before the simulated launch (about 6 minutes); consider a tighter chapter 1 and 2.
4. Thumbnail shows generic tracked howitzers, not North Korean guns; acceptable as illustration, but the fact that it is AI-generated is disclosed in the description.
