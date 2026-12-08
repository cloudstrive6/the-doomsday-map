PASS

Round 2. Checked: validate.txt ("ok", no `retention:` or `pace:` lines), re-rendered stills f00060, f00120, f00330, f00420, f07380, f07620, f12000, f22320, f27600, f30540 and the Bikini shots.

Round 1 findings re-checked:

1. f00330 (`open-notreal`, banner frame): FIXED. "SIMULATION · NOT REAL EVENTS" is centred, readable and clear of the SIMULATION tag and the "T+00:01" clock. The NEW YORK and LOWER MANHATTAN labels are gone; only "BAYONNE" and "RED HOOK" remain, both plated and well inside the frame. Nothing is cut off at the top edge. The flash is on the harbour target.
2. f07620 (`c2-bikini`, REAL HISTORY): FIXED. Lagoon outline drawn, "BIKINI ATOLL, MARSHALL ISLANDS" label, three white ship chevrons plus the red Baker shot point, and a legend ("TARGET FLEET", "SHOT POINT, BAKER"). "ABOUT 9 SHIPS SANK" is plated and inside the frame. The lagoon is a simplified ellipse rather than a real coastline, which is acceptable.
3. f27600 (`c4-bikini`): FIXED. A red 300 m ring sits on the burst with its label "BAKER: MEASURED 300 M OUT" attached to it. The orphan label is gone.
4. Other Bikini shots: f07380 shows "BIKINI LAGOON" and "WATER COLUMN: ABOUT 1,800 M". f22320 shows the NYC harbour with the ring, "AS AT BIKINI" and "FIREBALL · 1.593 KM". f30540 shows "BIKINI, 1946" and the atoll label. Each names its place and no longer has an orphan label.
5. f12000 (Port Newark and harbour): ACCEPTABLE. "MANHATTAN" is plated. A sliver of the basemap "NEW YORK" shows under that plate, but it is inside the frame and not at an edge. "ONE OF AMERICA'S BUSIEST" is plated and bright. "PORT NEWARK AREA" is dim amber with a road crossing it but is still legible. See nit A.
6. f00060 (open): minor point is addressed. A dashed trail now runs from the POSEIDON chevron to the "UPPER NEW YORK BAY" target, with Long Island and New York City labelled, and the "T-00:03" clock reads "UNTIL THE BURST". No gap remains.

Unchanged passes: end slate is 10.0 s after the last word with its half-empty layout intact; banner is 3.0 s over moving city shots; corner tags are correct (Bikini frames are REAL HISTORY, the rest SIMULATION); no wave-height figure is shown.

Nits (not blocking):
A. f12000: raise the "PORT NEWARK AREA" label to the plated amber style, or move it off the highway, if the director revisits this shot.
B. The Bikini shots (f07620, f27600, f07380, f30540) show a simplified ellipse on a near-black field. They read, but a real atoll coastline would be stronger.

## Shorts

FAIL

Checked: shorts.json windows against words.json and episode.json, and rendered Short stills at 0, 0.5, 1, 3, 8, 15, 25 s, the last seconds and the pill frame for s1, s2 and s3 (from video/public/episodes/027-poseidon-us-port-wave-s1..s3).

Passes:
- Length: s1 52.3 s, s2 30.5 s, s3 44.0 s, all inside 30 to 60 s.
- Starts: s1 (431.354) is the c5-wave shot, 0.4 s before paragraph p38 and the first word is "Now the wave". s2 (304.177) is the c4-light shot, 0.5 s before p28. s3 (259.664) is p24 (chapter card dropped, c4-sub covers the top). No window starts inside a shot.
- Ends: s1 ends on "a claim, not a finding ... unrealistic" (p39). s2 ends at the end of p30, "and the glass goes first". s3 ends on "The warhead goes off" over the fireball glow. None is a cliffhanger. The next narration after each end is a new unit.
- Single-strike count: only s2 is a strike Short (s1 is a question, s3 a clock). Within the limit of one.
- Wave height: no wave height is claimed as fact. The only figures are the 500 m in the title and the hook, shown as a question, and "THE CLAIM: NOT A FINDING" (s1 f02880), plus Bikini "about 29 m high" labelled "THE ONLY WAVE WE CAN QUOTE" with REAL HISTORY tag (s1 f01500).
- Title band: white and yellow two-line band at y 210 to 390, legible and centred on every frame, clear of the SIMULATION tag and the clock. No text is cut off at any edge in the frames checked. The red "FULL SIMULATION ON THE CHANNEL" pill is clear of the tag, clock and band (s2 f01740, s3 f02580). Subtitles sit at about y 1320, clear of labels.

Findings:
1. s2 f00000 and f00030 (opening): a dark map of the harbour with only a crosshair and the clock "T+00:04". The flash and the fireball are not on screen; the ring appears only about 0.5 s in. The Short does not open on the strike moment (the c4-flash shot, 302.1 to 304.2 s, was cut off because the window starts at 304.177). Fix: start s2 on the flash. Smallest change: start 295.248 (p27, c4-zero, "Five twelve, late afternoon. The warhead goes off.") so the flash lands about 7 s in, or start at the c4-flash boundary 302.1 if the packager accepts a start inside p27. Either way keep the end at 334.716 (the length stays under 60 s). Note this overlaps the last 8 s of s3; if that is unwanted, end s3 at 295.2 is a cliffhanger, so prefer instead to give s3 the "T-00:00 / 5:12 PM" ending and give s2 the flash start 302.1.
2. s1 f00000 to f00030 (opening): a dim, busy street map of the harbour with only a crosshair, a small "SIMULATION" tag, and the subtitle "Now the wave." There is no subject (no wave, ring or label) and the question in the title band is the only thing that says what this is. Fix: add a `short` override on shot c5-wave (field `short` in shotlist.py, adding a ring or a label such as "UPPER NEW YORK BAY" at the burst point, or start the Short on c5-surge) so the first frame shows the named target. Nit: the dense road map competes with the white title text; a darker map dim for the vertical cut would help.
3. s3 f00000 (opening): dark Greenland and Labrador coast with no marker. The torpedo chevron and label do not appear until about 0.5 to 1 s. Text and data are absent for the first frame, so the Short opens on a near-empty frame. Fix: `short` override on c4-sub to place the POSEIDON chevron and "LEAVES ITS SUBMARINE" label from frame 0 and centre the camera on the Atlantic position rather than on Greenland.
4. Opening rule overall: only s2 is near the strike moment and even it misses the flash, so zero or one of three Shorts opens on the strike moment or the named target. The rule needs at least two. Fixing findings 1 and 2 satisfies it; s3 should also be fixed (finding 3), since a dim map with no subject is a packager FAIL.
5. Nit, s3 f02400: the clock reads "T-00:00" while the 5:12 PM label shows; fine. The "JERSEY CITY" label in s2 f01740 sits north of the ring edge; acceptable.

## Shorts round 2

PASS

Checked frames 0 and later for s1, s2, s3 after the fixes (shotlist validate: 0 lines).
- s2: start 295.233 (c4-zero boundary, p27 "Five twelve"); 39.5 s. The flash and fireball land about 7 s in (f00438 shows the white-out fading to the fireball and ring, "The warhead goes off."). Frame 0 is the harbour with the T-00:04 countdown, so the strike moment is inside the first 7 s.
- s1: frame 0 now shows labels "NOW THE WAVE", "THE NARROWS" and "UPPER NEW YORK BAY" at the crosshair (named target in frame 0).
- s3: frame 0 now shows the amber POSEIDON chevron with "LEAVES ITS SUBMARINE" and "FAR OUT IN THE ATLANTIC", camera centred on the Atlantic; later frames show the chevron approaching New York.
- Lengths: s1 52.3 s, s2 39.5 s, s3 44.0 s. Nit: s2 overlaps the last seconds of s3 (acceptable, different framing).
