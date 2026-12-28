PASS

Visual screen round 1, episode 046. Frames are in build/stills/ (name = fNNNNN at 60 fps; shot id and time given). 123 stills, one near the end of every non-chapter shot plus the cold open. build/validate.txt reads "ok" (no retention: or pace: lines). No thumbnails or Shorts exist yet, so none were judged.

## Blocking

1. Labels pinned in the frame while their marker is outside it, so they name the wrong place (SafeLabel pulls in any label within 25% of the edge). Fix each camera so the marker is inside at both ends of the move, or drop that city label.
   - c1-bombers f06840 (114.0 s): "MINOT" sits below the real edge with no square, "BARKSDALE" has no square. Only Whiteman is marked while the narration talks about bomber bases. Use widthKm about 4200 to 4600, center [-97, 40.5].
   - c2-1991 f09924 (165.4 s): "MINOT" and "BARKSDALE" have no squares. Same fix (last two keys).
   - c3-bombers f15702 (261.7 s): "MINOT" and "BARKSDALE" have no squares; the frame has no marker at all. Same fix.
   - c4-wait f26832 (447.2 s): "MINOT" and "BARKSDALE" have no squares under "BOMBERS HAVE NOT LEFT". Same fix.
   - c3-first f17580 (293.0 s): "UZHUR FIELD" is pinned top right, thousands of km from Uzhur, and the Kozelsk dot is cut by the left edge. Widen to about 6000 km centred near [63, 55], or take Uzhur out of this shot.
   - c3-aim f17160 (286.0 s): "SUBMARINE HARBOURS" is pinned at the top with no marker. Use center [62, 61], widthKm about 7500 on the last key.
   - c6-cities f38322 (638.7 s): "BASE BESIDE SEVEROMORSK" has no marker. Raise the center latitude to about 62 and widen the last two keys to about 6000 to 6500.
   - c4-longest f25866 (431.1 s): "WYOMING FIELD" floats over the Greenland side of the globe; Wyoming is not visible. Hold the camera where Wyoming shows while it is named (key near lat 65, lon -100), or end that marker with `until`.
   - c3-officers f14808 (246.8 s): "MALMSTROM" has no square. Use center about [-106, 48], widthKm 1500.
   - open-doors f01062 (17.7 s) and c4-silos f19884 (331.4 s): "WYOMING" has no base square (off the bottom). c1-silos f06192 (103.2 s) and c3-silos f15156 (252.6 s): the F.E. Warren square is cut by the bottom edge. Move these centers south (about [-106, 44.8]) and do not zoom tighter than about 2100 km.

2. c2-timeline f12300 (205.0 s): text printed over text. "SILO CREWS: A FEW MINUTES" and "SUBMARINES: ABOUT 15" overprint into an unreadable string, and the cursor strikes through "30 MIN". Shorten the first segment label to "Silos: minutes" (it has about 160 px), and set cursorTo to 29 or drop it.

3. c1-treaty f07776 (129.6 s): "THE LAST ONE" is on a target marker on Moscow. Next to a nuclear map it reads as "Moscow is the last target", which contradicts "Moscow is not an aim point". Delete that marker and put "LAST LIMIT: EXPIRED" on a neutral Arctic point (ring, white), or label Moscow only "MOSCOW" with no target icon. In open-left f01902 (31.7 s), change "AFTER THE LAST ONE" to "AFTER THE LAST WARHEAD".

4. Opening banner timing (f00276, f00330, f00444). The banner runs 4.2 to 7.7 s. It opens on the approach, and leaves before "simulation" has finished (7.46 to 8.00 s) and before "it has not happened" (8.58 to 9.46 s). A 3.5 s banner cannot cover 4.45 to 9.46 s. Fix: set FL = 5.2 (flash lands on "near Yasny"), banner start 5.2, end 8.7. Change b0 to FL and the open-approach clock to 34*60 - FL. The banner then covers the first nuclear image and "This is a simulation", with the flash still inside 8 s.

5. Near-empty frames (dark or flat field, one marker or none). Each needs a wider view, a city or globe shot, or more real geography and markers.
   - c5-warhead f29010 (483.5 s): near black, one road, one dot, one label. Add the 1 km and 2 km "from the silo" rings and the villages from the start, or tighten until the road and water read.
   - c4-return f28686 (478.1 s): the same dark field with one thin circle. Widen to include Yasny town and the river, with their labels.
   - c4-plesetsk f22488 (374.8 s), c4-ground f25200 (420.0 s), c4-uzhur f26430 (440.5 s), c6-empty f34596 (576.6 s): flat khaki field, one dot. Widen to about 3000 to 4000 km so coast or borders and neighbouring targets show, or use a globe.
   - c1-howfast f08172 (136.2 s), c2-suppose f13164 (219.4 s), c2-last f10938 (182.3 s): flat blue field with one or two squares. Widen to show the US coastline and all the bases.
   - c1-steppe f02640 and c1-choice f03312: a thin ring on black. Lift roadTone or bring Yasny town and the roads into the frame.

6. Subject not shown, c6-fallout f36990 (616.5 s): the narration says "fallout spreads" and the map shows only target dots and the words "FALLOUT SPREADS". Add plumes (or short eastward arrows, labelled direction only) at the four fields.

## Also fix in this pass

7. Clock jump. c4-nextday f28296 (471.6 s) shows T+22:14:00; c5-warhead then shows T+34:06 with only a chapter card between, and c4-return has no clock. A viewer reads it as an error. Add to c4-return a stopped clock with clockLabel "REWIND: THE FIRST FLASH (SIM)" at 34:00, and use the same label on c5-warhead.

8. c5-windows f31968 (532.8 s): "WINDOWS BREAK · 9.8 KM" and a second "WINDOWS BREAK" are both on screen. Delete the second label.

9. c5-people f32574 (542.9 s): "THE MISSILE BASE" and "PEOPLE WORK HERE" sit at arbitrary points inside the rings, which asserts a base location we do not have. Replace with one label, "PEOPLE IN THE FIELD", or mark only a sourced location.

10. c6-estimate f39474 (657.9 s): the death-toll figure is huge, and the qualifier "A larger, different attack: not a toll for this simulation" is tiny dim grey, unreadable on a phone, under a REAL DATA tag. Put the qualifier in the large line, for example label "NRDC 2001 estimate for a larger, different attack", with "civilians killed" kept visible.

11. c6-arrow f37596 and c6-direction: the "THE SILO" label sits on the arrow and covers the Yasny dot. Move the silo name to a separate label about 30 km south of the marker.

12. c6-leaders f40386 (673.1 s): the narration names American, Chinese and Russian leaders but China has no label. Add "CHINA". China is also the same amber as Russia here and in c2-1960 and c2-thousand; give it its own neutral colour.

## Passed checks

Flash on the real silo is inside 8 s. Corner tags are present and match their shots. No label is printed over the tag or clock. No static disclaimer card. The attributed study is named on the death-toll card. The end slate keeps the half-empty layout.

---

PASS

Visual screen round 2 of 3, 2026-12-28. This supersedes the round 1 FAIL above; the first line was changed to match. 139 fresh stills (near the end of every non-chapter shot, the cold open, early frames of the fixed shots), then 5 extra frames at 13.6, 14.8, 15.8, 16.6 and 616.83 s. build/validate.txt reads "ok" (0 retention: lines, 0 pace: lines). No thumbnails or Shorts exist yet, so none were reviewed. No full render or audio was checked.

All 12 round 1 items are fixed: city labels now sit on visible markers (1), timeline text no longer overprints (2), Moscow target marker gone and "AFTER THE LAST WARHEAD" (3), banner 5.2 to 8.7 s over the flash (4), the near-empty frames now carry rings, towns or neighbouring targets (5), fallout arrows present and complete by f37010 (6), rewind clock (7), one "WINDOWS BREAK" (8), one "PEOPLE IN THE FIELD" label (9), death-toll qualifier in the large line (10), silo label off the arrow (11), China labelled in its own colour (12). No new blocking defect found: no clipped or overlapping labels, nothing over the corner tag or clock.

Non-blocking polish

1. c6-arrow f37595 and c6-direction f37751: "THE SILO" now sits on the border line, about 80 px below its marker, and reads a little detached. Move it up to about 20 km south of the marker.
2. c2-timeline f12295: the resting cursor crosses the "15 MIN" axis tick, and the axis text is very small on a phone.
3. c1-treaty f07771: "NEW START" uses a reticle-style marker on the US east coast; a plain label would avoid reading as a target.
4. open-doors f00816 (13.6 s) and c4-silos f19585: the map is bare for the first second or so before the base markers arrive.
5. open-flash: the banner fades at 8.7 s while "it has not happened" runs to about 9.5 s (the 3.5 s limit does not allow both words; "simulation" is covered).

---

## Shorts and thumbnail screen, 2026-12-28: FAIL

This sets the first line of the file. The long-video round 2 PASS above still stands. Frames are 9:16 stills named s<short>/f<frame at 60 fps>. Audio and a full render were not checked. Windows pass the structure checks: s1 30.9 s, s2 43.2 s, s3 40.8 s; each starts on a paragraph (p23, p07, p37) and ends on a paragraph end; no chapter card inside; title band and subtitles clear of YouTube's bottom overlay. The fixes below use per-shot `short` overrides in shotlist.py (so the long video does not change) or shorts.json.

### Blocking

1. s2/f02189, f02405 (c1-estimate): the label is cut at both edges, reading "VARHEADS COULD LEAVE IN THE FIRST MINUTES" / "...MINUTE". Fix: c1-estimate `short={"label": "warheads in the first minutes"}`, then re-check the width.
2. s1 title band "US SUBMARINE NUKES / 22 MINUTES TO RUSSIA": reads as a 22 minute flight. The submarines fire about 15 minutes after the order and arrive at about 22, so the flight is about 7 minutes (p23, p24). Fix: shorts.json s1 title line 2 "7 MINUTES TO RUSSIA" (yt_title can stay).
3. s3/f00060, f00247 (c6-empty): the "TATISHCHEVO FIELD" plate covers the Yasny marker, and "YASNY FIELD" sits about 300 px west of it with no marker. Fix: `short` override removing the city labels for Tatishchevo and Yasny and adding separate `labels` below each marker (about [45.6, 49.5] and [59.6, 48.5]); move "MAY BE EMPTY HOLES" to about [45.6, 46].
4. s3/f00849 (c6-doctrine): "SILOS CAN LAUNCH IN MINUTES" is printed over "YASNY FIELD". Fix: `short` labels with that line at about [55, 45].
5. s2/f00347, f02485, f02534, f02581 (c1-deployed, c1-estimate-map): the "MALMSTROM" plate hides the Minot square, so "MINOT" floats north of the US border, in Canada, with no marker. Fix: in the `short` override, drop Malmstrom's city label and add it as a separate label below its marker (about [-112, 45.5]); check that the Minot square shows.
6. Thumbnail A (build/thumb_a.png): the strike arc enters from the Atlantic and crosses western Europe into the fireball. On a picture with real coastlines this reads as the route, and the video shows no such route (silo missiles go over the Arctic; submarines fire from the Norwegian Sea and North Pacific). It implies US warheads overfly NATO Europe, so it is a factual misrepresentation on the only auto-uploaded variant. Fix without the image model: paint the streak out of video/public/thumbs/046-a.jpg left of the fireball (the fireball and text carry the frame), update `source_note`, run `package` and `thumbcheck` again. thumb_review.md counted the arc as illustration; this screen disagrees.

### Also fix in this pass

7. s1/f00000, f00060 (c4-subs): a globe with no marker, label or arc for the first 3 s; the route Short shows no route. Fix: `short` override with the two submarine markers at t 0 and the arcs starting at t0 0.
8. s2/f00000, f00060 (c1-holds): a dim US outline with no marker or number. Fix: `short` override with "ABOUT 3,700 WARHEADS" at t 0 and the base squares from the start.
9. s3 end: the window ends on "we do not simulate". Ending at about 607.4 (after "Russia's ability to fire back") lands on the line that answers the title, at about 35 s.

### Passed

s3 opens on named silo fields and its title band names Russia, so "The silo fields" is understandable with the band. s1 and s2 title bands are otherwise clear to a stranger. Corner tags and clock are present and unobstructed. All three thumbnails read at phone size with four words or fewer in the headline. B and C have no number in the headline (not auto-uploaded, not blocking). B's and C's claims are kept by the video.

---

## Shorts and thumbnail A re-check, 2026-12-28: FAIL

One blocking item is left. 57 fresh 9:16 stills (start, middle and end of every shot in all three Shorts, plus 8 frames over the first 3.5 s of s3) and build/thumb_a.png. The staged Shorts match the current episode.json. Audio and a full render were not checked.

Long video: the round 2 PASS stands. episode.json with the `short` keys removed is identical to the one at a103048 (visual approved), 122 shots.

Fixed: s2 label width (1), s1 title "7 MINUTES TO RUSSIA" (2), c6-doctrine plate clear of "YASNY FIELD" (4), Malmstrom/Minot markers (5), thumbnail A arc (6; only a very faint smudge left of the fireball under boosted contrast, not visible as a route), s1 opens with both patrol markers (7), s2 opens with the stockpile number and base squares (8), s3 ends on "Russia's ability to fire back" (9).

### Blocking

1. s3, c6-empty, 0 to about 2.5 s (round item 3, not fully fixed): "YASNY FIELD" is in the wrong place on the opening frames. At 0 to 0.5 s (f00000, f00030) the plate floats up and left of its marker, next to the two orange dots, so it reads as naming them. At about 1 to 2.5 s (f00060 to f00150) it is printed over the Yasny marker. At about 3 s it jumps below. Cause: the plate at [59.6, 48.5] collides with the Tatishchevo plate and gets re-stacked as the camera moves. Fix: in shotlist.py change `split_label("c6-empty", DOM, [59.6, 48.5])` to `split_label("c6-empty", DOM, [59.6, 53.8])`, which puts the name above its own marker. Tested on a temporary copy of the staged s3: at 0, 1, 2, 3.5 and 4.4 s the plate sits just above the Yasny marker, with no overlap and no jump.

### Non-blocking

1. s2, c1-estimate, first frame (35.54 s): only the title and REAL DATA tag on a dark field before "600 to 850" fades in.
2. s2, first frames of c1-silos and c1-subs: bare US outline for a moment before the base markers arrive.

---

## s3 c6-empty label check, 2026-12-28: PASS

9:16 stills of s3 at 0, 0.5, 1, 1.5, 2, 2.5 and 3 s (f00000 to f00180) and long-video stills at 572.5, 573.5, 574.5, 575.5 and 576.9 s (f34350 to f34614).

The one blocking item from the re-check above is fixed. In s3, "YASNY FIELD" sits just above its own marker in all seven frames: the dot stays visible (the plate covers only the top of the outer ring), it does not overlap another label, and it does not jump. In the long-video frames it sits beside its own marker, clear and unobstructed. No blocking items remain. The two non-blocking notes above still stand.
