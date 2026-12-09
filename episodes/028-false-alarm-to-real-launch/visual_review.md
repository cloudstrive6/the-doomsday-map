PASS

Checked: contact.png, f00180, f00360, f01800, f06000, f18000, f24000, f30000, f39000, f41100, validate.txt (ok, no retention: or pace: lines), episode.json.

Blocking checks, all clear:
- Opening: f00180 (3 s) is a moving region with the Pentagon target, INBOUND chevron, SIMULATION tag and clock; flash shot open-flash starts at 5.4 s; banner 5.1 to 8.1 s (3.0 s) reads "SIMULATION · NOT REAL EVENTS" over the moving city map (f00360), clear of the corner tag and the T+ clock. No static disclaimer card.
- Corner tags present and correct on every sampled frame (SIMULATION, REAL HISTORY, REAL DATA).
- No clipped or overlapping labels, none over the tag, clock or caption (f24000 source credit stacks above the caption without touching).
- Submarine areas are labelled "(LOCATION SIMULATED)" (c3-sub, c4-subs, c4-bulava).
- End slate: last word ends 680.72 s, durationSeconds 690.72 s (10 s); layout intact (f41100).

Non-blocking findings (fix if the director has a round):
1. f24000 (c4-speed, 399.1 to 404.5 s): near-empty frame. One blue dot (Washington) on a dim Chesapeake map for 5.4 s, no label. Fix: label the dot "WASHINGTON" and add the Pentagon/White House marker, or widen the view; or cut to a city shot of the Pentagon.
2. f06000 (c2-radar region, about 100 s) and f18000 (about 300 s, c3-verified): sparse. Three small grey dots on a dark field, no feature that matches the narration (radar site, Russian forces). Fix: add a ring or line for the radar horizon or the units named, or widen to show Russia against the US (who-against-whom).
3. f30000 (c5-air city, about 500 s): "A SIMULATED FIGURE" label floats at lower right far from the target crosshair, and the "WASHINGTON" and "ALEXANDRIA" place names are unplated over road lines (hard to read at phone size). The burst rings are not yet visible here. Fix: anchor the label near the Pentagon marker, give place names a plate.
4. f00180 (open-run, 3 s): INBOUND has no visible origin and no Russia, so who-against-whom is implied only by the clock caption. Fix: add the arc origin or a "RUSSIA" country label in the first shot if it fits.
5. f39000 (c6-stop, 650 s): only two red dots, unlabelled, over the whole US at 5,500 km, early in the shot (markers stagger in; later ones arrive). Fix: label Bangor and Kings Bay on the first two markers.


---

## Shorts review (2026-12-09)

FAIL

Checked: shorts.json, narration/words.json, and sample frames of s1 (0.3, 1.5, 2.5, 5, 10, 22, 32 s), s2 (0.3, 1.5, 3, 6, 10, 20, 28 s) and s3 (0.3, 1.5, 3, 5, 7, 8.5, 10, 12, 22, 30, 37 s), rendered from the staged 1080x1920 shot lists.

Passes: kinds are question, clock, strike (one single-strike window, rule 19). Lengths 34.7, 30.1 and 38.7 s (rule 20). All three start on a paragraph (shot boundaries c2-nodoubt, c3-petrovnight, c4-first). Titles are two lines, inside the safe area, and clear of the tag and clock. The "FULL SIMULATION ON THE CHANNEL" pill shows in the last 3 s of each. s1 ends on "No order was given, and the rocket fell", a real payoff.

Findings:

1. s3 (strike), f00018 and f00090 (0.3 s and 1.5 s): opens on a dim Pacific Northwest coast with only a "BULAVA" label floating in empty ocean at left. There is no marker, no target and no flash. Bangor is first marked at about 3 s, and the first flash (ground burst, f00420) arrives at about 7 s. Rule 19 asks for the flash in the first 3 s with the target named. Fix in shorts.json s3: start at the Bangor impact. Either start the window a few seconds later, inside "Minute nineteen point eight. Bangor...", or reorder in shotlist c4-first so the Bangor city shot with the burst is shot 1. At minimum, label BANGOR and put the marker on frame 0. Do not leave the BULAVA label alone on an empty ocean.

2. s1 (question), f00018 and f00150 (0.3 s and 2.5 s): the first 2.5 s is a static stamp card, "25 JANUARY 1995", on an empty dark grid. The rocket, Norway and the radar are not visible until about 3 s. This is the dim-field-with-no-subject case. Fix: drop the stamp or overlay it on the Andoya map shot, so frame 0 is the map with the rocket marker (shot c2-nodoubt in shotlist.py, or reorder the Short so the map shot leads).

3. s1, f00600 (10 s) and f00018 (0.3 s): the source credit ("Wikipedia, Norwegian rocket incident; Smithsonian Magazine", y about 1350 to 1420) overlaps the bottom of the subtitle plate (y about 1277 to 1360). At 10 s the caption "A Russian radar reads it" sits on it, and at 22 s "No order was given," does too. Text over text is a FAIL. Fix: in the Short's shot list move the credit below the caption (y 1380 or lower) or hide it in Shorts. Also check the credits on s2 and s3, which did not appear in the sampled frames.

4. s2 (clock), end of window (296.55 s, f01680): ends on "Each has a cost, and the screen gives no time to weigh them." This is a trailing sentence about options. It is not a payoff and does not echo the "30 MINUTES OF FLIGHT" title (rule 22). The last frame shows a Washington map with "EACH HAS A COST / NO TIME TO WEIGH THEM" stacked over a coastline. Fix in shorts.json s2: end the window on "Every minute spent deciding is a minute off that clock" (the end of that paragraph, about 285 s). To stay at 30 s or more, start one paragraph earlier at "Minus five. Minus four. ..." if a stranger can follow it, or hold it as is and cut the options paragraph. The packager should pick and re-check the length.

5. s2, f00018 (0.3 s): the opening globe has no clock and no arc. The T+ clock appears by 3 s and the arc at about 6 s. The first sentence "The clock that matters is flight time" works for a stranger only partly ("which clock?"). Fix: show the clock and a Russia-to-Washington arc from frame 0 (clockRate and lines on the c3-petrovnight shot), or open on the line "A long-range missile fired from Russia reaches the United States in about thirty minutes".

6. s1, f01920 (32 s): the "NO ORDER WAS GIVEN" label is faint, mid-fade, over the sea. Minor. Fix: hold it at full opacity or place it by Andoya so it reads on a phone.

Needed before this passes: items 1 to 4. Items 5 and 6 are advisory. Stage not changed.

## Shorts round 2 (2026-12-09)

PASS

Checked: shorts.json, the staged s1/s2/s3 episode.json (SHORT_OVR in shotlist.py), frames in build/shortstills/ (s1 f00006, f00174, f02076; s2 f00006, s2b f02076; s3 f00006, f00138), and build/validate.txt (still "ok", long video unchanged).

1. s3 f00006 (0.1 s): FIXED. Opens on the Puget Sound coast with the red Bangor target marker, a "BANGOR, PUGET SOUND" label, the BULAVA chevron inbound and the T+19:42 clock. f00138 (2.3 s) shows the white-out and fireball on Bangor with "Minute 19.8. Bangor," as the caption.
2. s1 f00006 (0.1 s): FIXED. The stamp card is gone; frame 0 is the Andoya map with the marker and "ANDOYA, NORWAY" label. f00174 (2.9 s) shows the SCIENCE ROCKET chevron and the date over Norway. Advisory: at 0.1 s the "25 JANUARY 1995" label is still faint, and the rocket is not yet in frame at 0.1 s.
3. s1 f00174 and f02076, s2 s2b/f02076, s3 f00138: FIXED. The source credit no longer appears in any sampled frame (the shot-level `source` is set to None in Shorts), so nothing overlaps the subtitle plate.
4. s2 end (s2b f02076, 34.6 s): FIXED. shorts.json s2 now ends at 283.0 on "...a minute off that clock." over the Russia to Washington arc, the "ABOUT 30 MINUTES OF FLIGHT" label and the title "30 MINUTES OF FLIGHT". Length 34.7 s.

Item 5 (s2 opening): addressed. f00006 shows the T-05:00 clock and the leader marker from frame 0, though the Russia to Washington arc comes in only in the final shot. Advisory only.
Item 6 (s1 "NO ORDER WAS GIVEN" label): now full strength at f02076 beside Andoya and Murmansk. Fixed.

Advisory: s3 f00138, the BANGOR and BULAVA labels sit on the fireball and fade out under the flash. Readable enough, not blocking.

Stage not changed.
