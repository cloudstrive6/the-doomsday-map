# Episode 044 decisions

## Director (2026-12-25)
Shot list: 101 shots, 660.6 s (above the 55 to 70 guide, in line with recent episodes, to meet the pace rule). `pace:` lines left: 0; no `retention:` lines.
Clocks: wall clocks in the cold open flashback, then T+ since the order (order T+00:00 = 04:55 Washington, silo T+05:00, burst T+31:18 = 19:26 North Korea).
Silo field dots, launch control centres and the airborne post are invented positions, labelled on screen or in the footer as simulated or invented.

## Director fixes after visual review round 1 (2026-12-25)
All 16 findings of visual_review.md addressed. Now 107 shots, 660.6 s; `validate.txt` ok, 0 `pace:` and 0 `retention:` lines.
- Engine: new optional city-shot field `roadTone` (video/src/scene.ts, components/CityMap.tsx), default 1 so other episodes are unchanged; lifts the sparse Sangnam-ni map (2.2) and quiets the Washington streets (0.55).
- Montana views show the blue US fill and the state outline (`montana.json`, from us-atlas); several repeats became stamps, a timeline, radar cards or globe views.

## Showrunner (2026-12-25): stopped at shotlisted
- Fact screener: 3 rounds, PASS. Visual screener: 3 of 3 rounds used, round 3 FAIL on one item only (c3-target "CHINA" label drawn over North Korea).
- After round 3 the showrunner moved that label (shotlist.py, off(GZ, -100, 125)), rebuilt (validate ok, 107 shots, 660.6 s) and rendered three stills that show it on the China side. The visual screener has NOT verified this fix.
- Not marked visual_approved. Next run: screen that shot, then packaging (step 6). Narration needs re-generating first (narrate, align).

## Showrunner (2026-12-26): visual_approved
- Narration regenerated (1,561 words, 10.9 min). The visual screener verified the round 3 label fix on c3-target: PASS. Two optional cosmetic label notes were left as they are (CHINA plate corner touches the border for the first 3 s; MOUNTAIN VALLEY crosses the east coast).
