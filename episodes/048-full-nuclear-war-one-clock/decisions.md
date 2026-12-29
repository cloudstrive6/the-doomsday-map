## Director, 2026-12-29 (shot list)

- 129 shots, 703.4 s. Over the 55 to 70 guide, so that map shots stay short and something new arrives every 4 s (to 90 s) and 6 s (after).
- `retention:` lines 0, `pace:` lines 0.
- Clock: the cold open shows the Washington local time (18:52). The T+ clock starts at minute zero (p14) and only moves forward. It is off in the chapter 05 replay of Washington (minute 52) and on study cards. Where the narration looks back (p23 Ile Longue, p26 Minot departure), the clock holds or runs slightly off the spoken minute rather than rewinding.
- Silo dots and plume shapes are illustrative and labelled so.
- New map data: `video/public/city/minot.json` and `video/public/city/washington-wide.json` (the latter is about 18 MB and is used by Short 2 and the wide Washington shots).

## Director, 2026-12-29 (visual review round 1 fixes)

- 136 shots, 702.48 s. `retention:` 0, `pace:` 0, hooks OK. The end slate runs 10 s after the last word ("warning", 692.48 s).
- All review findings addressed in shotlist.py. Time and event notes that belong to no place are now globe captions.
- The 1983 maps no longer colour Poland as NATO; East Germany is a Soviet-side zone, and its unit dots are labelled as illustrative positions.
- hooks.json: Short 1 first title line is now "LONDON HIT BEFORE D.C." (one line at 9:16). shorts.json must use the same title.
- Short framings are `short` overrides in shotlist.py; checked with temporary Short stills.

## Packager, 2026-12-29

- Title shipped: "What If Russia Nuked London Before Washington?" (lint 80; 46 characters; place and nuke in the first 40; the London-first twist, same as Short 1). Higher lint scores not shipped: "What If Russia Nuked Washington? One Clock, 83 Minutes" (94), "What If Russia Nuked London? The 35-Minute Clock" (94). Third: "What If a Nuclear War Hit London Before D.C.?" (84). Ten linted.
- Search queries: "what if russia nuked london", "what if russia nuked washington", "full nuclear war minute by minute".
- Thumbnails: A launch (dawn-gold) "450 SILOS / ALREADY EMPTY / WARHEADS INBOUND"; B engine map "11 MINUTES / FROM SEA" (Barents Sea flights to Europe, from launch); C control-room (radar-green) "ONE BLIP / OR HUNDREDS?". Previous A concepts were orbit (046) and skyline-strike (047). No duplicate finding; title.py flags A as 6 words (its three-word ceiling; the channel limit is seven). Gemini images worked on this episode. thumbcheck ok; thumbnail-reviewer not yet run.
- "450 silos" (A8: 400 missiles in 450 silos) is shown empty as the simulation's launch at minute 46, on one former launch officer's timeline.
- Shorts are the hooks.json passages: s1 302.479 to 348.9 (46 s), s2 506.137 to 547.6, s3 362.968 to 407.1. No chapter card inside a window.

## Showrunner summary (2026-12-29)
- Topic: idea 4 (full nuclear war, rebuilt on one clock). Idea 2 (Ukraine fallout) stays held until 035 reads at 7 days on 2026-12-30. The end slate names idea 5 (a Baltic capital, first ten minutes); if the next run takes idea 2 first, the slate's promise comes one episode later.
- Rounds per gate: fact screener 2 (round 1 FAIL, 11 issues; a first round 2 launch ran before the revision was saved and did nothing). Visual screener long video 3 (rounds 1 and 2 FAIL, round 3 PASS). Shorts check 2 (round 1 FAIL, then PASS). Thumbnail reviewer PASS.
- After narration, one change to script.md: the ref "[ideas.md]" was not stripped and was read aloud; the ref was removed and the line re-narrated and re-aligned. Spoken words are otherwise unchanged. Writers should use letter-number refs only.
- pace: lines left: 0. retention: lines: 0. Hook plan: ON, check OK.
- Thumbnail checklist score of A: 17/20 ("450 SILOS / EMPTY YET?", tag "WARHEADS INBOUND"). This replaces the packager note above.
- Top three titles (lint): 94 "What If Russia Nuked Washington? One Clock, 83 Minutes", 94 "What If Russia Nuked London? The 35-Minute Clock", 84 "What If a Nuclear War Hit London Before D.C.?". Shipped: "What If Russia Nuked London Before Washington?" (80), for the London-first twist.
- Hard craft rules to meet: the 4 s and 6 s pacing over wide maps (136 shots); readable labels in vertical framings; a clock that only moves forward while the script looks back.
- Risks: news framing (Finland and Poland missile and drone incidents from 2026-12-23 to 12-28; re-check on upload day). Britain's and France's launches rest on a labelled earlier readiness raise. Short 1 is 46 s, just over the 30 to 45 s guide. video/public/city/washington-wide.json is 18 MB.
