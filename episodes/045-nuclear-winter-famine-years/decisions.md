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

## Packager (2026-12-27)
- Search queries: "what if india and pakistan had a nuclear war"; "would nuclear war cause famine"; "nuclear winter".
- Titles (title.py, linted with the thumbnail A text), top three of ten:
  1. 84: "What If India and Pakistan Went Nuclear? 2 Years Later" (shipped)
  2. 84: "What If Pakistan and India Went Nuclear? Year 2"
  3. 70: "What If India and Pakistan Went Nuclear? Who Starves?" (tied with others)
  All three miss the 40-character preview and the 3-word thumbnail check; "India", "Pakistan" and "Nuclear" are inside the first 40.
- Thumbnails, FALLBACK: `thumbimages 045` failed once (Gemini, no images written). Not forced or retried. Owner action: top up credits.
  A (map, map): our engine, strike arcs from the simulated sites, "926 MILLION / WITHOUT FOOD / ONE STUDY'S MODEL". title.py 84, no duplicate.
  B (aftermath, ash): never-uploaded 025-c (closed port) with its pale rectangle painted out, saved as 045-b.jpg. "EXPORTS / STOP / ONE STUDY ASSUMES". 84.
  C (witness, dawn-gold): unused 006-witness.jpg. "250 WARHEADS / 53 MINUTES". 98.
  Previous A's: 043 daylight-flash/daylight, 044 launch/fire-night. thumbcheck: ok (all three). thumbnail-reviewer not run.
- Shorts: s1 route (p23 to p27, 47 s), s2 strike (p37 to p39, 44 s, flash at 2.0 s), s3 question (p48 to p50, 37 s). The chapter cards at the start of s1 and s2 are dropped in the vertical cut.
  Weak points: s1 opens on "minute zero" and ends on "the flash from our opening".
- 9:16 stills of all three checked by the packager: labels inside the frame; number-card sub-lines in s3 are small. Not screened.

## Showrunner summary (2026-12-27): packaged
- Rounds: fact screener 2 (round 1 FAIL with 8 issues, round 2 PASS); visual screener on the long video 3 (PASS; round 3 was one label on c2-fast, fixed by the showrunner); thumbnail reviewer PASS after 2 rounds; Shorts screen 2 rounds (PASS).
- `pace:` lines left: 0. No `retention:` lines. 148 shots, 719.0 s.
- Thumbnail A checklist score: 18/20. After that review the showrunner changed the A tag from "EXPORTS STOP" to "IF EXPORTS STOP" so the study's assumption reads as a condition; thumbcheck ok, the reviewer's score was not re-run.
- Short s1 was replaced after packaging with a 1983 history window (the route window could not meet 30 to 45 s with a clean opening and ending). The older s1 packager note above is superseded.
- Titles (lint): 84 "What If India and Pakistan Went Nuclear? 2 Years Later" (shipped); 84 "What If Pakistan and India Went Nuclear? Year 2"; 70 "What If India and Pakistan Went Nuclear? Who Starves?".
- Risks: Gemini image generation failed again (credits; owner action), so A is code-drawn and flat; the A line "926 MILLION WITHOUT FOOD" is one study's modelled figure, attributed in the description and video, not on the thumbnail; near-still share is unmeasured until render (stills only); s1 is a history Short; s3 legends sit low under YouTube's overlay and number-card source lines are small on a phone; engine change in CityMap.tsx (rings under 0.5 km now draw).
- Hard craft rules: labels on small-country and 9:16 views; pace rule needed 148 shots; rule 17a variety without the image model.
