# Episode 045 decisions

## Director (2026-12-27)
- 148 shots, 719.0 s (above the 55 to 70 guide, to meet the pace rule). `pace:` lines left: 0. No `retention:` lines; validate ok.
- Clocks: wall clocks 18:24 and 18:20 in the cold open (static). Chapter 04: T+ since first launch, set to each spoken minute and ticking in real seconds, never faster than the narration. Lahore rings carry a static "minute 24".
- Colours: India amber, Pakistan teal. The year-2 calorie map is red because the narration says so, with a legend.
- Famine and climate figures carry the study on screen. The only direct-death figure is Xia et al.'s 52 million, attributed. No toll of our own.
- City rings carry engine names and radii (the engine appends the km).
- End slate "Kashmir in 72 hours", no date, `drift` on.
- Checked on stills only, no full render. The 9:16 crop was not rendered (no shorts.json yet).
- For Shorts: a few globe labels sit near the sides of the frame (open-harvests, c1-reach, c2-nosummer, c3-outside); check them if a window uses those shots.

## Director, visual review round 1 fixes (2026-12-27)
- All 14 findings addressed. Sentence-like map markers and labels moved to captions throughout; markers now sit on places or sim sites (a few ring notes remain on the Lahore rings).
- Engine: `CityMap.tsx` draws rings under 0.5 km as plain circles (d3 dropped the 0.18 km fireball).
- c5-18: the scenario has one aim point for the 17 Lahore warheads, so no dots were invented; the phrase is a caption over the engine rings.
- 148 shots, 0 `pace:` and 0 `retention:` lines, end slate 10 s. Checked on stills only.
