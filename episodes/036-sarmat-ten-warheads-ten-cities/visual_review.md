# Visual review, episode 036 (round 1)

Verdict: PASS

Inputs: build/stills/contact.png and 16 stills (f00300 to f38400), build/validate.txt, episode.json, narration/words.json.

## Blocking checks

- validate.txt contains only `ok`. No `retention:` lines and no `pace:` warnings.
- End slate: `end` runs 659.497 to 675.76 s. Last word "fabs." ends 665.76 s, so the slate runs exactly 10.0 s after the last word. It starts on the spoken next-scenario line, title "Next scenario", line "Taiwan's chip fabs: the day after." No date or schedule promise.
- Episode ends on simulation aftermath: c8-end-a and c8-end-b are tagged SIMULATION; the real-data chapter (c7) sits before c8.
- Payoff: `open-flash` (city, New York) starts 4.2 s, inside 8 s. Banner 4.24 to 7.74 s (3.5 s) sits over it. f00300 shows "SIMULATION · NOT REAL EVENTS" over the moving New York city map with the flash.
- Opening cadence: shots 0 to 6 are 4.2, 2.6, 5.0, 2.5, 4.3, 3.6, 4.1 s. Shot 2 (5.0 s) and shot 4 (4.3 s) are over 4 s but are moving region and globe shots, not cards, and under 8 s, so within the rule. The only card before 90 s is the chapter card (3.7 s) and the stamp (3.4 s).
- Corner tags present in every still (SIMULATION, REAL DATA, REAL HISTORY). Clock and tag are not overprinted by labels in any still.

## Director's concerns

1. East Coast views tighter than set widthKm: not confirmed. Measured from scale bars against the camera keys: c4-phl f19200 shows a 50 KM bar of about 215 px, so about 446 km across 1920 px; the camera ends at 463.5 km. c4-norfolk f21600 is the same (bar 195 px, about 490 km vs 463.5). c4-run f18240 shows 200 KM at about 223 px (about 1,720 km) while the camera eases from 2,575 to 1,030 km. The views match the zoom keys; the shots just zoom hard.
2. Scale-bar text: reads correctly ("200 KM", "50 KM", "10 KM", "500 KM", "100 KM") and sits clear of the clock. One nit: on the white-out frame f18660 the "100 KM" text is almost invisible against the pale flash. Acceptable for a flash frame.
3. 4.5 km rings read as dots on wide shots: confirmed, but as a drawn-marker floor, not a data error. At f30000 ("TEN 20 PSI ZONES", about 1,950 km wide) the rings are about 18 px radius, which is far larger than the true 4.5 km (about 5 px), while the label implies zones. At f32400 and f38400 the ten targets are 3 to 4 px dots. Readable as "ten points" but not as blast areas. Fix 1 below.
4. c4-nyc is 1.5 s (310.77 to 312.31 s). It is the same cadence as c4-boston (1.7 s), c4-pit (2.2 s), c4-phl (2.4 s); this is a deliberate rapid-fire run synchronised to the narration, and no rule sets a minimum. f18660 (0.23 s in) is a near-blank pale white-out with "NEW YORK" washed to pink; the "28.0 MIN" label (t 0.5) and the 4.5 km ring (t 0.6) arrive in the last second. Acceptable, see Fix 2.
5. Dropped offframe labels: no frame shows a label cut by the edge or lost. In c4-nyc the Boston dot (-71.06) sits at the right edge at t=0 (f18660: dot at x=1878, no label defined for it), then leaves frame as the camera zooms to 515 km; that is a dot, not a label, so nothing is dropped. All text in the stills ("FIRST ARRIVAL: 27.4 MIN", "28.3 MIN", "29.1 MIN", "TEN 20 PSI ZONES", "3 MEGATONS IN ALL", "BUILT FOR A LIMITED ATTACK") is fully inside the frame with a plate and clear of the clock and tag.

## Other observations (non-blocking)

- Spoken disclaimer runs 6.2 to 11.3 s ("This is a simulation built from published numbers, and it has not happened."), one sentence, "simulation" at 7.0 s under the banner, not over a card. It lands a little after the "about 10 s" mark; the narration is already locked, so leave it.
- f00300 and f18240 are strong. f19200 and f21600 (Philadelphia, Norfolk) are clean: ring, dashed 12 km ring, glow, label, clock.
- c4-run label "FIRST ARRIVAL: 27.4 MIN" floats over upstate New York, not tied to a place (f18240). Minor.
- f38400 final aftermath frame has 3 px red dots on a very wide US map; low visual weight for the ending. Minor.

## Fixes (all optional; none blocks the stage)

1. In c5-t-20 / c5-t-5 / c6 wide shots, either scale ring radius by a floor of the true km (not 18 px) with a caption such as "NOT TO SCALE", or add a short label "RINGS NOT TO SCALE" so 18 px circles are not read as 20 psi zones.
2. For c4-nyc (the hero city, the shortest of the run), give the white-out less time or start the shot 0.3 s earlier so the "28.0 MIN" label and ring are visible before the cut; optionally keep the "NEW YORK" label at full opacity through the flash.
3. In c8-end-a and c8-end-b raise target dot size (7 to 10) or add a faint ring so the last two shots carry weight.
4. Attach the "FIRST ARRIVAL" label in c4-run to Boston rather than open ground.

## Shorts windows (s1 to s3), checked 2026-12-21

Method: shorts.json windows against words.json paragraph times and the staged short episode.json files (no short frames exist under build/, so shot lengths, tags and subtitles were checked, not pixels).

- s1 (p43 to p45, 486.38 to 523.0, 36.6 s): starts 0.7 s before p43 (487.09), ends 0.6 s after the last word of p45 (522.42) on "reach into the suburbs", a statement and not a cliffhanger. Eight shots, longest 7.1 s, all tagged SIMULATION. No burst anywhere, which is expected for this window.
- s2 (p21 to the "one estimate says a bus can spread warheads that far" sentence, 238.61 to 271.2, 32.6 s): starts on a paragraph and ends on a sentence end. Six shots, none over 6.8 s.
- s3 (p34 to "one missile can carry ten", 381.42 to 427.0, 45.6 s): starts on "What about the shield?", ends on the payoff line. Ten shots, none over 7.1 s.
- All three are 30 to 60 s, have a two-line title band, and carry the Short title and pill rules from the engine. Durations equal the window lengths, so there is no added fade at either end.

Verdict on s1 having no flash in its first 3 s: acceptable. The hook is the title band ("TEN 300 KT AIRBURSTS / INSIDE 3 MINUTES") plus the moving region shot with the red 5 PSI ring on New York and the "REPEAT IT TEN TIMES" tag, and the first subtitle line "Now repeat that ring 10 times" is a clear promise. The rings then multiply, which is the visual payoff.

Weak point: "that ring" refers to something a stranger has not seen.

**PASS**, with these optional fixes:
1. s1: make the first 4 s self-explanatory, either by a short label on the first ring ("ONE 300 KT AIRBURST, 5 PSI RING") or by starting the window on p42's last sentence if it names the ring. Do not move the end.
2. s1: the earlier ring-size note in this file (rings are 18 px floor at wide scale, Fix 1 above) applies to the c5-t-20 and c5-t-5 frames inside this Short. Add "NOT TO SCALE" there.
3. s2: opens mid-flight ("The booster burns and climbs"). If the title band is not on screen at 0 s, check that it is, since the narration gives no setup.
