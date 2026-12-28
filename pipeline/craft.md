# Craft guide (read on every episode)

From the orchestrated quality pass of 2026-11-10: four specialist reviews (retention, packaging, Shorts, map visuals),
each following its skill in `.claude/skills/`, and an independent scored review. The owner's playbook is
`doomsday-daily-episode` in the Bryce-Brain vault. Where this guide and `CLAUDE.md` differ, `CLAUDE.md` wins (its
editorial rules are hard). Episode 005 scored a mean of 2.3 of 5 on the rubric before these changes.

## Targets (judged on episodes 004 onward, 7 and 28 days after publish; `data/scorecard.md` is rebuilt daily)

| # | Criterion | Target | Baseline (2026-11-10) |
|---|---|---|---|
| C1 | Long-video thumbnail CTR at 7 days (median) | 5.0% or more | 001 2.49%, 002 4.55% |
| C2 | Viewers left at the 11% retention point (about 75 to 80 s) | 60% or more | 001 46%, 002 54% |
| C3 | Average percentage viewed, long video | 40% or more | 001 27%, 002 42% |
| C4 | Long-video views at 7 days | 150 or more | 001 47, 002 39 (lifetime) |
| C5 | Shorts views at 7 days, and average viewed | 300 or more, 80% or more | about 110, about 83% |
| C6 | Subscribers | 50 or more by 2026-12-10 | 3 |
| C7 | Final screener rubric (`pipeline/prompts/review_final.md`) | no P0; mean 4 or more | 005: 2.3 |

Samples are tiny (21 to 47 viewers per long video so far): read every pattern as a test, and change one thing at a
time (Experiments, below).

## Team and skills

| Agent | Skills it follows |
|---|---|
| script-writer | `yt-script` (hooks, first-15-seconds test; read only its curiosity and brevity scores) |
| director | `map-animation`, `video-director` (read and hold times, type floors, safe areas) |
| packager | `yt-package` (title and thumbnail as one pairing, `title.py` lint), `yt-seo`, `yt-shorts` |
| thumbnail-reviewer | `yt-package`, `youtube-thumbnail` (one focal subject, contrast, phone check) |
| visual-screener, final screener | `video-director` (critic rubric with quoted evidence, default reject) |
| growth-analyst | `yt-retention` (leak, cliff, slide), `yt-package` |

Skills that do not fit this channel, by design: `hookscore.py` rewards "you" and creator-advice words (a documentary
narrator scores low; use it only as a floor of 30); `retention.py` needs 1% bins; map-animation's 12 fps stutter and
Google Earth Studio path (60 fps HUD look, unattended CI); video-director's "ban HUD chrome" (the HUD is our identity;
only overprinting is banned).

## Craft rules

Script
1. Sentence one is the worst moment, its place and its clock time; the disclaimer is sentence two, by about 10 s.
2. The hook opens a question the episode answers out loud later.
3. No totals or inventories before 1:30; chapter 01 opens on a real scene.
4. Chapters 01 and 02 take at most 30% of the words; the trigger lands by 4:00 (aim for 3:30).
5. Each chapter before 05 ends on a line the next chapter answers.
6. Frame each simulation chapter once, then present tense; each honesty line once; never drop a label.
7. The day after is at most 20% of the words, one visible map change per paragraph.

Picture
8. The payoff (flash on the real target) shows inside 8 s, under the banner.
9. Up to 90 s: something new every 4 s, no card over 4 s, no shot over 8 s. After 90 s: something new every 6 s.
10. Reveal each item on the word that names it, never in a shot's last 2 s.
11. Labels stay inside the frame and clear of the tag, clock and caption at every point of a zoom; shorten or drop.
12. No region view under 150 km; the subject fills about a third of the frame at the end of the zoom.
13. One colour per actor all episode; red only for strikes and SIMULATION; no repeated camera move on adjacent shots.

Packaging
14. Title at most 60 characters; place and "nuke" or "nuclear" in the first 40; hypothetical framing for real conflicts.
15. Title names who and where; thumbnail gives the number and the stake; no shared words (lint with `title.py`).
16. Thumbnail: four words over two lines, a tag of three words or none; one bright subject a third of the frame.
17. The best-scored variant is `a` (the only one uploaded automatically); do not reuse the last two episodes' pattern.
17a. Three concepts from the library (packager.md), at least two palettes; A never repeats the previous two episodes'
     A concept or the previous A's palette (001 to 005 were all one mushroom cloud). A map concept is drawn by our own
     engine (`variant: map`, `region.theme: bright`), never by the image model (it put Iran's mountain in the Hindu Kush).
18. Description line 1 is the search question in the viewer's words.

Shorts
19. From 023 (test): at most one Short is a single-strike window (flash in the first 3 s, target named); the other two open a route, countdown or "can X stop it" question. Each has a `kind` in shorts.json.
20. No history-list Shorts; no two Shorts with the same rings; 30 to 45 s.
21. Title band: the weapon or number, then the named target; the first sentence makes sense to a stranger.
22. End on the biggest line, echoing the title, so it loops.
23. Test from 2026-12-29: `python -m studio hooks <id>` says whether the hook plan (`pipeline/hooks.md`) is ON for an episode.
    When ON it replaces rule 2 and the way Shorts windows are chosen. One episode first, then the owner decides.

## Engine work (rules that wait for it are warnings until it ships and two episodes pass)

Shipped 2026-11-11: a finished frame 0 and straight cuts (dips only around chapter cards and the end slate); flash v2
(full white, growing and cooling fireball, shock ring, shake, afterglow); safe labels (24 px floor, 1.5x in Shorts,
plates, clamped clear of the HUD, stacked on collision, long ones shrink); camera keys for region and city shots with
base maps repainted at the right scale; ticking clocks (`clockRate`); region legend chip; Shorts with no end fade, a
"FULL SIMULATION ON THE CHANNEL" pill in the last 3 s and the long-video link on description line 1; digits in
subtitles that never split a number.

Still to do, ranked: (1) make `pace:` and the near-still share blocking once two episodes pass them; (2) Shorts built
from several segments (a cold-open hook line first); (3) base map v2 (shaded relief, stronger land and sea contrast);
(4) a pinned-style channel comment on each Short linking the long video (needs the comment scope).

## Experiments (one change at a time; the growth analyst adds rows)

| Started | Change | Criterion | First episode | Result |
|---|---|---|---|---|
| 2026-11-09 | moving banner, history early, end on the day after, 10 s slate | C2, C3 | 004 | no result (2026-11-29): C2 has no long curve; C3 median 33% on 7 videos of 36 to 75 views, inside noise |
| 2026-11-09 | photoreal Gemini thumbnails, brightness gate | C1 | 004 | no result (2026-11-29): C1 median 4.2% (baseline 2.5% and 4.6%), 12 of 17 longs at 4.2% to 6.1% |
| 2026-11-10 | this guide: payoff-first open, pace rule, pairing rule, Shorts by type, scored review | C1 to C5, C7 | 006 | open: needs long retention curves (D1 below) |
| 2026-11-29 | analytics pull covers every long video (ids from `episodes/*/metadata.json`) so a retention curve exists for each | C2 | n/a | due 2026-12-01: a curve on every long video older than 3 days |
| 2026-11-29 | A-variant thumbnail line names a number tied to a physical thing plus a place or target noun; riddle lines go to B or C | C1 | 021 | not met (2026-12-07): 021 passes; 022 2.3% on 2,640 impressions and 024 1.6% on 490 miss; 023 has 84 impressions. Kept as a packager default, not a tested rule; next read 025 on 2026-12-15 |
| 2026-11-30 | Shorts by type: at most one single-strike Short per episode, two route, clock or question Shorts (`kind` field) | C5b | 023 | due 2026-12-09: median average viewed on 023 to 025 Shorts at 70% or more (62% now), C5a at 300 or more |
| 2026-12-07 | test, not a rule: on 026 and 027 pull the trigger into the first 3:00 and open chapter 01 on a place or moment (cut about 20 to 25 s of history) | C2, C3 | 026 | due 2026-12-14 once long retention curves exist (D1 in data/insights/2026-12-07.md); hypothesis only, rank correlation -0.61 over 10 videos |
| 2026-12-14 | test, not a rule: keep the A-line as a number plus a named place on 030, 032 and the next two episodes; no other packaging change (D2 in data/insights/2026-12-14.md; confounded with the "NO ___" lines) | C1 | 030 | due 2026-12-18: first-48-hour CTR of 4% or more on 150 or more impressions |
| 2026-12-28 | no Shorts window runs across a chapter card (the cut leaves a 2 to 4 s blank screen; 13 of 132 windows) | C5b | 046 | open: check 0 blank windows from 046; read C5b on its Shorts at 7 days (expect little movement in the median) |
