PASS

Round 3. All 20 stills viewed individually. build/validate.txt: "ok" (no retention or pace lines). No P0 remains; round 1 items resolved. Minor notes below.

Round 1 status
- Open-run / banner / flash / chapter / end slate evidence: now present and fine. f00150 (2.5 s) and f00180 (3 s): "SIMULATION · NOT REAL EVENTS" banner centred over a moving Ramstein city shot with flash, clear of the SIMULATION tag and T+08:12 clock, readable.
- f00072 (1.2 s): Germany map, red arrow heading to RAMSTEIN AIR BASE, label plate to the right of the marker, nothing clipped. Resolved.
- f29820 (497 s, THE DAY AFTER): now full rings, RAMSTEIN: DARK, BURNS and PSI labels, nothing clipped, tag and clock clear. Resolved.
- f28440 (474 s): plume visible, plate "NO DEATH TOLL: NO STUDY" sits next to the marker. Resolved.
- f28080 (468 s, rings + LITTLE LOCAL FALLOUT): labels stacked, no overlap, clear of tag and clock.
- f16800 chapter 04 card, f39480/f39900 end slate (half-empty layout, NEXT SCENARIO box, line "The Cuban Missile Crisis, hour by hour..." appears by 665 s): fine.

Minor notes (not blocking)
1. f00480 (8 s, MINUTE EIGHT): still sparse. Dark Germany map, GERMANY, BERLIN, RAMSTEIN marker low-left; no attacker shown. Fix if cheap: add a RUSSIA / "FROM RUSSIA" label or the arrow, and move Ramstein toward centre (camera centre ~49.4 N, 7.6 E).
2. f00900 (15 s) and f13200: globe with three tiny red markers, no labels. Add RUSSIA and NATO labels or zoom toward Europe so attacker and target read on a phone.
3. f20400 (T+07:33): fine, but the incoming red arrow is small; ok.
4. f24000 (Norfolk, T+40:18): a faint ghost "FIREBALL 0.153 KM" label mid-fade sits over the flash; transient, acceptable.
5. f28440: plume is still faint; raise opacity.
6. STRUCTURE FLAG for showrunner (not a visual P0, script was already approved): f32400 (540 s) is tagged REAL DATA with the clock label "BEFORE THE SIMULATION 2026" and f36000 (600 s) is a "3 YEARS AT LEAST, TO REBUILD" stat card, both after the simulation chapters and in the final ~160 s before the end slate. CLAUDE.md says the episode must end on the simulation's aftermath, not a statistics chapter. The clock label "BEFORE THE SIMULATION" contradicts its position near the end. Minimum fix: change the clock sub-label to e.g. "STOCKS, 2026". Better: re-tag or reorder so the last scene before the end slate is the SIMULATION aftermath.


## Shorts

FAIL

Checked: shorts.json, staged video/public/episodes/033-*-s1/s2/s3/episode.json (1080x1920, durations 42.8, 41.4, 43.2 s, all in 30 to 60 s, all start on a paragraph, two-line title bands of 15 and 20 characters, default "FULL SIMULATION ON THE CHANNEL" pill in the last 3 s, no `bridge` override), and long-timeline stills at the Short start, mid and end moments (f18480, f18960, f20760, f22080, f22320, f24480, f24720, f24960, f27120). `studio stills` renders the 16:9 episode, not the vertical crops, so the title band and pill placement inside the 9:16 safe area were judged from the staged config and not seen. Two of three Shorts open on the target (s2, s3), which meets the two-of-three rule, but s1 and s2 have findings.

1. s1 (367.1 to 409.9 s), first frame (f22080 at 368 s): a dim globe, Eurasia in night lights, no marker, arc or label; the only text is the subtitle "Radars see a hypersonic glider late: one try, by CRS." The glider, the Urals launch and Norfolk are not visible, and the globe holds for 14 s (shot at 367.1 to 381.1 s). FAIL (first frame is a dim map with no subject). Fix in shotlist.py for the shot starting at 367.1 s (T+00:00 globe): add a red launch marker labelled "SOUTHERN URALS (SIM)" and an arc heading to "NORFOLK", and zoom the globe toward the Atlantic/Arctic so both ends sit in frame; or reorder so the Short opens on the Norfolk city shot (399 s, "T+40:18"). Split the 14 s hold at the spoken "A Congressional Research Service report" and "In our simulation" so something new arrives every 4 to 6 s.
2. s1 ending (409.78 s): the last sentence is "And while it flies, the other two strikes have already landed." That points at other Shorts and is a bridge, not a payoff. Set `end` to 405.8 (after "...change the outcome."), giving 38.7 s, and keep the T+40:18 region shot as the final frame. The "In our simulation" phrase is inside the window, so the outcome is not shown as a prediction.
3. s2 ending (348.5 s): ends on "That split is our choice, between test records and wartime tallies, and not a forecast." This is a caveat, not a payoff (the flagged weak ending is confirmed). The last frame (f20760 area, 339 to 349 s) is only the small arrow group with the plate "OUR CHOICE, NOT A FORECAST" and a lone RAMSTEIN dot on a dark field. Fix: set `end` to about 340.8 (just after "Four arrive."), giving 33.7 s, so the Short ends on the arrows reaching Ramstein with the plate "TWO STOPPED, FOUR ARRIVE" in view. "In our simulation, Aegis Ashore stops two" stays inside the window, so it still says simulation. If a longer Short is wanted, instead add a payoff shot (flash on Ramstein at the T+08:12 moment) before the caveat; do not end on the caveat.
4. s2 labels (f18480 region start; f18960): "RAMSTEIN" plate and the arrow label sit near the left and right of a landscape map; in the 9:16 crop (about 31% of the width kept unless the camera is re-framed) Krichev and Ramstein are about 1,300 km apart and may not both be in the vertical frame. Director to check the Short's crop or give the Short its own camera key so both labels stay inside the safe area; I could not confirm this from stills.
5. s3 (410.9 to 454.1 s): first frame (f24960) is the Ramstein airburst flash with "ONE 10 KT AIRBURST" plate, tag and clock clear, not a card. PASS. Note the long source has a chapter card (f24720, static, 3.7 s) at 410.9 to 414.6 s; the staged Short already starts on the city shot (first shot 0 to 15 s), so keep it so; do not let the Short regenerate with the chapter card at frame 0. The first city shot is 15 s long: split it at "The fireball reaches out" and "At three hundred metres" so the rings arrive with the words. Ending (453.24 s) "...third-degree burns on bare skin" is a payoff.
6. Prediction risk: s3 opens at once on "ONE 10 KT AIRBURST" without saying simulation in the spoken words ("Take one of the four at Ramstein"); the SIMULATION tag is on screen but the narration says "one of the four" with no context. Fix: put the title band or a subtitle line "SIMULATION" into the opening, or set the first subtitle to "In our simulation, one of four warheads at Ramstein"; the band could read "SIMULATED 10 KT / ON RAMSTEIN". s1 and s2 say "In our simulation" in the window. s1 and s3 also start on "And on a third clock" and "Take one of the four", which need the long video for context; the packager should rework the hooks so each stands alone (for s1 e.g. start on "A glider leaves the southern Urals on an ICBM" if a paragraph boundary allows, otherwise cover with the title band).
7. Pill: present by config on all three (default bridge). Confirm on the rendered Short that it does not sit over the subtitle at the bottom or in the YouTube bottom overlay; I could not see it in a still.

Send to packager: items 2, 3, 6 (shorts.json `end` for s1 and s2, title for s3). Send to director: items 1, 4, 5 (shotlist.py, then re-stage the Shorts).


## Shorts round 2

PASS

Checked: every PNG in build/stills (f00072, f00180, f00480, f22080, f22800, f23700, f24720, f25080, f25500, f26400, contact.png) and build/validate.txt ("ok", no retention: or pace: lines). Opening rules still hold: f00072 (1.2 s) Germany map, red arrow to RAMSTEIN AIR BASE, label clear; f00180 (3 s) Ramstein city shot with the flash glow and the "SIMULATION · NOT REAL EVENTS" banner over it, clear of the SIMULATION tag and the T+08:12 clock; no disclaimer card.

1. s1 glider opening (f22080, 368 s): now a subject. Globe with a red launch stub and "URALS (SIM)" plate, tag and clock "T+00:54" clear. f22800 (380 s, T+14:13) shows the globe turned to North America with NORFOLK targeted, a red line coming in and subtitle "A CRS report: one intercept attempt."; f23700 (395 s, T+37:39) shows the full red arc and NORFOLK. Moving, labelled, inside the frame. Not blocking: at 368 s the arc is only a short stub and the globe is small on a black field (about 600 px of 1080); in the 9:16 crop the globe still fits. Optional fix: draw the arc to Norfolk already at the first shot.
2. s3 (f25080, 413.5 s; f25500, 420 s; f26400, 432 s): the Short starts on the city shot, not the chapter card (f24720 is a long-video-only card, 3.7 s, tag only, fine). Rings arrive with the words: "FIREBALL: 150 M", then "FIREBALL · 0.153 KM" and "EVERYTHING INSIDE: GONE", then at f26400 an orange fireball ring, the 20 PSI ring and the red 5 PSI disc with labels, all inside the frame and clear of tag and clock. No P0.
3. Fireball ring on the white runway map: NOT a P0. In f26400 the orange ring (about 100 px across) is visible and labelled "FIREBALL · 0.153 KM"; in f25500 the label carries the meaning with no visible ring yet. Subject, labels and who-hits-what read. Optional polish: raise the fireball ring stroke width to about 4 px and add a light fill, so the ring holds on the bright runway lines.
4. f25080 shows ghost labels mid-crossfade ("FIREBALL: 150 M" faint at bottom-right, a faint fireball label over the runway). Transient, over 2 frames; ignore.
5. f00480 (8 s, MINUTE EIGHT): still sparse (Germany, BERLIN, RAMSTEIN low-left, no attacker). Carried over from round 1, not blocking; if cheap, add the arrow or a RUSSIA label.
6. Not seen in stills (stills are 16:9): the 9:16 title band and pill placement; judge on the rendered Shorts.

No fixes required to proceed. Items 1, 3 and 5 are optional polish for the director.
