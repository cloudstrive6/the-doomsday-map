PASS

## Shorts re-check (2026-12-28): PASS

Checked only the director's two fixes and the s2 map edge: 15 stills from s1, 14 from s2 and 5 from the long video (421 to 431 s). The Shorts FAIL further down is superseded.

1. s2 c5-third (f02340 to f02676) and long video 429.5 s (f25770): fixed. The marker tick of "THIRD RING ROAD" is just inside the west side of the Third Ring, and "GARDEN RING" is on the inner ring.
2. s1 camera: fixed. All five sites are below the title band and the corner tag in all 15 stills. "TODAY: NOT PUBLIC" and "EVEN FULLY LOADED" are clear of the subtitle.
3. s2 straight map edge (director observation): NOT blocking. In f02520 the building detail stops at about y 1600 of 1920, inside the area YouTube's bottom overlay covers. Roads and rivers carry on to the frame edge, so the frame is not empty and no label is affected.

Non-blocking notes

- s2, f00360 and f00540 (about 6 to 9 s): the same detail limit is more visible here than at the bottom. When the camera is wide, the building layer is a lighter rectangle in the middle of the frame (about y 640 to 1280), with hard edges on all four sides. It does not read as a damage ring, but it looks like a pasted patch. If it is changed, widen the building detail in the city map or fade its edge.
- s2, f02520: the "THIRD RING ROAD" plate runs right across the west side of the Garden Ring. It is readable and the tick identifies the right road.

## Round 2 (2026-12-28): PASS

The first line of this file is the current verdict. 156 stills across the long video (every shot), a few re-checks, and 21 frames at 1080x1920 for the three Shorts. shorts.json is not written yet, so I built temporary test windows from the hooks.json passages (66.65 to 103.13 s, 386.33 to 431.23 s, 564.04 to 595.80 s). Thumbnails do not exist yet and were not judged. build/validate.txt is ok: 0 retention lines, 0 pace lines. `studio hooks` is ON with no WARN.

Round 1 findings

1. Clocks: fixed. Sampled T clocks only move forward, from T-15:59 to T-15:24 and T+00:01 to T+01:21; o-fires carries on from o-earlier.
2. Map edges: fixed. No blank band on c1-ne (f03103), c1-watch or s1-hook.
3. s1 in 9:16: fixed. The map fills the frame and all five sites show at frame 0.
4. Plume: fixed. Stroke-only arrow, "WIND WE ASSUMED", no filled area (f38940 to f39390).
5. Help lines: fixed. Globe with captions (f39480, f39690).
6. "Outside this blast's rings": fixed. It is outside the 17 km ring, and sites and airports are clear of the caption (f31540).
7. c1-10kt: fixed. Both named sites have their markers (f05168).
8. "This one is real": fixed, marker gone (f12150).
9. Floating phrase labels: fixed, now captions.
10. "The rest" collision: fixed (f39888).
11. 1961: fixed. Globe with captions, no location claimed (f08125).
12. Near-empty frames: fixed. c2-petrov keeps three cities and the border (f10488); c1-radar has the ring road (f03486).
13. Garden Ring label: fixed, clear of the glow (f24800).
14. Day card: fixed, cut and followed by a city shot (f33511, f33805).
15. No change needed.

Short openings match their planned first_frame: s1 five sites around the city, s2 flash over the Kremlin, s3 metro lines under the damaged centre with rings. Title bands and tags are inside the safe area.

Non-blocking notes (no new round needed)

- c5-command and c5-beds2 (f27181 to f27596): "DEFENCE COMMAND CENTRE" loses its dot when the camera drifts and the site leaves the bottom of the frame or goes under the source caption. The label stays at the correct edge. If the shot list is touched again, keep the site about 0.5 km higher in frame.
- o-ring first frame (f01279, 21.3 s): the basemap town name "SOLNECHNOGORSK" has the tops of its letters cut by the top edge. It is gone by 21.8 s. I treat this as map background moving with the camera, not an episode label.
- Short s1 holds one map view for about 36 s with only label changes. A push toward a site at the re-hook would help retention.

## Round 1 (superseded)

Visual screen, round 1. 126 stills across the runtime (build/stills), plus 5 test frames at 1080x1920 for the Short openings. build/validate.txt reads "ok": 0 retention lines, 0 pace lines. Banner, corner tags, the flash by 4 s and the end slate (10 s after the last word, half-empty layout) are good. Thumbnails and shorts.json do not exist yet and were not judged.

Blocking

1. Clock runs backwards (split_at copies the clock string, so the second half restarts). f26490 c5-inside shows T+00:30, then f26773 c5-expect shows T+00:22. The same happens at c5-command to c5-beds2 (f27168 T+00:31, f27584 T+00:30), c5-burns to c5-shade (T+00:37, T+00:36), c5-5psi to c5-third (f25353 T+00:13, f25808 T+00:11) and c5-1psi to c5-outer (f30376 T+01:02, f30814 T+00:55). o-earlier to o-fires also resets (f00764 T-15:56, f00968 T-15:57).
Fix: in split_at, set second["clock"] to the old clock plus d * clockRate. Give o-fires a clock that carries on from o-earlier (T-15:56).

2. Map data ends inside the frame.
- f03093 c1-ne: the top 28% is blank, and the radar dot and "NEAR SOFRINO" sit in the void, the dot almost on the top edge.
- f03742 c1-watch: the bottom of the map is cut off in a hard line.
- f04002 s1-hook: blank band across the top.
Fix: keep these cameras inside the moscow-wide tile extent (move centre south or north, narrow widthKm), or fetch a larger moscow-wide.

3. s1 opens on a dim, small map in 9:16 (my test render of f04002 and f04500 at 1080x1920; shorts.json is not written yet). The map is a band in the middle, about 60% of the frame is empty, and the five sites are tiny dots. s2 and s3 openings fill the frame.
Fix: fetch a moscow-wide tile tall enough for 9:16 (height about 1.8 times width), or narrow s1-hook and s1-loop to about 70 km so the sites and roads fill the vertical frame.

4. Plume with a scale bar (f39188 c6-plume, f39427 c6-illus): yes, a viewer can read a length from it. It is a hard-edged shape with a sharp tip, about five "5 KM" bars long, crossing the outer ring road, on a real street map. "Illustrative shape only" does not undo that.
Fix: remove the closed teardrop. Show the wind as a short arrow inside the city, labelled "WIND WE ASSUMED", with no area filled. City shots always draw the scale bar (CityMap.tsx line 209 ignores scaleBar), so hiding it needs an engine change, and the ring road would still give scale.

5. Help lines (f39492, f39578, f39594 c6-help): yes, they read as a claim. Solid lines run into Moscow from St Petersburg, Nizhny Novgorod and a third, unnamed origin off the bottom edge, like dispatched convoys. The St Petersburg dot is cut by the top edge. At 658.2 s the frame is a near-empty olive field with only Moscow.
Fix: delete `lines` and the origin cities in c6-help. Merge the shot into c6-country (globe) with "HELP FROM OUTSIDE" on the highlighted country, or use the city map at MKAD width with that one label.

6. "OUTSIDE THIS BLAST'S RINGS" is in the wrong place (f31516 c5-past). The label sits on the Kremlin, inside the 17 km ring, so it says the opposite. In the same frame the radar and most airports are out of view and one interceptor site is under the source caption.
Fix: move the label to a point well outside the ring (for example off(GZ, 20, 14)), move "NOT THE SAME AS WORKING" outside too, and widen or re-centre so all sites and airports sit clear of the caption.

7. Site label with no site (f05161 c1-10kt): "VNUKOVO SITE" floats over streets with no dot, because the site is out of frame and the label was clamped in. The Skhodnya disc is cut by the top edge.
Fix: in c1-10kt, centre between the two sites with widthKm of about 80 or more.

8. "THIS ONE IS REAL" (f12136 c2-nodoubt) is a red marker on a point in Central Asia in a SIMULATION shot. On a phone it reads as "this is a real attack, happening there".
Fix: delete the marker. The existing caption "In our scenario there is no doubt" is enough.

9. Question and phrase labels are pinned to random places with dots, so they read as named locations or targets:
- f01927 o-how: "HOW FAR?", "STREET BY STREET", "WHAT IS LEFT?"
- f07752 c1-ask: "EVER HIT A WARHEAD?", "HOW CLOSE HAS IT COME?"
- f12954 c2-board: "AIMED WHERE?", "WHAT IS ON BOARD?"
- f18862 c4-m5: "MINUTE FIVE" (dot in Central Asia, away from the arc head)
- f19809 c4-nothing: "NOTHING ELSE COMING" (dot in China)
- f14956 c3-russia: "RUSSIA HAS ABOUT THIS SIZE" (dot in Siberia)
- f38021 c6-grid: "A FEW LARGE PLANTS" reads as a plant position, which the director notes say is not sourced.
Fix: move these to `caption`, keeping dots only for real places (Moscow, the launch point).

10. "THE ONE CITY HIT" and "THE REST: UNTOUCHED" collide (f39872 c6-country). The second marker's dot is hidden under the first label and the two plates read as one line.
Fix: move "THE REST" to about [110, 66] or [100, 55], clear of the first plate, or make it a caption.

11. 1961 is in the wrong place and nearly empty (f08297 c2-1961). "A SOVIET TEST RANGE" sits at 66E 51N with no marker, on a blank field with a border line. To my knowledge the range was Sary Shagan near Lake Balkhash, about 46N 73E. research.md B4 names no site, so have it sourced before naming it.
Fix: source the range and put a marker on it, with Moscow also in frame. Otherwise drop the location and use a globe of the USSR or Russia with "4 MARCH 1961" as a caption.

12. Other near-empty frames (dark field with a dot or two):
- f10474 c2-petrov: only Moscow and Nizhny Novgorod on a blank field. St Petersburg and Minsk have left the frame by the end. Fix: hold widthKm at 1800 or more, or use a city shot.
- f03474 c1-radar: three labels on empty countryside. Fix: widen to about 75 km so the ring road is in view.

Fix in the same pass

13. f24779 c5-20psi: "GARDEN RING" is washed out under the fireball glow and barely readable. Fix: move it to off(GZ, -3.2, -1.5), on the ring and outside the glow.

14. Near-still risk: every map and globe camera moves, and no map shot goes much over 6 s without a new item, so I see low risk there. The exception is f33773 c6-day, a static "1 DAY +" card held 7.7 s. Fix: cut it at about 4 s and return to c6-advice or go early to a city view for the "unless" sentence. c3-split and c3-sizes (5.7 s each) are acceptable.

15. Who is against whom: Russia is highlighted and the launch point is labelled arbitrary with no attacker, which matches the script. No change.

## Shorts (2026-12-28): FAIL

Checked against shorts.json: 41 stills at 1080x1920 from the three staged Shorts, plus 3 extra on the s1 number card. Hook plan is ON and `studio hooks` is OK.

What passes
- Lengths are 40.2 s (s1), 44.7 s (s2) and 31.6 s (s3). They start on p07, p31 and p43, and end 0.35 to 0.37 s after the reward. None crosses a chapter card. Ids, kinds and titles match hooks.json.
- First frames are full and match the plan: s1 five sites ringing the city, s2 flash and fireball over the Kremlin, s3 metro lines under the damaged centre with rings.
- Title bands are readable and in the safe area. Corner tags and clocks are present and clear. No label is clipped at a frame edge. The end pill covers no text.
- thumb_a.png and the title "What If an 800 kt Nuke Hit Moscow?": 17 km matches the glass-breakage figure in the narration and the description, and the title is framed as a hypothetical. The video keeps the promise.

Blocking

1. s2, shot c5-third, f02520 and f02682 (42 to 44.7 s), "THIRD RING ROAD" is in the wrong place. The label sits inside the Garden Ring, about 1.5 km from ground zero and above the "GARDEN RING" label. A phone viewer reads the Third Ring as the inner ring, on the line that pays off the Short ("about as far as the Third Ring Road"). Its anchor (37.60154, 55.70335) is 5.4 km south, under the subtitle area in 9:16, so the label is pushed up.
Fix: in shotlist.py give c5-third a `short` override for `labels` (it replaces the whole list, so repeat "MOST BUILDINGS FALL" and "GARDEN RING" unchanged) and anchor "THIRD RING ROAD" at [37.534, 55.7433], the west side of that ring in geo.json, keeping t 3.55. Re-run shotlist and check f02520.

Fix in the same pass (not blocking)

2. s1, f01188 and f01800: the northern interceptor site drifts behind the title band, so the frame shows four clear sites while the Short says five. Fix: a `short` override on those c1 cameras that centres a few km further north.

Notes

- s1 holds one map view for most of its 40 s, with only label changes and two number cards. A push toward a site at s1-rehook would help.
- s2, f02100 to f02682: "MOST BUILDINGS FALL" repeats the ring label "BUILDINGS FALL · 6.3 KM". The `short` override in item 1 could drop it.
- thumb_a: the "GLASS SHATTERS" tag is very small at 168x94, so "17 KM FROM KREMLIN" beside a large orange disc can read as destruction to 17 km. A larger tag would help.
- Seen while checking item 1, long video unchanged in verdict: at 429.5 s the "THIRD RING ROAD" label is also pushed about 1 km north of its road (outside the Garden Ring, so it does not mislead as badly). The same west anchor would fix it.

## 2026-12-29: re-screen after the final-gate hold: PASS

Checked: build/stills, build/stills_s1b, the opening and ending frames of build/stills_s1, build/stills_s2, plus new renders (16 long, 9 Short 1, 7 Short 2, 8 Short 3, kept in /tmp so build/stills is untouched). validate.txt is "ok" (no retention: or pace: lines). Hook plan ON, `studio hooks 047` OK.

Final-gate findings

1. P0, air burst: FIXED. f24270 and s2 at 15 s show "KREMLIN: DIRECTLY BELOW". The s2 subtitle reads "The Kremlin sits directly below it," and words.json continues "and we would expect it to be destroyed". A search finds no "vaporis" in the script, shot list, staged episode.json files, words or metadata. The only hits are research.md:94 (now says not to claim it) and the director note. captions.srt is not built yet, so it must come from the new words.json at package time.
2. Count-up number cards: unchanged, accepted (minor). The final values are right.
3. 1961 range not marked: unchanged, accepted (minor). research B4 gives no location, so none is claimed.
4. Short 1 static: FIXED. The framing now changes between the full ring, the Sofrino close view, the five-site push out, the west and east pairs and the radar close-up. All five sites are in frame by the end of c1-five (15.7 s).

Low scores

- Map readability (thin labels): FIXED. "About 48 km north-east of central Moscow" (f03000) and "Our one warhead must pass this ring" (f08730) are captions and read clearly.
- Subject and fidelity: the 1961 globe is unchanged (item 3).

Shorts windows: PASS

- s1 66.648 to 106.8 (40.2 s), ends on "1 OR 2". s2 386.328 to 431.411 (45.1 s), ends on "the Third Ring Road or just beyond it". s3 564.77 to 595.981 (31.2 s), ends on "today." Each starts on its paragraph and none crosses a chapter card.
- First frames match hooks.json (five sites ringing the city, flash over the Kremlin, metro lines under the damaged centre). Title bands, tags and clocks are clear. "THIRD RING ROAD" is now on the west side of its own ring.

End slate: 680.76 to 698.2, 10.0 s after the last word (688.2). Banner 3.67 to 7.17 s is over the moving flash, clear of tag and clock.

Non-blocking, fix only if the shot list is touched again

1. c2-pass, f08580 (143 s): a site disc sits under the "REAL HISTORY" tag, and the caption says "this ring" while only two sites are in view. At f08730 to f08772 (145.5 to 146.2 s) two of the five discs are hidden behind the source line and the caption. The tag and text stay readable. Fix: in the c2-pass camera, start at about 110 km instead of 50 km, and end at about 180 km centred near [37.6, 55.84].
2. Short 1: the Sofrino disc passes behind the title band in some c1 frames (stills_s1b f00570). Fix: centre those `short1` cameras a few km further north.
3. Short 2: "KREMLIN: DIRECTLY BELOW" ends close to the right edge (inside the frame), near the YouTube button column. Fix: a `short` override moving it about 0.2 km west.
