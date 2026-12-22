PASS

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
