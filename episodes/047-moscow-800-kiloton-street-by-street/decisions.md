## Director pass (2026-12-28)
- 114 shots, 697.5 s (end slate 10 s after the last word, plus the final pause). validate.txt: ok. retention: lines 0; pace: lines left: 0.
- Ring roads and metro lines are OpenStreetMap geometry (geo.json, Overpass API, ODbL). New street map video/public/city/moscow-wide.json (130 km) for the interceptor sites, radar and airports.
- The s2 flash starts 0.45 s before its shot so the Short does not open on a white frame. Sound plan: radar at the s1 hook, boom at the s2 hook, music drop at the s3 hook.
- No water or power site is drawn. The plume is labelled illustrative (wind toward the east-northeast, our assumption).

## Director fixes after visual screen round 1 (2026-12-28)
- 1 Clocks: every T clock is now chained (never runs backwards): a shot starts where the last stopped and ticks no faster than real time toward the next written time. o-fires carries on from o-earlier. Short 2 counts from T+00:00.
- 2 Map edges: main cause was the engine painting a city base sized by width only, so north or south pans ran off it. City shots now set `view` to cover all camera keys. moscow-wide.json refetched larger (190 km, centre 55.84).
- 3 Short 1: 9:16 `short` overrides on its map shots (brighter tone, bigger site discs, all five present at frame 0, fewer labels). Shorts 2 and 3 use a slightly brighter tone.
- 4 Plume removed: a short stroke-only wind arrow, "WIND WE ASSUMED". 5 Help lines and origin cities deleted; c6-help merged into the c6-country globe as captions.
- 6 "Outside this blast's rings" moved outside the 17 km ring; c5-past widened. 7 c1-10kt frames both named sites. 8 "This one is real" marker deleted.
- 9 Phrase labels on globes are now captions (also the other floating phrase dots); "a few large plants" is a caption. 10 "The rest" is a caption, so no collision.
- 11 1961: no location claimed (research B4 names none): globe of the former USSR with Moscow and captions. 12 c2-petrov and c1-radar widened.
- 13 Garden Ring label moved off the glow. 14 The day card is cut at "unless", then a city shot. 15 No change.
- Also: site framings widened so dots are not cut; labels moved off site markers.
- 130 shots; validate.txt ok: retention: lines 0, pace: lines 0.

## Packager (2026-12-28)
- Search queries: "what would a nuclear bomb do to moscow"; "what if a nuke hit moscow"; "moscow missile defense nuclear".
- Titles (title.py with the A text), top three of ten: 100 "What If an 800 kt Nuke Hit Moscow?" (shipped); 84 "What If a Nuke Hit Moscow? 68 Missiles Guard It"; 84 "What If One Nuke Got Through to Moscow?". The only finding on the shipped one is thumb-length (6 words; our rule allows 7). No duplicate finding.
- Thumbnails, FALLBACK: `thumbimages 047` failed with Gemini HTTP 402 (prepayment credits depleted). Owner action: top up credits. Do NOT run `thumbimages 047 --force`.
  A (map, our engine): rings, ring roads and metro lines from geo.json, "17 KM / FROM KREMLIN / GLASS SHATTERS". 045 A was aftermath/daylight, 046 A orbit/fire-night. Glow 10.3%.
  B (launch, fire-night): never-uploaded 040-d, "ONE WARHEAD / GETS THROUGH". C (control-room, radar-green): never-uploaded 038-b, "68 INTERCEPTORS / STOP TWO?".
  thumbcheck ok. thumbnail-reviewer not yet run.
- Shorts are the hooks.json passages, none across a chapter card: s1 question 66.648 to 106.8 (40 s), s2 strike 386.328 to 431.05 (45 s), s3 question 564.042 to 595.6 (32 s).
- Upload day: re-check the news (research.md framing check).

## Showrunner summary (2026-12-28)
- Topic: idea 3 (Moscow). Idea 2 (Ukraine fallout) is held until 035 reads at 7 days on 2026-12-30. End slate names idea 4 (full nuclear war, minute by minute).
- Rounds per gate: fact screener 2 (round 1 FAIL, 7 issues); visual screener long video 2 (round 1 FAIL); Shorts check 2 (one wrong ring-road label, then PASS); thumbnail reviewer PASS (A 17/20, B and C 16/20). The thumbnail reviewer's final numbers replace the packager notes above: A glow is 30.4% and C reads "68 INTERCEPTORS / ENOUGH?".
- pace: lines left: 0. retention: lines: 0. Hook plan: ON, check OK.
- Thumbnail checklist score of A: 17/20 (engine map).
- Top three titles (lint): 100 "What If an 800 kt Nuke Hit Moscow?" (shipped); 84 "What If a Nuke Hit Moscow? 68 Missiles Guard It"; 84 "What If One Nuke Got Through to Moscow?".
- Risks: Moscow is a live wartime target in real news, so the framing stays hypothetical (re-check news before upload; holiday ceasefires reported 2026-12-31 to 2027-01-02 and 2027-01-06 to 2027-01-08). Gemini image credits are depleted (HTTP 402), so no photoreal thumbnail; owner should top up. In Short 2 the building detail has a visible edge (non-blocking).
- Hard craft rules to meet: a clock that never runs backwards while following story times; map coverage on wide pans (CityMap sizes its base by width only, worth an engine fix); something new every 4 to 6 s on a single-city map.

## Director fixes after final-gate hold (2026-12-29)
- 1 (P0, air burst): script p32 now says "The Kremlin sits directly below it, and we would expect it to be destroyed." (only script change); research.md section C fireball row no longer claims vaporisation; label is "KREMLIN: DIRECTLY BELOW" (white); the camera key that waited on "everything" now waits on "Kremlin". Re-narrated and re-aligned (script_review.md predates this sentence; the wording is the final screener's own suggestion).
- 2 (number cards count up): no change, both reach the right value; engine behaviour.
- 3 (1961 test range not marked): no change, research B4 gives no location, so none is claimed.
- 4 (Short s1 near static): every s1 map shot now has its own vertical framing (full ring, north site, west pair, east pair, ring, radar close-up).
- Rubric, thin labels: "About 48 km north-east" and "Our one warhead must pass this ring" are now captions.
- Rubric, run of similar dark maps: brighter road tone on several, west, east and north close framings in the long video.
- Shorts windows: s1 66.648 to 106.8 (40.2 s), s2 386.328 to 431.411 (45.1 s), s3 564.77 to 595.981 (31.2 s). No chapter card inside any; hooks check OK.
- 131 shots, 698.2 s, end slate 10 s after the last word; validate.txt ok: retention: lines 0, pace: lines 0.

## Showrunner: final-gate hold 1 of 2 fixed (2026-12-29)
- P0: "the Kremlin vaporised" did not fit an air burst. Sentence, research row and label corrected, paragraph re-narrated and re-aligned. Fact recheck PASS; visual recheck PASS (1 round), findings 1 and 4 fixed, 2 and 3 accepted as minor.
- Shorts: s1 40.2 s, s2 45.1 s, s3 31.2 s. 131 shots, 698.2 s. pace: lines left: 0. retention: lines: 0. Hook check OK.
- Title, description and thumbnail specs unchanged. Thumbnail A checklist 17/20; top titles (lint): 100 "What If an 800 kt Nuke Hit Moscow?", 84 "What If a Nuke Hit Moscow? 68 Missiles Guard It", 84 "What If One Nuke Got Through to Moscow?". thumbcheck ok.
- Non-blocking, left as is (visual_review.md): a site marker under the corner tag near 143 to 146 s; Sofrino marker behind the Short 1 title band; Short 2 label near the button column.
- Hard craft rule: map readability for small labels on large dark maps.
- News re-check 2026-12-29 (one search): no event seen that changes the hypothetical framing; holiday truces and strikes on Ukraine are in the news.
