PASS

Round 2. Checked build/validate.txt ("ok": no `retention:` or `pace:` lines), episode.json, contact.png and the 11 fresh stills. Last spoken word ends 655.8 s, end slate 648.312 to 665.8 s, so the slate is 10 s after the last word; music plan runs to 665.8 s. End slate layout unchanged (half-empty, as intended). No shorts.json exists yet, so Shorts were not reviewed.

Round 1 items re-checked
1. c6-end (f38640, f38790): Taiwan, the Chinese coast, the Ryukyu islets, Taipei, the "HOUR ZERO" ring and "THE LINE, CROSSED ONCE" are all in frame, labels clear of the islets, tag and DAY 01 clock. No longer near-empty. Fixed.
2. c4-whynot (f25590): "WHY NOT NUCLEAR?", TAIPEI, TAIWAN, the red path line and "SIMULATED BURST POINT" are visible, with the Chinese coast against Taiwan. Fixed.
3. c5 city shot (f30900, T+07:00): rings on a dark field over open sea, labels plated and legible, inside the frame, clear of the tag and clock, new shot every 4 to 7 s in c5. Accepted per the brief. Nit only: the 1 PSI ring line crosses the end of the "5 PSI · 1.354 KM" and "BURNS" labels; nudge those two labels about 40 px right if the director is touching the shot again. Not blocking.
4. c2-japan (f11340, f11460): "YONAGUNI, JAPAN" sits clear of the islets with the marker on its own; Taiwan labelled, China coast in frame. Fixed.
5. c4-path (f19800): "OUR CHOICE OF PATH" and "NOT A KNOWN CHINESE PLAN" are now in the sea clear of the coast outline. Fixed.
6. Hiroshima (f31200): REAL HISTORY tag, caption now one line "FAS 2026; Pentagon 2025", city basemap loaded. Fixed.

Cold open (f00120 at 2 s, f00300 at 5 s, f00480 at 8 s): at 2 s a moving map with DF-26 heading for Taiwan, T-03:06 clock, SIMULATION tag. At 5 s (banner 3.7 to 6.7 s) the flash and ring are in frame and "SIMULATION · NOT REAL EVENTS" is fully readable, centred, clear of the SIMULATION tag and the T+00:01 clock, over a moving region shot, covering the first nuclear image. At 8 s the afterglow fades on the target with the SIMULATION tag. No static disclaimer card.


## Shorts

FAIL

Round 2. Shot lists re-staged from the current episode.json (windows unchanged: s1 250.288 to 281.3, s2 331.552 to 377.4, s3 390.753 to 424.6) and 30 frames rendered (0.3 s plus every 3 to 6 s). Opening rule: s1 and s2 now open on the named target, so two of three pass and the set is no longer blocked on openings. Remaining fails are two label defects in s3 and one reading-order defect in s1.

Round 1 items re-checked
1. s1 opening (0.3 s): fixed. The Chinese coast, Taiwan, the DF-17 brigade marker with its dashed line, and a KADENA AIR BASE marker on Okinawa are all in frame under the "1,087 KM IN 7 MIN" band, clear of the SIMULATION tag and T-18:00 clock. Nit: labels are still ghosted at 0.3 s, and the red dashed line runs through the "DF-17 BRIGADE" text.
2. s1 c3-kadena (about 20 s): fixed. The red dashed line from the Chinese side arrives at the KADENA AIR BASE marker, Taiwan and Okinawa are both in frame; not near-empty.
3. s1 ending (c3-pm, 30.8 s): quote ending judged acceptable as a payoff only with a fix. The frame shows the REAL DATA tag, the "FULL SIMULATION ON THE CHANNEL" pill and the caption "Japanese Diet, 7 November 2025" (research.md reference gone, readable). The beat before it, "Hitting it also drags Japan in", is the consequence and the quote lands it. But the two labels read in the wrong order (see item 1 below).
4. s2 opening (0.3 s): fixed. Taiwan whole, "SIMULATED BURST POINT" with the red marker east of it, band with 8 KT. Opens on the named target.
5. s2 c4-nfu (about 6 s): fixed. "China's declared policy stays" now sits on a plate and the source line "China defence white paper, 23 July 2019" is legible; CHINA labelled, Taiwan small but in frame.
6. s2 Taiwan framing (c4-62 at 23.5 s, c4-half at 38.5 s, c4-doubt0 at 43 s): fixed. Taiwan is whole in every frame, with the burst marker and DF-26 chevron to its east; Chinese coast on the left shows who is against whom.
7. s3 opening (0.3 s): partly fixed, see item 2 below.
8. s3 legend: fixed. No legend at the bottom of any frame; the lower 20% holds only the caption and scale bar.
9. s3 last frame (c4-land, 33.7 s): partly fixed, see item 3 below.

New or remaining findings
1. s1, c3-pm (last frames, f01848): "SURVIVAL-THREATENING" is stacked above "BLOCKADE OF TAIWAN:", so it reads backwards, and a white islet outline runs through the first label. Fix: on c3-pm swap the two label y offsets (or their `at` times) in the `short` override so "BLOCKADE OF TAIWAN:" sits on top, and move both about 150 km into open sea east of Taiwan.
2. s3, opening frame (f00018, c4-h9): "US FORCES (SIMULATED)" has the US ring marker printed on top of the letters "US" and "FORCES", and the label also lies across the Fujian coast and the dashed line, so it is hard to read on a phone. A ghosted "HOUR NINE: THREE ANSWERS" caption sits behind the clock column. Fix: on c4-h9 `short` override offset the label about 250 km south-east of its marker (open sea, `offp(US, 250, -200)` style) and drop the ghosted line or start it earlier. The frame otherwise shows China, Taiwan, Japan and the US marker with a red line, which is enough to count as a subject.
3. s3, last frame (f02022, c4-land): the three stacked labels no longer collide with each other, but "MISSILE BRIGADE (SIMULATED)" is printed directly over the brigade marker and the impact ring, so the payoff point is hidden, and "CONVENTIONAL IMPACT" ends about 60 px from the right edge. No flash or ring change is visible at the landing. Fix: on c4-land move the brigade label to the left or below the marker (`offp(marker, -200, -120)`), shorten "CONVENTIONAL IMPACT" to "IMPACT" or shift it left, and add a visible impact ring or small `burst` at the marker as c4-burst does in s2.
4. s3, c4-diplo (f01080 area): frame is acceptable but the Taiwan outline is at the extreme left edge; if touching c4-diplo, shift its `short` camera about 100 km west so Taiwan is whole. Nit, not blocking on its own.

Verdict: FAIL on items 1 to 3 (label order and overlap, a label printed over a marker, the payoff marker hidden). All three are single `short` label overrides in shotlist.py; no window change needed, so shorts.json stays. Re-check s1 f01848, s3 f00018 and s3 f02022 after the fix.

Housekeeping: shot lists staged again into video/public/episodes/025-...-s1/s2/s3 (untracked build output); shorts.json and stage not changed.
