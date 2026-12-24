# Decisions, episode 042

## Director (2026-12-24)

- Shot list: 111 shots, 677.46 s. `validate.txt` is clean: 0 retention lines, 0 pace lines.
- The shot count is above the 55 to 70 guide because of the 4 s and 6 s pace rules.
- No launch, flight path or aircraft is drawn. No plume is computed; only the simplified 1954 outlines (research C4).
- Bikini and Rongelap reef outlines are real OpenStreetMap geometry; the lagoon ellipses on them are simplified.
- `video/public/city/rotterdam.json` was refetched wider (115 km, detail 9 km) so the 36 km ring has map under it,
  then simplified from 36 MB to about 8 MB; one odd place name ("kazakshtan") was removed.

## Director, visual review round 1 fixes (2026-12-24)

- All 18 findings addressed in `shotlist.py`. 111 shots, 677.46 s; `validate.txt` is "ok" (0 retention, 0 pace lines).
- The Bikini reef rim is a simplified smooth band through the real island outlines and the shot point.
- The airstrip layer was removed from `video/public/city/bikini-atoll.json` (it drew as a stray white stroke).
- City shots on Rotterdam now drop base-map place names that would collide with our labels or be cut by the frame.
- Bar charts, the Rongelap timeline and multi-line text cards became large-type number or single-line cards.

## Director, visual review round 2 fixes (2026-12-24)

- All 4 blocking and 3 non-blocking findings addressed in `shotlist.py`; affected stills re-rendered and checked.
  111 shots, 677.46 s; `validate.txt` is "ok" (0 retention, 0 pace lines). Shot timings did not change.
- The split card's small sublines are fixed at 15 px in the engine, so that text moved into the two panel titles.

## Packager (2026-12-24)

- Title shipped: "What If a 15 Megaton Nuke Hit Rotterdam? Castle Bravo" (53 chars; title.py 94 alone, 98 with "THEY PLANNED FOR SIX", 84 with A and C, only for word count and the mobile cut). No `duplicate` finding.
- Top three by lint (98 each): "What If Castle Bravo's 15 Megaton Nuke Hit Rotterdam?", "What If a 15 Megaton Nuke Hit the Port of Rotterdam?" (both put Rotterdam past character 40), "What If Rotterdam Was Nuked With 15 Megatons?" (meets the rule, drops the search term "Castle Bravo"). Shipped the 94 for the search term and the place inside 40.
- Search queries: "what if a nuke hit rotterdam", "castle bravo simulation", "15 megaton nuclear bomb".
- Thumbnails, FALLBACK: `thumbimages 042` failed with Gemini HTTP 402 (prepayment credits depleted), fourth episode running. A (skyline-strike) is a PIL composite of the unused 025-c port and the fireball from 005-a; 005-a was 005's uploaded A, so the cloud has been seen on the channel. B (daylight-flash) is the never-uploaded 035-a. C is our engine map with the simplified 1954 outlines. Do not run `thumbimages 042 --force`. thumbnail-reviewer: PASS (A 17, B 16, C 17; thumb_review.md). thumbcheck ok.
- Shorts: s1 question (p33 to p35, is the centre safe, 44 s), s2 question (p04 to p06, planned 6 got 15, 45 s), s3 question (p39 to p41, who is downwind, 51 s, over the 45 s craft target). No single-strike Short: the cold-open window ended on a setup line, not a payoff. All three are `question`; there is no route or clock window.
- shotlist.py: one Shorts-only override (c6-bikini closer view, for s3's opening). Long video compared unchanged without the `short` key.

## Packager, Shorts fixes after the visual review (2026-12-24)

- Windows: s1 unchanged (44.3 s); s2 end 83.4 to 79.369 (40.7 s, ends on "six was the number to plan around"); s3 start 531.447 to 546.999 (35.0 s, opens on ground zero and the footprint). All three are now under 45 s.
- shotlist.py, Shorts-only `short` overrides (the c6-bikini one is gone with s3's old opening):
  - c1-pacific: Bikini marker and Bikini-centred globe from frame 0.
  - c5-centre, c5-inside, c5-burns: labels moved onto their dots or clear of each other and of the port; c5-inside and c5-burns reframed for the vertical cut.
  - c6 region shots in or before s3: no NETHERLANDS or GERMANY labels, no legend (under YouTube's overlay), "1954 FALLOUT OUTLINE" named on the map; footprint drawn from frame 0 of s3.
- Checked on Shorts stills. The long video's shot list is identical without the `short` keys. `package 042` re-run.
- Left as is: a thin dark band remains at the top and bottom of c5-burns (the city data ends there); filling it would push the 32 km ring off the frame.

## Showrunner summary (2026-12-24)

- Topic: idea 9 (named on 041's end slate). Next on the end slate: Hiroshima's bomb on a modern city (idea 10).
- Rounds per gate: research 1; scenario 1; script 2 (FAIL on 4 blocking items, then PASS); long-video visual 3 (18 findings, then 4, then 1) plus one narrow confirmation after round 3, which is one pass over the 3-round limit, for a single misplaced "SANTA FE" label; thumbnails PASS; Shorts: round 1 FAIL (7 blocking), one void re-run (run before the fixes were saved), round 2 FAIL (1 new item), narrow confirmation PASS.
- Narration 11.2 min, 1,545 words. `pace:` lines left: 0. `retention:` lines: 0.
- Thumbnail A checklist score: 17 of 20. Fallback composite, fireball already seen on 005. Gemini HTTP 402 for the fourth episode running: the account needs credits. Do not run `thumbimages --force`.
- Top three titles by lint (98 each): "What If Castle Bravo's 15 Megaton Nuke Hit Rotterdam?"; "What If a 15 Megaton Nuke Hit the Port of Rotterdam?"; "What If Rotterdam Was Nuked With 15 Megatons?". Shipped "What If a 15 Megaton Nuke Hit Rotterdam? Castle Bravo" (94) to keep the search term and the place inside 40 characters.
- Hard craft rules: pace (111 shots against the 55 to 70 guide); Shorts are all `question` type (no strike or route Short).
- Open minor points: thin dark bands at the edge of the s1 city map; three small label placement notes on s1 and s3; one hard edge in `open-quays` building detail.
- Risks: a hydrogen pipeline fire on the Maasvlakte on 2026-12-06 was under investigation for possible sabotage (research A27). The episode does not mention it, names no attacker and places ground zero in the Europoort area: re-check that news on upload day. The lithium-7 explanation is presented as contested.
