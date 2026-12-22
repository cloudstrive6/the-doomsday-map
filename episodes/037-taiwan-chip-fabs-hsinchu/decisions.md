# Decisions 037 (2026-12-22)

- Director: 124 shots, 691.8 s. `pace:` lines left: 0. `retention:` lines: 0. No fallout plume; no scenario date on screen.
- The end slate starts on the spoken next-scenario line (675.8 s) and runs 10 s past the last word (16 s on screen).
- Engine limit: city rings under about 0.2 km radius are not drawn (d3 circle precision), so the 0.14 km fireball is shown with the flash glow on the word "fireball".
- Director, after visual screen round 1: 127 shots, 691.8 s, `pace:` 0, `retention:` 0, end slate tail 10 s. Findings 1 to 13 addressed. City shots gained two optional fields, `sites` (dots) and `outlines` (the traced reservoir); shots without them render as before. `mid` in c5-campus now keys on the only spoken "park" in p35 (the old second-hit lookup no longer matched words.json).
- 2026-12-22 director: visual round 2 fixes (14 to 19) plus a pass over stills of every shot; 0 pace lines left, 0 retention lines, end slate tail 10 s.

## Packaging (2026-12-22)

- Title shipped: "What a Nuke Would Do to Hsinchu, Taiwan's Chip City". "One" was changed to "a" because the lint flagged it as a duplicate of the thumbnail ("ONE ISLAND", "ONE WARHEAD"). Before pairing, the top three by score were "One Nuke on Hsinchu, Taiwan: What Happens to Your Phone?" 80, "What If a Nuke Hit TSMC? Taiwan's Chip City, Simulated" 80, and a tie at 76 including this form; the two 80s were passed over because the first promises phones more than the video shows and the second suggests TSMC is the named target.
- Search queries: "what if china attacks taiwan", "what if taiwan stops making chips", "what would a nuclear bomb do to taiwan".
- Thumbnails: A map (map palette; previous two A concepts were launch and daylight-flash), text right; B witness (fire-night); C aftermath (ash). "62%" is one Bloomberg Economics estimate of the most advanced logic chips (research A13), shown on the c1 bars card; the description attributes it. A's burst glow is an icon, far wider than the engine rings (no scale bar).
- Shorts: s1 question (day after), s2 clock (launch to burst), s3 strike (rings, opens on the chapter card with no flash in its first 3 s: the paragraph with the flash starts inside an earlier shot). s2 ends on the burst with two rings briefly visible; s3 is the ring sequence. s1's first sentence relies on the title band to name chips.
- 2026-12-22 director, Shorts round 1 (S1 to S6): engine fix in studio/shorts.py. When a chapter card is dropped and the next shot is stretched back to 0, that shot's internal times (camera keys, labels, cities, sites, rings, zones, markers, ships, lines, arcs, flashes, burst, plume, flashT) are now shifted by the card's length. City labels gained an optional `until` (CityMap.tsx, scene.ts). The other fixes are `short` overrides; c5-tsmc also fades 'INSIDE THE 5 PSI RING' out before the end pill. A running `clock` on a stretched shot would still start early (none here: clockRate 0). Long video unchanged apart from the `short` keys; 0 pace lines, 0 retention lines, end slate tail 10 s.

## Showrunner summary (2026-12-22)

- Rounds per gate: research 1, scenario 1, script 2 (FAIL on 7 items, then PASS; two small wording fixes and the year of the Texas cut added by the showrunner afterwards), long-video visual 3 (13 findings, then 3, then PASS), thumbnails: PASS after 2 fix rounds, Shorts 3 (6 findings, then 1, then PASS).
- `pace:` lines left: 0. `retention:` lines: 0. Narration 11.4 min, 1,579 words.
- Engine changes: city shots gained `sites`, `outlines` and label `until` (video/src); studio/shorts.py now shifts first-shot timings when a chapter card is dropped.
- Thumbnail A checklist score: 17 of 20 (62% is one Bloomberg Economics estimate, credited in the description, never spoken as 62%).
- Titles by lint score: "One Nuke on Hsinchu, Taiwan: What Happens to Your Phone?" 80, "What If a Nuke Hit TSMC? Taiwan's Chip City, Simulated" 80, shipped "What a Nuke Would Do to Hsinchu, Taiwan's Chip City" 76 (the 80s overpromise).
- Risks: 8 kt DF-17 aim point is an assumption; world shortage rests on assumed island-wide stoppage (said in the script); re-check Taiwan news on upload day.
- Hard craft rules: flash inside 8 s with a spoken disclaimer by 10 s; 127 shots against the director's 55 to 70 guide, chosen to meet the pace rule.
