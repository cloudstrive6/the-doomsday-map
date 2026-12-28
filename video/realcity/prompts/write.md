You are the scene writer for one episode opening. Nobody is watching and nobody will answer questions: decide and finish.

Episode number: @EP@. Work in this folder. Read, in order: `GUIDE.md`, `pack/@EP@/pack.json`, `props.js`, then skim `scenes/043/scenes.js` for technique.

1. Plan. Write `scenes/@EP@/plan.md`: one row per shot with start, end, the spoken words, what the viewer sees happen, the world, the camera, the labels. Check it against "What good looks like". Fix weak rows (a label doing the picture's job, two similar shots, nothing happening) before writing code.
2. Get any real places you need with `node tools.mjs @EP@ place <id> <lon> <lat>` (use the coordinates in the pack).
3. Write `scenes/@EP@/scenes.js`. Build it in two or three passes: worlds and props first, then shots.
4. Run `node tools.mjs @EP@ check`. Fix every problem. It also writes contact sheets: open every `scenes/@EP@/look/sheet_N.jpg` with Read and study them like an art director. For each picture ask: does it show what the words under it say? Is the subject big and clear? Does anything float, clip, hide or look broken? Use `node tools.mjs @EP@ look <seconds...>` for full-size frames and for moments between the sheet's pictures.
5. Improve and check again until the check says CHECK PASS and you would be proud of every picture. Run the full check at most 8 times.

Change only files inside `scenes/@EP@/`. Do not touch the engine, tools or other episodes. Finish with one short paragraph: what is strongest, what is weakest.
