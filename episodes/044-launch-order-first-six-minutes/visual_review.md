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

## Shorts

Verdict: **FAIL** (2026-12-26). Screened 56 vertical stills (frame 0, early and late in all 25 shots, last frame) from the staged `video/public/episodes/044-...-s1/2/3`. Frame numbers are on each Short's own 60 fps timeline. The long-video verdict above is unchanged. All fixes below leave the 16:9 video as it is: `shorts.json`, or a per-shot `short={...}` override in `shotlist.py` (`studio/shorts.py` applies it to the vertical cut only).

### Blocking

1. **s2 f00538, f00695 (`c4-keys`), f01449, f01633 (`c4-refuse`): text printed over the clock.** The radar panel heading and first row ("LAUNCH CONTROL, COLD WAR DESIGN / OFFICERS UNDERGROUND", "ONE SQUADRON, 50 MISSILES / LAUNCH CENTRES FIVE") run through "SINCE THE ORDER (SIM) T+02:30". Fix: add `short={"clock": None, "clockLabel": None}` to both `add(...)` calls. Test render of this override: clean.
2. **s1 f03011, f03023 (`c4-message`): end pill over labels.** "FULL SIMULATION ON THE CHANNEL" covers "NOT YOU" and "ONE WARHEAD, ONE TARGET". Fix 3 moves the pill onto `c4-arrive`, where the test render has no collision.
3. **s1, whole window: the target is never named.** The YouTube title says "US Nuke to North Korea", but the narration never says North Korea, and it ends on "is left open", which is unresolved. The only hints are a small "TARGET" tag (f01006, `c4-distance`) and a ring in Siberia labelled "ONE WARHEAD, ONE TARGET", which under "OVER RUSSIA" reads as a target in Russia. Fix: in `shorts.json` set s1 `end` to **450.3** (about 57.2 s), so it ends on "...in North Korea, and the warhead reaches the valley." Test frames of `c4-arrive` show North Korea filled, "PYONGYANG", "THE VALLEY", Russia and China, all inside the frame. Do not run on to 452.9: that ends on the question "What does one warhead do there?".
4. **s2 f00000, f00030 (`c4-lcc`): first frame is a dim map with no subject.** Montana, grey silo squares and town names; the launch control centre the first sentence is about appears only at about 4.3 s. Fix: a `short={"cities": [...]}` override on `c4-lcc`, the same list with the "LAUNCH CONTROL CENTRE (SIM)" entry at `"t": -2` and `"color": YELLOW`. Test render: yellow square and label are there on frame 0. Leave "TWO OFFICERS" at its present time (pulled to 0 it floats in the dark above the state).
5. **s3 f01915 (`c2-petrov`): labels on top of each other.** "JUDGED IT FALSE" covers "KYIV" completely (only fragments show) and clips "WARSAW". Fix: `short={"cities": [...]}` on `c2-petrov` with only WARNING CENTRE and MOSCOW (drop the `CAPITALS` dots).

After the fixes, run `shotlist` again and render s1 `c4-arrive` (early, end pill, last frame), s2 frame 0, `c4-keys`, `c4-refuse`, and s3 `c2-petrov` late.

### Checked and passing

- Starts and lengths: all three start on a paragraph. s1 50.5 s (57.2 s after fix 3), s2 47.4 s, s3 42.6 s, all within 30 to 60 s. Something new arrives at least every 9.2 s. s1 and s2 are over the craft guide's 45 s; accepted, as CLAUDE.md allows 60.
- Endings: s2 ends on "In our simulation, none is sent." s3 ends on "...the crews receive something else: an order.", which leads onward but lands as a punchline; accepted.
- First sentences: s2 and s3 make sense cold. s1 ("About minute five...") works with the title band and the "since the order" clock.
- Title bands are inside the frame and clear of the corner tag and clock. Corner tags are correct (s3: REAL DATA, REAL HISTORY, SIMULATION). Subtitles and source lines sit above the bottom overlay.
- Opening rule: the screener guide asks that two of three open on the strike or named target; craft rule 19 (at most one single-strike Short, the others route, clock or question) is applied instead, so this is not a finding.

### Minor, not blocking

- s1 `c4-message`: if the Siberia ring still reads as the target after fix 3, give its marker a `short` override away from the Russian interior.
- s1 `c4-china-sees`: the stacked plates read "THE PENTAGON SAYS: / DETECT WITHIN 90 SECONDS / CHINA'S SATELLITES", subject last, without "reportedly" on screen.
- s2 and s3 radar cards: the panel's small rows are hard to read on a phone; only the yellow line carries.

### thumb_a.png

Not misleading. "NO VETO / NO RECALL" and "5 MINUTES" match the script (no veto for officials, missile cannot be called back, about five minutes by outside estimates), and it reads at phone size. The number is in the tag, not first in the headline; not blocking.

## Shorts, round 2

Verdict: **FAIL** (2026-12-26). The five round 1 findings are fixed. Three wrong-place or overlap problems remain (two open notes plus one label I had not raised), and one of them brings a fourth edit with it. Staged `episode.json` files match a fresh build from `shotlist.py` and `shorts.json`. Fresh vertical stills: frame 0, early and late in all 26 shots, last frames, and extra frames on `c4-lcc`. Frame numbers are on each Short's own 60 fps timeline.

### Round 1 findings

1. Radar text over the clock (s2 `c4-keys`, `c4-refuse`): **fixed.** f00544, f00705, f00749, f01455, f01687: clock gone, panel rows clear of the title band and tag.
2. End pill over labels (s1): **fixed.** f03260 to f03430: "FULL SIMULATION ON THE CHANNEL" sits on `c4-arrive` with no label under it.
3. Target never named (s1): **fixed.** s1 runs 57.2 s; "North Korea" is subtitled and it ends on "...and the warhead reaches the valley." with North Korea filled.
4. s2 first frame with no subject: **fixed as asked** (yellow square and label on f00000). The placement fails, see A.
5. Petrov labels on top of each other (s3 `c2-petrov`): **fixed.** f01900 to f01969: MOSCOW, WARNING CENTRE and JUDGED IT FALSE are all separate.

### Blocking

A. **s2 f00000 to f00500 (`c4-lcc`), also `c4-vote` f00972 and f01411: the yellow square reads as Lewistown.** "LEWISTOWN" sits directly right of the square, where its label should be, and "LAUNCH CONTROL CENTRE (SIM)" floats about 130 px below it with no mark of its own. In `c4-vote`, "CENTRE 1 (SIM)" is pushed below the same way. Removing LEWISTOWN alone is not enough: the long label then covers its own square (test render).

B. **s2 f00240, f00270, f00300 (`c4-lcc`): text over text.** The "MONTANA" plate is printed over "TWO OFFICERS", leaving "TWO OFFIC". I missed this in round 1, which sampled only early and late.

C. **s1 f02547 to f03070 (`c4-message`): the Siberia ring still reads as the target.** A ring deep in Russia, labelled "ONE WARHEAD, ONE TARGET", under the title "OVER RUSSIA". The later naming of North Korea does not undo it. Moving the ring to North Korea does not work: at the start of the shot the plate lands over Central Asia (test render). Remove it; the subtitle already says the line, and "NOT YOU" stays on Moscow.

D. **s1 f03340 to f03430 (`c4-arrive`): "PYONGYANG" is in China.** The plate sits about 190 px above its violet dot, north of the border, with THE VALLEY between, and these are the last frames. Drop it and let the target label name the country.

### Exact fix (`shotlist.py`, vertical block)

Replace the `BY_ID["c4-lcc"]["short"] = ...` statement with the following; keep the radar loop and the `c2-petrov` line.

```python
# Lewistown sits on the launch centre square at 9:16 and MONTANA hits TWO OFFICERS
BY_ID["c4-lcc"]["short"] = {
    "cities": [dict(c, t=-2, color=YELLOW, label="LAUNCH CENTRE (SIM)") if c.get("label") == "LAUNCH CONTROL CENTRE (SIM)" else c
               for c in BY_ID["c4-lcc"]["cities"] if c.get("label") != "LEWISTOWN"],
    "labels": [l for l in BY_ID["c4-lcc"]["labels"] if l.get("text") != "MONTANA"]}
BY_ID["c4-vote"]["short"] = {"cities": [c for c in BY_ID["c4-vote"]["cities"] if c.get("label") != "LEWISTOWN"]}
# the ring in Siberia reads as a target in Russia
BY_ID["c4-message"]["short"] = {"markers": [m for m in BY_ID["c4-message"]["markers"] if m.get("label") != "ONE WARHEAD, ONE TARGET"]}
# the Pyongyang plate stacks up into China; name the country on the target instead
BY_ID["c4-arrive"]["short"] = {"markers": [dict(m, label="TARGET: NORTH KOREA") if m.get("label") == "THE VALLEY" else m
                                          for m in BY_ID["c4-arrive"]["markers"] if m.get("label") != "PYONGYANG"]}
```

The same changes, applied to scratch copies of the staged Shorts, render clean: each label beside its own square, no overlap from f00000 to f00500 in `c4-lcc`, "TARGET: NORTH KOREA" inside the frame to the last frame. After editing, run `shotlist` and re-render s2 f00000, f00240, f00972, f01411 and s1 f02547, f03070, f03430. The 16:9 video does not change.

### Minor, not blocking

- s3 f00000 (`c2-five`): "MALMSTROM" sits about 110 px above its base square, inside the silo field. It settles beside the square later in the shot. Optional: drop FORT BENTON from that shot's `short` cities (not tested).
- s3 `c2-radar` late (f02242): the panel heading starts just under the title band, with no overlap but almost no gap.
- s2 and s3 stamp sublines and radar rows are small and grey on a phone; the large yellow text carries each card.

## Shorts, round 3

Verdict: **PASS** (2026-12-26). Round 2 items A to D are fixed and no blocking defect was found. Fresh vertical stills from the staged s1, s2 and s3 `episode.json` files (they match a fresh build from `episode.json` and `shorts.json`). This was a targeted re-check of the changed shots plus a few s3 samples, not a re-screen of all shots. Frame numbers are on each Short's own 60 fps timeline.

### Round 2 findings

- A (square read as Lewistown): **fixed.** s2 f00000 to f00505 (`c4-lcc`): "LAUNCH CENTRE (SIM)" sits beside the yellow square. f00938 to f01417 (`c4-vote`): "CENTRE 1 (SIM)" and "CENTRE 2 (SIM)" sit beside their own squares.
- B (MONTANA over TWO OFFICERS): **fixed.** f00240 to f00505: "TWO OFFICERS" reads in full.
- C (Siberia ring as target): **fixed.** s1 f02512 to f03030 (`c4-message`): no ring in Siberia; "NOT YOU" stays on Moscow.
- D (PYONGYANG plate in China): **fixed.** f03150 to f03430 (`c4-arrive`): "TARGET: NORTH KOREA" sits beside the red dot on the violet fill, inside the frame to the last frame, clear of the end pill.
- `c4-vote` Centre 2 square: visible with FORT BENTON gone (f01215 to f01417).

### Cosmetic, not blocking

1. s2 f01250 to f01417 (`c4-vote`): "A SECOND VOTE" hops as the camera moves: below HELENA (f01320, f01340), above "TWO KEYS ARE NOT ENOUGH" (f01360 to f01400), below "AIRBORNE POST (SIM)" (f01405), then beside HELENA (f01411 to f01417). Every position is readable, inside the frame and covers no text. Possible polish: a `short` override that drops this label, since the next radar card shows the same words large (not tested).
2. s2 f01411 to f01417: the "HELENA" and "A SECOND VOTE" plates touch edge to edge, and the dashed link runs behind the second. Both read in full.
3. s3 f00000 (`c2-five`): "MALMSTROM" still sits above its base square, as noted in round 2.
