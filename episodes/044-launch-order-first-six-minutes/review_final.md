FAIL

# Final review: 044, "What If the US Nuked North Korea With 1 Missile?"

One blocking defect: the order clock contradicts the narration at the silo launch, the moment the episode is built around (finding 1). The fix is one timing anchor in `shotlist.py`.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | Flash on the simulated target just after 4.3 s, with the "SIMULATION · NOT REAL EVENTS" banner over it (frames at 4.6 and 5.6 s). `shots.txt` tiles 000 to 006 run 2 to 6 s each. Some shots run over 4 s (tile 003, 5.5 s; tile 008, 7.2 s). |
| Story pacing | 2 | The clock starts at "minute zero" only in chapter 04, after 5:03 (`build/chapters.txt`; tile 055, 314.5 s), past the 4:30 mark. The episode does end on aftermath (tiles 091 to 105) and chapters hand forward (`script.md`: "How fast can one of them be gone?"). |
| Map readability | 3 | Labels are plated and inside the frame (tiles 045, 086). Some float with no clear anchor: "DUTY OFFICER PETROV" sits beside Helsinki (tile 031), "NO LAUNCH" beside Kyiv (tile 035). |
| Subject and fidelity | 3 | Rings and aim point are large and placed with the words (tiles 084 to 087). The same dim Washington street map carries many beats (tiles 014 to 019, 054 to 059), and several beats are a stamp on black (tiles 020, 024, 029, 067). |
| Motion and pacing | 3 | The flash lands hard (frame at 4.6 s; tile 081). Holds over 4 s remain at 113.0 s (the "0" card) and at 647.7 and 652.5 s (end slate). `near_still` is 54.1 s, 8.2% of runtime. `pace:` lines: 0. |
| Packaging | 4 | Thumbnail "NO VETO / NO RECALL / 5 MINUTES" reads small and shares no words with the title (`thumb_a.png`). Title is framed as "What If" (`metadata.json`). |
| Accuracy and labelling | 2 | SIMULATION tags and sources are on screen (tiles 046, 083) and the description states invented position and no death toll (`metadata.json`). The T+ clock is wrong at the launch (frames at 396 and 398 s: T+06:27 and T+07:28). |

**Mean: 3.0**

## Findings

1. **P0, misleading: the clock runs fast from the words "minute five" (393.1 to 406 s).** The narration says "About minute five. A silo lid slides open" and "From this second, nobody on Earth can bring it back". The screen shows:
   - T+06:27 as "SILO LID OPENS" appears (396 s).
   - T+07:28 as the missile starts to climb (398 s).
   - T+09:00 while it is still climbing (401 s), and about T+10 at "From this second".
   - Tile 071 shows T+08:21.
   - Short 1 opens on this passage and shows T+07:01 to T+07:54 over the silo lid.

   This contradicts the thumbnail ("5 MINUTES"), the description, the closing line and Short 3.
   **Cause:** `shotlist.py` `ANCH` jumps straight from `(DOOR, 300)` to the impact anchor, so the 30x flight rate starts at the word "minute".
   **Fix:** add an anchor `(S("p32"), 300 + S("p32") - DOOR)` after `(DOOR, 300)` so the launch plays in real time and the clock speeds up only for the flight. Check the lid, climb and "nobody can bring it back" frames, then re-render the long video and Short 1.
2. **Shorts source plate overlaps the subtitle plate.** In `s1_silent_1.png` the "Pentagon 2025 China report, as quoted; Bulletin" box sits over the bottom edge of the two-line subtitle. No words are hidden, but it looks broken. `s2_silent_1.png` and `s3_silent_0.png` are tight in the same area. Shorten the source line on that shot, or move the source plate lower if the shot list allows it.
3. **Short 2 has a nearly empty stretch.** `s2_silent_1.png` shows only a radar sweep, cut off at the left edge, with its data panel gone. A viewer learns nothing from the picture there. Give the `c4-vote` / `c4-refuse` passage a map or a stamp in the vertical version.
4. Minor: anchor the "DUTY OFFICER PETROV" label to the warning centre (tile 031).
5. Minor: "FIREBALL · 0.75 KM" is a radius, while the narration says "about one and a half kilometres across" (tiles 001, 081). Adding "radius" would avoid an apparent mismatch.

## Checks that passed

- `qc.json`: no issues, -14.0 LUFS, -1.8 dBTP, no `shotlist_checks`.
- Banner present over moving footage and covering the first nuclear image.
- End slate has its blank end-screen area and names the next scenario.
- Title and description match the video, the simulation disclaimer is present, and no em-dash was seen in the metadata.
