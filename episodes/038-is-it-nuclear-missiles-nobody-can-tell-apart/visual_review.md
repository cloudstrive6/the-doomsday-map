PASS

Overall: long video PASS (rounds 1 to 3 below), Shorts PASS (Shorts round 3, at the end). Thumbnails are not covered by this review.


Round 1. 153 fresh stills (every shot, plus extra cold-open and flash frames), rendered from the current episode.json. build/validate.txt reads "ok": 0 `retention:` lines and 0 `pace:` lines. The end slate runs from 682.34 to 698.34 s with the next-scenario line spoken over its start. Not reviewed: thumbnails and Shorts, which do not exist yet. Frame names are in build/stills/.

Blocking

1. Wrong places, systemic. Off-frame cities are clamped inside the frame and drawn where they are not.
   - f20657 (c4-distance, 344.3 s) and f23839 (c4-quicker): "KRAKOW" sits right beside "LASK", about 200 km from its real place.
   - f01678 (open-two): "KRAKOW" sits next to "TWO ENDINGS".
   - f14047 (c3-nonukes), f35260 (c6-airspace), f25680 (e1-know), f38573 (c6-grave): "GDANSK" and "KALININGRAD" are pushed down into Poland, and "VILNIUS" and "MINSK" are stacked on the right edge.
   - f03203 (c1-mig), f04729 (c1-noreport), f05100 (c1-iskander), f16423 (c3-storage): Kyiv, Kharkiv, Cherkasy, Poltava and other cities are piled along the bottom edge, inside untinted or Russian territory.
   - f17498 (c3-watch): "WATCHERS" (Brussels) is pinned on the left edge.
   Fix: in shotlist.py `context()`, keep a reference city only if it is inside the frame with about a 6% margin at every camera key (check |dx| < 0.44 x widthKm and |dy| < 0.25 x widthKm). Apply the same test to the explicit `cities` (WARSAW in c4-see, BRUSSELS in c3-watch and c4-see): widen the view or drop the marker.

2. f37610 (c6-planners) and f36739 (c6-article) share the right-edge stacking. In c6-planners, "VILNIUS / MINSK / KALININGRAD" are stacked under the DAY 1 clock. In c6-article (603 to 612 s) the same names crowd the top right. Fix: as in 1. No NATIONAL context cities on these two shots.

3. f34453 (c6-gps): a red dot labelled "NOW EVERYONE KNOWS" is planted in Scandinavia ([19, 62]). Red is reserved for nuclear strikes, so it reads as a second strike in Sweden. Fix: delete that marker. Move the words onto the GZ marker ("NOW EVERYONE KNOWS", yellow), then "PLACE, TIME, YIELD".

4. Arcs that read as attacks:
   - f06899 (c1-congress, REAL DATA): a blue arc runs from Washington into Russia under "REPORT TO CONGRESS".
   - f23090 (c4-notice, REAL HISTORY): a white arc runs from Moscow to Washington for a phone notice.
   - f05886 (c1-west): an arc runs from Kansas into Germany under "WESTERN JETS WITH US BOMBS".
   - f37076 (c6-each): an arc runs from Warsaw to Washington.
   Fix: remove the `arcs` entry in all four shots. The markers carry the point.

5. f02600 (c1-alert): the yellow "whole country" polygon is a crude straight-edged shape spilling over Belarus, Russia, Romania and the Black Sea. It shows the wrong area under alert. Fix: delete `zones` in c1-alert. The teal Ukraine highlight plus the label is enough.

6. f11959 (c2-close, "ABOUT 320 KM TO RUSSIA"): Russia is cut off at the top edge (a thin amber sliver), and the dashed distance line runs out of frame, so the 320 km has no visible end. Fix: camera [([19.8, 53.2], 1100), ([19.6, 53.0], 950)].

7. Frame 0 and the first 4 s. f00000, f00090, f00180 and f00226 (open-in) are a flat blue grid with a few dots and a tiny arrow: no border, no Russia, no sense of who is against whom. f00000 has only a stray blue sliver at the right edge. Fix: camera [([19.5, 53.0], 1100), ([19.3, 52.0], 750)] so Kaliningrad, the Polish border and the whole track are in frame at frame 0. Start the missile track already drawn to pos(120).

8. Near-empty frames, a flat field with a marker or two:
   - f08687 (c2-briefcase): one "MOSCOW" dot on solid amber. Widen to [([33, 55], 3200), ([35, 55.5], 2400)] so borders and neighbours show.
   - f03979 (c1-either): one "KINZHAL" square on solid amber. Widen to about 2600 km on [36, 52] with the Ukraine highlight, or merge it into c1-mig.
   - f12990 (c3-choose): ends on a blank Poland interior. End the camera at 1100 km, not 500.
   - f22454 (c4-guess) and f23342 (c4-nonotice): end at 900 km or more, so Kaliningrad and the border stay in frame. Or use a city shot of Lask.
   - f21557 (c4-min2), f26413 (e2-final), f24758 (e1-arrive): same fix. End these at 700 to 900 km.
   - f14440 (c3-lodz), f32467 (c5-lodz), f35614 (c6-wind): dots on a flat field. Widen to about 700 km so Poland's border gives scale. Keep the Lodz line and labels.

9. The missile is cut off at the top edge, with only the arrowhead or a stub showing: f01148 (open-south), f01508 (open-question, where "IS IT NUCLEAR?" labels an arrow that is mostly off frame) and f21557 (c4-min2, "TRACK IS CLEARER" on the clipped tip). Fix: widen or move the centre north until the arrow and its label sit at least 10% inside the frame: open-south ([19.8, 53.4], 1100) to (900), open-question 900 to 750.

10. Maps that do not show who is against whom:
    - f07828 (c1-minutes): Poland is not tinted. "ONLY MINUTES" covers Kaliningrad. Add HLPR and legend=LEG, and move the label to [18, 56].
    - f09835 (c2-unarmed): no country names. Add countryLabels INDIA and PAKISTAN.
    - f24523 (c4-patriot): solid teal, no Russia, no country name. Use ([33, 51], 1600) to (1200) with the Russia highlight and countryLabels UKRAINE.
    - f40885 (c6-shelter): almost solid teal. Use 1800 to 1400 with the Russia highlight and countryLabels UKRAINE.

11. f08427 (c2-norway): "NORWAY: SCIENCE ROCKET" covers the Barents target marker and the whole rocket arc, and collides with "SUBMARINE MISSILE?". Fix: move the Norway label to a separate `labels` entry south-west of Andoya, around [0, 64]. Keep an unlabelled marker at ANDOYA. Put BARENTS further east, around [42, 74].

Should fix in the same pass

12. `LATE labels THRESHOLD NOT CROSSED` (shotlist output): the label is clamped to the last 1.2 s of c6-grave, too short to read on a phone. Fix: use `W("p45", "crossed") - 0.8` or extend c6-grave by moving the c6-answer start.

13. f06224 (c1-sat, REAL DATA): the "US SATELLITE SEES HEAT" square sits on the ground in Arabia, and the illustrative launch lands near the Polish border. Fix: put the satellite marker over open ocean or above the limb, around [60, 5]. Move the example landing away from NATO territory.

14. Long shots: c3-storage (11.4 s) and c6-article (12.0 s) are within the after-90-s limit and keep changing, so no split is required. After fix 1, check that c3-storage still has enough to look at. At f16903, "APART FROM THEIR MISSILES" sits in Poland: move it next to the storage site, around [23.5, 54.3].

Passed

The flash lands on the real target at about 4.4 s. The "SIMULATION · NOT REAL EVENTS" banner is readable and clear of the tag and clock. Corner tags are present and correct. The ring shots on Lask are clear, with no plume and no crater. The white frames at f01965, f26442 and f28380 are flash frames. The end slate keeps its half-empty layout.

---

## Round 2: FAIL (one blocking item, a one-line fix)

Fresh stills across all 136 shots (191 frames plus extra edge-case frames), from the current episode.json. build/validate.txt reads "ok": 0 `retention:` lines, 0 `pace:` lines, no `LATE` lines. Thumbnails and Shorts do not exist yet and were not reviewed.

### Blocking

1. Residue of round 1 finding 1, shot c6-reverse (647.0 to 651.3 s). The "ALLIES" marker leaves the frame as the camera widens. In f38974 (649.6 s) the blue dot is cut in half by the left edge. In f39072 (651.2 s) the dot is gone and the "ALLIES" label is clamped inside the frame, far from Brussels, its real position. Fix: in shotlist.py, c6-reverse, move that city from [4.35, 50.85] to [10.0, 50.8] (still an ally, inside the frame at every camera key). While there, drop the GDANSK city in the same shot: its plate sits on the Kaliningrad dot (f38940).

### Round 1 findings, verified

1. Clamped cities: fixed everywhere except c6-reverse (above). No Krakow beside Lask, no Ukraine city pile-ups, WATCHERS is inside the frame.
2. Right-edge stacking in c6-planners and c6-article: fixed.
3. Red marker in Scandinavia (c6-gps): fixed, the words are yellow on the GZ.
4. Attack-like arcs in c1-congress, c4-notice, c1-west and c6-each: removed.
5. Crude alert polygon (c1-alert): removed.
6. c2-close: fixed, the distance line ends in Kaliningrad.
7. Frame 0: fixed. Kaliningrad, the Polish border and the track are visible (f00000).
8. Near-empty frames: fixed.
9. Clipped missile and labels in open-south, open-question and c4-min2: fixed. Arrowheads and labels are inside.
10. Who is against whom (c1-minutes, c2-unarmed, c4-patriot, c6-shelter): fixed.
11. Norway label (c2-norway): fixed, marker, arc and target are clear.
12. THRESHOLD NOT CROSSED: fixed, on screen about 1.7 s (f38586).
13. c1-sat: fixed.
14. c3-storage: fixed, the labels sit by the site.

### Narration (from decisions.md)

The citation-code pattern in studio/narrate.py now matches lettered ids, the aligned words around the flagged times hold no codes, and the runtime fell from 712 to 698 s. Checked from words.json only, not by ear.

### Optional, not blocking

- c4-patriot (f24461): the "UKRAINE" country label touches the Cherkasy dot.

---

## Round 3: PASS (narrow check of c6-reverse)

Fresh stills at 647.3 s (f38838), 649.0 s (f38940) and 651.1 s (f39066). build/validate.txt reads "ok".

1. Round 2 blocking item fixed. The "ALLIES" dot and label are fully inside the frame at all three times and stay together on their position as the camera widens. The GDANSK plate is gone and the Kaliningrad dot is clear. Tags, legend, scale bar and labels are inside the frame with no text overlap.

Thumbnails and Shorts do not exist yet and are not covered by this verdict.

---

## Shorts: FAIL (round 1)

The long-video PASS does not cover this section. Stills were rendered from the staged s1, s2 and s3 shot lists (start, middle and end of every shot, plus frame 0). Frame names are s<n>/f<frame> at 60 fps on each Short's own timeline.

All fixes go in shotlist.py as per-shot `short={...}` overrides (read by studio/shorts.py) or in shorts.json, so the long video does not change. Then run `python -m studio shotlist` again.

### Blocking

1. s3/f00000 and s3/f00018 (c4-release) open on a dim map: Kaliningrad and the Polish border, with no marker, missile or target. "RELEASE" arrives at 1.4 s and Lask is not on screen until about 8.6 s. Fix, `short` override on c4-release: `camera` [{t 0, [19.8, 53.0], 950}, {t 4.3, [20.2, 54.0], 600}, {t 8.59, [20.4, 54.45], 340}]; `cities` LASK AIR BASE (red target, size 12, t 0) and RELEASE (amber base, t 0). Keep the drop line and KINZHAL ship.

2. s2/f00000 is a near-black frame with only the title band and tag, and the first 1.2 s (s2/f00018 to f00065, e1-card) is a stamp on black. With item 1, only s1 opens on the strike or the named target; two of three must. Fix, `short` override on e1-card: `type` "region" with e1-arrive's highlight, cities (LASK AIR BASE), arcs and clock, `camera` [([19.5, 52.8], 1000), ([19.4, 52.5], 900)], and one label "ENDING ONE: CONVENTIONAL (SIM)" at t 0.

3. s3/f00837, f00939 and f01050 (c4-radar1): the radar panel is printed under the clock. "TRACK: MINUTE ONE" runs through "SINCE RELEASE (SIM)" and "MISSILE" is overprinted by "T+01:10". The panel text is also too small for a phone, and the lower half of the frame is empty. Fix, `short` override on c4-radar1: `type` "region", `camera` [([19.9, 53.2], 850), ([19.7, 53.0], 750)], HLPR highlight, legend, the RELEASE and LASK markers, the amber track line, and labels "SENSORS: A MISSILE" and "WARHEAD: UNKNOWN". Removing only the clock would stop the overlap but leave a near-empty frame.

4. s1/f01717, f01790 and f01872 (open-same): the two-line subtitle covers the target dot, the subject of the shot, and "SAME TARGET" floats above it next to WARSAW. Fix: `short` override `camera` [([19.8, 52.3], 750), ([19.9, 52.3], 820)], which lifts the dot clear of the subtitle.

5. s1/f01028, f01088 and f01159 (open-south), and s3/f00533, f00667 and f00810 (c4-distance): the "VILNIUS" plate is pushed left of its dot and sits on the Kaliningrad and Poland border, so it reads as a city there. Fix: `short` override `cities` on both shots without VILNIUS (also drop KALININGRAD, whose plate crowds the launch).

6. s2 ends at 441.8 s, 1.2 s into the second flash, and cuts the line that answers the title. Fix: shorts.json s2 `end` 452.5 (about 43 s), ending on "So could anyone tell? Not from the track. In this ending, the answer arrives with the explosion." Give e2-answer a `short` override that keeps only the "THE ANSWER ARRIVES WITH THE BLAST" label: "WHAT DOES ONE WARHEAD DO?" (from about 449.9 s) would end the Short on a cliffhanger. Render the added frames (e2-track and e2-answer), which this round did not check.

### Not blocking

- s2/f00919 (e1-know): Kaliningrad is behind the title band at the start of the zoom. Start the camera at 700 km, not 450.
- s2/f01031 and f01153: the "NOW THEY KNOW" dot is at an arbitrary point in Poland. Put the words on the LASK marker or drop the dot.
- s2/f00245 to f00892 (e1-hit, e1-local): the conventional impact is only a very small orange dot. A larger site marker would make ending one read on a phone.
- s1 and the end of s2 both show the 1.5 km "HOMES COLLAPSE" ring over Lask. Consider `rings: []` in the e2-flash override.
- The legend chip sits at the very bottom left in all three, where YouTube's channel and title overlay will cover it. This is an engine layout matter, not a shot list fix.

### Passed

- Window starts are on paragraph starts (p01, p29, p23). s1 ends on "Only one ends in that flash" with the flash, and s3 ends on "a guess about the warhead", a complete line.
- Kinds: s1 route, s2 question, s3 clock. No Short puts a flash in the first 3 s, so the one single-strike limit holds. The labels are honest.
- Title bands are two lines, readable, inside the frame and name the weapon or number and the target.
- Subtitles use digits and are word-timed to the narration shown. The SIMULATION tag is present and clear. The closing pill is readable and clear of the clock. No history-list Short.

---

## Shorts: FAIL (round 2)

One blocking item, one field. 115 fresh stills (s1 31, s2 55 covering the whole 43.3 s, s3 29), rendered after the director's last edit and a fresh `python -m studio shotlist`. build/validate.txt reads "ok". Lengths: s1 33.9 s, s2 43.3 s, s3 43.4 s. With the `short` keys removed, episode.json is identical to the approved long video.

### Blocking

1. s2/f02501 (41.7 s) ends on a question. The subtitle reads "What does that one warhead do?", so the Short closes on a cliffhanger, and s2/f02591 shows only the intact base under the closing pill. The on-screen label was removed, but the narration is still inside the window. This comes from my round 1 fix: the end of 452.5 I gave was wrong. In words.json "explosion." ends at 449.24 and "What" starts at 450.05. Fix: shorts.json s2 `end` 449.7 (40.5 s). No shot list change.
   Note: at any end before 450.05, studio/shorts.py `subtitle_cues` still emits the cut sentence as a cue whose start (40.89) is after its end (40.54). It should not show on screen, but it lands in the Short's caption file as an invalid entry. Fix if convenient: drop cues with start >= end in `subtitle_cues`.

### Round 1 findings, verified

1. s3 opening: fixed. f00000 shows RELEASE, LASK AIR BASE, both sides and the clock.
2. s2 opening: fixed. f00000 is a map with LASK AIR BASE and "ENDING ONE: CONVENTIONAL (SIM)". All three Shorts now open on the named target.
3. s3 radar card: fixed (f00825 to f01050). The map has the track, "SENSORS: A MISSILE" and "WARHEAD: UNKNOWN", clear of the clock.
4. s1 open-same: fixed. The target dot and "SAME TARGET" sit above the subtitle (f01705 to f01872).
5. VILNIUS plate: gone from s1 open-south and s3 c4-distance.
6. s2 length: extended and the answer line is in, but the end overshoots (blocking item above). The added e2-track and e2-answer frames are readable, with no clipped or overlapping text.

### Not blocking

- s2/f00907 and f00991 (e1-know): the top of Kaliningrad is still behind the title band and clock at the start of the shot. It is map shape only, no text.
- s2/f00233 (e1-hit): the orange impact marker is on the runway about 1 s before "strikes the base".
- The legend chip still sits at the very bottom left, under YouTube's overlay (engine layout).

### Passed

SIMULATION tag present and clear on every map and card frame checked. Title bands readable and inside the frame. No clipped text, and no text printed over the tag, clock or subtitle. The closing pill is readable. s1 and s3 end on complete lines.

---

## Shorts: PASS (round 3, narrow check of the s2 ending)

Fresh s2 stills at 36.0, 37.2, 38.5, 39.5, 40.2 and 40.5 s (s2/f02160, f02232, f02310, f02370, f02412, f02430), rendered from the rebuilt s2 shot list. build/validate.txt reads "ok". s2 runs 40.5 s.

1. Round 2 blocking item fixed. The Short ends on "the answer arrives with the explosion." (s2/f02310 to f02412), and the last frame (s2/f02430) holds "THE ANSWER ARRIVES WITH THE BLAST". "What does that one warhead do?" is gone: the window closes at 449.7 s, before "What" starts at 450.05 s in words.json, and the staged subtitle list ends on the answer line with no empty cue. Audio was not checked by ear.
2. SIMULATION tag, title band, clock, closing pill, label and subtitle are inside the frame with no overlap.

Not blocking: the round 2 notes still stand. This round did not re-render s1 or s3.
