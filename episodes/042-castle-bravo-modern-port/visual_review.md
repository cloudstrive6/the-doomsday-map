PASS

Round 3 (final), 2026-12-24. Fresh stills rendered after the last `shotlist.py` change (18:00): a frame 0.25 s before the end of all 111 shots, a frame 1 s into each shot longer than 6.5 s, 0, 3.6, 5 and 7 s, extra frames inside the changed shots, and five frames through `m-alamos`. `build/validate.txt` reads "ok": 0 `retention:` lines, 0 `pace:` lines. Thumbnails and Shorts do not exist yet and are not reviewed.

All four round 2 blocking findings and all three minor ones are fixed. One wrong place remains, in `m-alamos`. It lasts under 2 s and needs a one-value edit.

## Blocking

1. `m-alamos` (f22176, f22212, f22249; about 369.4 to 371 s): "SANTA FE" is printed above "LOS ALAMOS DESIGNERS", north of Los Alamos, where there is no dot. The Santa Fe dot is south-east, below that label, and the nearest dot to the "SANTA FE" plate is Los Alamos. The label drops to its correct place once the camera closes in (f22272 onward). Fix: in `shotlist.py`, shot `m-alamos`, change the Santa Fe marker time from `a + 1.0` to `a + 3.0` (or remove that marker). Then check 369.6, 370.2 and 371.4 s.

## Round 2 findings

| # | Status | Seen in this round |
|---|---|---|
| 1 | Fixed | `c5-model` (f24724) and `c5-windows` (f30065, f30487): no base name under "WINDOWS BREAK · 36 KM" or against "HOMES COLLAPSE · 13 KM" |
| 2 | Fixed | `c6-dose` (f35336, f35651, f36010): ground zero and "ROTTERDAM" visible above the legend, NETHERLANDS label gone, Germany still labelled |
| 3 | Fixed | `c6-crude` (f38598, f38779, f39004): Cologne dot inside the frame with its label, endpoint reads "BY PIPELINE" |
| 4 | Fixed | `open-quays` (f01945): "STORAGE TANKS" sits beside the tank clusters |
| 5 | Fixed | `c5-ams` (f31123, f31413): rings fully inside the frame |
| 6 | Fixed | `c4-surface` (f16686, f16838): the explanation is now in the large panel titles |
| 7 | Fixed | "NEW MEXICO" present on `m-alamos` and `m-calc` |

## Not blocking

2. `m-alamos` (all frames): the "NEW MEXICO" plate sits across the Arizona border line. Its centre is inside the state. In the same edit, move it from `off(ALAMOS, -230, 0)` to about `off(ALAMOS, -140, -120)` and check that it clears the Albuquerque dot.

3. `open-quays` (f01623): a hard vertical edge in the building detail shows left of centre, where the city map's detail area stops. It does not hide the subject.

## Confirmation after round 3, 2026-12-24

PASS for the long video. This supersedes the round 3 verdict (FAIL) recorded above; the first line was changed to match. Scope: the `m-alamos` edit only, on fresh stills at 369.6, 370.2, 371.2, 371.4, 371.6, 371.9 and 372.5 s. No other shot was re-reviewed. `build/validate.txt` reads "ok". Thumbnails and Shorts are still not reviewed.

- Blocking finding 1: fixed. No "SANTA FE" label in f22176, f22212 or f22272. From its first faint appearance (f22284) through f22296, f22314 and f22350 it sits below and right of its own dot, south-east of Los Alamos.
- Finding 2 (not blocking): fixed enough. "NEW MEXICO" text is inside the state and clear of the Albuquerque dot. In f22176 and f22212 only the plate's left edge still touches the Arizona border line.
- Finding 3 (not blocking, `open-quays`): not re-checked.

## Shorts, 2026-12-24

FAIL. The first line of this file is now FAIL because of this section; the long video verdict above (PASS) is unchanged.

Scope: the staged 1080x1920 shot lists, 58 stills (0, 1.5, 3 s, middle, near the end, and each shot 1 s in and 0.25 s before its end). No rendered video or audio was checked.

Passes: title bands are readable and clear of the tag and clock; corner tags match the content; all three windows start on a paragraph; lengths are 44.3, 44.8 and 50.6 s (inside 30 to 60; s3 is over the craft target of 45).

### Blocking

1. s3 `f00000` to `f00316` (`c6-bikini`, 0 to 5.5 s): under "ROTTERDAM NUKE" the frame is a near-black field with two tiny Pacific atolls. No Rotterdam, no strike, no subtitle at frame 0. With s2 (item 2), only s1 opens on the named target; two of three are required. Fix (`shorts.json`, s3 `start`): 546.999 (p40, `c6-lay`), which opens on ground zero and the footprint and runs 35 s.
2. s2 `f00000` to `f00180` (`c1-pacific`, 0 to at least 3 s): a globe in a dark field with no Bikini marker, label or flash. The markers arrive late because the dropped chapter card delays them by 3 s. Fix (`shotlist.py`, `c1-pacific`): add `"short": {"markers": [...], "camera": [...]}` with the Bikini target at `t: -2` and the camera on Bikini at a scale of about 760 from `t: 0`.
3. s1 `f02172` (`c5-inside`): town names are on the wrong dots. "SCHIEDAM" sits over the Rotterdam centre dot (right), "ROTTERDAM CENTRE" sits up and left near Delft, and "BURNS · 32 KM" covers the Schiedam dot (left). Fix (`c5-inside`, `short.labels` and `short.rings`): put "SCHIEDAM" below and left of its dot (about 4.36, 51.885), "ROTTERDAM CENTRE" below and right of its dot (about 4.52, 51.89), and move the ring label angle away from both.
4. s3 `f01365`, `f01898`, `f02397` ("NETHERLANDS" in the North Sea); `f02472` ("GERMANY" in the sea near Denmark); `f00391`, `f00918` ("GERMANY" inside or straddling the Netherlands border). Label stacking has pushed the country names off their countries. Fix: add `short.labels` to `c6-known`, `c6-lay`, `c6-size`, `c6-reach` and `c6-inside` without the "NETHERLANDS" and "GERMANY" entries (the outlines already show both), keeping the other labels.
5. s3 `f00993` to `f03027`: the legend "CONTAMINATED AREA, 1954" sits at about y 1700 of 1920, under YouTube's bottom overlay. Fix: in `video/src/components/RegionMap.tsx` raise the legend's `bottom` to about 420 when `H > W` (both the `reserve` call and the chip). Without an engine change, set `"short": {"legend": null}` on those shots and add one "1954 FALLOUT OUTLINE" label.
6. s1 `f01330` (`c5-burns`, about 22 s): "HAZE, CLOUD, WALLS BLOCK" fades in underneath "BURNS · 32 KM", so two lines print over each other; by `f01616` it has moved to the top. Fix (`c5-burns`, `short.labels`): place it above "THIRD DEGREE BURNS" (about latitude 52.15).
7. s1 `f00599` (`c5-centre`): "NOT OUTSIDE WHAT COMES NEXT" sits over the port inside the collapse ring, so it reads as a statement about the port, not the centre. Fix (`c5-centre`, `short.labels`): place it below "ABOUT 26 KM" (about 4.47, 51.82).

### Not blocking

8. s1 `f00674`, `f01330`, `f01616` (`c5-burns`): the city map ends inside the frame, leaving a flat dark band over roughly the bottom quarter and a narrower one at the top. Fix: `short.camera` on `c5-burns` with smaller `widthKm` (about 88 before the 0.8 Shorts zoom; the 32 km ring may run off the sides), then check the bottom edge.
9. s2 `f02680`: it ends on the crater, not on "planned 6, got 15" (craft rule 22). Fix (`shorts.json`, s2 `end`): 79.369, which gives 40.7 s and ends on "six was the number to plan around".

Re-check after the fixes: run `python -m studio shotlist 042`, then stills of s1 at 10, 22 and 36 s, s2 at 0, 1.5, 3 s and the end, and all of s3 (its frame times change with the new start).

## Shorts round 2 (redo), 2026-12-24

The earlier "Shorts round 2" entry is void: it was run before the fixes had been saved. This entry replaces it.

FAIL. All seven round 1 blocking findings are fixed and s2 now ends on its payoff. One wrong place remains in s2 (finding 10). It was not listed in round 1, and `c1-largest` has no Shorts override, so the fixes did not cause it.

Scope: fresh stills from the staged Shorts shot lists (frame 0, the last frame, each shot 1 s in, mid and 0.25 s before its end, plus extra frames in s1 `c5-burns` and s2 `c1-largest`). No rendered video or audio was checked. `build/validate.txt` reads "ok". `episode.json` matches the approved commit once the `short` keys are removed, so the long video PASS stands.

All three Shorts now open on the strike or the named target. Lengths are 44.3, 40.7 and 35.0 s. Title bands and corner tags are correct.

| # | Status | Seen in this round |
|---|---|---|
| 1 | Fixed | s3 f00000: footprint, ground zero and the Netherlands from frame 0 |
| 2 | Fixed | s2 f00000 to f00214: "BIKINI ATOLL" target on the globe from frame 0 |
| 3 | Fixed | s1 f02172: "SCHIEDAM" and "ROTTERDAM CENTRE" are below their own dots |
| 4 | Fixed | s3: no "NETHERLANDS" or "GERMANY" plates |
| 5 | Fixed | s3: legend gone, "1954 FALLOUT OUTLINE" named on the map |
| 6 | Fixed | s1 f01340, f01380, f01616: "HAZE, CLOUD, WALLS BLOCK" sits under "THE LEAST CERTAIN RING", no overprint |
| 7 | Fixed, see 11 | s1 f00599: the line is below "ABOUT 26 KM", in the centre's label stack |
| 8 | Open (not blocking) | s1 `c5-burns`, `c5-inside`: flat dark bands at top and bottom where the city data ends |
| 9 | Fixed | s2 f02429, f02443: ends on "PLAN AROUND: SIX", subtitle "number to plan around." |

### Blocking

10. s2 `f01780`, `f01815`, `f01845`, `f01859` (`c1-largest`, about 29.5 to 31 s): "UNITED STATES" is pinned to the right edge over open Pacific, south of Alaska, with no dot. The globe has turned the mainland and its marker out of the vertical frame. Fix (`shotlist.py`, `c1-largest`): add a `short` override whose `markers` list is the shot's markers without "UNITED STATES" (keep "LARGEST US TEST" and "FIRED IN 1954"; the subtitle already says "United States"). Then run `python -m studio shotlist 042` and check s2 at 27, 29.5 and 30.9 s.

### Not blocking

11. s1 `f00599`, `f00600` (`c5-centre`): the left part of "NOT OUTSIDE WHAT COMES NEXT" still crosses the edge of the 13 km ring. If touched, break it shorter ("NOT SAFE FROM WHAT'S NEXT") so it stays clear of the ring.
12. s1 `f01909` to `f02172` (`c5-inside`): the "BURNS · 32 KM" ring label sits just under the Delft dot, far from the ring line. Its orange colour separates it from the town names. A ring `angle` nearer the right or upper edge of the circle would be clearer.
13. s3 `f00000`, `f01040`, `f02099`: the north-east tip of the footprint runs off the right edge. No text is cut.

## Shorts round 3 confirmation, 2026-12-24

PASS. The long video and the Shorts now both pass; the first line was changed to match. This supersedes the FAIL in the Shorts sections above. Scope: finding 10 only, on fresh stills of the staged s2 shot list at 27, 29.5 and 30.9 s (f01620, f01770, f01854). No rendered video or audio was checked. `build/validate.txt` reads "ok", and `episode.json` matches the last commit once the `short` keys are removed.

- Finding 10: fixed. No "UNITED STATES" plate in any of the three stills. "LARGEST US TEST" (all three) and "FIRED IN 1954" (f01770, f01854) sit beside the Bikini target, inside the frame and clear of the title band, tag, subtitle and source line. At 27 s the US mainland is in view and highlighted.
- Findings 8 and 11 to 13 (not blocking): not re-checked.
