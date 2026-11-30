PASS

Round 3 (final). Scope: freshly rendered stills in build/stills (f00522, f02580, f02730, f31380, f31560, plus contact.png) checked against fixes A, B and C from round 2. build/validate.txt reads "ok": no `retention:` lines, no `pace:` lines. The end slate (10 s after the last word, "do." at 619.7 s, slate to 629.7 s), the banner (4.98 to 7.98 s over the moving London shot) and the rest of the round 2 checks are unchanged, and nothing in the new stills contradicts them.

Verification of the three fixes

A. FIXED. f02580 (43 s, c1-bomb): the "TU-95 + THE BOMB" plate (x 1530 to 1810, y 248) sits beside the arrow (x 1490 to 1540, y 218), and the "NOVAYA ZEMLYA" plate has moved down to y 412, at x 1578 to 1810. No text overlaps the arrow or another plate; the NOVAYA ZEMLYA plate is only dimmed because it is still fading in. f02730 (45.5 s): "KARA SEA", "TU-95 + THE BOMB", "NOVAYA ZEMLYA", "BARENTS SEA" and "AS LONG AS A SCHOOL BUS" are all readable and separate. Tag REAL DATA present, source caption clear of the scale bar.

B. FIXED. f00522 (8.7 s, open-notreal, London shot, SIMULATION tag top left, T+00:30 clock top right): the red "SIMULATION" plate over the Dutch coast is gone. Only the "LONDON" label and the dot with its glow remain, and the Dutch coast at the bottom right is clean. The banner carries the disclaimer.

C. FIXED. f31380 (c6-1961 early) and f31560 (c6-1961 later), tag REAL HISTORY: the view is now wide, a dashed gold ring is drawn around the TEST SITE dot, and "1961 DAMAGE, 55 KM" labels it. The ring radius is about 535 px against a 20 KM scale bar of about 195 px, which is about 55 km, so the drawn ring matches the label. The frame is no longer near-empty. All labels are inside the frame and clear of the tag and caption.

Remaining cosmetic notes (not blocking, no fix required)
1. f02580 and f02730 (c1-bomb): the left two thirds is an empty grid and the 100 KM scale bar text sits over the island coast at the bottom right in f02730. A camera centre shifted toward the corridor midpoint would fill the frame.
2. f31380 and f31560 (c6-1961): the dashed ring passes close to the end of "1961: DAMAGE REACHED FURTHER" (x about 540), touching the final letter in f31560. Moving the plate 40 px left or down would clear it.
3. Round 2 finding 14 (tile seam) and the faint "as told to the crew" sub-line on c1-odds remain accepted as cosmetic.

Send to the director: nothing required. Nothing for the script-writer, packager or narrator step.

## Shorts (022-tsar-bomba-london-tokyo-new-york-s1, s2, s3)

FAIL

Scope: shorts.json staged with `python -m studio shotlist` (s1 36.5 s, 5 shots; s2 40.1 s, 7 shots; s3 37.0 s, 8 shots; no start moved by more than 0.02 s, all start on a shot boundary). Frames rendered at 0.2 s and then every 4 to 7 s with `video/scripts/stills.mjs` on each Short's episode.json (1080x1920). Windows: all three are 30 to 60 s; each starts on a paragraph start (358.51 "Take New York.", 282.23 "London, noon.", 404.72 "Now the comparison.") and ends in the silence after a finished sentence (s1 after "Haze and buildings would change that." 393.54; s2 after "...light they see it by, changes." 321.56; s3 after "...under five times the blast radius." 441.2). No window cuts a word. Title band (two lines, top, y 210 to 392) is readable on every frame, clear of the SIMULATION tag (y 420 to 466) and of the clock; subtitles (y 1278 to 1360) are present, word-timed and readable, with digits ("4.6 km", "5.3 km", "about 8 km").

Payoff: s2 ends on the "same rings, only the light and who is awake changes" line and s3 on "UNDER 5X THE BLAST RADIUS" (card at 36 s with the "FULL SIMULATION ON THE CHANNEL" pill). s1 ends on a hedge ("Haze and buildings would change that.") over the 53 km burn ring (f01860/f02160 at 36 s); the number lands about 3 s earlier, so it is acceptable, but it is the weakest ending.

Findings

1. s3, first frame (f00012, 0.2 s, c5-compare0): a dark New York street map with "PATERSON", "NEWARK", "NEW YORK" labels in grey, a faint cross at Midtown and no ring, flash or number. It is the "dim map with no subject" case. Only s1 opens on the strike moment, and s2 (finding 2) is borderline, so the "two of three open on the strike moment or named target" rule fails. Fix (packager/director): give c5-compare0 a `short` override that draws the 50 MT 5 psi ring (25 km) or the 4.6 km fireball from frame 0 with the "THE 50 MT BOMB" label (the long-video shot c5-5vs5 already has the labels), or start s3 at c5-5vs5 (421.7 s, "Its five-pound ring reaches five point three kilometres, not twenty-five") if the 100x line is not needed first. If the window start moves, keep it on a paragraph start.

2. s2, first frame (f00012, c4-lon-sea): UK/Europe map, a dim brown arrow near Kent, "RELEASE POINT: NORTH SEA" label sitting on the English coast (x 443 to 1020, y 1068), "LONDON TIME 12:00" clock. London itself is not marked and nothing has detonated; the target of the title is not visible. The release label overlaps land, not water. Fix: in shorts.json move `start` to the c4-lon-flash boundary (287.6 s, the paragraph "The bomb bursts high above Charing Cross" if it starts there) so the first frame is the flash on Charing Cross (as in f00480 and f00960, which are strong), or add a `short` override on c4-lon-sea with a London highlight and ring. Moving the start shortens the Short to about 34.5 s, still in range.

3. s1, first frame (f00012, 0.2 s): the flash white-out over a pale map; the fireball ring is a faint cream outline, "THE FIREBALL, TO SCALE" and "NEW YORK" are almost invisible, the scale bar is invisible, and the title band is the only high-contrast element. It does open on the strike moment, so this is not a blocker, but on a phone it reads as a blank beige frame for the first fraction of a second. Fix: if the engine allows, start the burst a few frames earlier or fade the labels in after the white-out; otherwise accept.

4. s1, 36 s (f02160, c5-burn): the "NEW YORK" city label (x 410 to 580, y 1025) is printed under the "FIREBALL · 4.618 KM" plate (x 483 to 947, y 1008), so the two texts overlap and the city name is unreadable. "PATERSON" (x 265 to 440, y 790) touches the "HAZE AND BUILDINGS CHANGE THIS" plate (x 305 to 1020), and that plate runs to x 1020 of 1080, inside the frame but outside the right-hand safe margin (about x 960 on a phone with the Shorts side buttons). Fix: in the short override of c5-burn, drop the `NEWARK`/`NEW YORK`/`PATERSON`/`STAMFORD` labels or move the plates (shorten "HAZE AND BUILDINGS CHANGE THIS" to "HAZE CHANGES THIS" or stack it on two lines); also the whole map is a letterboxed band (tiles end at y 1620, dark panel below), leaving 300 px of empty dark at the bottom.

5. s3, 31 s (f01560, c5-burnvs): "NEW YORK" city label (x 440 to 610, y 1052) is overprinted by the "5 PSI · 24.946 KM" plate (x 283 to 700, y 1068); "PATERSON" is crossed by roads and sits under the 50 MT ring. Fix: remove the city labels (`countryLabels`/`labels` city entries) from c5-burnvs in the short override, or move the "5 PSI" plate left of the W88 ring. The "THE 50 MT BOMB" plate is clear.

6. s1, 12 s (f00720, c5-20psi): the "NEW YORK" label (x 320 to 490, y 1395) is directly under the subtitle plate edge and the ring bottom; readable but crowded. Minor; the same fix as 4 (drop the city label in the Short).

7. s3, 4 s (f00240, c5-compare0) and 7 s (f00420, c5-bars): bars card has the bars in the top half and an empty lower half (y 930 to 1280) and the source caption "Scenario engine; CSIS, W88" printed at y 1400 right under the subtitle; the subtitle is also dimmed (fading) in that frame. Cosmetic: centre the bars vertically or move the caption.

8. Stills: number cards are static for 5.0 s (s1 c5-1955, 22.4 to 27.4 s of the Short) and 5.3 s (s3 c5-105 at 11.7 to 17.0 s) and 5.5 s (s3 c5-100x). The engine animates the glow and count, so the QC may not flag them, but a 5 s card with one number is the slowest stretch in each Short. If `qc.json` reports a frozen stretch, split these at a sentence or add a `camera`/count-up.

Sends

- To the packager/director: findings 1 and 2 (blocking), then 4 and 5 (label overlaps, blocking by rule: text over text). 
- Nothing was changed in shorts.json.

## Held-back fix re-check (2026-11-30)

FAIL

Scope: `build/validate.txt` reads `ok` (no `retention:` or `pace:` lines; banner at 4.98 to 7.98 s sits over the moving open-flash city shot, frame f00436 shows it clear of the SIMULATION tag and the T+ clock). Stills re-rendered from the current episode.json at f07410/f07530 (123.5 s, 125.5 s), f12990/f13050 (216.5 s, 217.5 s), f15720, f16260, f16560, f16650, f20460, f24330, f24690, f25050, f25170, f26040, f26190, f33420, f33600. `qc.json` is from before the director's fix (still lists the five stretches), so the near-still numbers have not been re-measured; only a re-render and QC will confirm them.

By finding in review_final.md:

1. c3-real tag: FIXED. f16260 (271 s) shows "THE WEAPON: REAL HISTORY" with the REAL HISTORY corner tag. It is still a text card of 5.8 s (269.1 to 274.9) with nothing moving; allowed after 90 s but it is the slowest frame in the chapter.
2. c3-choice labels: FIXED. f16560 (276 s, globe) shows "NEW YORK RELEASE: ASSUMED" and "LONDON RELEASE: ASSUMED" on dots in the Atlantic and North Sea; f16650 (277.5 s) shows "LONDON RELEASE: ASSUMED" and "TOKYO RELEASE: ASSUMED" on dots. All inside the frame, clear of the tag. Only two of the three are on screen at once, which is fine.
3. Near-still 216.1 (c3-50): FIXED. Now a globe with a camera sweep and a red target on Novaya Zemlya (f12990, f13050), subtitle clear of the label.
4. Near-still 417.0 (c5-105): FIXED. f25050 shows labels "105X LESS ENERGY" and "475 KT AGAINST 50 MT" with the 5 psi ring, camera moving.
5. Near-still 433.8 (c5-100x): FIXED. f26190 shows the 50 MT ring, the W88 ring, "100X THE ENERGY", "475 KT TO 50 MT", all inside the frame. Minor: the "NEW YORK" city label is under the W88 ring edge (x 885 to 1010, y 635) and "PATERSON" sits on the frame top edge at y 30; neither is the subject.
6. Near-still 556.9 (c6-bravo): FIXED. f33420 and f33600 show the ring and "BIKINI" / "CASTLE BRAVO: 18,000 KM²" moving across the frame.
7. Near-still 123.0 (c2-surprise): NOT FIXED, new finding. f07410 (123.5 s) is a near-black field: grid lines, REAL HISTORY tag, source caption and one faint brown glow at x 930, y 550; no marker, no label. f07530 (125.5 s) is the same dark field, the glow has drifted to the lower left (x 270, y 755) at about 5 percent strength, a tiny island at x 600, y 868, and "A SURPRISE TO ITS BUILDERS" floating at x 70 to 510 over empty space with nothing beneath it. This is the "dark field with one marker" case, for 4.9 s, and the label points at nothing. Fix (director, shotlist.py c2-surprise): remove the `burst` with `t: a - 6.0` (it has faded to nothing by the shot start) or start it at `a + 0.3` so the fireball is the subject; add `cities=[mk(BIKINI, "BIKINI", a, BLUE, "dot", 8)]` and `rings=[rg(BIKINI, 76, a + 0.6, AMBER, "CASTLE BRAVO: 18,000 KM²", False)]` as in c6-bravo; anchor the label to BIKINI (the `fl(BIKINI, -0.28, 0.3, ...)` offset form used elsewhere) instead of the fixed offset that now lands at the left edge; keep the camera at 600 km or narrower so the ring is large.
8. "Same ground zero" card: FIXED. It is no longer a card; c5-bars (f24690, 411.5 s) is the New York map with the W88 5 psi ring, "TIMES SQUARE, BOTH" at x 1520 to 1820 (inside the frame, 100 px clear of the right edge) and the "Same ground zero." subtitle. Weak point: the shot is 2.7 s and only the W88 ring shows at 411.5 s; the 50 MT ring arrives at +1.2 s, so the comparison is on screen for about 1.5 s. Optional: lengthen by moving the `b` cut, or bring `rk("p5")` in at `a + 0.6`.
9. Repeated NY maps: PARTLY ADDRESSED. c5 (361.4 to 490.7 s) is still one New York street map for about 130 s with only the ring set, labels and zoom changing (f24330 at 405.5 s, f24690, f25170, f26040 look alike: same roads, a red or yellow circle). The camera now moves in each shot, so no 4 s still is expected, but a viewer sees one image. Not a blocker alone. Optional: put one globe or a Hudson-valley region shot between c5-hiro and c5-hold1 (c5-hiro is already a different place), and cut c5-notsecond or c5-midtown to a different zoom level (for example 8 km on Midtown) so two neighbouring shots never share a ring set.
10. Wrong place or wrong tag elsewhere: none found in the stills read. c3-1961, c6-1961, c6-tamper and c6-bravo carry REAL HISTORY. c5-hiro carries REAL HISTORY, the others in c5 SIMULATION.

Not failed on runtime (10.5 min is a known script-level limit).

Fixes to send to the director:
1. c2-surprise (shotlist.py, `RG("c2-surprise", ...)`): give it a visible subject as in finding 7. Then re-run `python -m studio shotlist 022-tsar-bomba-london-tokyo-new-york` and re-render; QC must show no stretch over 4 s at 123.0.
2. c5-bars: bring the 50 MT ring in earlier (finding 8). Optional.
3. After the re-render, check `qc.json` `near_still.over_4s` lists only the end slate (615.8, 621.3).

## Round 2 re-check (2026-11-30)

PASS

build/validate.txt reads "ok": no `retention:` lines, no `pace:` lines.

1. Finding 7 (c2-surprise): FIXED. f07440 (124.0 s) shows the BIKINI dot and label, a glowing fireball with a shock ring and the amber 76 km disc, subtitle area clear, REAL HISTORY tag present. f07500 (125.0 s) shows the fireball inside the amber ring with "CASTLE BRAVO: 76 KM", "BIKINI" and "A SURPRISE TO ITS BUILDERS", all inside the frame, the camera moving between frames. f07620 (127.0 s) is the same view, zoomed out, with the ring still the subject. f07380 (123.0 s) is the previous shot (fishing boat 80 miles away, with the 1 of 23 CREW DIED label), so there is no near-black stretch at 123 s.
2. Finding 8 (c5-bars, f24660, 411.0 s): New York map, red W88 ring edge at the right, "Same ground zero." subtitle, SIMULATION tag. Readable and inside the frame. The "TIMES SQUARE, BOTH" label is not yet showing at 411.0 s (earlier stills had it at 411.5 s), and the 50 MT ring arrives later, so the comparison still gets about 1.5 s on screen. Optional only: bring `rk("p5")` in at `a + 0.6`.
3. Minor, not blocking: in f07500 the label "A SURPRISE TO ITS BUILDERS" sits about 250 px from the marker and above the "CASTLE BRAVO" label. It is readable and not overlapping anything, but anchoring it to BIKINI would tie it to the subject.

The other items (1 to 6, 9, 10) stay as passed in round 1. After the re-render, still check `qc.json` `near_still.over_4s` lists only the end slate.
