PASS

Final screen of episode 047 (second screen, after the hold), 2026-12-29. No P0. The earlier P0 ("the Kremlin vaporised" under an air burst) is fixed in the finished video: the caption says "The Kremlin sits directly below it, and we would expect it to be destroyed", the label reads "KREMLIN: DIRECTLY BELOW" (sheet 07 tile 7, and Short s2 at 15.5 s), and no "vaporise" wording remains in the captions or metadata. QC is clean: no issues, -14.0 LUFS, -1.7 dBTP, `shotlist_checks` empty, `near_still` 0.015 (10.6 s, none over 4 s), `pace:` lines 0.

## Rubric

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | Sheet 00 tile 2: flash on the Kremlin with fireball and "IT HAS NOT HAPPENED" (shot starts 3.9 s). Frames at 4.5 s and 5.8 s: "SIMULATION · NOT REAL EVENTS" banner over the moving flash. shots.txt: no shot in the first 44 s is over 6.2 s. |
| Story pacing | 4 | build/chapters.txt: trigger at 3:36, last chapter "The day after" from 9:02. script.md chapters 01 and 02 each end on a question the next one takes up. Sheet 10: DAY 2 aftermath, then the slate. |
| Map readability | 3 | Sheet 07 tiles 9 to 12 and sheet 08 tiles 7 and 8: ring labels plated and inside the frame. Sheet 02 tile 3 ("TODAY: NOT PUBLIC") and sheet 10 tile 2 ("WHICH SURVIVE? NOT SAID"): thin grey labels on dark maps are hard to read at sheet size. |
| Subject and fidelity | 3 | Sheet 02 tiles 11 and 12: the 1961 test-range intercept plays over a globe marking only Moscow. Sheet 09 tile 6: the 1953 Arbatsko-Pokrovskaya line is drawn and named as it is said. |
| Motion and pacing | 4 | validate.txt is "ok" with no `pace:` lines. Sheet 07 tiles 9 to 12: rings and sites arrive one by one. Sheet 01 tiles 8 to 12 and sheet 02 tiles 1 to 4: a long run of similar dark interceptor maps. |
| Packaging | 4 | Title "What If an 800 kt Nuke Hit Moscow?" is a hypothetical naming weapon and city. thumb_a.png: "17 KM / FROM KREMLIN / GLASS SHATTERS" gives number and stake, readable small, with no words shared with the title. |
| Accuracy and labelling | 4 | 253 s and 258 s: the 800 kt size is labelled "OUR CHOICE" against sourced US figures and about 15 kt for Hiroshima. 274 s: air burst drawn above the ground, "OUR CHOICE: LITTLE LOCAL FALLOUT". metadata.json states the simulation, the choices and that no casualty figure is given. |

Mean: 3.7

## Findings (none blocking)

1. Number cards count up, so a wrong value shows for a moment ("33" at 78.2 s, "371 KT" at 244.6 s). Both reach the right value (checked at 79.6 s: 68; 246.2 s: 800 KT).
2. The 1961 intercept (sheet 02 tiles 11 and 12) has no test-range marker. research.md B4 gives no location, so none is claimed.
3. An interceptor site circle passes behind the "REAL HISTORY" corner tag at about 143 s. It is a map marker, not text, and it has cleared by 144.5 s.
4. Short s2: "KREMLIN: DIRECTLY BELOW" and "HOW MANY WOULD WORK? UNKNOWN" (s3) sit close to the right edge, near the YouTube button column. Both are fully inside the frame.

Checked with no defect: corner tags on every sheet tile and Short frame; the banner; map places (Moscow, ring roads, the five sites, Andoya, the launch point); Short titles and subtitles inside the safe area, "FULL SIMULATION ON THE CHANNEL" pill at the end; end slate (blank by design); description has the disclaimer; no em-dashes.

## Hook plan (scores only, never a FAIL by itself)

| Video | Score | Quoted beat and frame |
|---|---|---|
| Long | 4 | Hook "Nine oh one on a weekday morning, Moscow: a nuclear flash over the Kremlin." (sheet 00 tiles 1 and 2). Loop "How far does the damage reach..." (sheet 00 tiles 7 to 10). Reward "The centre is ruined out to about six kilometres..." (sheet 10 tiles 9 and 10). |
| s1 | 4 | Hook "Moscow's missile shield is armed with nuclear warheads." Reward "about one or two intercontinental missiles" (39 s: "1 OR 2" card). The middle is a run of similar site maps (s1_silent_0 and 1). |
| s2 | 4 | Hook "In our simulation, eight hundred kilotons bursts over the Kremlin." (s2_silent_0, flash). Re-hook "Then the collapse reaches much farther." (s2_silent_2, 6.3 km ring). |
| s3 | 4 | Hook "Moscow's metro becomes the shelter under a nuclear blast." (s3_silent_0). Reward "Nobody outside can say how many stations would work..." (29.5 s: "HOW MANY WOULD WORK? UNKNOWN"). |
