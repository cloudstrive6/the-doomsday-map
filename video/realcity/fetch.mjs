// Real places: OpenStreetMap buildings WITH heights, roads, water (OpenFreeMap z14) + terrain (AWS open Terrarium z12).
import fs from 'fs';import path from 'path';import {VectorTile} from '@mapbox/vector-tile';import {PbfReader} from 'pbf';
// node fetch.mjs <id> <lon> <lat>: one real place (13 km of buildings, roads, water; 52 km of terrain). node fetch.mjs fonts: the channel fonts.
const[id,lonA,latA]=process.argv.slice(2);if(!/^[a-z0-9-]{2,40}$/.test(id||''))throw Error('usage: fetch.mjs <id> <lon> <lat> | fonts');const FONTS=id==='fonts';if(!FONTS&&!(Math.abs(+lonA)<=180&&Math.abs(+latA)<=80&&lonA&&latA))throw Error('bad longitude or latitude');
const GZ=FONTS?[0,0]:[+lonA,+latA],kmx=111.32*Math.cos(GZ[1]*Math.PI/180),kmy=110.95;
const out=path.join(import.meta.dirname,'data',FONTS?'':id);fs.mkdirSync(out,{recursive:true});
const X=(l,z)=>(l+180)/360*2**z,Y=(a,z)=>(1-Math.log(Math.tan(a*Math.PI/180)+1/Math.cos(a*Math.PI/180))/Math.PI)/2*2**z;
const loc=(px,py,z)=>{const n=2**z,lo=px/n*360-180,la=Math.atan(Math.sinh(Math.PI*(1-2*py/n)))*180/Math.PI;return[+((lo-GZ[0])*kmx*1000).toFixed(1),+(-(la-GZ[1])*kmy*1000).toFixed(1)]};
async function get(u){for(let i=0;i<4;i++){try{const r=await fetch(u);if(r.status==404||r.status==204)return Buffer.alloc(0);if(!r.ok)throw Error(r.status);return Buffer.from(await r.arrayBuffer())}catch(e){if(i==3)throw e;await new Promise(r=>setTimeout(r,600))}}}
if(!FONTS){
const tpl=(await(await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0];
const D={b:[],roads:{motorway:[],primary:[],secondary:[],minor:[],rail:[],bridge:[]},water:[],green:[],wwater:[]};
const RD={motorway:'motorway',trunk:'primary',primary:'primary',secondary:'secondary',tertiary:'secondary',minor:'minor',service:'minor',rail:'rail',transit:'rail'};
async function pass(z,half,fn){const j=[];const dx=half/kmx,dy=half/kmy;for(let x=Math.floor(X(GZ[0]-dx,z));x<=Math.floor(X(GZ[0]+dx,z));x++)for(let y=Math.floor(Y(GZ[1]+dy,z));y<=Math.floor(Y(GZ[1]-dy,z));y++)j.push([x,y]);
  console.log('z',z,j.length,'tiles');await Promise.all([0,1,2,3,4,5].map(async()=>{let q;while(q=j.pop()){const buf=await get(tpl.replace('{z}',z).replace('{x}',q[0]).replace('{y}',q[1]));if(buf.length)fn(new VectorTile(new PbfReader(buf)).layers,q,z)}}))}
const geo=(f,q,z)=>f.loadGeometry().map(r=>r.map(p=>loc(q[0]+p.x/f.extent,q[1]+p.y/f.extent,z)));
const each=(l,cb)=>{if(l)for(let i=0;i<l.length;i++)cb(l.feature(i))};
await pass(14,6.5,(L,q,z)=>{
  each(L.building,f=>{const p=f.properties;if(p.hide_3d)return;const rs=geo(f,q,z);D.b.push([rs,p.render_height??5,p.render_min_height??0])});
  each(L.transportation,f=>{const c=RD[f.properties.class];if(!c||f.type!=2||f.properties.brunnel=='tunnel')return;for(const l of geo(f,q,z)){D.roads[c].push(l);if(f.properties.brunnel=='bridge'&&c!='minor')D.roads.bridge.push(l)}});
  each(L.water,f=>f.type==3&&f.properties.brunnel!='tunnel'&&D.water.push(geo(f,q,z)));
  each(L.park,f=>f.type==3&&D.green.push(geo(f,q,z)));each(L.landcover,f=>f.type==3&&['grass','wood'].includes(f.properties.class)&&D.green.push(geo(f,q,z)));
});
await pass(11,26,(L,q,z)=>each(L.water,f=>f.type==3&&D.wwater.push(geo(f,q,z))));
fs.writeFileSync(path.join(out,'city.json'),JSON.stringify(D));
const h=D.b.map(b=>b[1]);console.log('buildings',D.b.length,'>5m',h.filter(x=>x>5).length,'>30m',h.filter(x=>x>30).length,'max',h.reduce((a,b)=>Math.max(a,b),0));
const z=11,x0=Math.floor(X(GZ[0]-26/kmx,z)),x1=Math.floor(X(GZ[0]+26/kmx,z)),y0=Math.floor(Y(GZ[1]+26/kmy,z)),y1=Math.floor(Y(GZ[1]-26/kmy,z));
await Promise.all([...Array(x1-x0+1).keys()].flatMap(i=>[...Array(y1-y0+1).keys()].map(async k=>fs.writeFileSync(path.join(out,`t_${i}_${k}.png`),await get(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${x0+i}/${y0+k}.png`)))));
const nw=loc(x0,y0,z),se=loc(x1+1,y1+1,z);fs.writeFileSync(path.join(out,'terrain.json'),JSON.stringify({nx:x1-x0+1,ny:y1-y0+1,nw,se}));console.log('terrain',nw,se);
}else{
// channel fonts (Google Fonts, open licence), saved beside the map data
let css=await(await fetch('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Barlow:wght@600&family=IBM+Plex+Mono:wght@500;600')).text();let i=0;
for(const u of new Set([...css.matchAll(/url\((.*?)\)/g)].map(m=>m[1]))){const f=`f${i++}.ttf`;fs.writeFileSync(path.join(out,f),await get(u));css=css.replaceAll(u,f)}
if(i<6)throw Error('expected 6 font files, got '+i);fs.writeFileSync(path.join(out,'fonts.css'),css);console.log('fonts',i);
}
