PASS

# Final review, 041 (2026-12-24)

QC: ok, no issues; `shotlist_checks` empty; loudness -14.0 LUFS, true peak -1.8 dBTP. `near_still`: 0.104 (75.6 s). `pace:` lines: 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | Flash on Busan at 4.0 s with the banner over it (long sample at 6 s; `episode.json` banner 3.75 to 7.25). Sheet 00 tiles 4 to 7 keep new missiles and labels arriving. Against 5: `c1-dec9` holds one shot 9.1 s and `c1-layers` 12.8 s inside the first 90 s (`shots.txt` tiles 008, 013). |
| Story pacing | 4 | The order (trigger) starts at 3:32 (`build/chapters.txt`); the chapter ends on a question, "So what could make Pyongyang fire a great many at once?" (`script.md`, chapter 02). The video ends on the day after (sheet 09 tile 5, "24 INTERCEPTORS STILL WAIT"). |
| Map readability | 4 | Labels are plated and inside the frame (sheet 07 tile 3, station and beach distances; sheet 05 tile 11, wave two counts). Small grey or blue labels are faint at sheet size (sheet 06 tile 3, "MISS"; sheet 08 tile 11, "SEOUL", "TOKYO"). |
| Subject and fidelity | 4 | Busan harbour fills the frame for the rings (sheet 07 tiles 1 to 3); the Sapporo to Aomori sirens map and Israel air bases match the narration (sheet 02 tiles 3, 5). Some maps are a bare country with one label (sheet 05 tile 5, sheet 08 tile 8). |
| Motion and pacing | 4 | 0 `pace:` lines; interceptors and missiles move in the wave shots (long sample at 340 s; s1 frames). Several number and stamp cards are plain (sheet 01 tiles 9, 11; sheet 05 tiles 3, 4). |
| Packaging | 4 | "112 INBOUND / 2 THROUGH" reads small and shares no words with "What If North Korea Nuked Busan Past 240 Interceptors?"; hypothetical framing. The thumbnail's crossing red tracks are busy (`thumb_a.png`). |
| Accuracy and labelling | 4 | Assumptions are labelled on screen ("INTERCEPTOR COUNTS ARE OUR ASSUMPTION", sheet 04 tiles 1, 2; "IN OUR STORY: 20 (OUR CHOICE)", sheet 03 tile 8). Description states the disclaimer and lists the assumptions (`metadata.json`). |

Mean: 4.0

No P0: no clipped text or collision with tag, clock or caption seen; places correct (Israel air base points checked at Nevatim and Ramon coordinates); SIMULATION tags and banner present; no em-dashes. Bars and isotype cards look empty on the sheets only because of capture time; later frames from `final.mp4` show them filled. The end slate is as designed.

## Findings (polish, not blocking)

1. Opening: split `c1-dec9` and `c1-layers` so no shot before 90 s exceeds 8 s.
2. The "1 LEAK IN 68" card says "EACH MARK = ONE MISSILE", but 20 of the 68 are decoys (the narration also says "sixty-eight missiles"). The later cards correctly say "missile or decoy".
3. The thumbnail's "112 INBOUND" counts decoys; the description and the day-after chapter make this clear.
4. The title's "240 Interceptors" is an assumed stock for Japan and South Korea together; Busan holds 32 of them. The video and description say so.
5. `near_still` stretches of 5.7 s at 224.9 s (law text card), 5.4 s at 500.1 s (10 KT card) and 5.0 s at 277.2 s (240 card) could use a second element.
