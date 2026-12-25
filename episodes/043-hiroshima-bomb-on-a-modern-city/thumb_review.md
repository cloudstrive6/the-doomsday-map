PASS

Reviewed 2026-12-25. thumbcheck: ok, no measured or variety failure. One fix round. Ranking: A 19, C 17, B 16; A is the top one, so no id swap. All backgrounds are drawn in code (Gemini returned HTTP 402).

## Round 0 (FAIL)
- Variety: A repeated 041's concept (map), and A, B and C were all street maps. B had glow 3.3% and read as grey.

## Variant A: "4.5 KM / OF GLASS / NO WARNING" (daylight-flash, daylight): 19/20
Brightness 163, glow 34.7%, dark 5.1%.
1. Phone read 2: at 250 px I see a fireball and a breaking window, and read "4.5 KM", "OF GLASS", "NO WARNING".
2. One subject 2: the white-gold fireball is the brightest thing and over a third of the height; bottom-right is plain window frame.
3. Words 2: "4.5 KM OF GLASS" plus a two-word tag.
4. Pairing 2: title.py shows no `duplicate` (84, flags only total word count and mobile title length).
5. Curiosity 2: "4.5 km of glass" is not answered by "1945 vs Now".
6. Truth 2: psi1_km 4.52 in scenario.computed.json; air burst, one weapon, no mushroom cloud, no people.
7. Distinct 2: window view, map, size comparison; palettes daylight, map, fire-night.
8. Versus competitors 1: bright and clear, but flat illustration is less rich than the photoreal or character art on the sheet.
9. Light 2: orange fire on deep blue.
10. Fresh 2: unlike the missiles of 038 and 039 and the mushroom clouds of 040 and 042.

## Variant C: "NOT 20X / AS FAR" (scale, fire-night): 17/20
Brightness 153, glow 30.2%, dark 31.5%.
Items 1 to 10: 1, 2, 2, 2, 1, 2, 2, 1, 2, 2.
- "15 KT" and "300 KT" labels are small at phone size; the meaning needs the title.
- Dome radii are in the ratio of the collapse rings, 1.67 to 4.53 km (psi5_km).

## Variant B: "15 KILOTONS / NEW CITY" (map, map): 16/20
Brightness 211, glow 37.1%, dark 0%.
Items 1 to 10: 2, 2, 2, 2, 1, 2, 2, 1, 1, 1.
- Pale cream map, not orange on blue; same concept as 041's A, acceptable only as B.

## Changes made
1. New A: room-window view of the flash with cracking glass, replacing the map.
2. B: took the old A map (colour rings) in place of the grey map; text kept, moved right.
3. C: two blast domes over a skyline, replacing the ring map.

## Possible improvement (not blocking)
1. When Gemini credits return, a photoreal version of A (same composition) could go into Test and compare.
