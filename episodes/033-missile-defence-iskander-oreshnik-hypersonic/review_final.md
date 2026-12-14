PASS

QC: `ok: true`, no issues, loudness -14.0 LUFS, true peak -1.6 dBTP, `shotlist_checks` empty (banner present, no retention lines). `near_still` = 39.2 s (5.8% of runtime; the two over-4 s stretches at 657.9 s and 663.4 s are the end slate). `pace:` lines: 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | sheet_00 tile 001 (open-flash, 2.2 to 6.2 s): fireball on Ramstein Air Base with the "SIMULATION · NOT REAL EVENTS" banner over moving city footage, flash inside 8 s. Tiles 000 to 011 change every 2 to 7 s, no card over 4 s; tile 002 (6.2 to 13.1 s) and tile 010 (6.9 s) are the longest holds. |
| Story pacing | 4 | Trigger chapter card at 215.8 s (sheet_02 tile 034 "THE TRIGGER"), well before 3:30 is not met but before 4:30; chapters 04 and 05 end pointing at the next (sheet_05 tile 062). Ends on "THE ANSWER" simulation globe (sheet_07 tiles 008 and 009), but chapter 07 real-data stock and price shots precede it. |
| Map readability | 4 | Labels plated and inside the frame on sheet_03 tile 003 (NAVAL STATION NORFOLK) and sheet_05 tile 004 to 010 (ring labels clear of tag and clock). Minor: sheet_05 tile 000 "40.3 MINUTES" label sits over the runway and 3 labels crowd the fireball ring. |
| Subject and fidelity | 4 | sheet_03 tiles 001 to 003 show the correct bases (Siauliai, Ramstein, Norfolk) at city scale as named; sheet_04 tile 007 Ramstein with four incoming chevrons; sheet_06 tile 007 Fort Greely on Alaska view. Some globe shots (sheet_04 tiles 006 to 010) show the subject small. |
| Motion and pacing | 4 | 0 `pace:` lines; varied globe, region and city moves across sheets 00 to 07; flash on tile 064 / sheet_05 tile 003 reads hard with white-out and glow. |
| Packaging | 4 | Title "What If Russia Fired 3 Nukes? Can Missile Defence Stop Them" is hypothetical; thumb_a.png "1 TRY GLIDER" over an orange streak, large and readable small, no shared words with the title. Rubric nit: thumbnail shows a person and car, no number of the stake beyond "1". |
| Accuracy and labelling | 4 | Corner tags correct throughout (REAL DATA on sheet_01, REAL HISTORY on sheet_02 tiles 000 to 005, SIMULATION on sheet_03 to 05). Simulation choices flagged on screen: "TEN KT IS OUR ASSUMPTION" (sheet_03 tile 000), "OUR CHOICE, NOT A FORECAST" (sheet_04 tile 003), "A simulation choice, not a record." (sheet_06 tile 011). metadata.json states "This is a simulation. It has not happened." |

Mean: 4.0

Findings:
1. Number card c6-three-years (shotlist.py:825) counts up from "1 YEARS" (sheet_07 tile 001 at 0.3 s). It resolves to "3 YEARS" but the first frames read as a grammatical error. Nit: use countTo with a start of 3 or drop the suffix pluralisation during the count.
2. c3-bars (sheet_03 tile 006) and the isotype cards (sheet_01 tiles 000 and 006, sheet_06 tile 008) are nearly empty at 0.3 s after arrival because the marks are still animating in. Expected, not a defect.
3. Shorts frames (s1_silent_1, s3_silent_2) have title bands, SIMULATION tag and clock inside the safe area; subtitle in s3_silent_2 is legible.
4. Metadata: no em-dashes, disclaimer present, {{CHAPTERS}} placeholder present for packaging to fill.
5. Trigger lands at 3:36 (chapter 03 card at 215.8 s), a little later than the 3:30 target.
