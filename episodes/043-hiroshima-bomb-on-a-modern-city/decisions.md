# 043 decisions

## Director (2026-12-25)
- pace: lines left: 0; retention: lines: 0; validate: ok. 119 shots, 655.5 s.
- Close city views are widened to 2.0 km or more (below that the roads print as white bands and the scale bar crosses the source footer).
- No launch, route or attacker drawn, including the 2017 Hokkaido and 2018 Hawaii history. No 20 psi ring. 300 kt appears as rings and bars only.
- 2007 study figures appear only on cards, never with engine rings. Modern OpenStreetMap streets are used for 1945 locations, stated in the footer.
- Near-still share is not measured until a full render.

## Director, visual fix round 1 (2026-12-25)
- All 11 findings of visual_review.md addressed in shotlist.py; no engine code changed. pace: 0, retention: 0, validate: ok.
- Fireball is traced as a 48-point outline wherever a shot has the fireball ring (CityMap does not draw a 0.18 km geoCircle).
- Chapter 06 clocks are HH:MM:SS per the review table; chapter 04 and 05 clocks shifted so they never run backwards.
- Size comparison ends at 23 km (not the suggested 20) so the 4.5 km ring stays clear of the caption.
- Item 11: qualifiers moved into bar titles, number-card labels and the stamp text; bar row and sub-line sizes are engine-set and unchanged.
- City cameras push in by up to 20% over a shot (PUSH in RegionMap), so ring shots are keyed wider than the rings need.

## Packager (2026-12-25)
- Search queries: "what if a nuke hit hiroshima today", "hiroshima bomb on modern city", "hiroshima 1945 vs today".
- Titles, top three by title.py (all miss only the 40-character mobile preview check):
  1. 98: "What If a 1945-Size Nuke Hit Hiroshima Today?" (not shipped: reads awkwardly)
  2. 94: "What If a Nuke Hit Hiroshima Today? 1945 vs Now" (shipped)
  3. 94: "What One 1945 Nuke Would Do to Modern Hiroshima"
- Gemini thumbnails failed with HTTP 402 (prepayment credits depleted). The stock map and card fallbacks were unusable (no city coastline, black card failing the gate), so all three backgrounds were drawn with PIL from video/public/city/hiroshima.json (OpenStreetMap) and the engine radii (1.67 and 4.52 km at 15 kt, 4.53 km at 300 kt, 0.18 km fireball; the soft yellow glow on A is decoration). Images: video/public/thumbs/043-{a,b,c}.jpg. The intended Gemini prompt for A is kept in thumbs.json as `gemini_prompt_unused`.
- A: "4.5 KM / OF GLASS / NO WARNING", concept map, palette map. title.py with the shipped title: 84 (word count only, no duplicate). B: "15 KILOTONS / NEW CITY" (aftermath, ash), 98. C: "NOT 20X / AS FAR" (scale, daylight), 98.
- A checklist, packager's own score (the thumbnail-reviewer has not run): 15/20. 2 phone read, 2 subject, 2 words, 2 pairing, 1 curiosity, 2 truth, 1 distinct (all three are street maps), 1 versus competitors, 1 light (bright, not orange on blue), 1 fresh.
- thumbcheck: A, B and C pass every measured gate. It reports FAIL on one variety line: A repeats 041's concept (map). Kept on purpose: the other honest fallbacks failed the brightness gate. To clear it, top up Gemini credits and regenerate A.
- Shorts: s1 question (15 vs 300 kt), s2 question (where to hide), s3 clock (when can help come). No single-strike Short. The casualty-study paragraph is excluded.

## Thumbnail review (2026-12-25)
- PASS after one round (thumb_review.md). A is now a code-drawn window view with the flash (daylight-flash, daylight), B the former A map, C a two-dome size comparison. This replaces the packager's notes on A, B and C above.

## Director, Shorts fix (2026-12-25)
- Shorts review items 1 to 9 addressed with per-shot `short` overrides at the end of shotlist.py; s3 moved to 544.034 to 576.773 (p44 and p45). Long-video shot list unchanged apart from the `short` keys.
- Also shortened the s2 and s3 card labels that reached the frame edges. validate: ok. Shorts stills checked by the director; not yet re-reviewed by the visual screener.
- metadata.json: the thumbnail sentence now says the pictures are drawn by our own code (narration stays marked AI).

## Showrunner summary (2026-12-25)
- Gate rounds: fact screener 2 (round 1 FAIL, six issues); visual screener long video 3 (PASS); thumbnail review 1 fix round (PASS); Shorts 2 (PASS).
- pace: lines left: 0. retention: lines: 0.
- Thumbnail A checklist: 19/20 (reviewer). Top titles (title.py): 98 "What If a 1945-Size Nuke Hit Hiroshima Today?", 94 "What If a Nuke Hit Hiroshima Today? 1945 vs Now" (shipped), 94 "What One 1945 Nuke Would Do to Modern Hiroshima".
- Risks: Gemini image credits are depleted (HTTP 402), so all thumbnails are code-drawn and look flatter than usual. Sensitive subject (real city, real victims): no attacker, no toll of our own; the only casualty estimate is the 2007 City of Hiroshima study, cited with its assumptions. Near-still share is unmeasured until render. Small number-card sub-lines in Shorts s2 and s3 are hard to read on a phone.
- Hard craft rules: shot rhythm (119 shots needed), rule 17a variety without the image model.
