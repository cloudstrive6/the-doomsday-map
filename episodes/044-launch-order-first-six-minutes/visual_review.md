PASS

Visual screen, round 2, 2026-12-25. 215 fresh stills (frame 0, then early and late in all 107 shots). Frame names are at 60 fps. `validate.txt`: "ok", 0 `retention:` lines, 0 `pace:` lines. Shorts and thumbnails do not exist yet and were not reviewed. Two label placements remain, both one-line fixes in `shotlist.py`.

## Blocking (wrong place)

1. **f14339 `c3-target`**: "MISSILE OPERATING BASE" sits on the orange China border, directly beside the new "CHINA" label and about 70 km north of the red SANGNAM-NI dot. On a phone it reads as a Chinese missile base. Fix (shotlist.py line 453): change `off(GZ, 0, 70)` to `off(GZ, 0, -25)` so it sits just under the target dot, clear of "MOUNTAIN VALLEY".
2. **f29491 `c5-villages`**: "THE AIM POINT" sits on the south-east road, well below and right of the white aim cross, with no dot of its own. It points at the wrong spot. Fix (line 635): change `off(GZ, 0.4, -0.4)` to `GZ`, as `c3-study` does for "AIM POINT (SIM)".

After the fix, render `c3-target` and `c5-villages` early and late.

## Round 1 findings, verified

1. Nagasaki: FIXED. f31949 shows the dot and "NAGASAKI, 1945" inside the frame, and the caption is "FIRST SINCE NAGASAKI".
2. `c1-same` Vandenberg: FIXED (f03372, f03520).
3. `c4-chain`: FIXED. f19853 and f20021 show the Montana outline, the silo dot and Washington.
4. `c6-capitals`: FIXED. f34777 and f35191 hold Moscow, Beijing and the valley with dots.
5. Minot: FIXED (f07584).
6. `c3-silo` Malmstrom over the target: FIXED (f14004).
7. Missing labels: FIXED. All are visible in f06209, f16501, f25703, f34678 and f38078.
8. Faint valley map: FIXED. Roads, river and village read in `c3-study`, `c3-yield`, `c5-*`, `c6-zone` and `c6-notoll`.
9. Montana maps: FIXED. They have the blue fill, state outline and "MONTANA", and `c4-lid` and `c6-door` show the silo from the first frame.
10. One label on a flat fill: FIXED.
11. `c1-kwaj` and `c1-same` length and markers: FIXED (globe arc, then Kwajalein view).
12. Route over China and Russia: FIXED. Both are named (f26176, f26599, f26699, f27151). The new "CHINA" label in `c3-target` exposes finding 1 above.
13. Dangling captions: FIXED.
14. Spelling: FIXED ("SANGNAM-RI VILLAGE" for the village).
15. `c6-before` clock: FIXED (removed).
16. Washington wallpaper: FIXED enough. Building dots are present and the run is broken up.

## New changes checked

- `roadTone`: at the default of 1 the drawing code gives the same colours and widths as before, so other episodes are unchanged. The lifted Sangnam-ni map and the quieter Washington streets both work.
- `montana.json` outline: it draws correctly, with no clipping over text.
- No label is cut at a frame edge or printed over the corner tag or clock in the sampled frames. Corner tags are present.

## Round 3, 2026-12-25: FAIL

Checked `c3-target` (f14040, f14328) and `c5-villages` (f29130, f29460). `validate.txt`: "ok", no `retention:` or `pace:` lines.

- Round 2 finding 1 (`c3-target`, "MISSILE OPERATING BASE"): FIXED. f14328 shows it under the SANGNAM-NI dot, clear of China and of "MOUNTAIN VALLEY".
- Round 2 finding 2 (`c5-villages`, "THE AIM POINT"): FIXED. f29460 shows it beside the white aim cross.

### Blocking (wrong place, same shot, missed in round 2)

1. **f14040 and f14328 `c3-target`**: the "CHINA" label is not in China. In f14040 the whole plate sits inside North Korea's purple fill, below the orange border, so it reads as "North Korea is China". In f14328 the border runs through the plate. Fix (shotlist.py line 454): change `off(GZ, -90, 78)` to about `off(GZ, -100, 125)`, which should put it north of the border at the start and clamp it to the top of the frame, over the Chinese bulge, at the end (estimated, not rendered). Re-render f14040, f14180 and f14328 to confirm the plate is on the orange-filled side throughout.

The stage was not advanced to `visual_approved`.

## Verification of the round 3 fix, 2026-12-26: PASS

Fresh stills of `c3-target` (233.752 to 239.337 s): f14026, f14058, f14112, f14190, f14286, f14358.

1. **CHINA plate: fixed.** In all six frames the word reads inside the orange-bordered Chinese bulge, no longer in North Korea. f14286 and f14358 show the whole plate clear of the border. It is not clipped and does not collide with another label, the SIMULATION tag or the scale bar.
2. **Minor, not blocking:** in f14026 to f14190 (about the first 3 s) the lower-left corner and accent bar of the plate cross the border line, so round 3's "orange side throughout" is met by the word but not by every pixel of the plate. Optional polish (shotlist.py line 454): `off(GZ, -100, 125)` to about `off(GZ, -100, 140)` (estimated, not rendered).
3. **Minor, not blocking:** in f14358 the "MOUNTAIN VALLEY" plate lies across the east coastline, partly over the sea, well below the SANGNAM-NI dot. Optional polish (line 453): `off(GZ, 0, -80)` to about `off(GZ, -15, -50)` (estimated, not rendered).
4. `build/validate.txt`: "ok", no `retention:` lines.
5. End slate: last narrated word ends at 650.60 s, the video ends at 660.60 s (10.0 s); the slate starts at 644.03 s and the music runs to 660.6 s.

Scope: only `c3-target`, `validate.txt` and the end timing were checked. Shorts and thumbnails do not exist yet and were not reviewed.
