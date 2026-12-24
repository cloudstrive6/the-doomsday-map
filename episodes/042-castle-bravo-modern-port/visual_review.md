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
