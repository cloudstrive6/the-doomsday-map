FAIL

Visual screen, round 1, 2026-12-25. Stills: near the end and near the start of every shot, plus spot checks. Frame names are at 60 fps (frame / 60 = seconds). Shorts and thumbnails do not exist yet and were not reviewed. After fixes, render each changed shot twice (early and late) and check it.

## Wrong place or missing content (blocking)

1. **f31830, f31943 `c5-nagasaki`**: "NAGASAKI, 1945" is pinned to the bottom edge with no target dot, over western Japan near the scale bar. Nagasaki is below the frame. In f31507 and f31620, "FIRST USE IN WAR SINCE" is a dangling half sentence. Fix: keep all three camera keys centred near [128.8, 36.5] with widthKm 2000 or more, so both the target and Nagasaki show with their dots. Change the label to "FIRST SINCE NAGASAKI".
2. **f03779 `c1-same`**: "TEST: UNARMED" is clamped at the bottom left with no Vandenberg dot. f03390 shows the dot only early. Fix: end the camera at center [-113, 41], widthKm 3600 or more.
3. **f20015 `c4-chain`**: "MONTANA" is clamped in the top left corner with no dot, and the chain line runs out of the frame. The message goes nowhere. f19865 shows the line ending in blank space. Fix: hold a view that contains both Montana and Washington with margin (about center [-93, 43], widthKm 4200), and add a silo dot.
4. **f35185 `c6-capitals`**: "MOSCOW" sits in the top left corner with no dot, on top of Russia's border far from Moscow. f34789 shows the correct dot early, and "THE VALLEY" loses its label side at the right. Fix: do not push in past a width that keeps Moscow [37.6, 55.8] and the valley both in frame; hold the opening view.
5. **f07578 `c1-wings`**: the Minot dot is cut against the top edge and "MINOT, NORTH DAKOTA" is detached about 55 px below it. Fix: center [-106.5, 44.8], widthKm 2500. Keep "400 MISSILES ON ALERT" and "ONE WARHEAD EACH" clear of the markers.
6. **f13998 `c3-silo`**: the "MALMSTROM" plate covers the red silo target, and "SILO: POSITION INVENTED" floats above with no visible dot. Fix: move SILO at least 80 km from Malmstrom in this view, or drop the Malmstrom label here and end at widthKm 700.
7. **Labels that never appear** (they are placed outside the city view, so the narration point has no picture):
   - f06203 `c1-stratcom`: "AND OFFER LEGAL OPTIONS".
   - f16495 `c3-yield`: "GROUND BURST (OUR CHOICE)".
   - f25697 `c4-china-sees`: "DETECT WITHIN 90 SECONDS".
   - f34672 `c6-notoll`: "WE GIVE NO DEATH TOLL".
   - f38072 `c6-hands`: "ANY COULD REFUSE AN ILLEGAL ONE" and "NONE HAD A VETO".

   Fix: move each offset inside the narrowest view shown after its `t`, then render and confirm.

## Near-empty and unreadable frames (blocking)

8. **Faint valley street map**: f15062, f15446 `c3-study`; f16102, f16495 `c3-yield`; f34341 `c6-zone`; f34672 `c6-notoll`; also the ground under the rings in `c5-*`. On a phone this is a black screen with captions floating on it. The roads and river are barely visible, and the label column in `c3-study` points at nothing. Fix:
   - `c3-study` and `c3-yield`: tighten to widthKm 3 to 4 so the village blocks and road fill the frame, and add the Sangnam-ri dot and a labelled aim point.
   - Alternatively, cut `c3-study` to a region view with North Korea and the target.
   - If the city renderer has no brightness control, the road, building and river strokes for `sangnam-ni` need lifting in the engine. This also fixes the ring shots.
9. **Sparse Montana maps**: f07742 `c1-howfast`, f08252 `c2-five`, f10357 `c2-crews`, f13998 `c3-silo`, f17267 `c3-accept`, f21215 to f22583 `c4-lcc`/`keys`/`vote`/`refuse`, f24113 `c4-lid`, f38615 `c6-door`. A dark field has 3 px silo dots that vanish on a phone, no state outline emphasis, and usually no "MONTANA" or "US". The same framing recurs about a dozen times. f17051 `c3-accept` is a tiny cluster in a mostly empty field. Fix in `mt()` and these shots:
   - Add `highlight=[HUS]` (blue fill) and a "MONTANA" label.
   - Raise the silo dot size from 3 to 6.
   - Tighten to widthKm 600 to 700, and start `c3-accept` there.
   - In f23677 `c4-lid` and f38189 `c6-door`, show the silo marker from the first frame.
10. **One label on a flat fill**:
    - f09001 `c2-doubt`
    - f23285, f23560 `c4-nostop`
    - f37730, f38072 `c6-hands`
    - f09728 `c2-petrov`
    - f11047, f11234 `c2-yeltsin`
    - f32330 `c6-plume` (first seconds)

    Fix: `c2-doubt` and `c4-nostop` become a globe with the flight arc, or a tight silo view with the dots. `c6-hands` shows both ends of the chain with dots (same view as fix 3). `c2-petrov` and `c2-yeltsin` use a wider view (widthKm 3500 or more) with coastlines, a "RUSSIA" country label and nearby capitals. `c6-plume` draws the plume from the start.
11. **f02806, f03273 `c1-kwaj`**: open blue ocean with a thin line and a dot. "ABOUT 4,200 MILES" and "PACIFIC OCEAN" have their own ring markers, which look like places. The shot also runs 9.7 s inside the first 90 s (limit 8 s). Fix: split it at about 50 s into a globe showing the whole arc (California and Kwajalein both labelled) and a closer Kwajalein view. `c1-same` (8.4 s) needs the same 8 s trim.

## Who is against whom

12. **Route over China unlabelled**: f26711, f27145 `c4-arrive`, and f26594 `c4-message`. The red track crosses a large amber China and Russia with neither named, so the viewer cannot tell what it is flying over. Fix: add country name markers "RUSSIA" and "CHINA" (names of the countries only, with no claim about the track) to `c4-arrive` and `c4-message`. In `c4-message`, the Moscow dot is also cut against the top edge (f26594), so lower the camera latitude. In `c3-target` (f14115), label "CHINA" on the amber area.

## Minor (fix in the same pass)

13. **Dangling captions**: "THIS LAUNCH: NOT" (f35669 `c6-notscheduled`) reads as cut off. Use "THIS LAUNCH: UNSCHEDULED". "SUBS, BOMBERS: NEED NOT" (f16934 `c3-russia`) becomes "SUBS COULD AVOID RUSSIA", or whatever wording the script supports.
14. **Spelling**: "SANGNAM-NI" (`c3-*`, `c6-bases`) and "SANGNAM-RI" (f29485 `c5-villages`, f34672 `c6-notoll`) look like a typo. Use "SANGNAM-RI VILLAGE" for the village so the difference reads as deliberate, or use one spelling.
15. **f32213 `c6-before`**: the T+33:08 clock sits over "BEFORE THE ORDER". Remove the clock for this flashback, or show 04:54 Washington.
16. **Washington street wallpaper**: f03896 to f07018 (`c1-sole` to `c1-bills`, about 55 s with one 10 s Omaha break) and f17790 to f20707 are near-identical maps with floating captions and no dot on the White House, Capitol or Pentagon. Thick white roads compete with the text. Fix: add a target or dot marker on each named building, and break up the run with a timeline or globe shot.

## Checked and fine

- **End slate**: it is 16.6 s long but ends exactly 10.0 s after the last word (650.6 s to 660.6 s), because it starts on the spoken next-scenario line. This is compliant, and the half-empty layout is correct.
- **Opening**: frame 0 shows the target and the incoming missile. The flash is at about 4.4 s, and the banner (4.1 to 7.6 s) is readable and clear of the tag and clock.
- **validate.txt**: "ok", with 0 `retention:` lines and 0 `pace:` lines.
- **Other checks**: no label was cut off by a frame edge or printed over the corner tag or clock in the sampled frames. Corner tags are present and match their content.
