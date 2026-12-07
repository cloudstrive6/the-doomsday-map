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

Checked shorts.json (s1 250.288 to 281.3 = 31.0 s, s2 331.552 to 377.4 = 45.8 s, s3 390.753 to 424.6 = 33.8 s), staged the vertical shot lists and rendered 22 frames (0.3 s plus every 5 to 7 s) per Short. All three windows are 30 to 60 s, start exactly on a shot boundary and a paragraph start, and the band carries a number in each (1,087 / 8 KT / 60 MIN), legible and inside the safe area, clear of the SIMULATION / REAL DATA tag and clock. No still stretch: a new label or marker arrives every 2 to 6 s.

1. s1, frame 0.3 s (first frame): a dim map of the Chinese coast and Taiwan with one tiny cyan marker and a ghosted "18 HOURS BEFORE" at about 15% opacity. No missile, no Kadena, no strike; the band promises "DF-17 TO KADENA" but Kadena is off frame until about 14 s. Fails the "open on the strike moment or the named target" rule. Fix: add `short` overrides on c3-18h (shorts.json untouched) so it opens zoomed on Fujian to Okinawa with the DF-17 line and KADENA AIR BASE label already drawn, or start the window on c3-df17-fly (260.2) and trim to the 30 s minimum by ending on c3-quiet (285.0) at the end of the "survival-threatening" sentence.
2. s1, frame at about 20 s (c3-kadena): near-empty, only Okinawa outline and one "KADENA AIR BASE" marker on a black field, no missile and no Chinese side, so there is no "who against whom". Fix: `short` override with a wider camera (Fujian coast, line, Okinawa) or the DF-17 line kept on screen.
3. s1, last frames (about 25 to 31 s, c3-pm): the Short ends on a Japanese prime-minister quote over a REAL DATA tag, not on the missile reaching Kadena (the title's payoff). Also "BLOCKADE OF TAIWAN:" and "SURVIVAL-THREATENING" labels sit on the coast and Taiwan outlines, and the 6 pt source line under the caption ("Japanese Diet, 7 November 2025; see research.md A21") is unreadable on a phone and shows an internal file reference. Fix: end the window on the c3-kadena impact (about 275.0) plus a closing sentence, or accept the quote ending but move labels into open sea and drop "see research.md A21" from the on-screen caption.
4. s2, frame 0.3 s: Taiwan with a red dot to its east, no label, no flash. The named target (burst point) is visible but unexplained; acceptable as an opening only if labelled. Fix: label the dot "SIMULATED BURST POINT" on c4-choice (as c4-burst does).
5. s2, frame at about 5 s (c4-nfu, REAL DATA): the grey caption "China's declared policy stays..." and the "China defence white paper, 23 July 2019" line are low contrast over the map, and the frame switches tag and view abruptly. Fix: give the caption a plate or raise its colour for the vertical cut.
6. s2, frames at about 24 s and 38 s: Taiwan is cut off by the left frame edge (only a sliver in frame) while the narration is about the strait. Fix: `short` camera on c4-62 and c4-half shifted east by about 150 km so Taiwan and the burst point are both whole.
7. s3, frame 0.3 s: opens on a Japan and Taiwan map with a ghosted "HOUR NINE" and the clock only; no US force, no missile. Dim map without a subject. Fix: open the Short on c4-jassm (411.9, JASSM-ER leaving) or put the US marker and a visible missile line in c4-sail.
8. s3, legend (CHINA / TAIWAN / US AND JAPAN) at the bottom-left of every frame sits at about 90 to 95% of the height, inside YouTube's bottom overlay (channel name, caption). Fix: move the legend above 80% for Shorts (`short` override on `legend` or None to drop it; the colours are already explained by labels).
9. s3, last frame (c4-land, 424.6): ends on "It lands at hour ten" with only a "LANDS AT HOUR TEN" label and the missile-brigade marker; no impact flash or arrival is shown, so the payoff is told, not seen. Fix: extend the end to the first frame of c4-whynot only if the pill still has 3 s, or add a small ring or flash at the target in c4-land.

Opening verdict for the packager: s1 opens on a dim map with no subject (FAIL), s3 likewise, s2 only partly (unlabelled burst point). Fewer than two of three open on the strike or the named target, so the set fails until items 1, 4 and 7 are fixed. Ends: s2 ends on "keeps the doubt alive until the last moment", a payoff; s3 is a payoff; s1 is borderline (item 3).

Housekeeping: rendering stills ran `studio.shorts.stage`, which wrote the untracked video/public/episodes/025-...-s1/s2/s3 shot lists; shorts.json and stage were not changed. The modified thumbs.json and video/public/thumbs/025-b.jpg, 025-c.jpg in the working tree were not touched by this review.
