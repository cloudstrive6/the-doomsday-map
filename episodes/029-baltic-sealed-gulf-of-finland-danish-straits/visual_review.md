FAIL

Reviewed: build/validate.txt (contains only "ok", no retention: or pace: lines), build/stills/contact.png, f00450.png (7.5 s), f09000.png (150 s), f26400.png (440 s).

1. f26400.png (SIMULATION, T+03:00, open-water ring): near-empty frame. A near-black field with one 0.153 km fireball circle and a 0.297 km ring label. The sea has no coastline, ship, cable or city, so the viewer cannot tell where this is. Fix: widen the shot (about 20 to 40 km) so both coasts and the nearest ship or cable show, or cut to a city or coast shot. Keep the 1 km ring only as an inset. Check the camera key on this region shot.
2. f26400.png: "FIREBALL · 0.153 KM" plate (x 483 to 812) runs into the ring edge (ring starts x 774), and "20 PSI · 0.297 KM" sits on the ring top. Fix: move the label anchors outward (offset in the label fields) so no plate touches the ring.
3. f09000.png (REAL HISTORY, 25 DEC 2024): the red cable line passes through the "EAGLE S" label and covers the "S". Text over a line is a legibility fail. Fix: move the Eagle S label to the left of the chevron (anchor "left"), or reroute and offset it.
4. f09000.png: the source footer "Wikipedia, Baltic Sea infrastructure incidents; Carnegie (positions approximate)" wraps to two lines. It is inside the frame and clear of the scale bar and tag, so it is acceptable. Wikipedia is a weak lead source for a footer. Merged shots should name two independent sources. Fix: shorten to "Carnegie; Baltic Sea incident records (positions approximate)" so it fits on one line.
5. Clocks: f00450 and f26400 both read T+03:00, at 7.5 s and 440 s. I cannot confirm the clocks tick from these stills. If both frames are in the same clockRate sequence, one is wrong. Fix: check the clockRate and start fields on these shots and re-sample two frames 5 s apart inside one shot.
6. Evidence gap: only three stills were rendered. They do not cover the end slate (10 s after the last word), the chapter cards, the globe or city shots, the other open-water ring frames, or merged-shot footers beyond one. Fix: run `python -m studio stills 029-baltic-sealed-gulf-of-finland-danish-straits` with one time per shot (including the last 12 s and every ring shot), then re-screen.
7. f00450.png passes: banner "SIMULATION · NOT REAL EVENTS" over the flash at 7.5 s, clear of the corner tag and clock. The Vaindloo marker and labels are readable. The red bar glow behind the banner text is cosmetic.

Not staged: the gaps in items 1, 3 and 6 block visual_approved.
