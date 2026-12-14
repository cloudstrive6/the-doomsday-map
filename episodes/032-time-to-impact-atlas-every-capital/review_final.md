PASS

QC: ok, no issues, `shotlist_checks` empty (banner present), loudness -14.0 LUFS, true peak -1.7 dBTP. `near_still` 39.5 s = 5.8% of the runtime (over-4 s stretches: 113.0 s for 9.6 s, 669.6 s for 5.7 s, 675.3 s for 5.2 s; the last two are the end slate, which is allowed to hold). `pace:` lines: 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | sheet_00 tile 2 (open-flash, 2.2 to 6.1 s): fireball and 20/5 psi rings on the Washington street map, flash inside 8 s. sheet_00 tile 1 (1.4 s): "SIMULATION · NOT REAL EVENTS" banner over a moving region shot. No card over 4 s except the chapter cards; open-bursts runs 6.4 s. The spoken disclaimer arrives late (finding 1). |
| Story pacing | 4 | Trigger (T+00:00 Inner Mongolia launch) is in the cold open at 25 s; chapters 1 to 7 each end on a pointer ("How many of the 33 minutes?", sheet_00 tile 10). Last chapter "The Day After" (sheet_08 tile 10 to sheet_09) ends on the simulated aftermath globe, "Nobody can say how many of them anyone could use". Chapters 2 and 3 run long on history. |
| Map readability | 4 | Labels plated and inside the frame, clear of tag and clock (sheet_06 tile 8 "WASHINGTON: 33 MIN"; sheet_09 tile 7 "POWER / PHONES / HOSPITALS: NO PUBLISHED ROW"). sheet_07 tile 4 "1995: 8 OF ROUGHLY 10" sits close under the clock but does not overlap it. Short 2 (s2_silent_2): "5 PSI" and "FIREBALL" plates stacked tight, still legible. |
| Subject and fidelity | 4 | Right places throughout: Washington, Jilantai/Inner Mongolia, Vandenberg, Kwajalein, Uzhur, Dnipro, Vilnius (sheet_00 tiles 7 and 8; sheet_05 tile 5; sheet_07 tile 5). City shots fill the frame with the rings. Some globe shots are small (sheet_03 tile 1). |
| Motion and pacing | 4 | Varied region, globe and city moves; no `pace:` lines; near-still 5.8%. The flash at sheet_00 tile 2 reads hard. Weak spots: the 9.6 s c2-norad shot (113 to 122.6 s, sheet_02 tile 1 is a mostly static map) and the sparse bars card c3 (sheet_02 tile 6, text only). |
| Packaging | 4 | Title "What If a DF-41 Nuked D.C.? Every Capital's Clock" names the missile and the place, hypothetical framing. thumb_a.png: "33 MIN CAPITOL" in large white and yellow type over a fireball on the Capitol, readable small. Little word overlap with the title. |
| Accuracy and labelling | 4 | Every scene has a corner tag: SIMULATION, REAL DATA, REAL HISTORY (sheet_01 tile 1, sheet_04 tile 1, sheet_02 tile 1). Engine labels: "ESTIMATE", "NOT A TRAJECTORY" (sheet_03 tiles 2 to 4), "NO DEATH TOLL COMPUTED" (sheet_08 tile 9), "LEFT BLANK ON PURPOSE" (sheet_09 tile 8). Metadata (metadata.json) has the disclaimer paragraph and no em-dashes. |

Mean: 4.0

Findings:
1. The spoken "simulation ... has not happened" line starts at 20.8 s and ends at 24.6 s. CLAUDE.md requires it by about 10 s. The banner (0 to about 3 s over moving footage) and the SIMULATION corner tag are on screen from frame 0, so nothing is misleading, but the director should move the line up or the cold open should be reordered. Not a P0 here because the banner and tag carry the label.
2. c2-norad holds one map for 9.6 s (113.0 to 122.6 s), the longest non-slate near-still stretch. Split it at a sentence.
3. The c3 bars card "1995 ROCKET SCARE: MINUTES USED" (sheet_02 tile 6) was caught nearly empty at its frame; check the bars appear in time.
4. Short 2 (s2_silent_2): the "5 PSI" and "FIREBALL" label plates touch. Readable, but tight.
5. Thumbnail shows a photoreal fireball over the Capitol. It is labelled synthetic in metadata (`synthetic_media: true`); no people or casualties.
