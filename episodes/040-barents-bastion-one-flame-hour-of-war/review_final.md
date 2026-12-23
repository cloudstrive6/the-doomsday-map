PASS

# Final review: 040 Barents bastion (screened 2026-12-23)

QC: ok, no issues, `shotlist_checks` empty. Loudness -14.0 LUFS, true peak -1.6 dBTP. `near_still`: 75.1 s, share 0.111. `pace:` lines: 0 (`build/validate.txt` reads "ok"). Banner at 3.49 to 6.99 s.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | Frames at 4.6 s and 5.5 s: flash over the Evenes runway with the "SIMULATION · NOT REAL EVENTS" banner. Sheet 00 tile 2: blast rings and "IT HAS NOT HAPPENED". Sheet 00 tiles 3 to 7: globe, launch map, runway, coast and reply question in quick succession. The first 3.8 s (tile 1) are a map approach before the flash. |
| Story pacing | 4 | `build/chapters.txt`: the hunt goes wrong at 3:33, one hour at 5:41, the day after at 8:51, ending on the aftermath. Sheet 02 tile 3 ("WHAT IF IT GOES WRONG?") and sheet 05 tile 9 ("HOW LONG?") point to the next chapter. The launch itself comes at about 5:45 (sheet 05 tile 11). |
| Map readability | 4 | Frame at 311.5 s: plated "ISKANDER: ABOUT 500 KM", "KOLA BASES" and "EVENES", all clear of the tag. Sheet 07: clock, tag and ring labels stay apart. Small grey labels such as "BODO" and "TROMSO" (sheet 08 tile 7) and the scale bars are hard to read on the sheet. |
| Subject and fidelity | 3 | Good: sheet 07 tiles 7 to 12 show each ring on the runway as it is named; sheet 09 tile 6 shows Lossiemouth. Weak: many sentences land on bare cards (sheet 03 tiles 2, 4 and 10; sheet 09 tiles 5 and 9). Sheet 10 tile 1 ("GAS KEEPS FLOWING") draws no flow. |
| Motion and pacing | 4 | `pace:` count 0 and flash with shock ring (frame 4.6 s; sheet 07 tile 2). `qc.json` still holds 4 to 6.2 s at 230.7, 275.9 and 613.9 s, all text cards. |
| Packaging | 3 | Title "What If Russia Fired 1 Nuke at Norway? 54 Minute Flight" is hypothetical and names who and where. `thumbnail.png` reads well small ("NATO HIT / NOW WHAT?") and shares no words, but carries no number, and its flat farmland with a ground-touching cloud does not look like an air burst over Evenes. |
| Accuracy and labelling | 4 | Sheet 04 tile 5: "Simulated reasoning, not a quote". Frame at 439 s: "10 KT, AIR BURST, our assumption". Sheet 08 tile 8: "NO DEATH TOLL". Sheet 09 tile 3: single source declared on 760,000. Deduction for the 1995 bar (finding 1). |

**Mean: 3.7.** No score under 3.

No P0 found: corner tags present, no text cut off or printed over the tag, clock or caption in the frames checked, places correct, banner present. Cards that look empty on the sheets (bars, RAND, doctrine, Article 5, choices) fill in later (checked at 120, 234, 279, 619 and 633 s). Shorts frames show title band, tag and subtitles inside the safe area. The end slate is as designed.

## Findings (none blocking)

1. `c2-vs` (202.9 to 206.3 s): the "1995 ALARM" bar is drawn with `value: 8`, a length with no source; the script and label say only "within minutes". "MINUTES TO DECIDE" also sets an alarm duration against a missile flight time. Next time use a card with no scale.
2. Thumbnail: no number, and the scene (flat plain, surface fireball) does not match the simulated air burst over a fjord-side air base. "NATO HIT" reads as a statement until paired with the "What If" title.
3. Short s1 and s2 title bands ("ONE MISSILE AT NORWAY", "10 KT NUKE / ON A NORWAY AIR BASE") have no "what if" wording; they rely on the SIMULATION tag.
4. Frequent full-screen text, stamp and number cards dilute the map (sheets 03, 04, 09, 10); the RAND and Article 5 body text is small and grey.
