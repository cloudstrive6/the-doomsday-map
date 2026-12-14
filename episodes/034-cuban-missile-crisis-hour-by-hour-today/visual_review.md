PASS

Frames read: contact.png, f00300 (5 s), f13860 (231 s), f15984, f19800 (330 s), f20580 (343 s), f28128, f31500 (525 s), f34008 (567 s), f36030 (600 s), f37200 (620 s, end slate). validate.txt reads "ok": no `retention:` and no `pace:` lines.

The 031 failure (site label or legend row pointing at geography outside the frame) is not present in any frame I viewed:
- f19800 (330 s, US-wide, T+20:42): Cuba is in frame at bottom right, the site ring sits on the western end of the island and "MISSILE SITE AREA" and "HAVANA" are beside it. Legend row is backed by a visible marker. OK.
- f20580 (343 s, T+28:54): Havana dot and the amber site ring with "SAME SITE AS THE 00:32 STRIKE" are on the Cuban coast, inside the frame. OK.
- f34008 (567 s, T+08:42): site square and "MISSILE SITE AREA" on the western tip of Cuba, inside the frame, clear of the legend by about 10 px. OK.
- f36030 (600 s, DAY AFTER): Cuba is not in frame, and the shot correctly carries no site label and a legend with United States only. "NEITHER IS THIS SCENARIO" is clear of tag and clock. OK.

Cold open: f00300 (5 s) shows the flash on the White House map, banner "SIMULATION . NOT REAL EVENTS" (3.7 to 6.7 s region) centred between the corner tag and clock with no overlap, moving city shot, no static card. OK.

End slate (f37200): half-empty layout kept, NEXT SCENARIO box and bottom-left free, next-scenario line without date; validate.txt has no end-slate or music line. OK.

Crowded stack at about 231 s (f13860): checked. Three stacked white, yellow and red labels ("TWO LAUNCHES AT ONCE", "THREE HOURS LATER", "NOBODY KNOWS WHAT IS LEFT") plus "LAUNCH 1", "HAVANA" and "MISSILE SITE AREA". No overlap, nothing clipped, all 24 px or larger and inside the frame, corner tag and clock clear. Readable. It is dense, but acceptable for a P0 gate.

Non-blocking fixes for the director (only if the shot is touched again):
1. f13860 (231 s): the missile-site ring (about x 386 to 434, y 876 to 924) touches the top edge of the legend box (y 912). Raise the camera centre about 0.5 degree south, or drop the legend row on this shot, so the marker is not crowded by the legend. "LAUNCH 1" label (460, 725) sits about 85 px from its red chevron (440, 810); lower its label offset so it sits beside the chevron.
2. f31500 (525 s, DAY AFTER): "WESTERN TIP OF CUBA" (517 to 845, y 797) floats over open water about 250 px above and left of the actual tip at the bottom edge (about 840, 1050). Nudge the camera south by about 1 degree so the tip is in frame, or give the label its own marker. The "PLUME" label is close to the orange plume and is fine.
3. f20580 (343 s): the Cuban coast line touches the "200 KM" scale text at bottom right. Minor; shift the camera north a little.


## Shorts

PASS

Re-check 2026-12-14 after fixes (stills in build/stills_shorts2/, s2 at 0.1, 10, 25, 36, 43, 44, 44.7 s; s3 at 0.1, 1, 8, 25, 38, 39 s; s1 at 0.1 and 38 s).

- Earlier item 1 FIXED. s2 now runs 44.796 s and ends on the region shot (f02682, 44.7 s): title band, SIMULATION tag, clock "T+30:12", the "FULL SIMULATION ON THE CHANNEL" pill (y 540 to 590) and the labels "NOW: 9 MINUTES" and "1962: 13 DAYS" are all separate, nothing prints over the tag, nothing clipped. The 0.1 s timeline sliver at the very end is not visible in the last frame. The Short ends on the payoff line "the pause for talking is gone."
- Earlier item 2 FIXED. s3 now starts at 378.407 and shot 1 is the White House street map at 1 km scale with the title band "ONE 300 KT NUKE ON THE WHITE HOUSE" and caption "The fireball reaches 600 m". At 1 s (f00060) the fireball ring is drawn on the White House; at 8 s (f00480) the label "FIREBALL · 0.597 KM" shows; at 25 s and 39 s the nested rings (fireball, 20 psi, 5 psi, burns 6.523 km) are all labelled, pill clear of the other text (f02340). The duplicate 20 psi label (old item 5) is gone.
- Opening rule: s3 opens on the named target, s1 on Florida and Cuba with the missile site, s2 on the US and Cuba map with the reply labels. At least two of three meet it.
- Nothing new at P0. Nits, non-blocking: s3 f00006 (0.1 s) shows only a thin crosshair, the ring arrives within about 1 s; s2 keeps the grey "CHARLESTON" and "MIAMI" labels beside the amber "MISSILE SITE AREA" (readable, inside the frame); s1 old items 3, 4 and 6 not re-judged as blocking.

Original findings below, kept for the record.

Frames rendered with `node scripts/stills.mjs` on the three Short episode.json files (1080x1920): s1 at 0.1, 5, 25, 37 s; s2 at 0.1, 10, 25, 49 s; s3 at 0.1, 8, 25, 51 s. Windows: s1 39.4 s, s2 49.7 s, s3 51.6 s, all inside 30 to 60 s. Cuts sit on word boundaries (s1 243.39 before "One", ends after "Washington." 282.14; s2 312.30 before "Minute", ends after "minutes." 361.42; s3 366.89 before "In", ends after "skin." 417.92). No mid-word cut. Title bands are two lines, inside the safe area, clear of the tag and clock in every frame viewed. Subtitles and the last-3-s pill are present.

1. s2, last shot (timeline, 44.7 to 49.7 s; frame f02940, 49 s): the card heading "FIRST WARNING TO AMERICAN REPLY" is printed straight over the SIMULATION corner tag (the letters "FIRST" sit under the tag box at x 55 to 268, y 420 to 466). The "FULL SIMULATION ON THE CHANNEL" pill (y 540 to 590) also lands on the sub-line "TWELVE MINUTES, NO PAUSE FOR TALKING" (y 532). Text over the corner tag is an automatic FAIL. Fix: in the s2 timeline shot, move the timeline content block down (about 300 px lower, e.g. heading y near 800) or shorten and centre the heading so it starts right of x 290; push the pill clear of the sub-line. The card is also a half-empty dark frame with one bar; if the timeline cannot be moved, end the Short on the preceding region shot plus a held "THE GAP is 12 minutes" label.
2. s3, first frame (f00006 and f00480, 0 to 11.5 s, shot c5-300+dist): a dim, zoomed-out Washington street map with one tiny crosshair and the label "300 KT AIR BURST". No fireball, no ring, nothing at the White House that reads as the subject, and the opening shot holds 11.5 s (over the 8 s cap) with `rings: []`. This is a "dim map with no subject" opening and fails the strike-moment rule. Packager's note: the frame has no chapter card (the card is trimmed), so that part is not the problem, but the missing flash or named target in the first 3 s is, and it does block. With s1 (Florida and Cuba with a "MISSILE" label and no visible missile at 0.1 s) and s2 (US-wide map, no strike) only s1 even partly opens on the named target, so "at least two of three open on the strike moment or named target" is not met. Fix, preferred: move s3 `start` to 378.43 (p29, "The fireball reaches six hundred metres"), so frame 0 shows the fireball ring and "FIREBALL 0.597 KM" label on the White House (window becomes about 40 s, still valid, still ends on "skin."). Alternative: keep the start and give shot c5-300+dist a `burst` at t 0 with the camera starting at widthKm 4 and pulling out, and split the 11.5 s shot at "The engine gives distances".
3. s2, first frame (f00006): US-wide map (1,000 km), T+11:21, labels "ATLANTA", "NEW ORLEANS", "TAMPA", "MISSILE SITE AREA" with Cuba as a tiny orange sliver under the labels; no reply missile visible. Weak open for "can America reply in time". Fix: start on a tighter view (widthKm about 1,500 on Montana to Washington with the reply chevron already moving) or start the window at "A simulated American reply" if that paragraph is earlier; drop the three grey city labels on this shot.
4. s1, first frame (f00006): "MISSILE" label (y 955) and "HAVANA" float with no missile chevron in view and no launch flash; the site marker is a small square. Fix: add a launch burst or a visible chevron at the site at t 0 in the first region shot, or move the "MISSILE" label onto the chevron.
5. s3, f01500 (25 s): the same ring carries two labels, "20 PSI · 0.923 KM" and "20 PSI: 900 M", with different numbers for one radius. Remove the duplicate (keep the engine label "0.923 KM" or the spoken "900 M", not both) in the s3 20 psi shot labels.
6. s1, f01500 (25 s, T+03:59): the amber label "EVERY SITE: PHOTOGRAPHED" sits across the Cuban coast line and the site square is under its left edge; no missile in frame. Nudge the label up about 80 px so it clears the marker.

Verdict on the s3 flag: the s3 packager note (chapter card with no flash in first 3 s) is borne out in substance, though the frame shows the map rather than a card. It blocks, because the first frame has no subject and the opening shot is 11.5 s. Fix 2 resolves it. Fix 1 also blocks. Fixes 3 to 6 are non-blocking if 1 and 2 are done.
