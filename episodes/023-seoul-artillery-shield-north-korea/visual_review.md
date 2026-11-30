PASS

Round 3. Re-checked build/stills/f31500.png and f32400.png against round 2 finding 1. validate.txt reads "ok" (no retention: or pace: lines).

Round 2 finding 1: cleared. f31500.png (T+04:23): the "AIR BURST: LIFTS LITTLE EARTH" caption now sits at the bottom (x 600 to 1075, y 970), clear of the "SEOUL" label at about x 770 to 850, y 105. No text overlaps other text. The five ring labels (FIREBALL, 20 PSI, 5 PSI, BURNS, 1 PSI) each have a gap, and the SIMULATION tag and T+04:23 clock are clear.

f32400.png (Day 03): passes. The red ring and "5 PSI · 1.459 KM" label are inside the frame, "WHAT REMAINS IS A RING" is clear of the SIMULATION tag and DAY 03 clock.

Non-blocking note
1. f31500.png: "SEOUL" is still dim grey (not the bright plated style of f31860.png) and the cyan 1 PSI ring touches its last letter. Readable, not blocking. Optional fix: use the plated label style or move it up about 20 px in that city shot.


## Shorts review (s1, s2, s3)

FAIL

Frames checked: stills at 480, 500, 520 s (s1), 421, 440, 462 s (s2), 311, 320, 330, 348, 357 s (s3), plus the shot list for each window. These are 16:9 stills; I could not render the 9:16 crop, so safe-area placement of labels is not verified.

Rules: all three start on a paragraph, none shares rings, only s1 is a strike (kind strike, question, clock all set). Two of three open on the strike or named target (s1 white-out of the burst over Yongsan, s2 the KN-23 leaving North Korea with Seoul labelled), so the opening-frame rule is met. s1 (42.1 s) and s2 (43.8 s) are inside 30 to 45 s.

1. s3 (310.6 to 359.0) runs 48.4 s, over the 45 s craft limit, and holds a 9.9 s shot (318.2 to 328.1, region, "Minute 0: the shelters open" then the Koksan labels). Fix in shotlist.py: split that shot at the sentence "The rocket launchers fire salvos..." (about 323 s) with a new camera key or label set, and trim the window to 45 s or less (drop the 347.4 to 354.6 stretch only if the paragraph still ends on "silenced too slowly"; otherwise start the window later, still on a paragraph).
2. s3 first frame (f18660.png at 311 s): dim dark map with a faint red ring, one small "SEOUL" label and a clock reading T-54:05. No strike and nothing moving that names the subject. Fix: open the window on the shelters-open / guns firing shot, or add a bright marker or label for the guns and a camera push in the first shot (the 310.6 to 314.5 region shot).
3. s3 switches the corner tag to REAL HISTORY for 7.2 s (347.4 to 354.6, Yeonpyeong 2010, a plain map with a source caption). It is one beat, not a history list, so not a FAIL by itself, but it reads as a dead stretch in a Short. Fix: shorten it to the sentence about 2010 or cover it with the guns map.
4. s3 title says "20 MINUTES" while the chapter card inside the window says "Forty minutes" (314.5 to 318.2). Fix: change the title band to match, or cut the chapter card from the Short.
5. s2 ends at 464.2 on "we do not say it would fail in life", a hedge rather than the payoff ("In our simulation, the interception fails."). Optional fix: end on "the interception fails" if the caveat sentence can stay on screen as a caption, otherwise keep as is. Non-blocking.
6. s2 is six region shots, 6.1 to 8.8 s each, with maps that are mostly empty (f27720.png layers map: three labels, no motion cue). Non-blocking; add a camera key to the longest (449.4 to 458.2, 8.8 s).

Fixes 1 and 2 block. Re-run `python -m studio shotlist 023` and re-check s3 after the change.
