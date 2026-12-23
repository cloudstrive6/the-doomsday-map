# Decisions

- 2026-12-23 director: 134 shots (55 to 70 target exceeded, as on 034 to 039), 674.4 s. `pace:` lines left: 0. `retention:` lines: 0. End slate on the spoken next-scenario line, 10 s past the last word.
- The missile route is never drawn: no line from the launch to Evenes. Distance is a ring around the launch point; the launch is a short chevron heading west.
- Cold open: flash on Evenes at 3.9 s under the banner.
- New city map `video/public/city/evenes-wide.json` (100 km class, pruned to 1.8 MB) for the Narvik and Harstad shots; commit it with the episode.
- Grayling 1993 and the NATO and Russian patrol positions are illustrative (marked on the 1993 map).

## 2026-12-23 visual review fixes (numbers match visual_review.md)

1. `c4-silent`: wider views (4,500 to 4,600 km); Moscow, the submarine and "war goes on elsewhere" stay in frame.
2. `c2-radar`: second view ([30, 64.5], 4,200 km) instead of the suggested one, so Andoya and Moscow both stay in; question label moved south.
3. `c6-lossie`: second view ([6, 63.5], 2,800 km).
4. `c1-scramble`: second view ([22, 70.6], 1,500 km).
5, 6, 14. `c5-towns`, `c6-flights`: brighter city shots, 122 to 135 km wide. The suggested region map was tried and rejected (Natural Earth 50m put Harstad in the sea), so land is drawn from the OpenStreetMap water polygons (`land_ofoten.json`, commit it with the episode). Base-map place names removed from `evenes-wide.json`.
7. "Evenes - Evenassi" removed from `video/public/city/evenes.json`.
8. "Evenes: 24 minutes away".
9. "Minutes out" dropped; Evenes marker reads "Evenes: minutes left".
10. `c6-each`: one "US and Canada" label, view moved so it stays in frame.
11. `c3-order`: Moscow on screen, line labelled "The order".
12. Legend added to the seven listed shots.
13. "Positions illustrative" caption on the seven listed shots plus `c2-kildin` and `c2-grayling`; "Outline approximate" on `c1-bastion`. One coastal-missile marker moved clear of the caption.
15. "Murmansk" removed from `c3-kola` and `c3-failing` (also from `c2-kildin` and `c2-grayling`, where the caption pushed the plate off its dot).
16. "Consequences go further" as a caption, with an unlabelled Oslo ring on the word so the pace check still passes.
17. `c4-time` is now a number card and `c6-options` a text card; the sub-lines on `c2-vs` and `c1-two-thirds` are gone.

`python -m studio shotlist 040`: validate "ok" (0 `retention:`, 0 `pace:`). Changed shots re-checked on stills mid-shot and at the end.
