PASS

Round 2. Reviewed the new build/stills (25 PNGs plus contact.png) and build/validate.txt. validate.txt contains only "ok": no `retention:` lines, no `pace:` lines, and the end-slate and music checks are clean (episode.json durationSeconds 745.72, banner 2.54 to 5.54 s).

Round 1 items re-checked:

1. Text over text on the Seattle city shot (was f37080): FIXED. In the ring-by-ring frames f33120 (T+13:51), f34200 (T+14:13) and f36000 (T+15:05) the FIREBALL, 20 PSI, 5 PSI, BURNS and 1 PSI plates are stacked clear of each other and none is clipped. Basemap names (SEATTLE, FIRST HILL) no longer print under the plates. MADRONA, LESCHI, FREMONT and MAGNOLIA remain, away from ground zero, and none touches a plate (LESCHI sits about 13 px under the 20 PSI plate in f36000 but does not overlap).
2. FIREBALL plate over FIRST HILL (was f36720): FIXED. f32400 (T+13:39) and f33120 show a clean map under the plates.
3. Basemap labels garbled under the rings (was f34500): FIXED, same evidence.
4. Submarine frame near-empty (was f00840): FIXED. f00540 (9 s, "Thirteen minutes earlier.") now shows the Aleutians and the BC coast outlined, the SUBMARINE (POSITION SIMULATED) marker, a dashed track to a labelled SEATTLE, clock T-13:18. Subject visible, who is against whom clear.
5. Petrov frame near-empty (was f15000): FIXED. f14880 now shows the Baltic states and Belarus in blue against Russia in amber, a red dashed "REPORTED US LAUNCH" line, MOSCOW, and a Petrov marker with a plate. Subject and sides are clear.
6. Moscow frame near-empty (was f15960): FIXED. f16500 (T-09:57) shows Scandinavia, the Andoya to Moscow line and both end markers. Plates sit on the line.
7. NORAD frame near-empty (was f24000): FIXED. f23700 shows the NORAD, CHEYENNE MOUNTAIN marker, a dashed line to WASHINGTON and the plate "JUDGED FALSE WITHIN A FEW MINUTES". f24030 shows an aircraft chevron leaving the site with "THAT NIGHT, 1980: ONE AIRBORNE COMMAND POST TAKES OFF". Correct place and subject.
8. Washington frame weak (was f13200): ACCEPTABLE. WHITE HOUSE and PENTAGON markers are now present and centred; the Chesapeake still fills the right half but the subject is on screen.
9. Seattle approach (was f20760): FIXED. f20700 shows the sub, the dashed line to SEATTLE, and the plates "THE PACIFIC APPROACH / CHOSEN FOR ITS GEOGRAPHY".
10. Coverage gap: CLOSED. Cold open, banner, flash, aftermath and slate are now all present.
    - f00030 (0.5 s): SIMULATION tag, clock T-10:57, a red missile chevron labelled ONE MISSILE heading for a labelled SEATTLE. Subject visible, not near-black.
    - f00174 (2.9 s) and f00192: "SIMULATION · NOT REAL EVENTS" banner top-centre over a moving Seattle city shot, with the white-out flash starting. The banner is clear of the SIMULATION tag (left) and the clock (right). The flash lands inside 8 s.
    - f00252 (4.2 s): fireball, 100 KT AIR BURST (SIMULATED) plate, banner still present and clear.
    - f37560 (Day 01) and f44100: aftermath frames, tag SIMULATION, clock replaced by "THE DAY AFTER / DAY 01", plates inside the frame.
    - f42000 and f44640: end slate has the half-empty layout (NEXT SCENARIO box right, free space bottom-left). Title and line name the next scenario with no date promise. Not defects.
11. Corner tags: correct throughout (SIMULATION on the Seattle, sub and aftermath frames; REAL HISTORY on the 1980, 1983 and Norwegian frames). The source credit bottom-left collides with nothing.

CityMap.tsx label-hiding change (video/src/components/CityMap.tsx): it drops basemap place names within max(3 km, 12 percent of widthKm) of ground zero. On the 024 frames this does what it should. For older episodes it causes no obvious breakage, since labels only disappear and no text collides, and published videos are not re-rendered. Two things to be aware of, not blockers. (a) At widthKm of 6 or less (episodes 003, 004, 006, 009, 019, 021 and others) almost every basemap name inside the frame is now hidden. (b) At widthKm of 40 to 90 (001, 013, 022) the radius is 5 to 11 km, so a basemap "city" name at ground zero is hidden unless the shot supplies its own label. Suggested hardening if the change is kept for future episodes: only apply it when the shot has ring plates, or cap the radius at about 3 km.

Remaining nits for the director (none blocks):

a. f00360 (6 s, T+00:05, 20 KM): the Puget Sound outline with a faint orange glow, and no label at all. It is the only frame in the opening 90 s without a plate. Fix: add a label on this shot ("SEATTLE" or "100 KT"), or tighten widthKm so the city is recognisable.
b. f30660 (T+13:31) and f31860 (T+13:39): two plates say the same thing at once ("FIREBALL: ABOUT 0.4 KM" and "FIREBALL · 0.384 KM"). They do not overlap, but the shot-level label is redundant. Fix: remove the shot label, or delay the ring plate until the narration says it.
c. f14880 (1983): the red dashed launch line crosses the REAL HISTORY tag at top-left. The tag text stays readable. Fix: start the line off-frame lower, or clip it at the frame margin.
d. f00030: an unlabelled white square at the left edge (the sub). Fix: label it or drop it from this shot.
e. f34200: the 1 PSI plate at bottom-left is faint while it fades in, and sits next to the BURNS plate. It is clear once the fade finishes (f36000).

Shorts frames were not supplied this round, so the Shorts opening-frame rule is not assessed here. The packager's Shorts check stands separately.


## Shorts review (shorts.json s1, s2, s3), 2026-12-01

FAIL

Frames rendered from video/public/episodes/024-first-fifteen-minutes-nuclear-warning-s1/s2/s3/episode.json (0.1 s, 1.5 s, 3 s and later). Timeline check: all three start on a paragraph (s1 p37 "Minute thirteen." at 506.3, s2 p23 "Why a submarine?" at 319.23, s3 p27 "Minute zero." at 365.42; the engine snapped starts to shot boundaries 505.692, 319.217, 365.401). Lengths 40.1 s, 38.7 s and 43.7 s are inside 30 to 45 s. s1 ends after "fail." (p41) and s2 after "minutes." (p25), s3 after "takes time." (p29). Title bands (two lines, y 210 to 390) are readable and clear of the SIMULATION tag and clock in every frame.

1. s1 f00540 (9 to 12.7 s, 10.5 s frame f00630): a near-black full frame with only the title band and the subtitle "What does 100 kilotons do,". The long video's chapter card for p38 ("What does one hundred kilotons do, ring by ring?") has no picture in the Short, so there is a 3.7 s empty stretch (shots list: c4-burst ends 9.056, c5-open starts 12.756). FAIL (near-empty frame, also a QC black/frozen risk). Fix: in the Short, cut p38 out (end c4-burst at 9.056 and start c5-open right after, so the window skips the question), or keep the question but give it a moving city or ring shot instead of the chapter card. Easiest: shorts.json s1 stays, and shorts.py drops chapter cards and closes the gap.
2. s1 f00006 and f00090 (0 to 3.0 s, shot c4-m13): the first frame is a dim Pacific Northwest region map. Seattle is an unlabelled dot, the missile is a faint dark-red chevron beside it, and the clock reads T-00:17. Not an empty frame, but the strike lands at about 3.3 s (f00210 shows the first glow and "The warhead bursts in"), so the opening 3 s show no named target and no strike. Rule needs two of three Shorts opening on the strike or named target: s1 is the only strike Short. Fix: in the Short, give c4-m13 a SEATTLE label, a bright red missile, and a tighter widthKm (about 120 km) so the target fills the frame, or start the city shot c4-burst at 0 s with the flash.
3. "Minute thirteen" opener on s1: not a banned pattern. It is a clock cue followed by the strike inside 3.3 s, not a history list, a question stack or a disclaimer. Its weakness is that "Minute thirteen" with no earlier minutes means nothing to a cold viewer. The T-00:17 clock and the 100 KT title carry it, so keep it, but fix item 2 so the first frame shows Seattle.
4. s1 subtitles (cues at 6.7, 11.4, 22.4, 27.6 and 37.1 s): source reference tokens leak into the burned-in subtitles. f02400 shows "Heavily built concrete buildings fail. [E]" in the caption, and episode.json for s1 has the cues "7:43. [E]", "ring by ring? [E]", "[E]" and "Nothing built survives inside it. [E]". s2 ends on a lone "[E]" cue (38.1 to 38.7 s). FAIL (script refs are not read aloud and must not be printed). Fix in studio/shorts.py subtitle_cues (and studio/build.py if the long video shares it): drop any word whose text matches ^\[.*\]$ before grouping cues, then rerun `python -m studio shotlist 024-first-fifteen-minutes-nuclear-warning`. Check that the s2 lone-cue goes away.
5. s3 f00006 (0 to 9 s, shot c4-m0): near-empty. A dark grid, a single white square with a faint chevron, a few Aleutian outlines, clock T+00:01, caption "Minute 0.". No Seattle, no ocean, no label until f00180 (3 s) which adds MINUTE ZERO and HEAT SEEN. The Aleutian outline also runs under the clock plate at top right. The Short opens on a dim map with no subject: FAIL finding for the packager. Fix: either replace s3 with a window that opens on a visual (for example start at p26 "The missile leaves the water at seven thirty" only if its shot has Seattle, or at p34 "Minute ten. Three minutes remain" if the clock and Seattle are in frame), or add Seattle and a dashed line to c4-m0 and a launch plate at 0 s (shot c4-m0, labels) and widen widthKm so the Pacific coast shows.
6. s3 f02520 (42 s, shot c4-chain, 35.9 to 43.7 s): the "FULL SIMULATION ON THE CHANNEL" pill is printed over the label "THE CITY", leaving "THE CI" visible next to it. Text over text: FAIL. Fix: move the shot's "THE CITY" label to x of at least 300 px or to the right, or lower the label stack below y 600 (the pill sits at y 540 to 590). Also change the last label stack so the pill zone is empty.
7. s3 promise versus content: the title says "13 MINUTES TO A NUKE ON SEATTLE" and the clock shows launch minutes, but the window covers only minutes 0 to 4 and the last 20 s are a US map with ANALYSTS, LEADERS and a 1980 stamp and number card (c4-1980, c4-200) and no Seattle, no strike. It ends on "each link takes time", a mid-chapter line, not a payoff, and it is history inside a simulation Short. Fix in shorts.json s3: end at the p28 line about assessment ("...warning centres judged it false within a few minutes" is still history), or better, re-window to p33 to p36 ("Minute five. The alert goes out ... Minute ten. Three minutes remain ... Minute thirteen. The warhead bursts") so the clock title is kept and the payoff is the burst. If the window moves, it will overlap s1 (s1 starts at 505.7); then s1 should be redone to start at p41 or later, or make s3 end at 505.0 right before s1 and change s1's opener to p42, "Out to about three kilometres".
8. s2 f00006 (first frame): a dim globe with no Seattle marker and no submarine. It is the pole view and Seattle is unlabelled until f00180 (3 s: SEATTLE plus OVER THE POLE: ICBM). The route and the sub appear at about 7 s (f00480: red chevron, SEATTLE, FROM THE SEA: SOONER). Passes the "named target" test only weakly (the title band names Seattle). Not a FAIL on its own, but with s3 failing, s2 should be fixed too. Fix: label SEATTLE from frame 0 on shot c3-pole and add the dashed pole route from frame 0.
9. s2 end (f02160, 36 s): the payoff line is "3,580 kilometres and the flight at 13.3 minutes". The frame shows the sub far from Seattle, a pill, and the caption "and the flight at"; the last shot (c3-flight, 35.0 to 38.7 s) must land the 13.3 min number on screen. Check the last frame: a big number plate "13.3 MIN" over the route should be visible at 38 s. If it is not, add it to c3-flight.
10. s1 title: "ONE 100 KT NUKE ON SEATTLE" and hook mention a "20-pound blast ring 0.6 km". The caption plate reads "20 PSI · 0.64 KM", which is consistent. Safe.

What to change in shorts.json:
- s3: re-window (see item 7), or drop s3 and replace with a Short that opens on a strike or a labelled target. Keep the title "13 MINUTES TO A NUKE ON SEATTLE" only if the window ends on the burst.
- s1 and s2: keep their windows. Edit the shot fields listed above in shotlist.py (c4-m13, c3-pole, c4-m0, c4-chain), and the Shorts chapter-card gap in shorts.py (p38).
- studio/shorts.py: strip [..] tokens from subtitles.


## Shorts round 2 (director), 2026-12-01

- Subtitles: `studio/package.py` now strips `[A1, C]` source refs in `cues` and `word_cues` (empty cues are dropped, so the lone `[E]` cue is gone); the same code makes long-video captions clean too. No `[` remains in any Short's subtitles.
- s3 re-windowed to 479.627 to 514.2 s (p35 "Minute ten" to the burst, 34.6 s). It opens on the Pacific coast with the SEATTLE marker, T-03:16, and ends on the burst with the "FULL SIMULATION" pill clear of the labels. A `short` camera override on c4-m10 (about 700 km on Seattle) puts the target in the first frame; the long video is unchanged.
- s1 moved to 518.448 to 557.2 s (p38 to p42, one strike, ring by ring), so it no longer overlaps s3 and has no chapter-card gap; it opens on the Seattle city shot with the clock and the warhead label.
- s2: SEATTLE marker, pole label and the pole arc now start at 0 s on c3-pole; the final frames show "FLIGHT: 13.3 MINUTES" and "13.3 minutes." with the pill clear.
- `python -m studio shotlist` re-run: validate.txt is `ok`. Stage unchanged (not repackaged).


## Shorts round 2 (screener), 2026-12-01

FAIL

Frames rendered from video/public/episodes/024-first-fifteen-minutes-nuclear-warning-s1/s2/s3/episode.json (s1 f00006, f00540, f01200, f02316; s2 f00006, f00180, f01200, f02304; s3 f00006, f00120, f01200, f01800, f02064).

Fixed since round 1:
- Black stretches: none. s1 shots c5-open to c5-area, s2 c3-pole to c3-flight, s3 c4-m10 to c4-burst are contiguous with no chapter card. Round 1 item 1 (s1 near-black p38 gap) is closed.
- Subtitles: no `[` in any of the three Shorts' subtitle lists, and the lone `[E]` cue on s2 is gone. Round 1 item 4 is closed for the Shorts.
- First frame: s3 f00006 is the Pacific coast with the SEATTLE marker, T-03:16 and the 13 MINUTES title band, and the SEATTLE label arrives by f00120. s1 f00006 is a Seattle city shot with T+13:20 and the SIMULATION tag. s2 f00180 shows the pole arc, SEATTLE and OVER THE POLE: ICBM. Round 1 items 5 and 8 are closed.
- Overlap: s3 ends 514.2 s, s1 starts 518.45 s. No shared window. The two rings are different frames (s3 f02064 shows the burst glow, s1 f02316 shows the 31 km2 ring).
- Endings: s3 ends on the burst (f02064 glow plus "The warhead bursts in"), s1 on "31 square kilometres." with the three ring plates, s2 on "FLIGHT: 13.3 MINUTES" and "13.3 minutes.". All three land on a payoff. Pill: clear of every plate in s1 f02316, s2 f02304 and s3 f02064 (it covers only map lines and, in s3, sits just under the basemap name FREMONT without touching it). Round 1 item 6 is closed.

New findings (blocking):
1. Text cut off at the frame edge, basemap names printed by CityMap: s1 f00006 "MADRO" and "LESC" at the right edge; s1 f02316 "MADR" and "LESC" at the right edge and "BELL" cut by the ABOUT 31 KM2 plate; s3 f01200 "LAURE" at top right; s3 f01800 "LAUREHU" at right; s3 f02064 "AGNOLIA" at left and "SEWARD PAR" at right. The rule is that clipped text is always a FAIL. Fix: in video/src/components/CityMap.tsx drop any basemap name whose box leaves the safe frame (or whose centre is within about 120 px of the left or right edge in vertical Shorts), and also drop names under the title band, clock plate and label plates.
2. Text over text, s2 f01200 (c3-place, "A REAL COASTAL CITY"): the DOWNTOWN SEATTLE plate sits on top of the basemap name BALLARD ("BALLARD" shows above and behind the plate); GEORGETOWN and DELRIDGE are printed under the "A REAL COASTAL CITY" plate and the caption box; RIDGECREST touches the red rule of the title band. Same cause and same fix as item 1 (cull basemap names that fall under any plate or the title band).
3. Text touching the clock, s3 f02064: LAURELHURST sits directly above "SINCE LAUNCH" in the clock plate, and "NA" (WALLINGFORD) shows out of the title band's right side. s3 f01800: FREMONT overlaps the title band bottom edge and LAURELHU sits at the right edge beside the clock. Same fix.
4. Weak opening frames (not a FAIL alone, noted for the director): s1 f00006 has no plate, ring or SEATTLE label (only the title band names the target); s2 f00006 is a dim globe with a ghosted SEATTLE label ("ATTLE" visible) and the route not drawn yet; s3 f00006 has the marker without its label until about 2 s. Two of three do open on the named target (s3 and s2 once the label fades in by 3 s), so the two-of-three rule is met only weakly. Cheap improvement: start the SEATTLE label and the first plate at full opacity on frame 0 in c5-open, c3-pole and c4-m10.
5. s2 f02304: the frame shows SEATTLE, FLIGHT: 13.3 MINUTES and "ONE MISSILE", but no sub marker and no route line are visible, and the bottom 40 percent is empty map. The payoff number is on screen, so this passes, but the sub-to-Seattle line is not drawn at the close. Fix (optional): keep the dashed route and sub marker visible in c3-flight, or tighten widthKm so the pair fills the frame.

Long-video captions (build/captions.srt): STALE. The file is dated 05:47 and package.py was edited at 05:50, so the captions were not regenerated. 22 lines still carry source refs, for example "a nuclear warhead detonates over downtown. [C, E]" (line 7), "Nobody in Seattle knows yet. [A10, C, E]" (line 31) and "Our submarine allows 13. [B2, A26, E]" (line 267). The new `_strip_refs` code in studio/package.py is correct on reading (regex `\s*\[[^\]]*\]`, empty cues dropped, applied in `cues` and `word_cues`), but it has not run on this file. Fix: rerun `python -m studio package 024-first-fifteen-minutes-nuclear-warning`, then `grep -c '\[' build/captions.srt` must print 0; check also that no cue is left with a zero length and that the numbering is still sequential.

To get to PASS: items 1 to 3 (one CityMap label cull fixes all of them) and the captions rerun. Items 4 and 5 are optional polish.


## Shorts round 3 (screener), 2026-12-01

FAIL

Frames rendered from the s1, s2, s3 episode.json (s1 f00006, f01200, f02310; s2 f00006, f01200, f02304; s3 f00006, f01200, f01800, f02064). Landscape check: 024 long video at 495 s (f29700) still shows MADRONA and LESCHI, so the cull did not remove names there.

Closed since round 2:
- Edge clipping: no basemap name is cut at the left or right frame edge in any frame (the MADRO, LESC, LAURE, AGNOLIA, SEWARD PAR cases are gone). Round 2 item 1 is closed.
- Title band, clock and SIMULATION tag themselves are clear of each other in every frame; the FULL SIMULATION pill is clear of plates in s1 f02310 and s2 f02304.
- Captions: no `[` (reported fixed in round 2 notes).

Remaining blockers (text over text; the cull only handles the frame edge, not other text):
1. s1 f02310: basemap name BELLTOWN is printed at x 280 to 360 and cut by the "ABOUT 31 KM2 INSIDE" plate, so only "BELL" and a fragment show. Text over text.
2. s2 f01200 (c3-place): BALLARD sits directly behind the top edge of the "DOWNTOWN SEATTLE" plate and is half hidden; GEORGETOWN is printed under the "a real coastal city" caption box and collides with DELRIDGE (letters overlap); a stray "D" fragment of a name shows under the title band left of NORTHGATE, and NORTHGATE touches the bottom edge of the title band; WALLINGFORD runs into FREMONT's line.
3. s3 f02064: LAURELHURST sits directly on top of "SINCE LAUNCH" in the clock plate (touching); MADRONA is overprinted by the FIREBALL plate (its bottom is hidden), WALLINGFORD touches the title band and the red "FULL SIMULATION" pill sits just under FREMONT.
4. s3 f01800: FREMONT touches the bottom edge of the title band, and a ghost "R D" name sits half hidden under the title band at about y 665 (previous frame of the same shot).

Fix (CityMap.tsx, one change): after the edge test, also drop a basemap name when its box (with about 12 px padding) overlaps the title band rectangle, the clock plate, the SIMULATION tag, the caption box, or any director label plate or pill drawn in the same frame; if the plates are not known to CityMap, cull names in the whole band y 340 to 520 plus the caption zone (y 1260 to 1380 portrait) and names whose box intersects any plate rect passed in. Also drop one of two names whose boxes overlap each other (keep the larger area, GEORGETOWN or DELRIDGE). Re-render s1 f02310, s2 f01200 and s3 f01800, f02064 and check.

Opening frames (optional, not blocking): s1 f00006 shows a Seattle city map with the title band and clock but no SEATTLE label; s2 f00006 is a dim globe with the OVER THE POLE label and SEATTLE at about 20 percent opacity and no route; s3 f00006 shows the coast with the Seattle marker but no label. Two of three name or show the target by 2 s, so the two-of-three rule is met only weakly.


## Shorts round 4 (screener), 2026-12-01

PASS

Frames re-rendered from the s1, s2, s3 episode.json with the portrait CityMap (no basemap names drawn):
- s1 f02310: BELLTOWN fragment is gone. Plates "ABOUT 31 KM2 INSIDE", "FIREBALL", "20 PSI", "5 PSI" are on clean map, the FULL SIMULATION pill is clear of the title band and clock, caption "31 square kilometres." is clear. No text over text.
- s2 f01200: BALLARD, GEORGETOWN, DELRIDGE, NORTHGATE, WALLINGFORD, FREMONT are all gone. "DOWNTOWN SEATTLE" plate, "A REAL COASTAL CITY" plate and the caption are separate and unclipped. SIMULATION tag clear of the title band.
- s3 f01800: no FREMONT or LAURELHU. Only the director label "AIR BURST OVER DOWNTOWN" is mid fade-in, visible as a 5 percent ghost ("R D" at about y 665) before it settles at y 717 (confirmed in f02064). It is the entrance animation of a director label, not a basemap name; not blocking.
- s3 f02064: LAURELHURST, MADRONA and WALLINGFORD are gone. Clock "SINCE LAUNCH T+13:23" is clean, the FULL SIMULATION pill, "AIR BURST OVER DOWNTOWN", "FIREBALL · 0.384 KM" and "07:43" do not overlap each other, the title band, the corner tag or the clock. FIREBALL plate ends at x 1030, inside the frame.

No clipped names, ghost basemap names or text-over-text remain. Items 1 to 3 of round 3 are closed. Opening-frame weakness (round 3 item "Opening frames") stays optional.
Optional nit for the director: s2 f01200 is sparse (one marker, two plates, no route); the payoff number appears later in the Short, so not blocking.
