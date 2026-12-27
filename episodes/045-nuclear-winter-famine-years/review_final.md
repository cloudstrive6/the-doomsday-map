PASS

# Final review: 045 nuclear winter, the famine years

QC: `qc.json` ok, no issues, `shotlist_checks` empty. Loudness -14.0 LUFS, true peak -1.8 dBTP.
`near_still` share 0.089 (63.8 s; four stretches just over 4 s, the longest 5.0 s at 618.6 s). `pace:` lines: 0.
No P0 found.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 5 | `shots.txt`: the city flash shot starts at 5.7 s; full-frame check at 6.0 s shows the white-out on central Lahore under the "SIMULATION · NOT REAL EVENTS" banner. Sheet 00 tiles 2 to 7: fireball, launch path, globe, Iowa, London, globe, none held over 8 s. |
| Story pacing | 4 | `shots.txt`: the simulated crisis starts at 208 s and first launch is shown by about 240 s (c3-first). Sheet 12 tiles 1 to 3 end on the aftermath and "In our world, the war has not happened", then the slate. Chapter 02 (124 to 208 s) is the slowest stretch before the trigger. |
| Map readability | 4 | Sheet 05 tiles 8 and 11: plated Amritsar, Ludhiana, Surat and Mumbai labels clear of the tag and clock. Sheet 09 tile 3: the "LAHORE" city label is very faint inside the rings. Full-frame check at 661 s: "KARACHI" sits tight above the source line, not covered. |
| Subject and fidelity | 3 | Sheet 09 tile 3: "17 more warheads fall on Lahore" shows one warhead's rings. Sheet 09 tile 9: "So does Iowa feel it?" over a veil map with no Iowa marker. Sheet 02 tile 8: the food riots map marks only London and Paris. Sheet 03 tiles 6 and 8: word-only stamps "HOW HIGH?" and "WHAT STARTS IT?". |
| Motion and pacing | 4 | `validate.txt` has no `pace:` lines. Frames at 6.0, 7.0 and 8.5 s show white-out, fireball, then rings. Number cards count up and bars grow (full-frame checks at 275 s and 424.8 s), though stamp and number cards over black repeat often (sheet 01 tiles 9 to 12). |
| Packaging | 4 | `thumb_a.png`: "926 MILLION WITHOUT FOOD / IF EXPORTS STOP" reads at small size. `metadata.json` title "What If India and Pakistan Went Nuclear? 2 Years Later" is hypothetical and shares no words with it. The thumbnail art is flat, clip-art-like drawing, not photoreal. |
| Accuracy and labelling | 4 | Sheet 10 tiles 6 and 7: "~429 M" mid-count then "A modelled risk of starvation, not a count"; the card ends on "~926 M" (checked at 608 s). Sheet 07 tiles 3 to 5: 2007 and sheet 11 tiles 9 to 10: Los Alamos model results carry the REAL DATA tag. |

Mean: 4.0

## Findings (none blocking)

1. Published model results (Robock 2007, Los Alamos 2018; c4-2007, c4-5tg, c4-cooler, c6-lanl, c6-nowinter) are tagged REAL DATA. The narration and source lines say "modelled", so it is not misleading, but "Over 1°C cooler for years" under REAL DATA (sheet 07 tile 5) could be read as observed. A clearer caption would say "in the model".
2. "What the model finds" (c6-cool, 586 s) draws 2°C and 15% less rain as bars on one scale. The labels are right, but the bar lengths compare nothing.
3. Some visuals trail the sentence: one ring for "17 more warheads", no Iowa marker on the veil map, and word-only stamps.
4. Chapter 05 and 06 captions and cards are sound, but the c5-wind smudge (sheet 09 tile 1) is too small to read as a drift toward India.
5. Shorts: three frames each show the title band, tag and subtitles inside the safe area. No defects seen.
6. `metadata.json`: the simulation disclaimer is present, the 926 million export assumption is stated, and there are no em dashes.
