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
