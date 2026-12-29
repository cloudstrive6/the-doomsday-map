PASS

First line is the latest verdict (Shorts round 2 at the end of this file: PASS; the long video passed in round 3).
Round 1 was FAIL; its findings follow.

Visual review of episode 048, 2026-12-29. Frames are given as frame number at 60 fps (seconds) and shot id.
One frame near the end of every shot, frame 0, extra mid-shot checks and vertical test renders of the three Short
windows. The Shorts were staged temporarily from the hooks.json passages (shorts.json does not exist yet).
Thumbnails are not made yet and were not reviewed. `build/validate.txt` is "ok": 0 `retention:` lines, 0 `pace:` lines.

What passes: frame 0 is finished (globe, incoming track, Washington, clock). The flash on the White House lands at
about 3.3 s under the banner (2.97 to 6.47 s), and the banner is clear of the tag and clock. No card in the first 60 s
runs over 4 s. Corner tags are present and match. The end slate layout is correct. Short 2 opens well.

## Blocking

1. **The narrator reads "ideas dot md" aloud.** `[ideas.md]` at the end of p43 was not stripped before synthesis (the
   ref pattern in `studio/narrate.py` only matches refs like `[A1, C]`). Transcribing narration.wav gives "ideas .md" at
   695.2 to 696.7 s, over the end slate. It is also in words.json, so it can reach the captions. The end slate then has
   only about 6.6 s after the last spoken word, not 10 s.
   Fix: delete `[ideas.md]` from script.md p43, run `narrate 048`, `align 048`, `shotlist 048`, then confirm END is the
   last word ("warning") plus 10 s.

2. **Short 1, every frame (s1 f00000 to f02767): the title band prints over the SIMULATION tag and the clock.**
   "LONDON HIT BEFORE WASHINGTON" wraps to two lines, so the band covers both. Only "T+33:36" peeks out underneath.
   Fix: change `first_text[0]` in hooks.json, and the matching shorts.json title, to `LONDON HIT BEFORE D.C.`, then
   render again to check that it stays on one line.

3. **Short 1 opening (s1 f00000, f00090, shot `s1-hook`): "LONDON" is labelled in Scotland.** Both "FASLANE" and
   "LONDON" sit beside the Faslane dot. The real London dot is lower, unlabelled, and under the subtitle. This is the
   planned first frame.
   Fix: give `s1-hook` a `short` camera centred further south (about lat 47 to 48), so both dots sit above the subtitle
   zone and each label stays on its own dot. Also move "US LAND MISSILES: NOT YET" clear of Britain.

4. **Short 3 opening (s3 f00000 to f00120, shot `s3-hook`): the planned first frame is not there.** Frame 0 lights only
   Montana. By 0.7 s "WYOMING" is stacked over Canada, and its dot is hidden behind the subtitle "Our simulated Russia
   aims a warhead".
   Fix: give all three markers `t=None`. Add a `short` camera that looks further south (lat about 45 to 35 instead of 62
   to 52), so all three dots sit above the subtitle.

5. **f18132 (302.2 s, `p21-europe`): London is off the bottom edge.** The "LONDON" label remains with no dot.
   Fix: end camera `([6.0, 57.0], 4000)` instead of `([6.0, 60.0], 3400)`.

6. **f04800 (80 s, `p06-alert`): "US SILOS" and "US SUBMARINES" float over northern Canada with no markers.** The globe
   has turned the United States out of view (it was correct at f04554).
   Fix: camera keys about `(80,-60,560)` to `(82,0,560)`, so Minot and the US submarine marker stay visible to the end.

7. **f29743 and f29754 (496 s, `p32-flight`): "SILO FIELD (SIM)" sits beside "ABOUT 9,200 KM" in the sea near
   Greenland.** The silo field itself is out of frame.
   Fix: end the camera near `(62,-60,650)` and check that the Dombarovsky dot stays in frame. Otherwise remove that
   label before the camera leaves it.

8. **Red target icons and event labels are placed where nothing happens.**
   - f27360 and f27600 (`p30-cities`): a red target on **Greenland** reads "BOTH SIDES FIRE AT CITIES".
   - f15619 (260 s, `p18-launch`): a red target **inside Russia** reads "FIRST WAVE (OUR CHOICE)", as if Russia were
     being hit.
   - f08550 (142.5 s, `p10-disagree`): "FOUR YEARS EARLIER: 1979", an American warning-screen event, is pinned in
     north-west Russia.

   Fix: use the globe `caption=` (as in `p08-ask`) for all three and remove those markers. Drop "SEQUENCE: PRINCETON
   MODEL" as a marker too, since the source line already says it.

9. **f34984 (583 s, `p36-plains`): the west-wind line is cut off at the left edge.** Only a short white stub shows, and
   it does not read as wind.
   Fix: draw it from `[-114, 38]` to `[-106, 38]`, or replace it with moving chevrons that point east.

10. **The first nuclear use is invisible (`p15-ships` and `p15-burst`, 209.6 to 220.6 s).** f13215 is a black sea with a
    6 px red ring under "SEVERE BLAST". `p14-fire` and `p14-family` (f12161, f12554, 198 to 210 s) are a line and a
    square on an empty grid. That is about 22 s of near-empty frames at the trigger, which is the re-watch point of the
    episode. f12810 shows only "MINUTE 9".
    Fix:
    - `p15-burst`: camera about 250 km wide (not under 150), with the ships and the 4 km ring large enough to read, and
      an ember or ring that holds after the flash. It needs a label naming it ("1ST NUCLEAR BURST (SIM)").
    - `p14-fire` to `p15-ships`: widen to 1,800 to 2,400 km so that Norway and Russia are both in frame, with Russia
      amber and the warships labelled "NATO". These shots now use `highlight=[]` or an off-screen Russia, so they do not
      show who is against whom.

11. **Illustrations are not labelled as illustrations.**
    - f24420 (407 s, `s3-burst`, also the last frame of Short 3): 14 red rings at Minot look like computed blast rings.
    - f34560 and f34984 (`p36-plains`), f35567 (`p37-bases`) and f36027 (`p37-bangor`): plumes with no "illustrative"
      label. Only `p36-illus` and `p37-faslane` have one.

    Fix: add "ILLUSTRATIVE" (a legend or label) to each of these from the first frame the shape appears.

12. **Short 3, vertical framing loses content.**
    - s3 f01755 (`s3-rehook`): "GONE BEFORE THEY ARRIVE" is cropped out, so the re-hook has no visible change.
    - s3 f01060 and f02115: the "DOTS ILLUSTRATIVE" legend sits at the very bottom, under YouTube's overlay.

    Fix: add `short` overrides. Move the yellow label inside the narrow frame, set `legend: None`, and add a mid-frame
    label "DOTS ILLUSTRATIVE".

## Also fix in the same pass

13. f22838 (380 s, `s3-fields`): "WARHEADS PER FIELD (SIM)" prints over the Wyoming dots, and reads as Wyoming's
    label. Move it to about `[-99, 43]`.
14. **Flat, subjectless map frames.**
    - f17216 (`p20-olenya`): flat fill and one dot.
    - f22282 (`s3-inside`): three squares.
    - f23893 and f24420 (`s3-minot`, `s3-burst`): tiny marks on flat fill.
    - f39362 (`p41-fields`, 9 s): three text plates on flat fill.
    - f07106, f07724 and f08030 (`p09-fired`, `p09-east`, `p10-hold`): a Germany outline with text only.

    Fix: widen until a coast or a second actor is in frame, or use a city shot. Add base or unit markers to `p09-east`.
    For `p41-fields`, use a globe with a crop-region highlight.
15. f00576 (9.6 s, `o-sub`): the first frame after the flash is an empty map with no submarine and no label. Put the
    submarine marker in from the start of the shot instead of on the word "submarine".
16. Small text that cannot be read at phone size: f40266 (`p42-clock` tick and segment labels), f33156 (`p35-split` sub
    lines) and f04404 (`p06-count` sub line). Enlarge it, or move the fact into a label.
17. Other time labels pinned to arbitrary spots as markers ("ABOUT 30 MINUTES" on Greenland, "MINUTE 18" and "MINUTE
    24" at sea). These would read better as captions.

## Not checked

Near-still share and frozen stretches cannot be measured from stills; QC measures them on the render. The flat frames in
10 and 14 are the likeliest contributors.

---

# Round 2 (2026-12-29)

FAIL

Fresh stills of every shot (136 shots, 702.48 s) and temporary vertical renders of the three Short windows built from
the hooks.json passages (shorts.json and thumbnails do not exist yet, so neither was reviewed; the temporary files
were removed). `validate.txt` is "ok": 0 `retention:` lines, 0 `pace:` lines. `hooks` OK.

"LONDON HIT BEFORE D.C." is true: in scenario.computed.json London is hit at minute 35.8 and Washington at minute 51.8.
The US land missiles leave at minute 46, so the spoken hook is also true.

## Round 1 findings

1. Fixed. The last word is "warning" (692.48 s) and the end is 702.48 s, a 10 s slate.
2. Fixed. The title is on one line, clear of the tag and clock.
3. Fixed in the Short (London and Faslane sit on their own dots; "US LAND MISSILES: NOT YET" is clear of Britain).
   The long-video version of the same shot has a new defect, A below.
4. Fixed. All three states and dots are there at frame 0, above the subtitle.
5. Fixed (f18130, London dot in frame).
6. Fixed (f04794, f04800: both US markers on the globe).
7. Fixed (f29525, f29746: silo field, track and label in frame).
8. Fixed for the three named cases (captions).
9. Fixed enough. The line is inside the frame (f34986). Optional: it has no arrowhead and the label covers it.
10. Fixed. Norway, Russia and the NATO warships show, and the burst and its label read.
11. Fixed. Every ring and plume shape is labelled illustrative.
12. Fixed. The re-hook label and "DOTS ILLUSTRATIVE" are inside the safe area. The new s3-burst labels cause defect B.
13. Fixed in the long video.
14. Fixed enough. Coasts or globes are now in frame.
15. Fixed (f00582).
16. Fixed for the three named cases.
17. Fixed (captions).

## Blocking (two small fixes)

A. **f18150, f18180, f18210 (302.5 to 303.5 s and on, `s1-hook`, long video): London is cut off at the bottom edge.**
   "LONDON" floats with no dot; only the top of its target ring shows at the frame edge. This is the Short 1 hook
   passage, as the track closes on London.
   Fix: in shotlist.py, change the `s1-hook` start camera from `([8.0, 63.0], 4300)` to about `([6.0, 59.5], 4300)`.
   Check that the London dot and ring are fully inside at f18150.

B. **s3 f02644 (Short 3, last 3 s, `s3-burst`): the "FULL SIMULATION ON THE CHANNEL" pill prints over "GROUND BURSTS".**
   Only the label's bar and a few letter fragments show through the red pill.
   Fix: in the `s3-burst` `short` labels, move "GROUND BURSTS" from `off(MINOT, 0, 110)` to about `off(MINOT, 0, 55)`,
   or put it under the rings with the other two labels. Render the last 3 s again.

## Optional, same pass (not blocking)

- s1 f01472 (`s1-europe`): the "BRUSSELS" plate hides the Büchel dot, so "BÜCHEL" has none. Nudge "BRUSSELS" left or down.
- s3 f01063: "WARHEADS PER FIELD (SIM)" stacks on "WYOMING: 150", and the subtitle covers the bottom dots. Move the
  yellow label up, between the two northern fields and Wyoming.
- f38270 and f39624: the grey hedge lines ("one 2019 study's estimate", "one study's model") are too small for a phone.

---

# Round 3 (2026-12-29)

PASS

Fresh long stills (302.5, 303, 303.5, 305, 306.5, 308.1, 309, 402, 404, 407.3 s) and temporary vertical renders of the
Short 1 and Short 3 windows (temporary files removed). Only the two round 2 blocking defects and their surroundings
were checked. `validate.txt` is "ok".

A. Fixed. f18150 to f18486 (`s1-hook`): the London dot, ring and label are fully in frame and on London, Faslane is
   on its own dot, and the tag and clock are clear. The Short 1 framing (s1 f00000 to f00338) is unaffected, and
   `s1-who` after it (309 s) reads correctly.

B. Fixed. s3 f02482 to f02661 (`s3-burst`): "GROUND BURSTS" reads in full below the "FULL SIMULATION ON THE CHANNEL"
   pill. "RINGS ILLUSTRATIVE" and "HEAVY LOCAL FALLOUT" are readable, and the long-video version of the shot is unchanged.

---

# Shorts (2026-12-29)

FAIL

Vertical stills of the three staged Shorts (`shorts.json`, after `shotlist 048`): first frame, hook, loop, re-hook,
reward, last 3 s, and the start, middle and end of every shot. Frames are Short frame numbers at 60 fps.

What passes: each window starts on its hook sentence and ends on its reward, with nothing after it. Titles match
`first_text`, stay on two lines and are clear of the tag and clock. Subtitles sit above the bottom overlay and do not
start before their words. No chapter card falls in a window and there is no black stretch (s3 f02344 is the deliberate
flash). Short 1 (`s1`) passes: the Barents Sea tracks close on Faslane and London at frame 0. Short 2 opens on the
White House strike.

## Blocking

1. **s2 f02311 to f02484 (38.5 s to the end, `s2-glass`): "THE LAST RING" prints under the "FULL SIMULATION ON THE
   CHANNEL" pill.** At f02340 the ghost letters run through "ON THE CHANNEL". This is the reward and the last 3 s.
   Fix: in shotlist.py, after the Washington `short` loop, drop that label from the Short only:
   `ov = byid["s2-glass"]["short"]; ov["labels"] = [x for x in ov["labels"] if x["text"] != "THE LAST RING"]`.

2. **s3 f00368 to f00515 (6.1 to 8.7 s, `s3-inside`): North Dakota has no marker and its label is in Canada.** The
   "MONTANA" plate covers the North Dakota square, so only two squares show and "NORTH DAKOTA" floats north of the
   border. This is the loop, "Will the missiles still be inside?".
   Fix: add a `short` override for `s3-inside` on the `s3-hook` pattern: three unnamed `cities` squares, with the three
   names as separate labels placed clear of them (Montana well west, North Dakota just above its square, Wyoming
   below). Render f00390 and check that all three squares show.

## Fix in the same pass (not blocking)

3. s3 f00530 to f00588 (8.8 to 9.8 s, `s3-fields`): a blank state map with "DOTS ILLUSTRATIVE" and no dots for over a
   second. Fix: start the Montana dots and "MONTANA: 150" at the shot start in the `short` override, or hold the legend
   until the first dots appear.
4. s2 f01040 to f01294 (`s2-fireball`): "FIREBALL · 0.86 KM" and "FIREBALL: ABOUT 1.7 KM" are on screen together and
   read as two different sizes (radius and width). Fix: in the `short` labels, say "1.7 KM ACROSS" and drop the ring
   label for this shot, or mark the ring label as a radius.
5. s1 f01482 (`s1-europe`): the "BRUSSELS" plate hides the Büchel dot, so "BÜCHEL" has no marker. Fix: nudge the
   Brussels label clear in a `short` override.
6. s3 f00000 (`s3-hook`): the planned "tracks coming over the pole" are only stubs above the title band, and the
   "NORTH DAKOTA" plate sits over Canada. Fix: advance the three arcs so their heads are below the title at frame 0,
   and lower that label (about `off(MINOT, -50, 250)`).

## Shorts round 2 (2026-12-29)

PASS

Fresh vertical stills after `shotlist 048` (s1 0, 18.6, 21, 24.7 s; s2 0, 17.3, 19, 21.6, 35.7, 38.5, 39, 41.4 s; s3 0,
1, 5.9 to 10, 12.5, 15, 17.9, 44.05 s). Only the round 1 findings and the shots around them were checked. Frames are
Short frame numbers at 60 fps.

1. Fixed. s2 f02142 to f02484 (`s2-glass`): "THE LAST RING" is gone, and nothing prints under the "FULL SIMULATION ON
   THE CHANNEL" pill. "WINDOWS STILL BREAK" and the ring labels read clear of it.
2. Fixed. s3 f00366 to f00522 (`s3-inside`): all three squares show, each with its own name. "NORTH DAKOTA" sits just
   above its square and "MONTANA" is clear to the west.
3. Fixed. s3 f00528 to f00600 (`s3-fields`): the Montana dots are on the map from the start, then "MONTANA: 150".
4. Fixed. s2 f01140 and f01296 (`s2-fireball`): "FIREBALL RADIUS · 0.86 KM" and "FIREBALL: 1.7 KM ACROSS" now agree.
5. Fixed. s1 f01482 (`s1-europe`): the Büchel dot shows beside its label.
6. Fixed. s3 f00000 (`s3-hook`): the track heads are below the title band, and "NORTH DAKOTA" is off Canada.

No new blocking defect in these frames. s3 f02643 (`s3-burst`, last 3 s) still reads clear of the pill.
