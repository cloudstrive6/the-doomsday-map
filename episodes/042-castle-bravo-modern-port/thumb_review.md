PASS

# Thumbnail review, episode 042, 2026-12-24

thumbcheck: ok on all three, `variety` empty. No `thumbimages` run (Gemini out of credits); the pictures are deliberate fallbacks.

Title: "What If a 15 Megaton Nuke Hit Rotterdam? Castle Bravo"

| Item | A | B | C |
|---|---|---|---|
| 1 Phone read | 2 | 2 | 1 |
| 2 One subject | 2 | 1 | 2 |
| 3 Words | 2 | 2 | 2 |
| 4 Pairing | 2 | 2 | 2 |
| 5 Curiosity gap | 1 | 2 | 2 |
| 6 Truth | 2 | 2 | 2 |
| 7 Distinct concepts | 2 | 2 | 2 |
| 8 Against competitors | 1 | 1 | 1 |
| 9 Light | 2 | 1 | 1 |
| 10 Fresh | 1 | 1 | 2 |
| Total | 17 | 16 | 17 |

## A (skyline-strike, fire-night): 17

1. "32 KM / OF BURNS", tag "THE HAGUE TOO", cloud and cranes all read at 250 px.
2. The orange cloud fills about half the frame height and is the brightest thing. Glow 18.2%. No text or subject competes in the bottom-right corner (dim containers only).
3. Four words plus a three-word tag.
4. title.py: "thumbnail and title carry different words", no `duplicate`. It notes seven words including the tag.
5. A distance and a second city. It states a consequence more than it asks a question.
6. Third ring `thermal3_km` 32.436; script: "about thirty-two kilometres", The Hague "about twenty-one kilometres up the coast", inside it. The ring is the least certain one (direct sight of the flash), as the script says.
8. Big and clean, but it is a composite: the cloud edge is hard and the water is very smooth. The first-person street scene on the competitor sheet is stronger.
9. Brightness 147, fire orange on deep blue.
10. 040 A is also an orange cloud on blue. This one differs in subject setting (container port, ships), side and large left text. 041 A is a map but also leads with a number at top left.

## B (daylight-flash, dawn-gold): 16

1. "THEY PLANNED / FOR SIX" and the cloud read at once.
2. Cloud about a third of the height; glow only 9.4%, with much road and field.
3. Four words, no tag.
4. No `duplicate`.
5. "Six what, and what did they get?" sits well against "15 Megaton".
6. Script: "Its builders planned on about six megatons. They got about fifteen."
9. Brightness 157, but golden daylight, no deep blue.
10. Mushroom cloud again. It is a copy of 035-a, so it is not a new picture.

## C (map): 17

1. "WHO IS / DOWNWIND?" reads; a viewer needs a moment to see that the orange shape is fallout.
2. The plume fills the frame. Glow 41.8%.
6. Tag "1954 PATTERN" says it is the Pacific outline, not a forecast.
9. Bright (192), flat map colours rather than fire on night blue.
10. Clearly unlike the last live pictures.

## Ranking

A and C tie at 17; A keeps `id: "a"` as the photoreal, one-subject picture that names itself at phone size. No ids swapped.

## Change made

1. `video/public/thumbs/042-a.jpg`: removed most of the horizontal banding on the water, and enlarged the cloud cap about 6% (glow 17.5% to 18.2%, meeting the 18% line). Text, layout and ids unchanged. Rerendered with `python -m studio package 042`.

## For later (not blocking)

1. When image credits return, regenerate A as one native picture with the fireball lower and larger, and replace B so it does not repeat 035-a.
