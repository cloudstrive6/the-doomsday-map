# Hook plan (standard from episode 048)

Run `python -m studio hooks <id>` first. **OFF:** ignore this file. **ON:** follow it. Where it differs from an older
hook or Shorts rule, this file wins. The editorial rules in `CLAUDE.md` always win over it: one spoken disclaimer, no
invented facts, no hype words, no unlabelled simulation, nothing misleading.

Every video, long or short, asks something early, turns it over partway, and answers it at the end.

| Beat | Long video | Each Short |
|---|---|---|
| Hook | Sentence one, at most 15 words: the worst moment, its place and clock time | Sentence one, at most 12 words, a statement that names the weapon, target or clock and makes sense to a stranger |
| Loop | In the first minute: what is about to be found out, without the answer | The next sentence: what is still unknown. Do not give the answer |
| Re-hook | At 28% to 65%, normally as the trigger lands: a fact that changes the picture, then what it leaves open | One or two short sentences, at 35% to 75%. Needed over 40 s (about 92 words) |
| Reward | The answer to the opening question, in the day-after chapter, before the end slate | The answer, in the last sentence. Nothing after it |

A Short's re-hook or reward may also serve as the long video's, when it truly answers both.

## The start of a Short
- **Picture** (`first_frame`): the most striking frame of the passage, already moving. A new shot starts exactly at the hook.
- **Title band** (`first_text`): its two lines, readable with the sound off, not the spoken line word for word.
- **Sound** (`first_sound`): one effect on the first word, or a drop to near silence. The director puts it in the episode's
  sound plan; Shorts reuse the long video's sound.

## Lines (the examples show the shape only: write new ones from this episode's facts)
- **Hook, a reversal:** what most people assume, turned over by a true fact. "Four hundred missiles launch first. They do not land first."
- **Hook, a clock:** place, time left, consequence.
- **Hook, a limit:** the biggest number, then what it cannot do.
- **Loop:** name the open thing plainly. "One thing decides whether it gets through."
- **Re-hook:** a fact that breaks the picture so far. "The range figure leaves out the wind."
- **Reward:** plain, true and specific. If the true answer is "nobody outside can say", that is the reward, and the hook must
  not have promised more. Any limit on the answer comes just before it, never dropped.

Do not use: "you won't believe", "nobody talks about this", "wait for it", "what they don't tell you", or any claim that
something is hidden or secret. A hook that the passage does not pay off is misleading.

## Writing the three Shorts inside the script
The Shorts are cut from the long video, so the passages are written there: three runs of whole paragraphs, 70 to 103
words each (30 to 45 s), each inside one chapter, none overlapping.
- Never start on a chapter's first paragraph: the chapter card would cover the first frame.
- Each reads naturally in place, and also alone: name the weapon and target again rather than writing "it".
- Do not give a Short's answer away earlier in the long video.
- A simulated passage says so once, inside its first two sentences. If the hook tells a simulated strike as done, the label
  opens the hook itself ("In our simulation, ..."), or it sounds like news. Vary the wording and the order between the three:
  "bold claim, in our simulation, tease" three times in a row sounds like a formula.
- Never open mid-story ("the order", "the submarines"): say whose, and where.
- At most one `strike`; the others are `route`, `clock` or `question`.

## hooks.json (script-writer writes it beside script.md)
Quote the sentences word for word, without the source refs.
```json
{"long": {"hook": "", "loop": "", "rehook": "", "reward": ""},
 "shorts": [{"id": "s1", "kind": "route", "hook": "", "loop": "", "rehook": "", "reward": "",
             "first_frame": "", "first_text": ["LINE ONE", "LINE TWO"], "first_sound": ""}]}
```

## Who does what
- **script-writer:** writes the beats and hooks.json before the stage `scripted`, runs the check, fixes each WARN. A script
  change in the review rounds updates hooks.json too.
- **fact-screener:** a hook, loop or reward that is untrue, misleading, or simulated without saying so is a FAIL. Anything
  else about the plan is a note. If the plan is still the reason for a FAIL after round 2, the writer deletes hooks.json and
  the episode goes on under the normal rules.
- **After narration script.md is frozen.** No WARN is a reason to change it, narrate again or cut shots again.
- **director:** a new shot starts on each Short's hook with the `first_frame` picture, a visible change lands on each
  re-hook, and `first_sound` goes into the sound plan.
- **packager:** the three windows in shorts.json are exactly these passages: same `id` and `kind`, `title` equal to
  `first_text`, `start` at the hook paragraph's start, `end` at most 0.4 s after the reward (the next sentence starts at 0.55 s).
- **final screener:** adds a "Hook plan" section to review_final.md: 1 to 5 for the long video and each Short, with the
  quoted beat and frame as evidence.

A WARN never holds an episode. If one cannot be fixed honestly, leave it and give the reason in decisions.md.
