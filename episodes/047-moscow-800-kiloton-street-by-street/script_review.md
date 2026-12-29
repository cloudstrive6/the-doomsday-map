PASS

Review round 2, 2026-12-28. Script draft 2, hooks.json and research.md row A30 against the round 1 review, research.md, scenario.computed.json, CLAUDE.md and pipeline/hooks.md. `python -m studio hooks 047`: ON, OK.

## Round 1 issues: all 7 fixed

1. Short s1 now says the performance today is not public and that the estimate is "old Soviet", before the answer. The next paragraph no longer repeats it. hooks.json matches.
2. Shelter advice now reads "at least a day, unless officials say otherwise or the building becomes unsafe". Row A30 and section C match.
3. The order of flash and fireball is correct.
4. The radar screen claim is gone.
5. The Defence Ministry sentence is repaired.
6. The casualty study sentence is now "We know of no published study".
7. Short s3 asks about stations and the reward answers it. The hook says "nuclear blast".

## Notes (not blocking; script.md may be narrated as it stands)

1. "In our simulation, Moscow's metro becomes the shelter under a nuclear blast." The passage goes on to say nobody knows how many stations would work. It is labelled and the reward carries the limit. "turns to its metro for shelter" would be tighter.
2. "The Metro runs under all of it": say "under the centre". The metro does not cover the whole city.
3. "Heat, power and tap water across the city depend on a few large plants and stations." A21 says "largely".
4. "The system is called A-135." This is the one numeral in spoken text. Check that the narration reads it as "A one thirty-five".
5. "depends almost entirely on how far away you stand": shielding matters too. "depends first on" is safer.
6. Director: tag the 2005 blackout shot REAL HISTORY. Show the streets on the maps, since the title says "street by street". Label the plume "illustrative".
7. Chapter 02 has four events against the agent file's three.
8. End slate: idea 4 (full nuclear war) has its own condition in data/ideas.md. The showrunner should confirm it can be made. The line promises no date.

## Checked

- Engine numbers match scenario.computed.json as in round 1 (fireball, 20 psi, 5 psi, burns, 1 psi, areas, range, flight time).
- No section D figure, no death toll, no real upcoming date, no named living victim, no em-dashes.
- The cold open disclaimer is one short sentence. About 1,600 words. The episode ends on the simulation's day after. The end slate is one sentence.
- Every hook, loop, re-hook and reward in hooks.json is in the script word for word and is paid off.

## 2026-12-29: recheck after the final-gate hold (review_final.md finding 1): PASS

Scope: the changed fireball sentence, the rest of script.md, shotlist.py on-screen labels, shorts.json, metadata.json, thumbs.json, hooks.json, the research.md section C fireball row and scenario.computed.json.

1. "The Kremlin sits directly below it, and we would expect it to be destroyed." PASS. It makes no claim that the fireball reaches the ground. The aim point is the Kremlin, the burst is air (engine), and "we would expect" frames the damage as expectation. The radius (about 880 m) matches fireball_km 0.883.
2. Context: "This warhead never touches the ground" and "reach far beyond the fireball" agree with the air burst and "little local fallout". The 20 psi, 5 psi, burn and 1 psi figures and areas match scenario.computed.json.
3. On screen: the label is now "KREMLIN: DIRECTLY BELOW" (checked in episode.json, the s2 episode.json, stills/f24270.png and the s2 stills). No "vaporise" wording remains in episode.json or the Short episode files. The split card draws the air burst fireball above the ground.
4. shorts.json, metadata.json, thumbs.json and hooks.json text: no claim that the fireball touches or vaporises anything on the ground, and no conflict with the engine.
5. research.md section C fireball row: no longer claims vaporisation.

Nothing needs to change. `python -m studio hooks 047`: ON, OK.

Notes (not blocking, visual only): the burst glow on the maps and in thumbnail a (drawn at 3.4 km in thumbs.json) spreads beyond the 0.88 km ring. It reads as light, with no label claiming a fireball size. The thumbnail c source image has a blank rectangle at upper left; the thumbnail reviewer should confirm the rendered text covers it (the render was not checked here).
