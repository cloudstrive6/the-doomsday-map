FAIL

Round 1 visual screen. Frames are build/stills/f<frame>.png at 60 fps. All fixes are in shotlist.py unless noted.

validate.txt says "ok": 0 `retention:` lines and 0 `pace:` lines. The end slate tail is correct (last word 681.8 s, end 691.8 s). The banner (3.77 to 6.77 s) is readable and clear of the corner tag and clock. The flash lands at about 4.2 s on Hsinchu. No thumbnails or Shorts exist yet, so none were judged.

## Blocking

1. f13951 (c3-economy, 232.5 s; same at f13920): "TAIPEI" is a label with no dot, pushed to the top edge beside "HSINCHU". It reads as a second town next to Hsinchu, so it is in the wrong place. "HSINCHU" also sits well below its dot.
   Fix: `c3-economy` camera `[([121.0, 24.3], 720), ([121.0, 24.3], 560)]`, so both Taipei (25.04 N) and Hsinchu are in frame. Check that the two labels attach to their dots.

2. f07145 and f07367 (c1-south, 119 to 123 s): the "HSINCHU" label floats at the top with no dot. In f07367 the city it names has left the frame and the clamped label sits east of Taichung.
   Fix: `c1-south` second key `([120.6, 23.8], 520)` instead of `([120.6, 23.6], 420)`.

3. f05084 (c1-kaoh, 84.7 s): the yellow dashed line runs off the top edge to nothing. Hsinchu and its label are gone, so the "too" in "KAOHSIUNG: 2 NM TOO" has no referent.
   Fix: `c1-kaoh` camera `[([120.8, 23.9], 520), ([120.7, 23.8], 500)]`.

4. f28643 (c5-centre, 477.4 s): "HSINCHU CENTRE: ABOUT 5.5 KM" is printed over the basemap text "NORTH DISTRICT". "NOT A FLATTENED CITY" also sits on basemap lettering. There is no dot for the city centre, so the viewer cannot tell what is 5.5 km away.
   Fix: `c5-centre`: move the centre label to `offp(HCITY, -1.0, -0.6)`. Add a small marker ring at HCITY (see item 5). Move "NOT A FLATTENED CITY" to `offp(GZ, -3.5, -4.0)`.

5. City shots draw no `cities` dots at all (CityMap.tsx renders only labels and rings), so every named site is a floating tag:
   - f19780 and f20198 (c4-ahead): "TSMC HQ AND FAB 12A" and "FAB 20 (2 NM)".
   - f25147 and f25500 (c5-tsmc): "TSMC HQ: ABOUT 400 M" and "FAB 20: ABOUT 1 KM". This is the key distance beat.
   - f28349 (c5-centre): Hsinchu centre.
   - f03679 (c1-flash-park): the park target.
   - f02264 (c1-water): the reservoir.
   Fix: add a small solid ring (about 0.05 to 0.1 km, scaled to the view) at HQ, FAB20, HCITY and BAOSHAN in those shots. Alternatively the engine can draw `cities` on city shots. Put each label right beside its ring.

6. f29325 (c5-wind, 488.8 s; also f29190): the thick white wind line is drawn through the label "WINTER WIND: FROM THE NORTH-EAST".
   Fix: `c5-wind` label to `[122.2, 25.15]` (east of the line), or end the line short of the label. Keep it inside the right edge.

7. f30810, f30900 and f30951 (c5-abroad, 512.8 to about 516 s): a dark Asia globe with no marker, label or arc, only "TSMC fab list, 2026". The subject is missing for about 3 s. f31281 then shows "JAPAN: PRODUCING, OLDER CHIPS" squeezed onto the limb of the globe.
   Fix: `c5-abroad`: put the Kumamoto marker at `a + 0.2` with the label "JAPAN", and add the status text on the word. Hold the second camera key near `(35, 170, 500)`, so Japan and Arizona are both well inside the disc.

8. f38203 (c6-dresden, 636.7 s): a near-empty flat field with one dot and an unidentifiable stretch of border. Nobody would know this is Germany.
   Fix: widen `c6-dresden` to about 1,300 to 1,600 km and add a "GERMANY" countryLabel.

9. Opening 90 s, the 8 s shot limit: `c1-need` runs 8.8 s (40.9 to 49.7 s) and `c1-tsmc` runs 8.2 s (70.1 to 78.3 s). validate.txt does not flag either.
   Fix: split each at a spoken word, for example `c1-need` at "power" and `c1-tsmc` at "research", with a change of framing.

## Should fix in the same pass

10. f02047 and f02264 (c1-water): at 24 to 8 km wide, the reservoir the shot is about is an almost invisible dark-blue shape on near-black. At 34 s only "TRUCKS CARRIED WATER" is on screen.
    Fix: add a teal outline or ring around the reservoir from the start of the shot, and frame it closer.

11. f07666 (c1-routes): a ship chevron sits on the "SEA ROUTES" label and another on the "200 KM" scale bar. f39211 (c6-wholewar) has a mark over the "500 KM" scale text.
    Fix: move the ship paths or labels so chevrons stay clear of both.

12. f27535, f29668 and f31895 (c5-burns, c5-notoll, c5-why): the basemap name "HSINCHU" is crammed against or under the SIMULATION tag at the top left.
    Fix: nudge each city camera centre by a few hundred metres so the name sits clear of the tag.

13. f03164 (c1-grid, "BY ONE ESTIMATE" alone at the south tip) and f13951 ("THOSE WAR GAMES", "NO STRIKE LIKE THIS" scattered in open sea): these read as stray notes, not map labels.
    Fix: replace them with one plain label each, for example "TSMC: ABOUT 8% OF POWER" and "WAR GAMES: NO NUCLEAR STRIKE ON HSINCHU". Check that the wording matches the script.
