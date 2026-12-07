PASS

Round 4 (long video, after the global first-frame label change). `python -m studio shotlist` re-run: validate.txt is `ok` (no retention or pace lines), 142 shots, 659.17 s. Last spoken word "port." ends at 649.17 s, so the end slate runs exactly 10.0 s after it. Banner 3.8 to 6.8 s (3.0 s). Stills checked: 0.5 s, 3 s, 6 s, 7 s, 20 s, 100 s, 175 s, 214 s, 292.5 s, 326 s, 333 s, 600 s, 652 s.

1. 0.5 s (f00030): SIMULATION tag, T-03:20 clock, ISKANDER-M, WARSAW, RZESZOW-JASIONKA, BELARUS all inside the frame and unstacked. The opening has a subject on frame 0.
2. 3 s and 6 s: the SIMULATION banner appears at 3.8 s over the moving burst frame (checked at 6 s: "SIMULATION · NOT REAL EVENTS" plated, clear of the tag and the clock). The flash and fireball labels ("10 KT AIR BURST (SIMULATED)", "FIREBALL (NOT TO SCALE)") do not overlap.
3. 100 s (f06000): REAL DATA tag, RUNWAY label, source line and caption "November 2026." are separate, none clipped. The frame is sparse (one marker on a dark field); non-blocking, a city shot or a second label would help.
4. 214 s, 292.5 s, 600 s: the new first-frame labels (c3-aim, c3-pat PATRIOT BATTERY FAILS and OUR ASSUMPTION, c6 FOURTH CHANGE: READINESS) are readable, inside the frame, clear of the corner tag and clock.
5. 652 s: end slate keeps the half-empty layout with NEXT SCENARIO (Poseidon). Correct.
6. No regressions from the global label change found in these frames.

## Shorts

FAIL

Round 3. Checked: shorts.json, shotlist output (s1 40.9 s, s2 33.2 s, s3 41.5 s, all inside 30 to 60 s; starts on shot boundaries), words.json first and last sentences, and long-video stills at each start and end (f10476, f12438, f12498, f14958, f19980 and the earlier set). The engine does not render vertical Shorts stills, so the title band, subtitles and end pill were not seen.

Opening tally: 3 of 3 open on a labelled shot with a subject. s1 (292.3 s): RZESZOW-JASIONKA, PATRIOT BATTERY FAILS, OUR ASSUMPTION and the clock on a city view. s2 (174.6 s): "OUR MISSILE: 4 MINUTES" with the chevron at the Belarus border, RZESZOW-JASIONKA lower right, T-03:32 clock. s3 (208.3 s): ROAD-MOBILE LAUNCHER and TOWARD RZESZOW-JASIONKA. The empty openings of round 2 are fixed.

1. s1 end (333.2 s) cuts through the next sentence. words.json: "airport." ends 332.21 s, the next sentence starts "The" at 332.98 s and "only" runs 333.05 to 333.31 s. A window ending at 333.2 s plays "The on-" and the subtitle shows "The only". Fix (packager, shorts.json s1): set `end` to about 332.6 s (inside the 0.8 s pause after "The hub is gone as an airport."). The ending then lands on the payoff. If the shot boundary matters, the last frame is the post-burst map with RZESZOW-JASIONKA and T+04:20 (f19980).

Non-blocking notes:
- s1 first sentence "We also assume the hub's Patriot battery fails." says "the hub" and "also" with no antecedent, but the labelled frame (RZESZOW-JASIONKA) carries it. Passable.
- s2 ends at 207.6 s on "Putin said in twenty twenty-three that Russia had moved Iskander launchers to Belarus" with a REAL DATA tag after a SIMULATION open. It is a plausible answer to the route (launchers are in range), not a strict payoff. Acceptable; ending on the 294 km sentence would be tighter.
- s3 ends at 249.6 s on "about a quarter of Iskanders and Kinzhals together, up to October twenty twenty-five" over a Ukraine map. It answers the title's question. Fine.
- s1 last frame (f19980) is a plain map with one label after the burst afterglow; a near-empty frame. Ending slightly earlier (item 1) may land closer to the burst.

Send item 1 to the packager. After that single field change this Short passes; s2 and s3 pass as they are.
