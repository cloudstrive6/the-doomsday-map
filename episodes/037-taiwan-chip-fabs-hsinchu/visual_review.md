PASS

Round 1 visual screen. Frames are build/stills/f<frame>.png at 60 fps. All fixes are in shotlist.py unless noted.

validate.txt says "ok": 0 `retention:` lines and 0 `pace:` lines. The end slate tail is correct (last word 681.8 s, end 691.8 s). The banner (3.77 to 6.77 s) is readable and clear of the corner tag and clock. The flash lands at about 4.2 s on Hsinchu. No thumbnails or Shorts exist yet, so none were judged.

## Blocking

1. f13951 (c3-economy, 232.5 s; same at f13920): "TAIPEI" is a label with no dot, pushed to the top edge beside "HSINCHU". It reads as a second town next to Hsinchu, so it is in the wrong place. "HSINCHU" also sits well below its dot.
   Fix: `c3-economy` camera `[([121.0, 24.3], 720), ([121.0, 24.3], 560)]`, so both Taipei (25.04 N) and Hsinchu are in frame. Check that the two labels attach to their dots.

2. f07145 and f07367 (c1-south, 119 to 123 s): the "HSINCHU" label floats at the top with no dot. In f07367 the city it names has left the frame and the clamped label sits east of Taichung.
   Fix: `c1-south` second key `([120.6, 23.8], 520)` instead of `([120.6, 23.6], 420)`.

3. f05084 (c1-kaoh, 84.7 s): the yellow dashed line runs off the top edge to nothing. Hsinchu and its label are gone, so the "too" in "KAOHSIUNG: 2 NM TOO" has no referent.
   Fix: `c1-kaoh` camera `[([120.8, 23.9], 520), ([120.7, 23.8], 500)]`.

4. f28643 (c5-centre, 477.4 s): "HSINCHU CENTRE: ABOUT 5.5 KM" is printed over the basemap text "NORTH DISTRICT". "NOT A FLATTENED CITY" also sits on basemap lettering. There is no dot for the city centre, so the viewer cannot tell what is 5.5 km away.
   Fix: `c5-centre`: move the centre label to `offp(HCITY, -1.0, -0.6)`. Add a small marker ring at HCITY (see item 5). Move "NOT A FLATTENED CITY" to `offp(GZ, -3.5, -4.0)`.

5. City shots draw no `cities` dots at all (CityMap.tsx renders only labels and rings), so every named site is a floating tag:
   - f19780 and f20198 (c4-ahead): "TSMC HQ AND FAB 12A" and "FAB 20 (2 NM)".
   - f25147 and f25500 (c5-tsmc): "TSMC HQ: ABOUT 400 M" and "FAB 20: ABOUT 1 KM". This is the key distance beat.
   - f28349 (c5-centre): Hsinchu centre.
   - f03679 (c1-flash-park): the park target.
   - f02264 (c1-water): the reservoir.
   Fix: add a small solid ring (about 0.05 to 0.1 km, scaled to the view) at HQ, FAB20, HCITY and BAOSHAN in those shots. Alternatively the engine can draw `cities` on city shots. Put each label right beside its ring.

6. f29325 (c5-wind, 488.8 s; also f29190): the thick white wind line is drawn through the label "WINTER WIND: FROM THE NORTH-EAST".
   Fix: `c5-wind` label to `[122.2, 25.15]` (east of the line), or end the line short of the label. Keep it inside the right edge.

7. f30810, f30900 and f30951 (c5-abroad, 512.8 to about 516 s): a dark Asia globe with no marker, label or arc, only "TSMC fab list, 2026". The subject is missing for about 3 s. f31281 then shows "JAPAN: PRODUCING, OLDER CHIPS" squeezed onto the limb of the globe.
   Fix: `c5-abroad`: put the Kumamoto marker at `a + 0.2` with the label "JAPAN", and add the status text on the word. Hold the second camera key near `(35, 170, 500)`, so Japan and Arizona are both well inside the disc.

8. f38203 (c6-dresden, 636.7 s): a near-empty flat field with one dot and an unidentifiable stretch of border. Nobody would know this is Germany.
   Fix: widen `c6-dresden` to about 1,300 to 1,600 km and add a "GERMANY" countryLabel.

9. Opening 90 s, the 8 s shot limit: `c1-need` runs 8.8 s (40.9 to 49.7 s) and `c1-tsmc` runs 8.2 s (70.1 to 78.3 s). validate.txt does not flag either.
   Fix: split each at a spoken word, for example `c1-need` at "power" and `c1-tsmc` at "research", with a change of framing.

## Should fix in the same pass

10. f02047 and f02264 (c1-water): at 24 to 8 km wide, the reservoir the shot is about is an almost invisible dark-blue shape on near-black. At 34 s only "TRUCKS CARRIED WATER" is on screen.
    Fix: add a teal outline or ring around the reservoir from the start of the shot, and frame it closer.

11. f07666 (c1-routes): a ship chevron sits on the "SEA ROUTES" label and another on the "200 KM" scale bar. f39211 (c6-wholewar) has a mark over the "500 KM" scale text.
    Fix: move the ship paths or labels so chevrons stay clear of both.

12. f27535, f29668 and f31895 (c5-burns, c5-notoll, c5-why): the basemap name "HSINCHU" is crammed against or under the SIMULATION tag at the top left.
    Fix: nudge each city camera centre by a few hundred metres so the name sits clear of the tag.

13. f03164 (c1-grid, "BY ONE ESTIMATE" alone at the south tip) and f13951 ("THOSE WAR GAMES", "NO STRIKE LIKE THIS" scattered in open sea): these read as stray notes, not map labels.
    Fix: replace them with one plain label each, for example "TSMC: ABOUT 8% OF POWER" and "WAR GAMES: NO NUCLEAR STRIKE ON HSINCHU". Check that the wording matches the script.

## Round 2

FAIL

Fresh stills: 156 frames, at least one late in every shot, plus the round 1 timestamps. validate.txt is "ok": 0 `retention:` lines, 0 `pace:` lines. End slate tail is correct: last word 681.8 s, end 691.8 s (10 s), and music runs to 691.8 s. No thumbnails or Shorts yet, so none were judged.

### Round 1 findings

1. Fixed. f13950/f13980: TAIPEI and HSINCHU each sit on their own dot, both in frame.
2. Fixed. f07140/f07380: HSINCHU keeps its dot and stays in frame.
3. Fixed. f05082/f05090: the dashed line runs HSINCHU to KAOHSIUNG, both named.
4. Fixed. f28644: centre label is clear of "NORTH DISTRICT" and has a dot; "NOT A FLATTENED CITY" is readable.
5. Fixed for every shot listed: dots at f19961 (HQ, Fab 20), f25519 (same), f28644 (centre), f03688 (park), and the teal reservoir outline. New dot problems are items 16 to 18 below.
6. Fixed. f29338: the wind line stops short of its label.
7. Fixed. f30828 onward shows JAPAN, f31200/f31299 show Arizona and Japan well inside the disc. The bare globe at f30792 lasts under half a second.
8. Fixed. f38202: Germany outlined and named.
9. Fixed. c1-need 5.7 s + c1-need2 3.1 s; c1-tsmc 5.9 s + c1-tsmc2 2.3 s. No shot over 8 s in the first 90 s.
10. Fixed. f02040: the reservoir is large and traced in teal.
11. Fixed. f07675: no chevron on "SEA ROUTES" or the scale; f39218: the 500 KM scale is clear.
12. Fixed. f27552, f29677, f31902: nothing crowds the SIMULATION tag.
13. Fixed. f03171 and f13950 now carry plain statements.

### Blocking (new)

14. f32990 (c6-day1, 549.8 s): "PARK HIT" has no dot. Hsinchu is above the top edge and the clamped red label sits beside the yellow TAICHUNG dot, so Taichung reads as the place that was hit. This is a wrong place (missed in round 1).
    Fix: `c6-day1` second camera key `([120.6, 23.8], 520)` instead of `([120.6, 23.4], 420)`. Check the first frame of the shot too.

15. f31667 (c5-samsung, 527.8 s): the red HSINCHU target ring is cut in half by the bottom edge; the island is a sliver. The beat is "the blast touches none of these" and the struck point is off the frame.
    Fix: `c5-samsung` camera `[([125.0, 30.6], 3400), ([125.3, 30.6], 3200)]`. Keep the Samsung dot and label clear of the top edge.

16. f04519 then f04680/f04682 (c1-tsmc, c1-tsmc2, 75 to 78 s): the same dot at the same point (HQ) is labelled "TSMC HEADQUARTERS" and then "TSMC R&D CENTRE". research.md A4 lists them as separate facilities and gives no coordinate for the R&D centre.
    Fix: `c1-tsmc2`: remove `cities=[mk(HQ, ...)]` and replace the pointed label with one that claims no position, for example "ALSO IN THIS PARK: TSMC R&D CENTRE". Alternatively use a sourced coordinate for the centre.

### Should fix in the same pass

17. f20514 (c4-umc, 341.9 s): two unnamed teal dots (HQ, Fab 20) sit between "SAME PARK: UMC" and "SAME PARK: MEDIATEK", so they read as unidentified UMC or MediaTek sites. f26169 (c5-plant) has one unnamed teal dot.
    Fix: drop `cities` from `c4-umc`; in `c5-plant` name the dots or drop them.

18. f33540 (c6-quake, 559.0 s): "TSMC, HSINCHU" floats with no dot.
    Fix: add `cities=[mk(HQ, None, color=TEAL)]` and put the label at `HQ`.

19. f34942 (c6-weeks) and f38440 (c6-replace): an arc leaves the globe into black space and ends in a small hook, because its Taiwan end is behind the globe. It looks like a render fault.
    Fix: remove that arc, or turn the camera so both ends are on the visible side.

## Round 3 (final)

PASS

Fresh stills from the episode.json written at 05:50:44 (127 shots, 691.8 s), four frames in each of the eight shots that differ from the round 2 screen, start to end. validate.txt is "ok": 0 `retention:` lines, 0 `pace:` lines. No other shot changed, so the round 2 results stand for the rest, including the 10 s end slate. No thumbnails or Shorts exist yet, so none were judged.

14. Fixed. c6-day1: PARK HIT has its own target dot on Hsinchu from the first frame to the last, well apart from TAICHUNG.
15. Fixed. c5-samsung: the Hsinchu target ring, all of the north of Taiwan, Samsung and Kumamoto are inside the frame throughout.
16. Fixed. f04577 (c1-tsmc2): no HQ dot; "ALSO IN THIS PARK: TSMC R&D CENTRE" sits clear of the plant blocks and claims no position.
17. Fixed. c4-umc has no unnamed dots; c5-plant names both (TSMC HQ, FAB 20).
18. Fixed. c6-quake: "TSMC, HSINCHU" is attached to its dot.
19. Fixed. c6-weeks has no arc; in c6-replace both ends of the arc are on the visible side (f38462).

### Not blocking (no further round needed)

20. f25611 (c5-plant, first second or so): "TSMC HQ" is clamped under the T+06:00 clock while its dot is still off frame to the upper right. It does not overlap the clock, and the camera pans to the dot. If the shot list is touched again, give that label a `t` of about 1.5 s after the shot starts.
21. c6-weeks, first frames: the globe carries no marker until "BUYERS LIVE ON STOCK" arrives about 1.4 s in. If the shot list is touched again, bring that marker in at the start.

## Shorts, round 1 (2026-12-22)

FAIL

The long-video verdict (round 3, PASS) stands; the first line now reads FAIL because of the Shorts. Vertical stills are in build/stills_shorts/s1, s2, s3 (first 3 s, two per shot, last 3 s). Frame names are at 60 fps.

Windows: s1 55.0 s, s2 58.9 s, s3 41.5 s, all inside 30 to 60 s. All start on a paragraph (p42, p23, p30) and end at a paragraph end on a payoff (p45 buyers and device makers, p28 the burst, p33 TSMC inside the ring). s1 and s2 are longer than the craft guide's 30 to 45 s; CLAUDE.md allows 60, so this is not blocking.

Packager concerns. s3: the chapter card is not shown (shorts.py drops chapter shots), but the concern holds because the flash is lost, see S1. s1: the first line "How long until the world runs short?" is clear under the title "ONE NUKE ON HSINCHU / THEN CHIPS RUN SHORT?". No change.

### Blocking

S1. All three, first shot (s1 c6-war, s2 c4-lift, s3 c5-fire): the dropped chapter card stretches the shot back to 0, but its relative times are not moved, so everything in it runs about 3.4 s before the narration. s3 has flashT -1.4: no flash anywhere in the Short (f00000 to f00180 show a fireball already burning, no white frame at f00129), while the sound mix has the boom at about 2.0 s. s2 f00180 shows "LIFT-OFF, FUJIAN" under "Taiwan time", about 3 s before "lifts off". s1 "THE WAR DECIDES" appears at 5.5 s, spoken at about 9 s.
    Fix in studio/shorts.py, shot_list(), right after s["start"] and s["end"] are made relative and before the `short` overrides are applied:

        lead = s["start"] if not shots else 0
        if lead > 0:
            for k in s.get("camera") or []:
                if k["t"] > 0: k["t"] = round(k["t"] + lead, 2)
            for key in ("labels", "cities", "sites", "rings", "zones", "markers", "ships", "lines", "arcs"):
                for it in s.get(key) or []:
                    for f in ("t", "t0", "t1", "until"):
                        if it.get(f): it[f] = round(it[f] + lead, 2)
            if s.get("flashT") is not None:
                s["flashT"] = round(s["flashT"] + lead, 2)

    This gives s3 a flash at 2.0 s, in step with the boom. No window in shorts.json needs to move.

S2. s2 f00000 to f00120: a dim map with only the China coastline; no target, launch point or Taiwan island (s2 opens on neither the strike nor the named target). With S1 applied, lift-off moves to about 5.9 s, so this needs its own fix.
    Fix in shotlist.py, add to c4-lift: short={"camera": [{"t": 0, "center": [119.2, 25.35], "widthKm": 620}, {"t": 8.44, "center": [119.4, 25.3], "widthKm": 600}], "cities": [{"at": LAUNCH, "kind": "base", "color": AMBER, "size": 10, "label": "LAUNCH SITE (SIM)"}, {"at": GZ, "kind": "target", "color": RED, "size": 11, "label": "HSINCHU CHIP PARK"}]}. Both points must be in frame and both labels inside it at f00000.

S3. s3 frame 0 after S1: the fireball and its label will not arrive until 2.0 s, leaving an unmarked city map.
    Fix, add to c5-fire: short={"sites": [{"at": GZ, "color": RED}], "labels": [{"at": offp(GZ, 0, 0.35), "text": "AIM POINT: CHIP PARK", "color": RED, "until": 2.0}, {"at": offp(GZ, -0.3, 0.22), "text": "ABOUT 280 M ACROSS", "color": WHITE, "t": 4.3}, {"at": offp(GZ, 0.3, -0.28), "text": "SMALLER THAN HIROSHIMA", "color": YELLOW, "t": 7.44}]}.

S4. s2 f03289 to f03530: the "FULL SIMULATION ON THE CHANNEL" pill is printed over "AIR BURST OVER THE PARK" (the label is unreadable; only "AIR" shows at f03289).
    Fix, add to c4-burst: short={"labels": [{"at": offp(GZ, 0, -1.0), "text": "AIR BURST OVER THE PARK", "color": RED, "t": 1.0}]}.

S5. s3 f02311 to f02488: the same pill is printed over "5 PSI · 1.354 KM" (only "354 KM" shows).
    Fix, add to c5-tsmc: short={"rings": [dict(ring("p20", 0), t=-2.0), dict(ring("p5", 0), t=-2.0, angle=180)]}, so the 5 PSI label sits at the bottom of the ring. Check it stays clear of the subtitle.

### Should fix in the same pass

S6. s1 f01231 to f01849 (c6-intact): the "THIS TIME: A NUCLEAR BURST" plate covers the Hsinchu target dot it names.
    Fix, add to c6-intact: short={"cities": [{"at": GZ, "kind": "target", "color": RED, "size": 11}], "labels": [{"at": [121.0, 25.45], "text": "THIS TIME: A NUCLEAR BURST", "color": RED}, {"at": [120.9, 23.6], "text": "IN 2024, POWER AND TOOLS WERE INTACT", "color": YELLOW, "t": 1.09}]}.

### After the fix

Run `python -m studio shotlist 037-taiwan-chip-fabs-hsinchu`, render the three Shorts stills again and re-screen. Check s3 frames at 0, 2.0 and 3 s, s2 at 0 s, and the last 3 s of s2 and s3. The `short` keys do not change the long video.

## Shorts, round 2 (2026-12-22)

FAIL

S1 to S6 are all fixed. One wrong label placement in s1, missed in round 1, still blocks. Fresh vertical stills of all three Shorts from the staged episode.json (which matches what studio/shorts.py builds from the current source): first 3 s, start, middle and end of every shot, last 3 s.

### Round 1 findings

S1. Fixed. s3 flashes white at f00120 (2.0 s), with an unburnt map before it and the fireball after. s2 carries no early lift-off text. s1 "THE WAR DECIDES" is on screen at f00570 with "The war does."
S2. Fixed. s2 f00000: launch site, Taiwan and "HSINCHU CHIP PARK" all in frame and labelled.
S3. Fixed. s3 f00000 to f00060: "AIM POINT: CHIP PARK" with a red dot.
S4. Fixed. s2 f03435 to f03530: "AIR BURST OVER THE PARK" is clear of the pill and subtitle.
S5. Fixed. s3 f02401 to f02488: "5 PSI · 1.354 KM" reads in full, below the pill.
S6. Fixed. s1 f01666 to f01874: the Hsinchu dot is visible below "THIS TIME: A NUCLEAR BURST".

Long video: with the `short` keys removed, all 127 shots and the top-level fields of episode.json are identical to the visual-approved commit (1b08f95). Sample stills (250, 300, 325, 374, 395, 420, 540, 565 s) show no new fault. The long-video PASS (round 3) stands.

### Blocking

S7. s1 c6-day1, about f00946 to f01116 (15.8 to 18.6 s; seen at f01020 and f01111): "KAOHSIUNG: CHECKS" is stacked above "TAINAN: CHECKS", well north of its city. The southern dot, which is Kaohsiung, has no label, so Kaohsiung reads as lying north of Tainan. This is a wrong place. Cause: the dot sits below the Shorts label safe box (SafeLabel.tsx, bottom edge y = 1150), so the label is pushed upward. The long video places it correctly (548.5 s).
    Fix in shotlist.py, add to c6-day1: short={"camera": [{"t": 0, "center": [120.9, 23.2], "widthKm": 700}, {"t": 7.77, "center": [120.6, 23.2], "widthKm": 640}]}. Tested on a temporary copy of the s1 shot list: all four city labels sit on their own dots and "PROTECT STAFF" stays clear. Then run `python -m studio shotlist 037-taiwan-chip-fabs-hsinchu` and re-check s1 f00660, f01020 and f01105. Do not use a separate `labels` entry for Kaohsiung: tested, it stacks further north.

### Not blocking

- s2 f00000 to f00500: the opening map holds for 8.4 s with only a slow zoom and the subtitles changing. If c4-lift is touched again, use a stronger push toward the launch site.
- s1 f03295: the "MEDICAL DEVICE MAKERS" dot has drifted to the left edge and its halo is slightly clipped; the text is whole.

## Shorts, round 3 (2026-12-22, S7 only)

PASS

Re-rendered s1 vertical stills f00660, f01020 and f01105 (build/stills_shorts/s1_s7) from the staged s1 episode.json with the c6-day1 `short` camera. Scope was S7 only; the round 2 results stand for everything else.

S7. Fixed. f01020 and f01105: PARK HIT, TAICHUNG, TAINAN and KAOHSIUNG each sit beside their own dot, in north to south order, with Kaohsiung below Tainan. All labels are inside the frame and clear of each other, the title band, the SIMULATION tag, the DAY 1 clock and the subtitle. f00660: PARK HIT is on Hsinchu, with Taiwan fully in frame. At f01020 "PROTECT STAFF" is still fading in; it is fully readable at f01105.
