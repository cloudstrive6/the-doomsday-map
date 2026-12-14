PASS

Round 3 (final). Re-rendered full-resolution stills at 1, 2.5, 6, 75, 118, 180, 200, 245, 352, 402, 461, 598, 625 s and the end slate (680 s) and read each one. `build/validate.txt` is `ok` (no `retention:` or `pace:` lines). Both round-2 blockers are resolved.

Round-2 blocking items

1. FIXED. `f10800.png` (180 s, c3-choice): the view is now wide enough to show a place. The Mongolian border and ULAANBAATAR sit at the top, the amber LAUNCH POINT square is in the Gobi north of LANZHOU and XI'AN (both dotted and labelled), with a gold "CHINA" label and a "200 KM" scale. Labels "ONE WARHEAD: 300 KT", "LAUNCH POINT: OUR CHOICE" and "TOP OF THE PUBLISHED RANGE" are inside the frame and clear of the tag and clock. It is still a sparse dark field, but a viewer can see where it is and who owns it. Nit: the top-of-range label has no marker or arc, so it reads as a caption; fine for a moving shot.
2. FIXED. `f04500.png` (75 s, c1-cold): WASHINGTON is now on the Atlantic seaboard of the lit US coast (Virginia/Mid-Atlantic), no longer in the Gulf. The red arc runs from JILANTAI across the Arctic. Nit: the dot sits perhaps 100 km south-east of the true position at this globe scale; it reads as the right place. Subtitle clear of the labels.

Other frames

- `f00060.png` (1 s): banner "SIMULATION · NOT REAL EVENTS" over the moving Washington region shot, clear of the corner tag and clock; WASHINGTON marker with Baltimore, Annapolis, Chesapeake correct. Nit: the red chevron is hidden behind the banner at the top; first flash at 2.2 s is inside 8 s.
- `f00150.png` (2.5 s): flash white-out with banner readable; PSI labels low contrast while it fades (transient).
- `f00360.png` (6 s): fireball and rings on the dark Washington map, GOVERNMENT DISTRICT, ONE WARHEAD, all inside the frame.
- `f07080.png` (118 s): SALT LAKE CITY, CHEYENNE, DENVER, NORAD each marked; REAL HISTORY tag, source line, nothing clipped.
- `f12000.png` (200 s): LONDON on the UK outline, dashed "NO TRAJECTORY IS FLOWN" line to JILANTAI; UK/Russia/China geography correct.
- `f14700.png` (245 s): UZHUR, KRASNOYARSK REGION marker inside the yellow Russia fill; REAL DATA tag and source line present. It is a wide dark field with one marker, but with the outline and grid it reads as Siberia; acceptable for a moving shot.
- `f21120.png` (352 s): BRUSSELS: 8 MIN on Belgium, red warhead chevron in Belarus polygon.
- `f24120.png` (402 s): LONDON 23 MIN and BERLIN 25 MIN on the correct cities.
- `f27660.png` (461 s): ORESHNIK 9, SARMAT 18, DF-41 24 MIN lines all end at London; labels inside the frame, clock clear.
- `f35880.png` (598 s): Washington rings (fireball, 20, 5, 1 PSI, burns) all labelled and inside the frame. Nit: "5 KM" scale text sits over a map tile fragment at the bottom right.
- `f37500.png` (625 s): WESTERLY FLOW: OUR ASSUMPTION and THIN PLUME (ASSUMED) flag the choice as ours; Chesapeake correct.
- `f40800.png` (end slate): half-empty layout kept, NEXT SCENARIO box and bottom-left free, line names the next scenario, no date.
- Corner tags correct on every frame (SIMULATION, REAL HISTORY, REAL DATA; none on the end slate).

Remaining nits (non-blocking): hidden chevron at 1 s, scale text over tile fragment at 598 s, c1-half 8.47 s in the first 90 s (limit 8 s, not flagged by validate.txt).

## Shorts (s1, s2, s3)

PASS

Round 2 (2026-12-14). Method: `python -m studio shotlist` re-run clean (validate.txt is `ok`, 118 shots, 684.44 s, unchanged; s1 37.7 s, s2 45.4 s, s3 54.6 s). Fresh stills rendered from the current Short episode.json files (first, middle and last frames and the pill frames of each) into /tmp/r2_s1, /tmp/r2_s2, /tmp/r2_s3.

Previous blocking findings, all re-checked on the new frames:
1. FIXED, s3 `f00006.png` (0.1 s): now opens on Washington, the blue WASHINGTON marker on the Chesapeake with the red "MINUTE ZERO: LAUNCH DETECTED" label and OTTAWA for context. The named target is in frame, labels are inside it, clear of the tag and clock.
2. FIXED, s3 `f03264.png` (54.4 s): the RIGA label is gone. The pill sits over empty map, "NO TIME LEFT OVER" is clear of VILNIUS and the pill, MINSK is removed. Nit: the "100 KM" scale text at the bottom right is crossed by a map border line.
3. FIXED, s1 end: the window now ends at 450.8 and the last frame `f02250.png` shows "DF-41 TO WASHINGTON: 33 MIN" with the subtitle "and Washington about 33.", a payoff. The pill is clear in `f02100.png`.
4. FIXED, s1 labels: the Sarmat stretch reads "SARMAT TO OTTAWA: 27 MIN" and "SARMAT TO WASHINGTON: 29 MIN" (`f00720.png`), the DF-41 stretch reads "DF-41 TO OTTAWA: 31 MIN" and "DF-41 TO WASHINGTON: 33 MIN" (`f01920.png`, `f02100.png`, `f02250.png`). The title band is now two-sided ("SARMAT: 18 MIN TO LONDON / DF-41: 33 MIN TO DC") and matches the content.
5. FIXED, s1 `f00006.png` (0.1 s): shows UZHUR (yellow Russia fill) and "SARMAT TO LONDON: 18 MIN" on the UK/France outline; Kyiv is gone. It opens on the named target, with the Sarmat chevron appearing by `f00360.png`. Nit: the London marker sits at the English Channel edge of the UK outline and a faint "SARMAT TO PARIS" label fades in `f00360.png` (transient).

Other checks: opening rule met (s1 named target, s2 strike moment, s3 named target; all three open on the subject). All pills present and clear of text in the last 3 s (s1 `f01920`/`f02100`, s2 `f02580`/`f02712`, s3 `f03264`). Titles inside the frame and readable. Subtitles present, digits used.

Warnings (not blocking):
- s2 `f00006.png`: frame 0 is a flat cream white-out with only the title band, tag and clock; the fireball and "At minute 33," are visible by `f00036.png` (0.6 s). A feed thumbnail at frame 0 would be blank. Optional fix: start the c6-flash short override with the burst already 0.15 s in.
- s2 `f02040.png` (34 s): "FIREBALL: 0.597 KM" and "ALMOST NOTHING STANDS" sit on adjacent lines and read tightly but do not overlap.
- s3 `f02400.png` (30 s): a faint ghost of a fading label ("THE TOP ... THE ... AS") is visible in the Lithuania crossfade (transient).
