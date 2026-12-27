PASS

Visual review round 3, 2026-12-27. Scope: the one open defect from round 2 (shot `c2-fast`), judged on fresh stills of the rebuilt episode.json (md5 672e095952dabd87418d3a01c337e77f) at 199.0, 202.6, 203.6, 204.4, 205.4, 205.7 and 205.9 s. Other shots were not re-rendered; their results carry over from round 2. No thumbnails or Shorts exist yet, so they are not reviewed. No full render was checked.

No open findings.

1. **c2-fast** (f11940, f12156, f12216, f12264, f12324, f12342, f12354): fixed.
   - The Amritsar dot is visible at the end of the teal line, with the AMRITSAR label beside it.
   - The Lahore dot is visible at the end of the amber line, with the LAHORE plate below and to the left, covering neither dot.
   - "LAUNCH SITE (SIM)" stays directly under its square marker from its appearance (fading in at 204.4 s) through 205.9 s. No label jumps.
   - Labels are inside the frame and clear of the corner tag, legend, source plate and caption.

validate.txt is `ok`: no `retention:` or `pace:` lines.

## Note for the packager (not blocking)
The 9:16 crop has not been rendered. Check side-placed globe labels (c1-reach, c3-outside, open-harvests) if a Short uses those shots.

## Shorts review, 2026-12-27: FAIL

Judged on fresh 1080x1920 stills of the staged s1, s2 and s3 shot lists (sampled frames, not a full render, no audio). Times are seconds within each Short. The first line of this file is still the long-video verdict.

| Short | Length | Opening | Ending | Verdict |
|---|---|---|---|---|
| s1 | 32.2 s | empty card | payoff ("effects stayed regional") | FAIL |
| s2 | 44.2 s | Lahore city map, flash by 2 s | payoff ("walls and roofs come down") | PASS |
| s3 | 36.6 s | empty card | payoff (Britain, 12 to 30% fewer) | FAIL |

Only s2 opens on the strike or named target; at least two of three must.

The fixes below use the per-shot `"short": {...}` override in shotlist.py (studio/shorts.py applies it to the vertical cut only). Then restage and re-check.

1. **s1, `c2-1983`, 0.0 to about 1.5 s (f00000, f00030): empty opening.** Frame 0 is a dark field with only the title band, tag and source. At 0.5 s the "1983" stamp is up but its line is barely visible. It is also a history opening. Fix: override this shot to a moving map with a subject at frame 0, such as the burning-cities view of `c2-burning` with its smoke, or Kuwait with the wells burning.
2. **s3, `c6-year2`, 0.0 s (f00000): empty opening.** Same dark field; "YEAR TWO" then sits on a blank card. Fix: override it to the US map with the IOWA marker (the target the title names), visible at frame 0.
3. **s1, about 8.4 to 14.8 s, `c2-dispute` (f00810): a stranger cannot follow "a war like ours".** The globe shows only LAHORE and WASHINGTON, and neither the title, picture nor captions say the war is India against Pakistan. Fix: in shorts.json change the s1 title to name it, for example ["INDIA-PAKISTAN WAR", "WOULD SMOKE SPREAD?"], and in the override label both India and Pakistan.
4. **s1, `c2-dispute`, about 13.5 to 14.5 s (f00810): WASHINGTON jammed at the frame edge.** Its dot is on the far left limb, about 25 px from the edge beside the REAL HISTORY tag, with the label hanging below on its own. Fix: remove the Washington marker in the override.
5. **s1, `c2-burning`, about 5 to 8 s (f00330, f00420): WARSAW reads in the wrong place.** The BERLIN plate covers Warsaw's dot, so the WARSAW plate floats alone to the north-east with no dot. Fix: drop Warsaw in the override, or widen the separation so its dot shows.
6. **s3, `c6-choose`, about 27.1 to 30.4 s (f01710): CHICAGO label detached.** The plate sits just above the IOWA marker while Chicago's dot is far to the right, so CHICAGO reads as a place in Iowa. Fix: remove Chicago in the override, or put its label beside its own dot.
7. **s3, `c6-half`, 22.3 to 27.1 s (f01440): bar labels unreadable.** "ANIMALS FED AS BEFORE", "HALF THE FEED TO PEOPLE" and the subtitle line are tiny thin text (below the 24 px floor), so on a phone the two bars have no meaning. Fix: give the vertical bars chart larger category labels, or override this shot with a large two-figure card or map. This is not the known source-line limitation.

Minor, not blocking: s3 `c6-risk` (6.8 to 11.7 s, f00480) is an unlabelled globe centred on Africa with no visible subject for "a modelled risk of starvation". A highlight or label would help.

Checked and clean: title bands are clear of the tags and clock; no title or label overlaps the captions; s2's ring labels are inside the frame and on the right city; IOWA, the United States, Britain, its three cities and Kuwait are correctly placed.

## Shorts re-review, 2026-12-27: PASS

Judged on fresh 1080x1920 stills of the restaged s1, s2 and s3 (episode.json md5 s1 6b571f1c, s2 8bf9d9d2 unchanged, s3 c7880da5). Sampled frames, not a full render, no audio. This supersedes the Shorts FAIL above; the first line of this file is still the long-video verdict.

Long video: not changed in content. 148 shots, all identical to the round 3 list once the new `short` keys are removed (that stripped file hashes to the round 3 md5, 672e095952dabd87418d3a01c337e77f). Six shots carry a `short` override. validate.txt is `ok`.

All six findings are fixed:

1. s1 `c2-1983`, f00000: opens on a map with London, Paris and smoke; no empty card.
2. s3 `c6-year2`, f00000: opens on the United States with IOWA marked.
3. s1: title is "INDIA-PAKISTAN WAR / WOULD SMOKE SPREAD?", and `c2-dispute` highlights and labels PAKISTAN and INDIA.
4. s1 `c2-dispute`: WASHINGTON removed; no label near an edge.
5. s1 `c2-burning`: WARSAW removed; London, Paris, Berlin and Rome each sit on their own dot.
6. s3 `c6-choose`: CHICAGO removed; only IOWA remains.
7. s3 `c6-half` (f01440 to f01500): the bars are now an "ABOUT LEVEL" card with a readable "Half the feed to people. Fed as before: 46% fewer".

Openings: s2 (Lahore, flash by 2 s) and s3 (Iowa) open on the strike or named target, which meets two of three. s1 is still a history opening.

Not blocking:

- s1 `c2-1983`, f00000: the override's caption is hidden because subtitles are on, so the first half second shows London and Paris with smoke under REAL HISTORY with nothing saying it is the 1983 warning. The subtitle explains it within a few seconds. Suggested fix: add an on-map label such as "1983 WARNING" to the override.
- s3 `c6-red`, `c6-feed`, `c6-choose`, `c6-britain`: the colour legend sits at about y 1700, inside YouTube's bottom overlay. The captions and title carry the meaning. I did not note this in the first Shorts review.
- s3 `c6-risk`: still an unlabelled globe.
