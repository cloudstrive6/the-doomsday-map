# Decisions, episode 041

- Director: 114 shots, 726.6 s; `pace:` lines left: 0, `retention:` lines: 0.

## Visual screen round 1 fixes (numbers as in visual_review.md)

1. c1-layers: ships on screen from the start of the shot, "AEGIS: SM-3" label on the word; AEGIS ships moved south (36.9 and 37.3 N, lower than suggested so they stay in frame after the drift); last key [133.2, 35.0], 1500 km, so the Sasebo ring shows.
2. c4-japanwave: last key [131.6, 34.7], 900 km.
3. c4-nobody: centre [131.8, 34.9], 600 to 540 km; muted ring at the interception point, label below it.
4. c6-japan: "SASEBO NUCLEAR: STOPPED" at [129.0, 33.7].
5. c6-treaty: "THE COMMON DANGER" marker removed.
6. c6-2029: one US marker; the other two are dot-less labels over the Pacific.
7. c5-city: keys widened to 26 km and centred 5 km west, 2 km north (the city data ends 7.8 km east of ground zero); "BUSAN IS NOT DESTROYED" 3 km south. Both site dots draw.
8. c3-strikes: both labels moved as suggested.
9. c3-nodong: range is now a label at [138.0, 32.0] on "longer"; the ring is unlabelled.
10. c1-korea: PATRIOT, CHEONGUNG-II and the low-missiles label moved as suggested.
11. c1-two: two explicit one-missile, two-interceptor pairs (`duel`), separated at the hit, held with ring markers and labelled; about 300 km view.
12. c4-study: three of the same pairs, size 18 interceptors, ring markers at the hits.
13. c1-shots: "BUSAN" label; missiles and separated interceptors still in flight at the end.
14. c6-250 ends 2 s early; c6-front runs 2 s.
15. c6-wait: site names with the counts, and BUSAN.
16. c3-decides: 700 to 500 km.
17. open-which: camera 0.8 degrees north.
18. c1-dec9: "PYONGYANG AREA" is a label south of the launch point.
- `pace:` lines 0, `retention:` lines 0 after the fixes.

## 2026-12-24 packager

- Title shipped: "What If North Korea Nuked Busan Past 240 Interceptors?" (54 chars; title.py 98 alone, 100 with each thumbnail). The only finding is the mobile cut, which keeps "North Korea Nuked Busan".
- Top three by lint: that title 98; "What If North Korea Hid 3 Nukes in 112 Missiles?" 98; "What If North Korea Nuked Busan in a 112-Missile Salvo?" 98.
- Search queries: "what if north korea nuked south korea", "can japan stop north korean missiles", "south korea missile defense".
- Thumbnails, FALLBACK: Gemini returned HTTP 402 (credits depleted), third episode running. A map "112 INBOUND / 2 THROUGH" (our engine, strike lines are schematic). B control-room "REAL OR / A DECOY?" (041-b.jpg, a copy of the never-uploaded 038-b). C launch "68 FIRED / THEN 44" (041-c.jpg, a crop and colour lift of 008-b). Do NOT run `thumbimages 041 --force`: the prompts do not describe the reused pictures. thumbcheck: ok. thumbnail-reviewer: PASS (thumb_review.md).
- "110 STOPPED / NOT ENOUGH" was dropped as too close to a competitor's "2 STOPPED 3 DIDN'T".
- Shorts (after the visual screen, numbers as in visual_review.md): s1 clock (p41 to p45, 44.0 s, "SEOUL HOLDS / BUSAN RUNS SHORT"), s2 route (p32 to p34, 34.0 s, "48 MISSILES / SEOUL TO BUSAN"), s3 question (p35 to p37, 36.9 s). No single-strike Short: in p46 the flash lands about 8 s in, past the 3 s limit, and moving it in the picture alone would part it from the boom.
- Shorts-only overrides in shotlist.py: c4-leak, c4-even and c4-generous cards become maps (s3); c4-seoul2 has its missiles in flight at frame 0 (s1, to differ from s2).
- Long video: the only change is "1 CONVENTIONAL HITS" to "1 CONVENTIONAL HIT" (c4-humph). c4-left checked: IWAKUNI label sits at its marker, no change.

## Showrunner summary (2026-12-24)

- Topic: idea 8 (040's end slate named it). Next on the end slate: Castle Bravo (idea 9).
- Rounds per gate: research 1, scenario 1, script 2 (FAIL on 2 blocking items and 1 more fix, then PASS), long-video visual 2 (18 findings, then PASS), thumbnails PASS after 2 fix rounds, Shorts 2 (6 findings, then PASS). Narration 12.0 min, 1,530 words.
- `pace:` lines left: 0. `retention:` lines: 0.
- Thumbnail A checklist score: 17 of 20 (engine map; strike lines schematic). No new images: Gemini HTTP 402, third episode running, owner action needed. Do not run `thumbimages --force`.
- Top three titles by lint: "What If North Korea Nuked Busan Past 240 Interceptors?" 98 (shipped); "What If North Korea Hid 3 Nukes in 112 Missiles?" 98; "What If North Korea Nuked Busan in a 112-Missile Salvo?" 98.
- Hard craft rules: pace (114 shots against the 55 to 70 guide); real data and history before the trigger run about 170 s (target about 160); no single-strike Short; no new thumbnail images.
- Open minor points, not blocking: s2 shows no missiles for about 3 s; s3 subtitles mix "nine in ten" and "9 times in ten"; Shorts legend sits under YouTube's bottom overlay.
- Risks: interceptor counts, salvo size, decoys, target, 10 kt yield and timing are simulation choices; several real figures are single-source or search-result only and are attributed or softened. North Korea launched missiles in December 2026: re-check the news on upload day.
