PASS

Reviewed 2026-12-27, two rounds. `thumbcheck`: all three OK, no `variety` lines. Gemini images failed, so A is drawn by our own code and B and C use our engine and an existing image.

## Changes made

1. A: replaced the strike-arc map (tiny fire, a disclaimer for a tag) with a new drawn picture, `video/public/thumbs/045-a.jpg`: a mushroom cloud rising out of an empty rice bowl, blue sky, golden field. Tag "ONE STUDY'S MODEL" became "EXPORTS STOP".
2. A: a first tag, "IF EXPORTS STOP", was dropped because `title.py` reported `duplicate` on "if".
3. B: the grey closed-port picture was replaced by the map, with new words "18 BOMBS / ON LAHORE / AND 232 ELSEWHERE".
4. C: the desert picture (the strikes are on cities) was replaced by the city-and-witness image `thumbs/037-b.jpg`.

## A: 18/20 (aftermath, daylight; brightness 181, glow 45.6%, dark 0.6%)

| Item | Score | Evidence |
|---|---|---|
| 1 Phone read | 2 | At 246 px: bowl with a mushroom cloud, "926 MILLION / WITHOUT FOOD" read at once; the tag is small but legible |
| 2 One subject | 2 | Bowl and cloud fill about the left half and most of the height; bottom-right is bare field |
| 3 Words | 2 | "926 MILLION WITHOUT FOOD" is four words; "EXPORTS STOP" is two |
| 4 Pairing | 2 | `title.py`: "thumbnail and title carry different words" (its `thumb-length` note counts the tag) |
| 5 Curiosity gap | 2 | The title asks about two years later; the picture says hunger, and the viewer asks how |
| 6 Truth | 2 | script.md: "about nine hundred and twenty-six million people without food"; the tag is the study's assumption ("assumes exporters stop selling") |
| 7 Distinct | 2 | aftermath / map / witness; daylight, map, fire-night |
| 8 Versus competitors | 1 | As bright and clear as the illustrated hits, but flatter artwork and no face |
| 9 Light | 2 | Orange fire and white bowl on saturated blue |
| 10 Fresh | 1 | The bowl is new on the channel sheet, but it is still a mushroom cloud, and right-aligned number text with a tag matches 043 |

## B: 14/20 (map, map; brightness 208, glow 52.1%)

Scores, items 1 to 10: 2, 1, 2, 2, 1, 2, 2, 0, 0, 2. "18 BOMBS / ON LAHORE" reads at phone size, but the subject is thin red arcs on a beige map with a small flash. It would lose to the fiery competitors. Numbers: "eighteen nuclear bombs", "two hundred and thirty-two on other cities".

## C: 14/20 (witness, fire-night; brightness 121, glow 26.4%)

Scores, items 1 to 10: 2, 2, 2, 2, 1, 1, 1, 1, 1, 1. "250 WARHEADS / 53 MINUTES" and a white fireball over a city. The city is generic and shows one burst, the image was made for episode 037, and the lower half is dark.

## Ranking

A (18), then B and C (14 each). A is already `id: "a"` and `build/thumbnail.png` matches it.

## Follow-ups (not blocking)

1. When image credits are back, remake A as a photoreal empty bowl with the cloud, and compare in Studio.
2. `thumbs/045-b.jpg` is no longer used by any variant.
