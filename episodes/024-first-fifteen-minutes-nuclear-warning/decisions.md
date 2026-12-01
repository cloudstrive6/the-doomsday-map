# Decisions 024

## 2026-12-01 director
- 156 shots (over the 55 to 70 guide: the 4 s and 6 s arrival rules and the 8 s cap in the first 90 s need them), 745.7 s. validate: ok. retention: lines 0. pace: lines left: 0.
- Payoff first: flash on "nuclear" at 2.8 s over downtown Seattle (city shot), banner 2.54 to 5.54 s over moving city and region shots; end slate runs to last word + 10 s (validator), names the Baltic scenario from ideas.md.
- Positions of the sub launch point (50N, 172W), Serpukhov, Moscow, Olenegorsk radar and Andoya are approximate and labelled "area" or "position simulated". 1980 and 1983 shots avoid inventing sites.
- Some labels over 30 characters auto-shrink. Stills checked at 45 times; the ring maps keep the 1 psi ring inside the frame from about 20 km wide.

## 2026-12-01 packager
- Title top three (title.py): "What If One Nuke Hit Seattle After a Real Warning?" 84 (shipped); "What If One Nuke Hit Seattle? Every Minute Simulated" 80; "What One Nuke Would Do to Seattle, Minute by Minute" 80. Others scored 80 (no-number flag).
- Search queries: "what would one nuclear bomb do to seattle"; "nuclear warning how much time"; "hawaii false missile alert".
- Thumbs: previous A were weapon/fire-night (023) and scale/daylight (022). A = launch/dawn-gold (experiment: number tied to a thing plus a place noun, "13 MIN MISSILE / PACIFIC"), B control-room/radar-green, C witness/daylight. Thumbnail 13 is the engine's 13.3 min; title carries the name only.
- Shorts: s1 strike, s2 route, s3 clock (rule 19). No REAL DATA Short.
## 2026-12-01 thumbnail-reviewer
- Round 1: thumbcheck OK on all three; title lint found C "ONE FLASH" duplicating "One" in the title. Changed C line2 to "THE FLASH", reran package and thumbcheck: PASS. A (launch) is top at 17/20, kept as id a, image thumbs/024-a.jpg verified. B (control room) is weak (12/20, no fire subject); kept as a test variant. Images not regenerated.

## Showrunner summary 2026-12-01
- Rounds: script 3 (fact-screener), visual 2 on the long video, Shorts 4, thumbnail review 1 fix round (A 17/20, B 12, C 13).
- `pace:` lines left: 0. `retention:` lines: 0.
- Titles: "What If One Nuke Hit Seattle After a Real Warning?" (lint 84), runners-up at 80.
- Engine changes: `studio/package.py` strips `[X]` script refs from Short and long-video captions; `video/src/components/CityMap.tsx` hides basemap names within 3 km of ground zero, drops edge-clipped names, and draws none in portrait Shorts.
- Risks: the 13 min thumbnail number and the "8 minutes to act" B variant rest on our assumed alert at minute five. Shorts openers are weaker than the long video (labels fade in after frame 0). Sources: about ten research rows were single-source and were softened or cut.
- Hard craft rules: 4 s arrival rule gave 156 shots; rule 19 Shorts mix needed three re-windows.
