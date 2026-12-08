FAIL

Checked: 30 stills, contact.png, build/validate.txt, episode.json.

Passes (no action):
- validate.txt contains only "ok": no `retention:` lines, no `pace:` lines.
- End slate: shot `end` runs 602.105 to 620.36 s. The last word ("warning.") ends at 610.36 s, so the slate runs exactly 10.0 s after it. f36900 keeps the half-empty layout (NEXT SCENARIO box and bottom-left space), and its title and line carry no date.
- Banner: episode `banner` is 3.82 to 6.82 s (3.0 s) over the moving city shots `open-flash` and `open-notreal`. f00264 shows "SIMULATION · NOT REAL EVENTS" centred and readable, clear of the corner tag and the T+00:01 clock. No static disclaimer card.
- Corner tag: SIMULATION, REAL DATA and REAL HISTORY are present and correct on every still. f03960 (1,000 M) is REAL DATA. The Bikini frames f07620 and f27600 are REAL HISTORY.
- Wave height: no wave-height figure on screen in any still. The only wave text is "US and New Zealand: the tsunami bomb", which is a history line. The `c5-noheight` shot (433.9 to 441.9 s) has no height label.
- Open: f00060 and f00210 show New York Bay with the POSEIDON chevron and "UNTIL THE BURST" clock. f00264 shows the flash on the real target inside 8 s.

Findings (fix before approval):

1. f00330 (about 5.5 s, `open-notreal`): text is cut off at the top frame edge and collides with the banner. The label "NEW YORK" sits at y=0 with its top clipped (visible as "NEW YORK" cut at the top edge). Directly under the banner, "LOWER MANHATTAN" is dimmed and struck through by a road line ("LOWER MAN-ATTAN"). Cut-off text is an automatic FAIL. Fix: in `open-notreal` and `open-flash`, drop the "NEW YORK" and "LOWER MANHATTAN" labels, or move the camera centre or `widthKm` so Manhattan labels fall in the lower half, below y=150 and clear of the banner band (about y 35 to 100). Keep BAYONNE and RED HOOK.

2. f07620 (REAL HISTORY, `c2-bikini`, 121.0 to 125.4 s): this is the sparse Bikini open-ocean region shot the director flagged. It is a near-black field with three white chevrons and one dot. No coast, no atoll and no place name. The only text is "ABOUT 9 SHIPS SANK", so a viewer cannot tell it is Bikini. Fix: widen to the lagoon (about 60 to 80 km), draw the Bikini Atoll outline (highlight or zone from the atoll coastline) and add a label "BIKINI ATOLL, MARSHALL ISLANDS". Add a `legend` or lines so the ships read as target fleet versus the shot point.

3. f27600 (REAL HISTORY, `c4-bikini`, 323.0 to 325.0 s): the same problem. One dot labelled "BAKER, 1946" on an empty dark field, plus an orphan label "MEASURED 300 M FROM THE SHOT" floating at the upper right (x 1090 to 1560) with nothing to point at. Fix: use the atoll shot, show Baker as a ring over the lagoon with the atoll outline, and move the 300 m label next to a ring or line from the burst. Alternatively cut to a city-style shot with a real-scale ring against the NYC harbour for the 300 m comparison.

4. `c3-bikini2` (223.2 to 226.0 s), `c5-bikini` (371.2 to 373.3 s) and `c6-bikini` (507.8 to 511.9 s): built the same way as findings 2 and 3 (cities and labels or rings on the same empty ocean view). Not among the sampled stills, so I did not see them. Re-render with `python -m studio stills 027-poseidon-us-port-wave 223.5s 372s 509s` after the fix and confirm each shows the atoll outline and a place name. The `c2-bikini` to `c6-bikini` set is five near-empty shots of the same view, which hurts the "something new every 6 s" feel even though validate.txt is clean.

5. f12000 (`c1`/`c2` Port Newark shot): labels are weak on a busy basemap. "PORT NEWARK AREA" is dim amber and a road line runs through it ("PORT NEWARK AREA" is half-covered by a highway). "NEW YORK" is a grey label overlapped by roads near Manhattan and barely readable. Fix: give these labels the plated style used for "ONE OF AMERICA'S BUSIEST", or nudge the anchors off the roads. It may be a fade-in frame, so re-sample 1 s later to confirm.

6. f00060 (minor, not blocking): the POSEIDON chevron is the only mark in a dark ocean field. It reads, but the lower-right half of the frame is empty. A `camera` push toward the bay, or a trail line from the vessel to the target, would fill it.

Verdict: FAIL on findings 1 to 3 (cut-off and overlapping text in the cold open, and sparse Bikini frames with no place shown). Send to the director for `open-notreal`, `open-flash` and the five `*-bikini` shots in shotlist.py, then re-run `python -m studio shotlist 027-poseidon-us-port-wave` and re-review.
