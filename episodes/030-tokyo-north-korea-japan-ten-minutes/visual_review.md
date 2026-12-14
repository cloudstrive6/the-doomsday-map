FAIL

Round 1. validate.txt reads "ok" (no `retention:` or `pace:` lines). Banner at 3.46 to 6.46 s (3.0 s) sits over the moving Tokyo city shot, readable, clear of the SIMULATION tag and the T+ clock (f00270). The boom is at 3.96 s, so the first flash is covered. End slate runs 605.073 to 623.08 s; last word ends 613.08 s, so exactly 10.0 s after the last word, layout half-empty as intended (f36960). Corner tags are present and correct on every sampled frame (REAL DATA, REAL HISTORY, SIMULATION; chapter cards carry their tag). No em-dashes in episode.json or script.md. No casualty numbers on screen. The chapter-3 yield bars are clean and inside the frame: "ABOUT 15 / 50 / ABOUT 250" in f14220, "ABOUT 250" ends at about x=1700. Chapter-2 bars (f12240, 14 / 19 / ABOUT 22 / 6.5) are fine.

The one blocking item is a map that does not show who is against whom.

Findings

1. FAIL, f08160 (about 136 s, shot 29, "FIRST OVER JAPAN SINCE 2017", dated 4 OCT 2022). The frame shows Tohoku and Hokkaido with the labels "FIRST OVER JAPAN SINCE 2017", "AOMORI" and "ABOUT 22 MIN", and nothing else. "ABOUT 22 MIN" floats in empty ocean with no marker, track or impact point. North Korea and the launch site are off-frame, so it is a near-empty frame with no subject. Fix in shotlist.py, shot 29 (region, 127.2 to 136.1 s): widen `widthKm` to about 1,400 and recentre on the Sea of Japan so North Korea (highlight) and Japan are both visible. Add a `lines` entry for the 2022 flight track from the launch area over Aomori to the Pacific impact area, and pin the "ABOUT 22 MIN" label to the end of that line. Alternatively drop the label into the existing line's endpoint.

2. Warning, f00030 (0.5 s, opening shot). "JAPAN" country label is printed across the Tsugaru coastline (x about 1360 to 1470, y about 590) and the T+00:51 clock overlaps the Hokkaido coastline top right. Legible, not clipped, but move the Japan `countryLabels` position inland or south-east (about 40 km) in shot 0.

3. Warning, f27960 (about 466 s, "One warhead, ring by ring" city shots). Ring labels read "0.291 KM", "0.508 KM", "2.495 KM", "3.129 KM" with no effect name; only "THIRD-DEGREE BURNS: 3.1 KM" is named, and it duplicates the 3.129 km label. The "1 KM" scale bar bottom right is partly lost on a white road. Fix: give each ring label a short name (for example "FIREBALL", "HEAVY BLAST", "5 PSI", "BURNS") in the city shots, and drop the duplicate 3.129 km label. The 5 PSI frame (T+07:12) does already name its ring, so match that.

4. Warning, f08640 (about 144 s, timeline "OCTOBER 2022: LAUNCH TO IMPACT AREA"). A faint dark-red "ALERT" word sits at x about 600, y about 710, under the bar, almost invisible mid-fade. If it is meant to read, raise its opacity or hold it for 1 s; if it is a fade artefact, confirm it finishes as a readable label by the end of the shot. Also the "5 min" tick is half hidden beside the playhead.

5. Note, banner and opening. The 0.5 s frame is a region map with launcher, missile and Tokyo Station, so the first frame names who is against whom and the target. Good.

Re-check after fix 1: render `python -m studio stills 030-tokyo-north-korea-japan-ten-minutes 130s 134s` and confirm North Korea, the track and the 22 MIN label are all in frame. Stage stays `shotlisted` until then.
