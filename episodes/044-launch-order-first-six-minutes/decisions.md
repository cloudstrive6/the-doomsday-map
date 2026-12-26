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

## Packager (2026-12-26)
- Titles (title.py, linted with the thumbnail text), top three of ten:
  1. 88: "What If the US Nuked North Korea With 1 Missile?" (shipped)
  2. 84: "What If the US Nuked North Korea? 1 Order, 0 Vetoes" (restates the thumbnail)
  3. 66: "What If the US Nuked North Korea? The Launch Order" (tied with others)
- Search queries: "what if the us nuked north korea"; "who can stop a nuclear launch"; "how long to launch a nuclear missile".
- Thumbnails, FALLBACK: `thumbimages 044` failed with Gemini HTTP 402 (prepayment credits depleted). Owner action needed. Do NOT run `thumbimages 044 --force`; prompts are kept as `gemini_prompt_unused`.
  A (launch, fire-night): 044-a.jpg is a PIL edit of the never-uploaded 001-c (second distant launch and tail fins painted out, sky cooled, cropped). B (control-room): copy of the never-uploaded 008-c. C (map): our engine.
- A checklist, packager's own score (thumbnail-reviewer not run): 17/20. Phone read 2, subject 2, words 2, pairing 2, curiosity 2, truth 1 (the missile is a generic drawing, not an exact Minuteman III; night sky for an evening-to-dawn order), distinct 2, versus competitors 1, light 2, fresh 1 ("NO VETO / NO RECALL" is new on A, but "NO ..." stake lines ran on 025 to 028).
- Shorts: s1 route (p31 to p34, 50 s), s2 question (p28 to p30, 47 s), s3 clock (p13 to p15, 43 s). No single-strike Short.

## Showrunner summary (2026-12-26): packaged
- Rounds: fact screener 3 (PASS); visual screener 3 on the long video, plus one verification of the last label fix on 2026-12-26 (PASS); thumbnail reviewer PASS after one fix round; Shorts screen 3 rounds (PASS).
- `pace:` lines left: 0. No `retention:` lines. 107 shots, 660.6 s.
- Thumbnail A checklist score: 17/20 ("NO VETO / NO RECALL", tag "5 MINUTES").
- Titles (lint): 88 "What If the US Nuked North Korea With 1 Missile?" (shipped); 84 "What If the US Nuked North Korea? 1 Order, 0 Vetoes"; 66 "What If the US Nuked North Korea? The Launch Order".
- Risks: Gemini image API returned HTTP 402 (prepaid credits depleted), so A and B reuse never-uploaded images from earlier episodes; A's missile is generic, not an exact Minuteman III; B is weak at phone size; the title cuts off on phones before "Missile". s1 and s2 run over 45 s. Cosmetic only: "A SECOND VOTE" moves and touches HELENA in s2; "MALMSTROM" sits slightly high on s3's first frame.
- Hard craft rules: no label collisions in 9:16 and on small-country maps; subject variety in the Montana silo shots.
