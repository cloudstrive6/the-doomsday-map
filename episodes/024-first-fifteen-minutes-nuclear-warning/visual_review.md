PASS

Round 2. Reviewed the new build/stills (25 PNGs plus contact.png) and build/validate.txt. validate.txt contains only "ok": no `retention:` lines, no `pace:` lines, and the end-slate and music checks are clean (episode.json durationSeconds 745.72, banner 2.54 to 5.54 s).

Round 1 items re-checked:

1. Text over text on the Seattle city shot (was f37080): FIXED. In the ring-by-ring frames f33120 (T+13:51), f34200 (T+14:13) and f36000 (T+15:05) the FIREBALL, 20 PSI, 5 PSI, BURNS and 1 PSI plates are stacked clear of each other and none is clipped. Basemap names (SEATTLE, FIRST HILL) no longer print under the plates. MADRONA, LESCHI, FREMONT and MAGNOLIA remain, away from ground zero, and none touches a plate (LESCHI sits about 13 px under the 20 PSI plate in f36000 but does not overlap).
2. FIREBALL plate over FIRST HILL (was f36720): FIXED. f32400 (T+13:39) and f33120 show a clean map under the plates.
3. Basemap labels garbled under the rings (was f34500): FIXED, same evidence.
4. Submarine frame near-empty (was f00840): FIXED. f00540 (9 s, "Thirteen minutes earlier.") now shows the Aleutians and the BC coast outlined, the SUBMARINE (POSITION SIMULATED) marker, a dashed track to a labelled SEATTLE, clock T-13:18. Subject visible, who is against whom clear.
5. Petrov frame near-empty (was f15000): FIXED. f14880 now shows the Baltic states and Belarus in blue against Russia in amber, a red dashed "REPORTED US LAUNCH" line, MOSCOW, and a Petrov marker with a plate. Subject and sides are clear.
6. Moscow frame near-empty (was f15960): FIXED. f16500 (T-09:57) shows Scandinavia, the Andoya to Moscow line and both end markers. Plates sit on the line.
7. NORAD frame near-empty (was f24000): FIXED. f23700 shows the NORAD, CHEYENNE MOUNTAIN marker, a dashed line to WASHINGTON and the plate "JUDGED FALSE WITHIN A FEW MINUTES". f24030 shows an aircraft chevron leaving the site with "THAT NIGHT, 1980: ONE AIRBORNE COMMAND POST TAKES OFF". Correct place and subject.
8. Washington frame weak (was f13200): ACCEPTABLE. WHITE HOUSE and PENTAGON markers are now present and centred; the Chesapeake still fills the right half but the subject is on screen.
9. Seattle approach (was f20760): FIXED. f20700 shows the sub, the dashed line to SEATTLE, and the plates "THE PACIFIC APPROACH / CHOSEN FOR ITS GEOGRAPHY".
10. Coverage gap: CLOSED. Cold open, banner, flash, aftermath and slate are now all present.
    - f00030 (0.5 s): SIMULATION tag, clock T-10:57, a red missile chevron labelled ONE MISSILE heading for a labelled SEATTLE. Subject visible, not near-black.
    - f00174 (2.9 s) and f00192: "SIMULATION · NOT REAL EVENTS" banner top-centre over a moving Seattle city shot, with the white-out flash starting. The banner is clear of the SIMULATION tag (left) and the clock (right). The flash lands inside 8 s.
    - f00252 (4.2 s): fireball, 100 KT AIR BURST (SIMULATED) plate, banner still present and clear.
    - f37560 (Day 01) and f44100: aftermath frames, tag SIMULATION, clock replaced by "THE DAY AFTER / DAY 01", plates inside the frame.
    - f42000 and f44640: end slate has the half-empty layout (NEXT SCENARIO box right, free space bottom-left). Title and line name the next scenario with no date promise. Not defects.
11. Corner tags: correct throughout (SIMULATION on the Seattle, sub and aftermath frames; REAL HISTORY on the 1980, 1983 and Norwegian frames). The source credit bottom-left collides with nothing.

CityMap.tsx label-hiding change (video/src/components/CityMap.tsx): it drops basemap place names within max(3 km, 12 percent of widthKm) of ground zero. On the 024 frames this does what it should. For older episodes it causes no obvious breakage, since labels only disappear and no text collides, and published videos are not re-rendered. Two things to be aware of, not blockers. (a) At widthKm of 6 or less (episodes 003, 004, 006, 009, 019, 021 and others) almost every basemap name inside the frame is now hidden. (b) At widthKm of 40 to 90 (001, 013, 022) the radius is 5 to 11 km, so a basemap "city" name at ground zero is hidden unless the shot supplies its own label. Suggested hardening if the change is kept for future episodes: only apply it when the shot has ring plates, or cap the radius at about 3 km.

Remaining nits for the director (none blocks):

a. f00360 (6 s, T+00:05, 20 KM): the Puget Sound outline with a faint orange glow, and no label at all. It is the only frame in the opening 90 s without a plate. Fix: add a label on this shot ("SEATTLE" or "100 KT"), or tighten widthKm so the city is recognisable.
b. f30660 (T+13:31) and f31860 (T+13:39): two plates say the same thing at once ("FIREBALL: ABOUT 0.4 KM" and "FIREBALL · 0.384 KM"). They do not overlap, but the shot-level label is redundant. Fix: remove the shot label, or delay the ring plate until the narration says it.
c. f14880 (1983): the red dashed launch line crosses the REAL HISTORY tag at top-left. The tag text stays readable. Fix: start the line off-frame lower, or clip it at the frame margin.
d. f00030: an unlabelled white square at the left edge (the sub). Fix: label it or drop it from this shot.
e. f34200: the 1 PSI plate at bottom-left is faint while it fades in, and sits next to the BURNS plate. It is clear once the fade finishes (f36000).

Shorts frames were not supplied this round, so the Shorts opening-frame rule is not assessed here. The packager's Shorts check stands separately.
