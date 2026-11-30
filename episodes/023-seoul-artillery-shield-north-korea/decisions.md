# Decisions 023

## 2026-11-30 director
- 97 shots (over the 55 to 70 guide: the 4 s and 6 s arrival rules need them), 634.26 s. validate: ok. pace: lines left: 0. Some labels over 30 characters auto-shrink. Gun, DMZ and coast positions are approximate and labelled so. End slate runs to last word + 10 s (validator), not TOTAL + 10.

## 2026-11-30 packager
- Titles linted (title.py, vs thumb A): 1) "What If North Korea Nuked Seoul After 40 Minutes of Shells?" 100 (SHIPPED); 2) "What If North Korea Nuked Seoul? 40 Minutes of Shells First" 98; 3) "What One Nuke Would Do to Seoul After 40 Minutes of Shells" 98 (also 98: "North Korea Nuked Seoul? One Missile, 3.5 Minutes Simulated", "What One Nuke Would Do to Seoul: 10 kt, 3.5 Minutes"). Dropped: "...The Guns Fire First" (62, duplicate with thumb "guns"). Country, city and "Nuked" sit inside the first 37 characters. Hypothetical framed by "What If".
- Search queries covered by tags: "what if north korea nuked seoul", "what would one nuclear bomb do to seoul", "north korea artillery seoul".
- Thumbs (previous A: 022 scale/daylight, 021 orbit/fire-night): A weapon/dawn-gold (artillery gun leaving a hardened shelter, text right), B map/map (peninsula, Sondok to Seoul line, 250 KM ONE MISSILE), C witness/fire-night (rooftop figure, "ZERO WARNING"). No title words repeated. thumbcheck ok. The image shows a row of guns, not 162 of them; "about 162 guns" is the research A5 figure.
- Shorts (D1): s1 strike (p38 to p42), s2 question (p33 to p35, 250 km, "can anyone stop it"), s3 clock (p25 to p28, first 20 minutes of shells). s3 is 48 s with a 9.9 s shot (318.2 to 328.1): over the 8 s beat rule, shorten if the Short validator flags it.

## 2026-11-30 showrunner summary
- Rounds: script 2 (fact-screener PASS on round 2), visual 3 (PASS), thumbnails 2 fix rounds (PASS, A checklist 18/20), Shorts screener 1 FAIL then director fix (s3 shot split, window 44.5 s; fix not re-screened by the visual screener; s3 opens on a chapter card, a soft spot).
- pace: lines left: 0. retention: lines: 0. Shot count 98 (over the 55 to 70 guide).
- Top titles (title.py): 100 "What If North Korea Nuked Seoul After 40 Minutes of Shells?"; 98 "What If North Korea Nuked Seoul? 40 Minutes of Shells First"; 98 "What One Nuke Would Do to Seoul After 40 Minutes of Shells".
- Risks: single-source rows (Koksan and 240 mm counts, missile defence); flight time 3.5 min is an engine fit, not a sourced figure; simulated t0 in the engine is a future date (never spoken). Hard craft rules: chapters 01 and 02 at about 38% of words (limit 30%); Short s3 length and opening.
- D1 test starts: shorts.json carries `kind` (strike, question, clock). Experiments row for D1 is already in craft.md.
