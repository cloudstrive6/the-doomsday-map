FAIL

Round 3 (final). Frames re-rendered now (names are frame numbers at 60 fps): f00060 (1 s), f00600 (10 s), f18000 (300 s), f19800 (330 s), f33180 (553 s), f34200 (570 s), f35400 (590 s), f35550 (592.5 s), f35700 (595 s), f36000 (600 s). validate.txt reads "ok" (no `retention:` or `pace:` lines).

Fixed and verified:
- f00060 (1 s, open-run, T+02:09): Cuba is in frame, gold, "CUBA" and "MISSILE SITE (SIM)" on the island's western end, "1,890 KM TO THE TARGET" now white on black and readable, "THE WHITE HOUSE" top right clear of the clock. The missile chevron over south Florida is a moving marker 2 s into flight, labelled "MISSILE" only, so it no longer claims a site there. OK.
- f00600 (10 s, open-nine, T-08:35): Cuba fully in frame, "MISSILE SITE, WESTERN CUBA" sits on the marker, "CUBA" on the island, Miami and Key West clear. OK.
- f35400 / f35550 (c6-princeton, REAL DATA): the Moscow dot and label are gone from the clock corner. Kaliningrad has a target marker, two red rings ("NATO BASES TARGETED"), "PRINCETON 2020: NOT A FORECAST" in yellow, source line "Arms Control Today, 2020" bottom-left, tag REAL DATA, corner box "PRINCETON MODEL 2020". No text overlaps. OK.
- f33180 (553 s, REAL HISTORY, JUN 1963): Washington, Moscow, dashed line, "MESSAGE" readable; tag and clock clear. OK.
- f34200 (570 s, SIPRI 2026, REAL DATA): readable, Moscow label clear of the clock. Minor only: the New York dot sits under the WASHINGTON label.
- f18000 (300 s): unchanged and acceptable; "300 KT AIR BURST" and "THE FLASH FROM SECOND ONE" do not overlap.

New label "90M+ DEAD OR INJURED, HOURS" (f35550, Princeton shot, 592.5 s): ALLOWED.
- Tag REAL DATA, source plate "Arms Control Today, 2020", sits in the Princeton shot whose labels say "PRINCETON 2020: NOT A FORECAST".
- research.md A25 says "by the end more than 90 million people are dead or injured within the first few hours" (Arms Control Today July/August 2020, Princeton Alumni Weekly, two sources) and instructs "quote 'more than 90 million dead and injured'". "90M+ ... HOURS" matches that. The 34.1 and 57.4 million split is not used. Good.
- It is attributed to the study on a Europe map, not to our Cuba strike. Rows 88 and 120 of research.md allow naming A25 by name and year as a different, larger scenario; the on-screen source plate does that.
- Nit (not blocking): "HUNDREDS OF WEAPONS" and the 90M label are stacked tight at the bottom-left, 40 px apart, no overlap; the label is a bit terse. If the director touches the shot, "90M+ DEAD OR INJURED IN HOURS" reads better.

Remaining findings (both are "label printed over the wrong place", a FAIL):
1. f19800 (330 s, c4-order2, SIMULATION, T+20:52, camera [-85, 30.5] at 4,600 km): Cuba is only a sliver at the bottom-right edge. The amber "MISSILE SITE AREA" label floats at (1273, 971) over the Gulf of Mexico, about 360 px west of the HAVANA label, with no marker beside it; the label was clamped and stacked away from its point, which is below the frame edge. The legend row "MISSILE SITE (SIMULATED)" points at nothing visible, and the "500 KM" scale text is touched by the Florida/Cuba coast line. Fix in shotlist.py (c4-order and c4-order2, lines 694 to 701): remove `mk(SITE, "MISSILE SITE AREA", ...)` and `mk(HAV, "HAVANA", ...)` from `cities` (these shots are about the US reply and Washington), or lower the camera centre to about [-84, 27.5] at 3,600 km so the site is inside the frame with its own marker. Keep the legend only if the site is visible.
2. f36000 (600 s, DAY AFTER, SIMULATION, 200 km scale, final c6/c7 shot at lines 874 to 889): the red "MISSILE SITE AREA" label sits at (555 to 850, 971) at the bottom edge over the south tip of Florida and the Keys. Cuba is not in frame; the site is below the bottom edge, so the label reads as a site in Florida. The legend row "MISSILE SITE (SIMULATED)" also lists something not shown. Fix: shift the camera centre south by about 4 degrees (about [-81.5, 25.5]) so Cuba and the site are inside the frame, or drop `mk(SITE, "MISSILE SITE AREA", ...)` and the legend from this shot and the neighbouring "NEITHER IS THIS SCENARIO" shot (line 889) and keep Washington and the US coast only. Same fix for any other shot in the final chapter whose site point is below the frame (check the shots at lines 863 and 874 with `studio stills`).

Still clean: banner and flash timing (3.72 to 6.72 s, flash at 4.02 s); corner tags correct on every frame viewed; chapter cards; end slate 10 s after the last word.

Verdict: the opening, Cuba maps and Princeton fixes all reached the rendered frames. Two frames (330 s and 600 s) still print the missile-site label over the wrong geography, so the stage is not advanced. These are two small shotlist.py edits; one more round should pass.
