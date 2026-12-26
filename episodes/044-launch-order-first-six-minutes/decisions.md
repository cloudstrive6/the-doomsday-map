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

## Director (2026-12-26): final gate hold 1 fixes
- P0 clock: anchor added at S("p32"), so the launch runs in real time (T+05:01 lid, T+05:07 climb, T+05:11 "nobody can bring it back"). Clock now first appears at T+00:00 on "minute zero" (new globe shot c4-minute0).
- Shorts: 9:16 source plate lowered (Cards.tsx, vertical only); c4-keys, c4-refuse and c2-radar are maps in the vertical cut.
- Labels: Petrov and "NO LAUNCH" sit on Moscow; rings say "radius".
- Holds and variety: "0" card about 2 s; end slate has a soft moving light band (new optional `drift`, layout unchanged); c1-badlegal, c1-limit and c1-howfast are maps.
- 108 shots, 660.6 s; validate ok, 0 pace and 0 retention lines. No full render yet.

## Showrunner (2026-12-26): re-packaged after hold 1 of 2
- Final gate held the render (P0: order clock ran fast at the silo launch). All 5 findings of review_final.md were fixed, plus the holds over 4 s listed in qc.json. Engine: vertical source plate moved lower (Cards.tsx); optional end slate `drift` band (scene.ts, Cards.tsx).
- Visual screener after the hold: round 1 FAIL (two Shorts labels pinned to the frame edge), round 2 PASS. s3 end trimmed by one frame (173.0 to 172.993) to drop a blank last frame; validate ok, not re-rendered as a still.
- `pace:` lines left: 0. No `retention:` lines. 108 shots, 660.6 s. Shorts: s1 57.2 s, s2 47.4 s, s3 42.6 s.
- Metadata and thumbnails unchanged: thumbnail A checklist 17/20; title lint scores 88, 84, 66 (listed above). Gemini image credits are still the owner's to top up.
- Risks: a second hold drops the episode. The hold fixes were checked on stills only, not a full render. Hard craft rules: no misplaced labels in 9:16, subject variety in the silo shots.
