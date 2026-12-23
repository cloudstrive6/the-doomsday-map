PASS

Reviewed 2026-12-23, two fix rounds. thumbcheck ok, no variety lines. A scores 17/20. Gemini returned HTTP 402, so no new image was generated: A and B are edits of never-uploaded pictures.

## Scores (0 to 2 per item)

| Item | A "NATO HIT / NOW WHAT?" | B "FROM UNDER / THE SEA" | C "760 KM / TO TARGET" |
|---|---|---|---|
| 1 Phone read | 2 | 2 | 1 |
| 2 One subject | 2 | 2 | 0 |
| 3 Words | 2 | 2 | 2 |
| 4 Pairing | 2 | 2 | 2 |
| 5 Curiosity | 2 | 2 | 1 |
| 6 Truth | 1 | 1 | 2 |
| 7 Distinct | 2 | 2 | 2 |
| 8 Against competitors | 1 | 1 | 0 |
| 9 Light | 2 | 2 | 1 |
| 10 Fresh | 1 | 1 | 2 |
| Total | 17 | 17 | 13 |

## Evidence

**A (witness, fire-night).** At 250 px an orange mushroom cloud, a lone soldier on blue snow and "NATO HIT / NOW WHAT?" all read at once. The cloud is about half the frame height and the brightest thing; glow 21.1%, brightness 120; bottom right is empty. title.py: no duplicate. The title gives Norway, one warhead and 54 minutes; the thumbnail adds NATO and the question of the response. Truth 1: the flat plain is not a fjord air base, and the cloud meets the ground although the scenario is an airburst. Fresh 1: snow, night and a witness differ from 038 A and 039 A, but 036 A was also a mushroom cloud.

**B (launch, fire-night).** A missile climbing out of the sea on a large orange plume, "FROM UNDER / THE SEA" top left; glow 28.5%, brightness 145. Matches "a Russian attack submarine fires one missile". Truth 1: the airframe looks more ballistic than a Kalibr cruise missile. It cannot lead, because 039 A was a launch.

**C (map).** Bright blue and amber map, "760 KM / TO TARGET" top right; 760 km is in scenario.computed.json, shown as a distance ring with no route. The two dots are unlabelled and nothing reads as a subject.

A and B tie, and A stays `id: "a"` because B breaks the rotation rule as a lead.

## What changed

1. Original A (005-e reused, grey sky): glow 4.9% against the 18% minimum. Failed item 2.
2. Round 1: led with a crop of 004-c (sea launch). Failed the variety rule (039 A concept `launch`) and title.py `duplicate` ("AIMED AT NATO", on "at"). It is now B with new words.
3. Round 2: A is `video/public/thumbs/040-e.jpg`, a composite of the 005-e snow and soldier, a sky rebuilt from the same picture, the fireball from 025-a (the 025 lead picture, reused here only as a cut-out) and a blue night grade with firelight.
4. B is `040-d.jpg` (004-c cropped and brightened). C is the map, "FROM SEA" changed to "TO TARGET". The wrecked airfield variant was dropped and its copy `040-c.jpg` removed.

## Later

1. Do not run `thumbimages --force` on this episode unless replacing these edits is intended.
2. If credits return, an Arctic fjord version of A with an airburst clear of the ground would fix the item 6 point.
