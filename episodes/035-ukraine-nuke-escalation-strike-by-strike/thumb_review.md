PASS

Round 1 found the original A weak (glow 11.0%, under the 18% needed for A; small cloud about a quarter of frame height; right-aligned number-and-word text like 032 and 033, and another orange cloud like 030 and 032). B (launch) was the strongest, so the ids a and b were swapped in thumbs.json and `python -m studio package` was rerun. thumbcheck passes on all three. Scores below are for the final ids.

## A (launch, "3 MIN / TO IMPACT", left, fire-night): 16/20
1. Phone read 2: a missile on a lit launcher is named at 250 px, and the 4 words read at once.
2. Subject 1: the glow is 37.1% and the missile and truck fill well over a third of the frame height. The truck sits in the bottom-right corner, where the duration badge goes.
3. Words 2: 4 words, no tag.
4. Pairing 2: title.py shows no duplicate; the thumbnail says 3 MIN and the title says 24 hours.
5. Curiosity 1: "3 min to impact" raises a question, but there is no red tag stake.
6. Truth 2: script.md has "Flight time: three minutes" for the Iskander, and the scenario computes 3.0 min.
7. Distinct 2: launch, daylight-flash and scale are three concepts over three palettes.
8. Vs competitors 1: it is close to the "04:13" HIMARS launch thumbnail, but it lacks that thumbnail's huge number and red stake line.
9. Light 1: brightness 132 with fire orange, but there is no deep blue.
10. Fresh 2: no launch in the last five live thumbnails, and the text is left-aligned where 032 and 033 were right-aligned.

## B (daylight-flash, "4 STRIKES / 2 WARHEADS", right): about 11/20
The glow is 11.0%, the cloud is small, and the picture repeats the cloud-and-right-text pattern of 032. Truth is OK ("Four strikes. Two nuclear warheads.").

## C (scale, "10 KT / THEN 5", left, ash): about 11/20
Brightness 187 but the glow is only 3.9% and the palette is pale, with low saturation. The numbers are real (10 kt and 5 kt in the script).

## Fixes (optional, for the Test and compare run)
1. Add a red tag to A as a stake, for example "NO WARNING" (2 words); A is on the left and the text is over sky.
2. Regenerate A with the truck moved left of the bottom-right corner, and add deep blue to the sky.
3. Regenerate B with the fireball larger, about a third of the frame height, and lower.
4. Regenerate C with a saturated orange fireball and a bluer sky.
