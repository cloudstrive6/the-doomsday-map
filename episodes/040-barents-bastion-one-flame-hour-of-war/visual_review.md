PASS

Round 2, 2026-12-23. Checked: fresh stills at 45% and 82% of all 134 shots, plus the last frames of the camera-move shots that were fixed. build/validate.txt is "ok": 0 `retention:` lines, 0 `pace:` lines. Thumbnails and Shorts do not exist yet and were not reviewed.

## Round 1 findings

1. Fixed. `c4-silent` (f24724, f24887, f24965): submarine, Moscow and "WAR GOES ON ELSEWHERE" stay in frame.
2. Fixed. `c2-radar` (f11604 to f11765): Andoya dot and label stay in frame, the question is readable, Moscow alarm appears.
3. Fixed. `c6-lossie` (f34028, f34120): the Evenes dot is in frame with its label.
4. Fixed. `c1-scramble` (f03448, f03516): the Su-24 and F-35 icons are whole.
5. Fixed. `c5-towns` (f30756, f31032): Harstad is in frame on land, no base-map text under it.
6. Fixed. `c6-flights` (f32834, f32974): same.
7. Fixed. `c5-village` (f30459): no base-map text under the village dot.
8. Fixed. `c4-half` (f24476): "EVENES: 24 MINUTES AWAY".
9. Fixed. `c4-six` (f25121): "EVENES: MINUTES LEFT", nothing over Tromso.
10. Fixed. `c6-each` (f37348 to f37521): one "US AND CANADA" label, inside the frame.
11. Fixed. `c3-order` (f20126, f20184): Moscow on screen, line labelled "THE ORDER".
12. Fixed. `c3-war`, `c3-limit`, `c3-silent`, `c3-failing`, `c3-meets`, `c6-why`, `c4-member`: legend present.
13. Fixed. The listed shots carry "POSITIONS ILLUSTRATIVE" (or "OUTLINE APPROXIMATE"), readable.
14. Fixed. `c5-towns`, `c6-flights`: land and water are now distinct.
15. Fixed. `c3-kola`, `c3-failing`: no plate over the strike markers.
16. Fixed. `c5-beyond`: "CONSEQUENCES GO FURTHER" (see note A).
17. Fixed. `c4-time` and `c6-options` are cards; the listed sub-lines are gone.

No clipped labels, no text on text, no text over the corner tag or clock, and no empty or black frame found.

## Minor, not blocking (fix only if the shot list is reopened)

A. `c5-beyond` (f31818): an unlabelled yellow ring appears on southern Norway under "THE RINGS STOP HERE". It can read as a second strike. Fix: label `mk(OSLO, "OSLO", ...)`.
B. `c1-kola` (f02389, f02564): three NATO aircraft positions under REAL DATA with no note (missed in round 1; the next shot says "POSITIONS ILLUSTRATIVE"). Fix: add the same caption.
C. `c6-lossie` (f34028, f34120): "BRITISH P-8 BASE" floats in open sea, apart from the RAF Lossiemouth marker. Fix: move the label next to the marker, or drop it.
D. `c2-vs`, `c3-ranges`, `c6-half` bar category names, and the sub-lines on `c2-sixteen`, `c3-one`, `c4-yield`, are very small at phone size.

## Shorts

PASS

Round 2, 2026-12-23. Checked: fresh vertical stills of the staged s1, s2 and s3 (first frames, midpoint and late frame of every shot, last frame, the three fixed stretches and card entrances). Shot lists have no timing gaps.

### Round 1 findings

1. Fixed. s2, 17.9 to 19.7 s (f01098, f01152, f01182): the Evenes map, SIMULATION tag and clock stay up until the fireball shot (f01186). No black gap.
2. Fixed. s3 `c3-meets` (f01796 to f02195): no Moscow label on the Barents coast. Only "SUBMARINE LOST", "KOLA UNDER ATTACK" and "THE TEST IS MET (SIM)".
3. Fixed. s3 now opens (f00000 to f00128) on a labelled "SUBMARINE SILENT" marker with Russia and Norway coloured and the SIMULATION tag. "CAUSE: UNKNOWN" follows at about 1.5 s.

No regressions found: no clipped labels, no text on text, nothing over the tag, clock or subtitles. Card shots are blank for only a fraction of a second while the card animates in. All three open on the target or the named subject.

### Minor, not blocking

- A. s1 `c4-nobody` (f02466, f02626) and s3 `c3-pick` (f02656, f02775): the edge of the city data tile shows as a faint hard line above or below the map in the widest part of the zoom, and the air station is small. Fix if reopened: a smaller starting `widthKm` through a `short` override.
- B. s3 `c3-notcity` (f02512, f02626): "NOT A CITY" sits above its grey dot, and "A SIGNAL TO STOP" floats in open sea.
