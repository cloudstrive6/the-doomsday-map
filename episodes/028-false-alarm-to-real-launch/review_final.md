PASS

qc.json: ok, no issues, loudness -14.0 LUFS, TP -1.6 dBTP, `shotlist_checks` empty (banner present, no retention lines). `near_still` 0.147 of runtime (101.7 s; nine stretches over 4 s, the longest 8.8 s at 81.7 s). `pace:` lines: 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 5 | sheet_00 tile 001 (5.4 s): fireball on the Pentagon with the "SIMULATION · NOT REAL EVENTS" banner over moving footage; tiles 000 to 008 change every 2.6 to 5.4 s and none is a card. |
| Story pacing | 4 | shots.txt: first impact (c3-feed onward, "Bangor" at T+19:47) lands by about 8:30 in the simulation chapter, after chapters 1 and 2 of real data. The ending (sheet_14 tile 1, "HERE, NOTHING STOPS IT", T+27:24) is on the simulation's aftermath. The trigger arrives later than the 4:30 target. |
| Map readability | 4 | sheet_13 and sheet_06: labels plated and inside the frame, clear of tag and clock ("MALMSTROM: MINUTE 27.4", "LAUNCH ON WARNING"). Minor: sheet_09 tile 3 "FLIGHT TIMES DIFFER BY WEAPON" sits close to the top edge. |
| Subject and fidelity | 4 | sheet_09 tile 8: Bangor fireball and 5 psi ring fill the frame; tile 10: four warheads over the Pentagon with rings. Some political-map shots (sheet_06 tile 6, only a dot on a blank field) show a small subject. |
| Motion and pacing | 4 | 0 `pace:` lines, varied card types (stamps "WAIT. STOP.", "MINUTE ZERO", number "18 MINUTES"). Weakness: near_still 14.7%. |
| Packaging | 4 | Title "What If Russia Nuked Washington on a False Alarm? 6 Minutes" is hypothetical. Thumb_a: "ONE SCREEN / NO DOUBT" on a red console, readable small, shares no words with the title. |
| Accuracy and labelling | 4 | Corner tags are correct throughout (REAL DATA on the Hawaii shots, REAL HISTORY on the globe at sheet_13 tile 12, SIMULATION elsewhere). The metadata description says "This is a simulation. It has not happened." and discloses the scenario choices. No em-dashes in metadata.json or script.md. |

Mean: 4.14

Findings (none blocking):
1. Bars charts "SUBMARINE MISSILES: FLIGHT TIME" and "LAND MISSILES: FLIGHT TIME" (sheet_09 tiles 4 and 5) and "ABOUT 30 MINUTES OF FLIGHT" (sheet_06 tile 4) are almost empty 0.3 s after arrival, with the bars still growing. Check that they fill in quickly; these are the weakest frames of the episode.
2. Near-still stretches over 5 s at 81.7 s (8.8 s), 133.8 s (8.2 s) and 259.0 s (7.5 s) are the longest. Consider more camera movement on those region shots.
3. The label "FLIGHT TIMES DIFFER BY WEAPON" (sheet_09 tile 3) sits near the top edge but inside the frame.
4. The Short frame checked (s1_silent_1) has its title band and subtitle inside the safe area, with a REAL HISTORY tag.
