PASS

Round 2. build/validate.txt reads "ok" (no `retention:` or `pace:` lines). Round 1 checks on the banner (3.0 s over the moving Tokyo shot), end slate (10.0 s after the last word), corner tags and no em-dashes still stand.

Findings (all resolved or warnings)

1. Round 1 FAIL resolved, f07800 (130 s, shot 29, 4 OCT 2022). North Korea (amber) with "LAUNCH AREA", a red flight track with arrowhead crossing the Sea of Japan to AOMORI, and Japan in teal: who is against whom is clear. f08040 (134 s) follows the track over Aomori to the Pacific with "FIRST OVER JAPAN SINCE 2017", "ABOUT 22 MIN" pinned on the line, and AOMORI. All labels inside the frame, clear of the REAL HISTORY tag and date. North Korea is off-frame in the second half, but the track carries the subject. Fixed.
2. Opening, f00030 (0.5 s). "JAPAN" label no longer sits on the coastline. NORTH KOREA, LAUNCHER (SIMULATED), MISSILE, TOKYO STATION and NAGOYA are all readable and inside the frame. Warning only: the T+00:51 clock still touches the Hokkaido coastline top right; legible, not clipped.
3. Ring labels, f27960 (466 s, T+07:26). Now "FIREBALL 0.291 KM", "20 PSI 0.508 KM", "5 PSI 2.495 KM", "BURNS 3.129 KM", plus "THIRD-DEGREE BURNS". All named, inside the frame, clear of the SIMULATION tag and clock. Warning: "THIRD-DEGREE BURNS" and "BURNS 3.129 KM" still name the same ring twice, and the "1 KM" scale bar bottom right is faint over a white road.
4. Timeline, f08640 (144 s). The "ALERT AT 6 MIN" highlight is very faint dark red under the bar, caught at 0.5 s into the shot (mid-fade). Warning: confirm it ends readable. The chart itself is readable (title, NO ALERT YET / AFTER THE ALERT, bar, red box at 6 min). The "5 min" tick label now sits next to the playhead (x 483 vs 491) without being covered. Not blocking.

Staged as visual_approved.

## Shorts

FAIL

Frames in build/shorts_stills/ (s1, s2, s3, s3b). `python -m studio shotlist` run twice; windows now snap to shot boundaries (s1 395.954, s2 329.576, s3 360.441).

1. s3 ending (was a FAIL, fixed in shorts.json). The old window 360.4 to 396.0 ended on "the interception fails, and the warhead continues. ... no second chance in the minutes that remain": a cliffhanger, with the detonation sitting in the next Short. Fixed: s3 end is now 405.4 (end of shot c4-flash+moment, after "That is the moment we began with."), 45.0 s, 8 shots. Recheck s3b/f02688 (44.8 s): Tokyo map with the fireball, 20 PSI and 5 PSI labels, "THE MOMENT WE BEGAN WITH", 06:16:30, SIMULATION tag, T+06:36 clock, title band and the end pill, with no overlaps. The old end frame (f02880) had the "FULL SIMULATION ON THE CHANNEL" pill printed over the small timeline subtitle "ALERT AT 3:00, BURST AT 6:30": removed by the new end. The hook text in shorts.json was updated to match. Note: s3 now overlaps s1 (396.0 to 405.4) by 9.4 s, the same flash is in both; acceptable, but the packager may prefer a different s1 open.
2. s2 opening, f00018 (0.3 s). A near-black map with only the subtitle "6:13." and the clock T+03:00; no subject, no marker, no phone or Tokyo label. Per the rule (at least two of three Shorts open on the strike or named target), only s1 qualifies (f00018 shows WARHEAD and TOKYO STATION), s3 opens on a Japan outline with a missile arrow and a barely readable "PAST THE MIDDLE: TURNS DOWN". FAIL for the packager. Fix: in episode.json via shotlist.py, give c4-buzz (329.6) a `short` override with a label such as "TOKYO: PHONES BUZZ" at a to-be-visible time at a=0 and a brighter first frame (the city tile is not drawn yet at 0.3 s), or move s2 so it opens on the flash/target. At 8 s the "WINTER MORNING" frame is fine.
3. s3 opening, f00018 (0.3 s): region frame with the missile arrow and NODONG-CLASS label, but the label "PAST THE MIDDLE: TURNS DOWN" is dark and almost invisible under the title band, and North Korea is only an amber sliver at the left edge, so "who against whom" is weak. Fix: brighten that label (shot c4-down, label colour YELLOW is not reading in the vertical crop) and add a NORTH KOREA label or shift the view west.
4. s3 mid, f02280 (38 s): flash white-out with the cream map; the SIMULATION tag and T+06:30 clock almost vanish on white. Deliberate flash, warning only.
5. s2 end, f01830 (30.5 s): the end pill sits above the label "A TRAIN STOPS WHEREVER IT IS" with a small gap and no overlap; label inside the frame. Ends on the payoff "A train stops wherever it is." Pass.
6. Checks passed: all three windows 30 to 60 s (52.2, 30.8, 45.0), two-line title bands in the safe area, SIMULATION tag on every frame (REAL HISTORY tag on the 2017/2022 shot f00600 is correct), no casualty numbers (only 20 PSI, 5 PSI and fireball radius from the engine), no fade at either end, the end pill present in the last 3 s of s1 and s2 and s3.

## Shorts round 2

PASS

Re-staged with `python -m studio shotlist 030` (validate.txt reads "ok": no `retention:` and no `pace:` lines; windows unchanged: s1 395.954, s2 329.576, s3 360.441). Fresh frames in build/shorts_stills2/ (s1, s2, s3).

1. s2 opening, f00018 (0.3 s) and f00000. Fixed. The Tokyo street map is now lit and readable, with the cross-hair at the station, the label "TOKYO: PHONES BUZZ AT ONCE" and "T+03:00: ALERT", subtitle "6:13.", the title band, SIMULATION tag and T+03:00 clock. All labels inside the frame and clear of the title band. Subject and place are clear on the first frame.
2. s3 opening, f00018 (0.3 s). Fixed. Japan (teal) against an amber, labelled NORTH KOREA, missile arrow on the Sea of Japan coast, "NODONG-CLASS", "PAST THE MIDDLE: TURNS DOWN" now white and legible, plus NAGOYA, SENDAI, NIIGATA, TOKYO. Who is against whom is clear. Nit: the NODONG-CLASS label sits well away from the arrow, and the city labels sit left of their dots; legible, not blocking.
3. s1 opening, f00018 (0.3 s). Region map of Kanto with "WARHEAD" and "TOKYO STATION" at the target ring, YOKOHAMA, T+06:23 clock, SIMULATION tag, title band. Opens on the named target. f03100 (51.7 s) ends on the 1 km frame: "ONLY 1 KM ACROSS", "FIREBALL 0.291 KM", "20 PSI 0.508 KM", pill below the clock, no overlaps.
4. Opening rule: all three Shorts now open on a subject (s1 the target, s2 Tokyo with the alert label, s3 the missile and the two countries). Meets "at least two of three".
5. s3 end, f02640 and f02688 (44.0 s and 44.8 s). The last frames are the Tokyo map with the fireball ring, "THE MOMENT WE BEGAN WITH", 06:16:30, 20 PSI 0.508 KM, FIREBALL 0.291 KM, 5 PSI 2.495 KM, subtitle "we began with.", end pill clear of everything. The white-out itself is mid-Short (about 38 s); the Short closes on the detonation moment with its rings, not on a cliffhanger. Pass.
6. s2 end, f01830 (30.5 s): ends on "A TRAIN STOPS WHEREVER IT IS", pill above it, no overlap. Nit: the "1 KM" scale bar is faint over a white road, bottom right.
7. s1/s3 overlap (396.0 to 405.4, 9.4 s): acceptable. The two open on different shots (Kanto warhead map vs Japan/Korea missile map), have different title bands and different ends (s1 runs on to the 1 km zoom). The packager may leave as is.
8. Long video: validate.txt "ok", so no `retention:` lines and no `pace:` warnings. Round 1 banner, end slate and corner tag checks still stand.
