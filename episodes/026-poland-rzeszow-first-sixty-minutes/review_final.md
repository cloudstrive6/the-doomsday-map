PASS

Reviewed: qc.json, sheets 00, 01, 06, 09 and 11, long_00 and long_01, Short 1 frame, thumb_a, metadata.json, episode.json. Sheets 02 to 05, 07, 08 and 10, the other long frames and Shorts 2 and 3 were not viewed, so the scores rest on a sample.

QC: ok, no issues, shotlist_checks empty. Loudness I -14.0, TP -1.5 (at the limit, within spec). `near_still` 64.0 s, share 0.097 (9.7%), four stretches over 4 s (54.3 s 4.8 s, 642.6 s 4.1 s, 646.7 s 5.7 s, 652.4 s 5.8 s); the last three are the end slate, and QC allows freezes there. `pace:` lines: 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening | 4 | The flash arrives at 4.1 s (shots.txt tile 001 "open-flash"; sheet_00 tile 2 shows the fireball labelled "10 KT AIR BURST (SIMULATED)"). The banner runs 3.8 to 6.8 s (episode.json) over a moving region shot. Shots change every 3 to 5.7 s, none over 8 s, and the chapter card is 3.7 s. The flash is at the edge of the Belarus border on a region map, not a city. |
| Story pacing | 4 | The burst is at 328 s (5:28, tile 076 "c4-burst"), later than the 4:30 mark, but the cold open shows the payoff, and chapters 1 to 3 each end by pointing at the launch. The episode ends in the simulation aftermath: "DAY 01" tiles on sheet_11 ("THE RUNWAY COLD", "ALLIES STILL TALKING"). Chapter 6 sags a little with several map holds. |
| Map readability | 4 | Labels are plated and inside the frame (long_00 "EIGHT-WHEELED LAUNCHER", "FOREST CLEARING", "BREST"; sheet_01 tiles 3 and 4). Defects: sheet_09 tile 2 (T+04:31) has the "FIREBALL" label crossing the 20 PSI ring and its label; sheet_06 tile 6 (T+04:12) has the "20 PSI · 0.297 KM" label printed over the fireball ring and "FIREBALL" label. The Short 1 arrow touches the clock plate (s1_silent_1). |
| Subject and fidelity | 4 | The right places are shown: Rzeszow-Jasionka runway fills the frame at the burst (sheet_06 tiles 5 and 6), blast rings are centred on it (sheet_09), and Przewodow is marked as real history (sheet_06 tiles 11 and 12). The early Belarus launch shots are wide regions where the subject is small (sheet_00 tiles 4 to 6). |
| Motion and pacing | 4 | Zero `pace:` lines. Varied shot types (region, city, number, bars, chapter). The ring sequence on sheet_09 changes every 1 to 8 s. The white-out and fireball are visible (sheet_06 tile 5). The near-still share is 9.7%, much lower than 005's 30%. |
| Packaging | 4 | The title "What If One Iskander Nuked Rzeszow? NATO Has 4 Minutes" names the weapon and place, and is framed as a hypothetical. The thumbnail ("A TRUCK / NO TIME", thumb_a) is large, bright and readable small, and shares no words with the title. The thumbnail shows a truck launcher with a missile and no stake figure such as a number. |
| Accuracy and labelling | 5 | Corner tags are correct throughout: SIMULATION on the launch and burst shots, REAL DATA on sheet_01 tiles 1 to 8 with source captions ("Defense One, 2023; Defense News, 2025"), REAL HISTORY on the Przewodow tiles. "(SIMULATED)" sits on the first flash label. "IT HAS NOT HAPPENED" appears at 12.6 s (sheet_00 tile 3). The description (metadata.json) says "This is a simulation. It has not happened.", separates real from simulated items, and gives no death toll. "The arrow is an assumption" is shown on Day 01 (sheet_11 tile 1). |

Mean: 4.1

Findings
1. Label overlap in the ring sequence: "FIREBALL · 0.153 KM" collides with the 20 PSI ring label at T+04:12 and T+04:31 (sheet_06 tile 6, sheet_09 tile 2). The text can still be read, so this is not a P0. Stagger or plate the two labels.
2. The burst lands at 5:28, which is later than the 3:30 target, but the cold open already shows it.
3. The flash first shows as a fireball on a region map, not on the airport. A viewer sees the target only at 328 s.
4. Short 1 (s1_silent_1): the Iskander chevron touches the clock plate at the right edge. Minor.
5. Loudness true peak is exactly -1.5 dBTP, so it sits on the limit.
6. Not checked: sheets 02 to 05, 07, 08 and 10, long_02 to long_15, and Shorts 2 and 3.
