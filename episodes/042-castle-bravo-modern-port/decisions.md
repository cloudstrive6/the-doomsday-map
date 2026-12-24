# Decisions, episode 042

## Director (2026-12-24)

- Shot list: 111 shots, 677.46 s. `validate.txt` is clean: 0 retention lines, 0 pace lines.
- The shot count is above the 55 to 70 guide because of the 4 s and 6 s pace rules.
- No launch, flight path or aircraft is drawn. No plume is computed; only the simplified 1954 outlines (research C4).
- Bikini and Rongelap reef outlines are real OpenStreetMap geometry; the lagoon ellipses on them are simplified.
- `video/public/city/rotterdam.json` was refetched wider (115 km, detail 9 km) so the 36 km ring has map under it,
  then simplified from 36 MB to about 8 MB; one odd place name ("kazakshtan") was removed.

## Director, visual review round 1 fixes (2026-12-24)

- All 18 findings addressed in `shotlist.py`. 111 shots, 677.46 s; `validate.txt` is "ok" (0 retention, 0 pace lines).
- The Bikini reef rim is a simplified smooth band through the real island outlines and the shot point.
- The airstrip layer was removed from `video/public/city/bikini-atoll.json` (it drew as a stray white stroke).
- City shots on Rotterdam now drop base-map place names that would collide with our labels or be cut by the frame.
- Bar charts, the Rongelap timeline and multi-line text cards became large-type number or single-line cards.

## Director, visual review round 2 fixes (2026-12-24)

- All 4 blocking and 3 non-blocking findings addressed in `shotlist.py`; affected stills re-rendered and checked.
  111 shots, 677.46 s; `validate.txt` is "ok" (0 retention, 0 pace lines). Shot timings did not change.
- The split card's small sublines are fixed at 15 px in the engine, so that text moved into the two panel titles.
