FAIL

Final screen of episode 047, 2026-12-28. One P0 (finding 1: a misleading physical claim). QC is clean: no issues, -14.0 LUFS, -1.8 dBTP, `shotlist_checks` empty, `near_still` 0.015 (10.4 s, none over 4 s), `pace:` lines 0.

## Rubric

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | Sheet 00 tile 2: flash on the Kremlin with fireball and "IT HAS NOT HAPPENED" (shot starts 3.9 s). Frames at 4.5 s and 5.8 s: "SIMULATION · NOT REAL EVENTS" banner over the moving flash. shots.txt: no shot in the first 44 s is over 6.2 s. |
| Story pacing | 4 | build/chapters.txt: trigger at 3:36, ends on "The day after" from 9:01. script.md chapters 01 and 02 each end on a question the next one takes up. Sheet 10: the last frames are DAY 2 aftermath, then the slate. |
| Map readability | 3 | Sheet 07 tiles 10 to 12 and sheet 08 tiles 1 to 3: ring labels are plated and inside the frame. Sheet 03 tile 1 and sheet 01 tile 4: thin small labels ("OUR WARHEAD MUST PASS IT", "ABOUT 48 KM NORTH-EAST") on large dark maps are hard to read at sheet size. |
| Subject and fidelity | 3 | Sheet 02 tiles 11 and 12: the 1961 test-range intercept plays over a globe marking only Moscow, not the range. Sheet 09 tile 5: the 1953 Arbatsko-Pokrovskaya line is drawn and named as it is said. |
| Motion and pacing | 4 | validate.txt is "ok" with no `pace:` lines. Sheet 07 tiles 4 to 9: rings arrive one by one. Sheet 01 tiles 10 to 12 and sheet 02 tiles 1 to 4: a long run of similar dark interceptor maps. |
| Packaging | 4 | Title "What If an 800 kt Nuke Hit Moscow?" is a hypothetical naming weapon and city. thumb_a.png: "17 KM / FROM KREMLIN / GLASS SHATTERS" gives number and stake, large and readable small, with no words shared with the title. |
| Accuracy and labelling | 2 | Sheet 07 tile 6: "KREMLIN: VAPORISED" under an air burst (finding 1). Sheet 04 tile 12 and sheet 05 tile 1: the 800 kt size is labelled as illustrative against sourced US figures. metadata.json: simulation, choices and "no casualty figure" are all stated. |

Mean: 3.4

## Findings

1. **P0, misleading: "the Kremlin vaporised" does not fit an air burst.** Spoken at paragraph p32 ("Everything inside is vaporised, the Kremlin included", captions.srt near line 591), printed as "KREMLIN: VAPORISED" (shotlist.py:591; sheet 07 tile 6), and also inside Short s2 (386.3 to 431.1 s).
   - A fireball radius vaporises things on the ground only if the fireball reaches them. This episode says the burst is in the air, shows it above the ground (split card at 272.5 s) and says there is little local fallout because it never touches down.
   - `studio/scenario.py:29` computes the blast rings for an air burst at the height that maximises the 5 psi ring. For 800 kt that height is well above the 0.88 km fireball radius (screener's scaling estimate, not an engine output).
   - The source of the line is research.md:94, "Everything inside is vaporised", a generic fireball description applied without the burst height.
   - Fix: replace the spoken sentence with one that claims destruction, not vaporisation, for example "The Kremlin sits directly below it, and we would expect it to be destroyed." Change the label to "KREMLIN: DIRECTLY BELOW". Correct research.md:94, then re-narrate and re-align that paragraph, re-render, and re-cut Short s2.
2. Minor: the number cards count up, so a wrong value is on screen for a moment ("33" for 68 at 78.2 s, "371 KT" for 800 at 244.6 s). Both reach the right value (checked at 79.6 s and 246.2 s).
3. Minor: the 1961 intercept (sheet 02 tiles 11 and 12) has no marker for the test range.
4. Minor: Short s1's three review frames are nearly the same static map of five sites; only labels and subtitles change.

Checked with no defect: corner tags on every sheet tile and Short frame; the banner; map places (Moscow, the five sites, Andoya, the launch point); Shorts titles and subtitles inside the safe area; end slate (blank by design); description has the disclaimer and no em-dashes.

## Hook plan (scores only, never a FAIL by itself)

| Video | Score | Quoted beat and frame |
|---|---|---|
| Long | 4 | Hook "Nine oh one on a weekday morning, Moscow: a nuclear flash over the Kremlin." over sheet 00 tiles 1 and 2. Loop "How far does the damage reach..." (sheet 00 tiles 7 to 10). Reward "The centre is ruined out to about six kilometres..." (sheet 10 tiles 7 and 8). |
| s1 | 3 | Hook "Moscow's missile shield is armed with nuclear warheads." Reward "about one or two intercontinental missiles" (s1_silent_2: "EVEN FULLY LOADED"). The picture barely changes. |
| s2 | 4 | Hook "In our simulation, eight hundred kilotons bursts over the Kremlin." (s2_silent_0, flash). Re-hook "Then the collapse reaches much farther." (s2_silent_2, 6.3 km ring). Carries the finding 1 sentence. |
| s3 | 4 | Hook "Moscow's metro becomes the shelter under a nuclear blast." (s3_silent_0). Reward "Nobody outside can say how many stations would work..." (s3_silent_2: "HOW MANY WOULD WORK? UNKNOWN"). |
