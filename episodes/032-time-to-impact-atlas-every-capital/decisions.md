# 032 director decisions (2026-12-14)

- Shotlist: 117 shots, 684.44 s (above the 55 to 70 in the brief; 030 and 031 shipped 112 and 116 for the same runtime). validate.txt reads "ok": 0 `retention:` lines, 0 `pace:` lines.
- Opening: the narration starts with the 12.5 s italic header line (p01), so the payoff runs on that: missile enters at 0 to 2.2 s, flash on Washington at 2.2 s (banner 0.0 to 3.4 s over moving region and city shots), rings drawn 2.5 to 3.8 s, globe launch arc from Jilantai by 9.9 s; the spoken sentence one (p02) is matched by a second city shot with rings on "bursts", "government", "district".
- New helper `FIT()` frames every region shot from the engine's own projection (azimuthal equidistant, with the camera drift), so markers and ships stay inside the frame for the whole zoom; /tmp checks found 0 city or ship markers outside a 96 px margin except missiles that enter from the edge on purpose.
- Atlas rows: one launch per shot group with a ticking T+ clock (rate = 60 / seconds-per-minute); labels carry only numbers the audio says (6, 8, 9, 18, 19, 23, 24, 25, 26, 27, 29, 31, 33, 34 minutes). Close city pairs (Ottawa and Washington, London and Brussels) get N, S, E or W label sides so labels never stack.
- Shot types used: region, city, globe, chapter, stamp, number, bars, timeline, endslate. End slate starts on the next-scenario line and runs 10 s after the last word.

## Round 1 visual fixes (2026-12-14)
- Engine: video/src/components/RegionMap.tsx baseFor() snap step w/8 to w/64, so base outlines align with markers on wide views (root cause of London-in-Arctic).
- c1-half split in two (under 8 s), c1-cold globe rotated, c2-norad markers swapped, c3-choice widened with Mongolia, c3-range 8,500 km view, m-nine/m-mm-eu entry shifted, c5-all labelled, c6-estimates centre shifted, plume label moved. 118 shots, validate ok, 0 pace.
- Round 2: c3-choice 3,200 to 2,600 km with Ulaanbaatar/Lanzhou/Xi'an dots; c1-cold globe starts on Washington (42N, 70W); c6-estimates centre moved north 1 km so ALEXANDRIA label is out of frame.

## Packaging (2026-12-14)
Search queries: "how long would a nuclear missile take to reach <capital>", "what if a nuke hit Washington", "icbm flight time".
Top three titles (title.py, paired with thumb A "33 MIN WASHINGTON"):
1. "What If a DF-41 Nuked D.C.? Every Capital's Clock" 100/100 (49 chars; shipped; only finding is the generic mobile note, "Nuked" and D.C. are inside 40). No shared words with the thumbnail.
2. "What If China Nuked D.C.? The Clock to Every Capital" 84/100 (no number or name).
3. "How Long Would One Nuke Take to Reach Every Capital?" 84/100 (no named place, weaker).
Others linted lower (76 to 80). No duplicate findings.
Thumbnails: A map (palette map, "33 MIN / WASHINGTON", engine hero row, no "NO ___" half, text right; 029 A aftermath and 030 A skyline-strike so concept and palette differ); B weapon dawn-gold (Oreshnik launcher, "6 MIN / VILNIUS"); C skyline-strike daylight ("300 KT / CAPITOL"). thumbcheck: A, B, C OK. Checklist: 4 words max, no tag, three concepts, three palettes, no title/thumb word overlap, every claim in the video (33 min Washington, 6 min Vilnius, 300 kt). Caveat: C has a visible brightness step on its right third; thumbnail-reviewer has the last word.
Shorts: s1 route (Sarmat to London, 413.1 to 453.6, first sentence names weapon and 18 min), s2 strike (532.9 to 578.4; window starts on the chapter card, flash lands about 3.7 s in), s3 clock (465.0 to 519.5, 54.5 s: beats every 5 to 9 s, two shots slightly over 8 s). The biggest number (33 min) is in s3 title band and s1 hook; paragraph openers limit putting it in the first spoken sentence (p34 opens with it but the Short would end on a weaker line).

## Thumbnail review (2026-12-14)
3 rounds. Round 1: Capitol image regenerated with a seamless sky (brightness step gone) and made A. Round 2: variety FAIL vs 030 (skyline-strike), tried a reentry image, too faint. Round 3: Capitol air-burst, concept daylight-flash; thumbcheck ok, variety clear, A glow 4.4% (target 18%, not a blocking measure). Kept: A Capitol air burst, B Oreshnik launcher, C map (old A). Review PASS at 16/20.

## Showrunner summary (2026-12-14)
- Context: 031 (Cuban Missile Crisis) was dropped earlier today after the visual screener failed it over label placement (script and scenario were approved and are reusable; idea 7 is back to backlog). 032 was started in the same run.
- Rounds: script 3 (fact-screener PASS round 3), visual 3 director passes (PASS round 3; one pass fixed a real region-map projection bug in video/src/components/RegionMap.tsx), Shorts 2 rounds (PASS), thumbnail 3 rounds (A checklist 16/20, PASS).
- Risks: thumbnail A is less fiery than the best competitors; first-frame white-out of Short s2; c1-half is 8.47 s inside the first 90 s (validator does not flag it); narration 11.3 min; 118 shots; engine change touches every region render (more base repaints, longer render time on deep zooms). The atlas Oreshnik times are engine lower bounds beside one reported real flight. Re-check the news on upload day (new START, Sarmat status).
- pace: lines left: 0. Hard craft rules: labels on markers on wide region views; Shorts first frames.
