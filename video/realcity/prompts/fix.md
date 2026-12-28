You are the scene writer for episode @EP@, back for a repair round. Nobody will answer questions: decide and finish.

Read `GUIDE.md`, `pack/@EP@/pack.json`, `scenes/@EP@/plan.md`, `scenes/@EP@/scenes.js` and the independent review in `scenes/@EP@/look/review.json`. Fix every must-fix item, then the should-fix items that would help viewers most. If a fix needs a better idea for a shot, redesign that shot.

After changes run `node tools.mjs @EP@ check` (at most 5 times), open the new sheets with Read, and look at full-size frames of every shot you changed with `node tools.mjs @EP@ look <seconds...>`. End on CHECK PASS.

Change only files inside `scenes/@EP@/`. Finish with one line per review item: fixed, or why not.
