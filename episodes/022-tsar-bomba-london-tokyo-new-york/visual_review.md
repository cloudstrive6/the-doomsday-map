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
