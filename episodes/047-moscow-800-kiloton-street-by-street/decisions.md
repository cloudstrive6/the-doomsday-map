## Director pass (2026-12-28)
- 114 shots, 697.5 s (end slate 10 s after the last word, plus the final pause). validate.txt: ok. retention: lines 0; pace: lines left: 0.
- Ring roads and metro lines are OpenStreetMap geometry (geo.json, Overpass API, ODbL). New street map video/public/city/moscow-wide.json (130 km) for the interceptor sites, radar and airports.
- The s2 flash starts 0.45 s before its shot so the Short does not open on a white frame. Sound plan: radar at the s1 hook, boom at the s2 hook, music drop at the s3 hook.
- No water or power site is drawn. The plume is labelled illustrative (wind toward the east-northeast, our assumption).

## Director fixes after visual screen round 1 (2026-12-28)
- 1 Clocks: every T clock is now chained (never runs backwards): a shot starts where the last stopped and ticks no faster than real time toward the next written time. o-fires carries on from o-earlier. Short 2 counts from T+00:00.
- 2 Map edges: main cause was the engine painting a city base sized by width only, so north or south pans ran off it. City shots now set `view` to cover all camera keys. moscow-wide.json refetched larger (190 km, centre 55.84).
- 3 Short 1: 9:16 `short` overrides on its map shots (brighter tone, bigger site discs, all five present at frame 0, fewer labels). Shorts 2 and 3 use a slightly brighter tone.
- 4 Plume removed: a short stroke-only wind arrow, "WIND WE ASSUMED". 5 Help lines and origin cities deleted; c6-help merged into the c6-country globe as captions.
- 6 "Outside this blast's rings" moved outside the 17 km ring; c5-past widened. 7 c1-10kt frames both named sites. 8 "This one is real" marker deleted.
- 9 Phrase labels on globes are now captions (also the other floating phrase dots); "a few large plants" is a caption. 10 "The rest" is a caption, so no collision.
- 11 1961: no location claimed (research B4 names none): globe of the former USSR with Moscow and captions. 12 c2-petrov and c1-radar widened.
- 13 Garden Ring label moved off the glow. 14 The day card is cut at "unless", then a city shot. 15 No change.
- Also: site framings widened so dots are not cut; labels moved off site markers.
- 130 shots; validate.txt ok: retention: lines 0, pace: lines 0.
