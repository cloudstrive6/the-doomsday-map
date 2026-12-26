PASS

Review of 2026-12-26, one fix round. `thumbcheck`: all three OK, no `variety` line. No new images were generated (Gemini HTTP 402). A scores 17/20 with no 0 on items 1 to 4 and stays `id: "a"`.

| Item | A (launch) | B (control room) | C (map) |
|---|---|---|---|
| 1 Phone read | 2 | 1 | 2 |
| 2 One subject | 2 | 1 | 1 |
| 3 Words | 2 | 2 | 2 |
| 4 Pairing | 2 | 2 | 2 |
| 5 Curiosity | 2 | 2 | 1 |
| 6 Truth | 1 | 1 | 1 |
| 7 Distinct | 2 | 2 | 2 |
| 8 Versus competitors | 1 | 0 | 1 |
| 9 Light | 2 | 1 | 1 |
| 10 Fresh | 2 | 1 | 2 |
| Total | 17 | 13 | 15 |

## A: "NO VETO / NO RECALL", tag "5 MINUTES"

1. At 250 px a missile lifting off is clear and both lines read at once. The tag is small but legible.
2. Missile and flame run nearly the full height and are the brightest thing. Glow 18.4% (limit 18%, little margin). Only fence and ground sit in the bottom-right corner.
3. Four words plus a two-word tag.
4. `title.py` shows no `duplicate`. Its thumb-length warning counts the tag.
5. "No recall" of what, and who had no veto: the title answers neither.
6. "About five minutes" from order to missiles leaving silos, no veto for the defence secretary or chairman, and no recall are all in script.md. The missile is a generic drawing, not an exact Minuteman III. The night sky fits a launch before dawn in February.
7. `launch`, fire-night palette.
8. Cleaner than the dusk launch scenes on the sheet, but with less drama than "2 STOPPED / 3 DIDN'T".
9. Brightness 137, fire orange on deep blue.
10. A night silo launch with text left. 039 A is also a launch, but a truck in a daylight forest. The "NO / NO" pattern differs from 042 and 043.

## B: "ONE CREW / SAYS NO?"

- Fixed: the reused picture had a large red button as its subject, while the script says "There is no button". Cropped it out and brightened slightly. What remains is two separate consoles, which fits the two-officer crew.
- Weak: at phone size the consoles are dim shapes in a red room, with no deep blue (items 1, 2, 8, 9). The curved glowing wall is not a real launch control center. Brightness 155, glow 46.3%.

## C: "70 KM / TO CHINA", tag "FROM GROUND ZERO"

- Fixed: the red dot had no name at phone size. Added a "NORTH KOREA" label, a fireball glow on the target and the tag.
- 70 km is in script.md ("China is only about seventy kilometres away"). The glow is a symbol, not a scaled effect ring.
- Still a flat map with a small subject. Brightness 191, glow 34.5%.

## Follow-ups (not blocking)

1. When image credits return, replace B with two officers' hands on two keys set far apart, amber light against deep blue.
2. Before any Test and compare, consider leaving B out: it is the weakest of the three.
3. `title.py` warns that a phone feed cuts the title at "With 1...", losing "Missile". This is for the packager to decide.
