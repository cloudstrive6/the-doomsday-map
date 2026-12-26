FAIL

# Final review: 044, second render (2026-12-26)

The video itself passes. The one blocking defect is the upload title of Short 1 (finding 1), a text-only fix in `shorts.json` that needs no re-render.

**Note for the owner:** this is the second FAIL, so `python -m studio hold` will mark 044 `dropped` (CLAUDE.md, Stages). To keep the episode, fix finding 1 by hand and revive it.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | Flash on the simulated target with the banner over it (`final.mp4` at 4.6 and 6 s). `shots.txt` tiles 000 to 006 run 2 to 6 s. Tile 008 runs 7.2 s. |
| Story pacing | 2 | Minute zero comes after 5:03 (`build/chapters.txt`; tile 055). Ends on the day after (tiles 093 to 106) and chapters hand forward (tile 023, "How fast can one be gone?" on tile 024). |
| Map readability | 4 | Labels plated and inside the frame (tiles 045, 088). "DUTY OFFICER PETROV" now sits by the warning centre (tile 031). The plume and wind maps read clearly (tiles 094 to 096). |
| Subject and fidelity | 3 | Rings large and placed with the words (tiles 085 to 088). The same Washington street map carries many beats (tiles 014 to 016, 054 to 057), and several beats are a stamp on black (tiles 029, 058, 068, 070). |
| Motion and pacing | 4 | The flash lands hard (`final.mp4` at 4.6 s; tile 082). No still stretch over 4 s (`qc.json`). `near_still` 30.0 s, 4.5% of runtime. `pace:` lines: 0. |
| Packaging | 3 | Thumbnail "NO VETO / NO RECALL / 5 MINUTES" reads small and shares no words with the "What If" long title. Short 1's title reads as news (finding 1). |
| Accuracy and labelling | 4 | The clock now holds real time through the launch: T+05:05 at "SILO LID OPENS" (tile 071), T+05:12 at "NOBODY CAN CALL IT BACK" (tile 073). SIMULATION tags on simulation shots, invented positions stated (tiles 043, 063). |

**Mean: 3.4**

## Findings

1. **P0, title states a simulated attack as news.** `shorts.json` s1 `yt_title` is "US Nuke to North Korea: The Path Crosses Russia #shorts". It has no "What If" or "Simulated", and `studio/youtube.py:541` uploads it unchanged, so in the feed it reads as a report of a US nuclear strike on North Korea. CLAUDE.md requires hypothetical framing for real conflicts. **Fix:** for example, "US Nuke to North Korea, Simulated: Over Russia #shorts".
2. Same fix pass, not blocking: s2 and s3 `yt_title` ("US Nuclear Launch: Can One Crew Say No?", "US Nuke Launch: About 5 Minutes From Order") describe real procedure, so they are not attack claims. Adding "Simulated" would still match the footage.
3. Minor: the description's first paragraph says "one missile in North Korea, where outside estimates put about five minutes between the order and an open silo". "Where" attaches the US launch estimate to North Korea. Suggest "one missile aimed at North Korea. Outside estimates put ...".
4. Minor: Short 1's band "ONE US NUKE / OVER RUSSIA" has no hypothetical word. The SIMULATION tag sits just below it, so this is not counted as a P0; "SIMULATED" in the band would be safer if Short 1 is re-rendered.

## Previous findings, checked

- Clock at the silo launch: fixed.
- Source plate over the Shorts subtitles: fixed (`s1_silent_1.png`).
- Empty radar in Short 2: fixed, now a map with five centres arriving in turn (`s2_silent.mp4`, 17 to 26 s).
- Petrov label and "fireball radius": fixed.

## Checks that passed

- `qc.json`: no issues, -14.0 LUFS, -1.8 dBTP, no `shotlist_checks`.
- Banner present over moving footage and covering the first nuclear image.
- End slate runs 16.6 s from tile 107 with its blank end-screen area.
- Long title is framed as a hypothetical, the simulation disclaimer is in the description, and no em-dash is in `metadata.json`, `shorts.json` or `thumbs.json`.
