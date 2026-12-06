FAIL

Checked: build/validate.txt ("ok": no `retention:` or `pace:` lines), episode.json, contact.png and all 8 stills. Last spoken word ends 655.8 s and the end slate runs 648.312 to 665.8 s, so the slate is 10 s after the last word. Music plan runs to 665.8 s. The end slate keeps its half-empty layout (it is correct). No `shorts.json` exists yet, so Shorts were not reviewed. The banner is set at 3.7 to 6.7 s over `open-run` / `open-flash` (region shots, moving, SIMULATION tag), which is correct on paper. No still was supplied for the cold open (0 to 8 s), so the banner's readability and its clearance from the corner tag are unverified.

Findings

1. f38850.png (about 647.5 s, shot `c6-end`, 640.89 to 648.312 s, 7.4 s): near-empty frame. It shows a dark grid with a single red ring and the label "HOUR ZERO", a sliver of Taiwan at the left edge, and "THE LINE, CROSSED ONCE" and the "DAY 01" clock. Nothing new arrives for 7 s on the closing shot. Fix in shotlist: widen `c6-end` `widthKm` from about 200 to about 700 so Taiwan, the Chinese coast and the Ryukyus are all in frame. Add a second label or ship marker. Split the shot at a sentence into two camera moves. Move "THE LINE, CROSSED ONCE" off the island outline (it touches the Yonaguni islets).

2. f25500.png (about 425 s, shot `c4-whynot` 424.826 to 427.43 s): a wide map with no label, marker, ring or line. Only coast outlines and a 500 KM scale are visible. The subject of the narration is not shown. Fix: add `labels` and `lines` for the point being discussed (target and path, or the two sides), or cut to a tighter region on the named subject. Add `legend` or `countryLabels` (CHINA, TAIWAN, JAPAN) so the map shows who is against whom.

3. f30900.png (about 515 s, a `c5` city shot, T+07:00): the blast rings sit on a plain dark field with no street basemap, so it reads as a near-empty frame with a diagram. If this is a city shot, the `video/public/city/<slug>.json` basemap did not load. Also, "FIREBALL", "20 PSI", "5 PSI" and "BURNS" labels are stacked over the rings and overlap the ring lines, and "BEYOND 3.7 KM: NO BLAST EFFECT" floats far from the subject. Fix: fetch or fix the city basemap (`node scripts/fetch-city.mjs`), or switch to a region shot with the sea around the target. Move the labels outside the rings with leader lines.

4. f11340.png (about 189 s, shot `c2-japan`): the label "YONAGUNI, JAPAN" is printed over the island outlines (the marker dot sits left of the islets, and the text covers the islet shape). The marker is not on the island. Fix: offset the label above the island and put the dot on Yonaguni. The frame also shows no China or US side, so it does not show who is against whom. Add `countryLabels`.

5. f19830.png (about 330 s): "OUR CHOICE OF PATH" and "NOT A KNOWN CHINESE PLAN" sit on the Chinese coast outline, and the second label's left end overlaps the coast line. The red path line is clear. Fix: shift both labels about 150 px right and into the sea. Keep their order, since they are stacked.

6. f31200.png (about 520 s, Hiroshima, REAL HISTORY): the tag is correct and the label is readable. The source caption at the bottom-left wraps to two lines ("FAS Status ... Power Report / 2025") and sits close to the frame edge. Fix: shorten it to "FAS 2026; Pentagon 2025". The frame has no ring or comparison to the Taiwan blast, so the Hiroshima 15 kt comparison is only a label. Consider overlaying the same 8 kt rings from the scenario.

Passes: f01980.png (chapter card, REAL DATA tag, title fully inside the frame, 3.7 s). f39600.png (end slate, "NEXT SCENARIO" box and the bottom-left space left open, "Poland: one Iskander..." line has no date or schedule).

Verdict basis: findings 1 to 3 are near-empty or subject-less frames, and the spec treats each as a finding that must be fixed before approval. The stage `visual_approved` was NOT set. Director: fix 1 to 5, re-run `python -m studio stills 025-taiwan-strait-nuclear-warning-shot 425s 515s 640s 189s 330s` and include the cold open at 2s, 5s and 8s so the banner can be checked.
