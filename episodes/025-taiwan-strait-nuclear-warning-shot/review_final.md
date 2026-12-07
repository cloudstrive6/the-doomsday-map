PASS

QC: `qc.json` ok=true, no issues. Loudness -14.0 LUFS, true peak -1.8 dBTP. `shotlist_checks` is empty, so the banner is present and there are no `retention:` lines. `near_still` 13.1% (87.2 s). `pace:` lines: 0.

| Criterion | Score | Evidence |
|---|---|---|
| Hook and opening (0 to 90 s) | 4 | sheet_00 tile 001 `open-flash` (4.0 to 7.7 s): 8 KT fireball on the open-water aim point, SIMULATION tag and T+00:03 clock. Tiles 002 to 007 (7.7 to 32.4 s) change every 3 to 6 s with no card. `open-notreal` runs 5.7 s, over the 4 s target for the first 90 s. |
| Story pacing | 3 | The flash opens the episode, but the full trigger chapter (sheet_04, "THE TRIGGER") starts around 4:20 and the simulated hours follow after the CSIS wargame detour. Sheet_08 pos 7 to 12 ("ONE TARGET, THEN STOP", "HOUR 10 TO HOUR 72") and sheet_11 (Day 01 chain, then the end slate) end on the aftermath. |
| Map readability | 4 | Labels are plated and inside the frame on sheets 00 to 12. long_00_20s: "NUCLEAR WARHEAD" and "ON ITS LAUNCHER" clear of the tag and clock. Sheet_05 pos 9 ("WHAT DOES IT REACH FOR NEXT?") sits close under the SIMULATION tag during a dip. Ring labels on sheet_09 and sheet_10 are crowded but legible. |
| Subject and fidelity | 3 | Taiwan, Hualien, Kadena and Yonaguni sit in the right places (sheet_06 pos 2, sheet_05 pos 2 to 4). Several region shots are small-scale with the subject at about a tenth of the frame (sheet_01 pos 7 to 8, sheet_05 pos 7). |
| Motion and pacing | 3 | Ring-by-ring build (sheet_09 pos 4 to 12) adds a ring every 1 to 8 s and the flash is hard. `near_still` over_4s: 465.0 s (12.6 s) and 477.6 s (16.6 s) in the ring section, plus 648 to 665 s (the end slate, allowed). |
| Packaging | 4 | Title "What If China Nuked Near Taiwan? 72 Hours Simulated" is hypothetical and names who and where. thumb_a.png reads "8 KILOTONS / NO TARGET / LINE CROSSED" over a sea burst: number and stake, no shared words with the title, readable at small size. |
| Accuracy and labelling | 4 | Corner tags switch correctly: REAL DATA (sheet_01), REAL HISTORY (sheet_02 pos 8 onward), SIMULATION (sheet_05 to sheet_09). Sheet_07 pos 9 reads "NONE OF THIS IS SOURCED / IT IS OUR ASSUMPTION". The description states "This is a simulation. It has not happened." and gives no casualty figure for the burst. Zero em-dashes in `metadata.json`. |

Mean: 3.57

Findings:
1. Ring chapter holds two near-still stretches (465.0 s for 12.6 s and 477.6 s for 16.6 s). QC passes them because the rings animate, but a viewer may notice slow pacing. Suggest splitting at a sentence next time.
2. Subject scale (score 3): several region shots show Taiwan or the aim point small in frame. A tighter `widthKm` would raise the score.
3. `open-notreal` (7.7 to 13.4 s) runs 5.7 s, over the 4 s limit for the first 90 s, though the shot keeps moving.
4. Short 1 (s1_silent_1): the "SINCE LAUNCH" clock overlaps the Japan coastline. It is still readable.
5. No P0 found: no text cut off, no wrong place, the SIMULATION tag and banner are present, and no QC issue.
