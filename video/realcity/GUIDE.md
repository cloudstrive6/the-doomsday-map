# Scene writer's guide

You turn the approved opening of one episode into 3D scenes. You write one file, `scenes/<ep>/scenes.js`. The words, voice, music, facts, tags, clocks, sources and blast sizes are already approved and fixed. You decide what the viewer sees.

## What good looks like

- **Every line gets its own picture of what the line says.** With the sound off, a viewer should still follow the story. If the voice says silo doors open, silo doors open. If it says submarines fire, a submarine fires.
- **Something happens in every shot.** Verbs are actions on screen, landing on the spoken word. A label is never a substitute for the picture.
- **No two shots look alike.** Change place, distance and angle: a globe, then ground level, then a cutaway, then a close-up of people. Never two globe shots in a row unless the second is a very different framing.
- **Build new things for this script.** The ready-made props are a start. Model what the script names, from boxes, cylinders and shapes, at real sizes in metres. Do not copy episode 043's sets.
- **Numbers become things you can see**: 201 flights as 201 small missiles in rows, not a number card. Put a person beside a big thing for scale.
- **Respect.** People have died of these weapons. No gore, no bodies, no comedy. Where people would be hurt, show the place before and after, or people leaving slowly, bent and dusty. Never standing grey dolls.
- **Honest.** A real place uses real map data (`place`). Anything invented (a set, a layout, a ship's look) gets `note:'Illustrative'` or similar. If something moves faster than real time (blast, cloud, missile flight), say so in `note`. No attacker or target beyond what the lines say. No real person, no flags, no unit badges.
- **Order of events is clear.** If a place is shown again at an earlier or later time, the label says when.

## The timeline

`pack/<ep>/pack.json` holds: `end` (length in seconds), `lines` (each spoken line with every word's start time), `shots` (the current version's cues: tag, clock, source and the words it showed), `flashes` (when the sound has a boom: the burst must be on screen exactly then), `impacts` (a softer hit, usually the chapter title), `strikes` (id, place, yield, effect sizes), `numbers` (the only numbers allowed in labels).

- Shots run from 0 to `end` with no gaps. Each is 1 to 8 seconds; 2.5 to 5.5 is best. In the first 30 seconds something new arrives at least every 4 seconds.
- Start each shot on a spoken word. Where the tag changes between two cues, a shot must start exactly there.
- The engine draws the tag, clock, source line and the simulation banner for you. Never draw your own.

## The file

```js
export default async E=>{
  const {V,ss,eo,lerp,mat,box,cyl,mesh,path,title,lab}=E;
  const field=E.world('field');            // a world is a group; several shots can share it
  E.stage(field,{color:'#8f9a68'});        // ground to the horizon, y = 0
  const silo=E.siloTop();field.add(silo);
  const steam=E.smoke(field,{kind:'white'});
  const real=E.world('town',g=>E.city(g,'yasny',{pal:'steppe'}));  // heavy worlds load only when needed
  return [
    {id:'doors',a:13.55,b:18.01,w:'field',say:'Silo doors open on the northern plains',
     mood:'dusk',live:1,sh:[0,0,60],note:'Illustrative',
     cam:path([[30,9,34],[22,6,28]],[[0,2,0],[0,4,0]],[42,40]),
     f(s){silo.open(ss(.6,2.4,s));silo.raise(Math.max(0,s-2.8)*9);steam.set(s,{at:[0,0,0],spread:10,rise:14,size:6,op:ss(2.4,3,s)*.6});
          title('SILO DOORS OPEN',{t:.8})}},
    // ...
  ];
};
```

`f(s,u)` runs for every frame. `s` is seconds since the shot began, `u` is 0 to 1. Set everything from `s`; frames are drawn out of order on several machines, so never store anything between frames, never use random numbers without `E.rng(seed)`, and never use the clock.

Shot fields: `id`, `a`, `b`, `w` (world), `ex` (extra worlds shown too), `say`, `mood`, `light` (small changes to a mood, for example `{sun:2}`), `cam`, `io` (optional: seconds to 0..1 camera progress), `live:1` (small set with moving things; shadows redrawn every frame), `moving:1` (big world with one moving thing), `near`, `sh:[x,z,radius]` (the area with shadows: keep it tight, 40 to 150 for sets, 1200 to 2600 for cities), `note`, `f`.

## The engine, `E`

- **Worlds:** `world(name, build?)`, `city(g, placeId, {pal, clear:[[x,z,r]], trees})` with `pal` one of `now`, `steppe`, `desert`, `snow`; `oldTown(g, placeId)` (1940s wooden town on the same rivers); `stage(g,{color,hills,tufts,seed,cut})`, where `cut:true` ends the ground at z = 0 so a camera on the +z side can look underground; `globe(g)` (returns `outline(isoNumber,color)`; call it inside the build function and keep the result; an outline is hidden until you set `.visible=true` in `f`).
- **Globe (radius 100):** `ll(lon,lat,up)` is a point. `over([lon,lat],height,southDegrees)` is a camera position; height 60 is a region, 130 a continent, 230 the whole Earth. `arc(world,[lon,lat],[lon,lat],{color,loft,w})` then `.set(from,to)` each frame, 0 to 1. `mark(world,[lon,lat],{color,r})` then `.set(size, s)`. Use `mood:'space'`. Aim the camera at `V(0,0,0)` or near the place.
- **Places:** run `node tools.mjs <ep> place <id> <lon> <lat>` first. The point becomes x 0, z 0 (x east, z south, metres). `node tools.mjs <ep> metres <lon0> <lat0> <lon> <lat>` converts. Empty steppe has almost no buildings: add your own set there, marked illustrative.
- **Props (metres, front along +x, on y = 0):** `missile({len,r})`, `silo({depth})` (cut open towards +z, with `.open(k)` `.raise(y)`), `siloTop()` (same methods), `submarine({len})` (waterline at 0), `sea()` (call `.wave(s)`), `bomber()`, `ship({cargo})`, `crane()`, `house()`, `block({floors})`, `truck()`, `tree()`, `person({top,leg,s,skin})` (1.8 m; `.walk(phase)`; `.L` = leg, arm, leg, arm), `tram()`, `stack({n,cols,rows,size})` with `.show(k)`, `field(()=>missile({len:4,r:.3}),n,cols,step)` with `.show(k)`.
- **Building blocks:** `box(w,h,d,mat,[x,y,z],[rx,ry,rz])`, `cyl(topR,botR,h,mat,pos,rot,sides)`, `mesh(geometry,mat,pos,rot)`, `mat(color,{roughness,metalness,emissive})`, `flat(color)` (unlit), `T` (three.js).
- **Effects:** `smoke(world,{kind:'dark'|'white'|'dust',n})` then `.set(s,{at,spread,rise,size,op,speed,wind})`; `fire(world,{n})` then `.set(s,{at,spread,size,op,dir,len})` (`dir` and `len` make an engine flame); `fade(object,0..1)`.
- **The burst:** at a boom call `E.flash(k)` where `k` is seconds from the shot's start to the boom, and `E.blast(s-k,{at,up,fireball,homes,cloud,ground})` every frame. Sizes only from the scenario: `E.km('strike-id','fireball_km')`, `'psi5_km'` (homes collapse), `'psi1_km'` (windows break), `'thermal3_km'`. `ring(color)` then `.set(radiusMetres, thickness, height, opacity, 0)`. Show it from far enough away: the camera distance should be at least 6 times the fireball radius.
- **Drawn textures:** `canvas(w,h,g=>{...})` gives a texture for `new E.T.MeshStandardMaterial({map})` (clock faces, dials). Never use `document`.
- **Pointers:** `beam(color)` then `.set(from,to,width,opacity)`; `dot(color)` then `.set(point,size)`.
- **Camera:** `path([positions],[targets],[fovStart,fovEnd])`, two or more points each. One steady move per shot. No reversals.
- **Easing:** `ss(a,b,x)` smooth 0 to 1, `eo(x)` fast then slow, `lerp`, `clamp`.
- **Hiding:** objects that belong to only one shot of a shared world: `E.hide(obj)` once, then `obj.visible=true` in that shot's `f`.
- **Moods:** `day`, `dusk`, `night`, `history` (sepia, for the past), `cutaway`, `smoke`, `indoor`, `space`.

## Labels

`title('WORDS',{t,sub,c,out})` is the big line at the top. `lab('WORDS', V(x,y,z) or ll(...), {t,out,dx,dy,c,big,sub,pl})` points at a thing. At most three at once, capitals, at most about 30 characters. They support the picture; they do not repeat the whole sentence. Appear on the word. Only numbers from the pack. Add `pl:1` (dark plate) when the background is bright or busy. Colours: red `#ff6a5e` strike, amber `#ffd23f` key fact, teal `#6fe3d6` safe or real data, white normal. The corners belong to the tag (top left), clock (top right) and source (bottom left).

## Lessons already paid for

- Something that moves must face the way it moves.
- A thing far from the camera is invisible on a phone: fill at least a third of the frame with the subject.
- Nothing floats, nothing passes through anything, every post touches the ground.
- Smoke hides the subject when too big: keep `size` under half the subject's height.
- Do not put a label across the edge of a wall or over fire without `pl:1`.
- Dark objects on dark ground vanish. Give the subject a lighter colour or a brighter mood.
- More than about 3,000 separate meshes is slow. Repeat things with `T.InstancedMesh`, `stack` or `field`.
- Two amounts side by side must look right at a glance: same distance from the camera or a view from above, both labelled. A nearer group looks bigger, and that is a false picture.
- On a cut to a boom, start the shot on the flash (`E.flash(k)` with the cut at the boom), never on an empty untouched scene.
- Nothing cartoonish in serious places: no big red button, no toy rockets, no cheering crowd at a launch.
- The same object looks the same in every shot (a missile keeps its colours and shape).
- The small line under a title needs `pl:1` unless plain dark sky is behind it. Look at it full size against roofs, white objects and the horizon.
- A real attack on real people is never acted out: no attackers, no victims, no moment of violence. Show the place, quiet, or an empty chair or a candle.
- After a direct hit the target is wrecked. If it survives in the picture, say it is a different place.
- The tag in the corner is fixed by the approved episode. Under REAL DATA never show an attack that has not happened (missiles in flight, a hit on a real city): show the fact itself, for example a ruler and a clock. A small "illustrative" note is not enough.
- When paths or missiles cross a map, name both ends, keep the two starting points well apart, colour each path by country, and stop at the foot of the pin.
- A disputed border (Kashmir, for one) is drawn dashed with the words "disputed" or "Line of Control", or kept out of frame.
- Things never fade away like ghosts to show a shortage. Start with less, or show someone taking the last one.
- A field of plants redrawn with shadows on every frame is far too slow: hundreds of plants, not thousands. The check times every shot.

Worked example: `scenes/043/scenes.js` (written by hand; blind score 3.7 of 5). Read it for technique, not for ideas to copy.
