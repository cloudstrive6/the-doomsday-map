PASS

Round 2. Checked re-rendered stills f00252 (4.2 s), f00300 (5 s), f00360 (6 s), f00480 (8 s), f00600 (10 s), f28200 and f28320 (470 and 472 s, Baltic), f32700 and f32880 (545 and 548 s), f33060 and f33300 (551 and 555 s), f36540 (609 s), plus validate.txt ("ok", no `retention:` or `pace:` lines) and episode.json (banner 4.61 to 8.11 s, end slate unchanged from round 1: 10 s after the last word).

Round 1 findings re-checked

1. "No city" vs villages (f32700): FIXED. The label "NO CITY IN ANY RING" now sits with "LOZOVA: NEAREST VILLAGE, 5.7 KM" and "BERESTOVE: VILLAGE, 5.8 KM". Both are outside the 1 PSI ring (3.949 km), so the frame is consistent and tells the viewer what is and is not near. All labels are inside the frame and clear of the tag and clock.
2. Open-flash frame (f00252, 4.2 s): FIXED enough. It is still a pale white-out, but it now carries "KHARKIV REGION, UKRAINE", a crosshair, road lines and a faint village name, and the next frame (f00300) has a dark map with the fireball and ring. Not a blocker.
3. Banner (f00300, f00360, f00480): FIXED. Banner is on at 5 s and 6 s, readable and centered, clear of the SIMULATION tag and clock. At 8 s it is fading out. The duplicate red "SIMULATION" label is gone (f00600 has only the corner tag). Nit: it ends at 8.11 s, 0.3 s before "simulation" is spoken at 8.44 s; the tag carries it from there.
4. Baltic second warhead (f28200, f28320): FIXED. Region widened to about 20 km, with the Helsinki and Tallinn coasts, naval group chevron, legend and "OPEN WATER, AWAY FROM PEOPLE" (fully readable by 472 s). Nit: at f28200 that label is still at about 10% opacity because it is fading in; it is fully shown 2 s later.
5. Dark farmland base (f00480, f00600, f32700): ACCEPTED, not a P0. The base map stays near-black with faint roads and ponds, but the rings (red, orange, yellow, teal) and every label are high contrast and readable at phone size, and the villages are now named with distances, which supplies the context the dark map lacked. Roads and rivers are visible as grey lines. Optional later fix: raise the city-map line opacity.
6. Baltic T+06:01 nit: not re-rendered, not blocking.
7. Pace: no `pace:` lines.

New nits (not blocking)
- f33060 and f33300 (551 and 555 s, c5-trident, 546.8 to 557.2 s): open-sea city shot, a dark field with rings only, and the 5 PSI ring is cropped by the top and bottom of the frame. Two labels for one ring are on screen together in f33300 ("5 PSI · 1.158 KM" and "5 PSI: 1.2 KM"). Fix if the director revisits: drop the second 5 PSI label, and start `camera` widthKm near 4.5 so the whole ring shows. f32880 (548 s) is near-empty for about 1 s (label and crosshair only) while the camera settles.
- f36540 (609 s, c6-ring): the 5 PSI ring top is cut off at the frame edge, and "5 PSI · 1.158 KM" is mid-fade next to "5 PSI: A LITTLE OVER 1 KM" (a duplicate that is fading out).
- f32700: "NO CITY IN ANY RING" and "BURNS · 1.617 KM" have ring lines passing behind their plates; still readable.
