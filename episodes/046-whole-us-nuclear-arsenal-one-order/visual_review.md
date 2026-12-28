FAIL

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
