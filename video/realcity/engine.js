// Real-map 3D engine for The Doomsday Map. Runs only in a sealed browser page. Episode scenes live in scenes/<ep>/scenes.js.
// The tag, clock and source line on screen come from the approved episode (pack/<ep>/episode.json), never from a scene.
import * as K from './kit.js';
import * as P from './props.js';
import {feature} from './nm/topojson-client/src/index.js';
const {T,clamp,lerp,ss,eo,rng,mat,flat,mesh,box,cyl,U,PAL}=K;
const q=new URLSearchParams(location.search),W=1920,H=1080,EP=q.get('ep'),LIST=q.has('list');
const json=async u=>{const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);return r.json()};
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setPixelRatio(q.has('lo')?.5:1);R.setSize(W,H);document.body.prepend(R.domElement);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.shadowMap.autoUpdate=false;R.toneMapping=T.ACESFilmicToneMapping;R.outputColorSpace=T.SRGBColorSpace;
R.domElement.addEventListener('webglcontextlost',()=>{window.lost=1;console.log('CONTEXT LOST')});
const scene=new T.Scene(),cam=new T.PerspectiveCamera(35,W/H,1,70000),V=(x,y,z)=>new T.Vector3(x,y,z);
await Promise.all([...document.fonts].map(f=>f.load()));await document.fonts.ready;
const pack=await json(`pack/${EP}/pack.json`);

// ---------- light, sky, moods ----------
const sun=new T.DirectionalLight('#ffe2b8',3.1);sun.castShadow=true;sun.shadow.mapSize.set(...(q.has('lo')?[1536,1536]:[3072,3072]));scene.add(sun,sun.target);
const hemi=new T.HemisphereLight('#cfe2f2','#8a7b66',1.35);scene.add(hemi);
const flashL=new T.PointLight('#ffd7a0',0,0,0);flashL.position.set(0,620,0);scene.add(flashL);
const sunDir=V(.80,.46,.42).normalize();
const skyM=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{a:{value:new T.Color()},b:{value:new T.Color()},c:{value:new T.Color()},s:{value:sunDir},st:{value:0}},vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}',
 fragmentShader:'varying vec3 d;uniform vec3 a,b,c,s;uniform float st;void main(){vec3 n=normalize(d);float h=clamp(n.y,0.,1.);vec3 k=mix(b,a,smoothstep(0.,.42,h));float g=max(dot(n,s),0.);k+=c*(pow(g,8.)*.45+pow(g,60.)*.6)*(1.-h*.6);if(st>0.){vec3 q=floor(n*190.);float r=fract(sin(dot(q,vec3(12.98,78.23,37.7)))*43758.5);vec3 f=fract(n*190.)-.5;k+=st*step(.985,r)*smoothstep(.32,.0,length(f))*vec3(.8,.88,1.);}gl_FragColor=vec4(k,1.);\n#include <colorspace_fragment>\n}'});
const sky=new T.Mesh(new T.SphereGeometry(100,32,16),skyM);sky.frustumCulled=false;sky.renderOrder=-10;scene.add(sky);
const MOOD={
 day:{a:'#5f93bd',b:'#d6dfe0',c:'#ffd9a0',fog:'#c9d5d8',f:.000062,sun:3.2,hemi:1.4,sc:'#ffe4bd'},
 dusk:{a:'#2f4a72',b:'#e0a07a',c:'#ff9a50',fog:'#b98f80',f:.00007,sun:2.6,hemi:1.05,sc:'#ffb27a',st:.15},
 night:{a:'#0c1830',b:'#2a4163',c:'#5d7fae',fog:'#223552',f:.00007,sun:1.25,hemi:.95,sc:'#a9c4ff',st:.8},
 history:{a:'#8b9a9b',b:'#e4d3b0',c:'#ffd08a',fog:'#d8c6a4',f:.00011,sun:3.1,hemi:1.25,sc:'#ffddab'},
 cutaway:{a:'#77878c',b:'#d8c9aa',c:'#ffd08a',fog:'#d8c6a4',f:0,sun:2.5,hemi:2.1,sc:'#ffe8c4'},
 smoke:{a:'#241a18',b:'#7a3f22',c:'#7a3512',fog:'#4a2c1f',f:.0002,sun:.7,hemi:.7,sc:'#ffb070'},
 indoor:{a:'#1a2026',b:'#2a323a',c:'#000000',fog:'#1a1f24',f:0,sun:1.7,hemi:1.5,sc:'#ffe4bd'},
 space:{a:'#04070d',b:'#070d18',c:'#0e2038',fog:'#000000',f:0,sun:3.4,hemi:.55,sc:'#fff4e2',st:1}};
const mood=(m,o2)=>{const o={...MOOD[m],...o2};if(!o.a)throw Error('unknown mood '+m);skyM.uniforms.a.value.set(o.a);skyM.uniforms.b.value.set(o.b);skyM.uniforms.c.value.set(o.c);skyM.uniforms.st.value=o.st||0;scene.fog.color.set(o.fog);scene.fog.density=o.f;sun.intensity=o.sun;sun.color.set(o.sc);hemi.intensity=o.hemi;sunDir.set(...(o.dir||[.80,.46,.42])).normalize()};
scene.fog=new T.FogExp2('#c9d5d8',.00006);
const shad=(x,z,r)=>{sun.target.position.set(x,0,z);sun.position.set(x,0,z).addScaledVector(sunDir,6000);const c=sun.shadow.camera;sun.shadow.bias=-(r<150?.12:1.6)/8500;c.left=-r;c.right=r;c.top=r;c.bottom=-r;c.near=1000;c.far=9500;c.updateProjectionMatrix();sun.target.updateMatrixWorld()};

// ---------- worlds ----------
const G={},builders={},built=new Set(),hidden=[];
const world=(name,build)=>{if(G[name])throw Error('world twice: '+name);const g=G[name]=new T.Group();g.visible=false;scene.add(g);builders[name]=build||(()=>{});return g};
const hide=(...o)=>{for(const x of o.flat()){if(!x.parent)scene.add(x);x.visible=false;hidden.push(x)}return o[0]};
const placeCache={};const loadPlace=id=>placeCache[id]??=(async()=>({D:await json(`data/${id}/city.json`),H:await K.loadDEM(`data/${id}/`)}))();
const PALS={...PAL,steppe:{...PAL.now,land:'#a89a6c',green:'#8b8a55',block:'#a89a6c'},snow:{...PAL.now,land:'#dfe5e8',green:'#b9c6bd',water:'#3f6f86',minor:'#cfd6d8',sec:'#c3ccd0',pri:'#b8c3c8'},desert:{...PAL.now,land:'#d2b884',green:'#a9a263'}};
// a real place from map data. Metres; x east, z south; origin at the place's own point.
async function city(g,id,{pal='now',clear=[],trees=true,cars=0}={}){const{D,H:Hh}=await loadPlace(id),pl=PALS[pal],flat0=(x,z)=>Math.max(Math.abs(x),Math.abs(z))<1310?0:Hh(x,z);
  const near=K.groundTex(D,1300,4096,pl),mid=K.groundTex(D,6500,4096,pl),far=K.groundTex(D,26000,2048,pl,{roads:false,far:true}),m=t=>new T.MeshStandardMaterial({map:t.t,roughness:.95});
  const a=new T.Mesh(K.terrain(1300,8,()=>0,0),m(near)),b=new T.Mesh(K.terrain(6500,260,(x,z)=>Math.max(Math.abs(x),Math.abs(z))<1310?Math.min(Hh(x,z),0):Hh(x,z)),m(mid)),c=new T.Mesh(K.terrain(26000,320,Hh,6,6300),m(far));
  b.position.y=-.25;for(const o of[a,b,c]){o.receiveShadow=true;g.add(o)}
  const px=near.c.getContext('2d').getImageData(0,0,4096,4096).data,pick=(x,z)=>{const o=(clamp(near.S(z)|0,0,4095)*4096+clamp(near.S(x)|0,0,4095))*4;return[px[o],px[o+1],px[o+2]]},wc=new T.Color(pl.water),wr=[wc.r,wc.g,wc.b].map((_,i)=>parseInt(pl.water.slice(1+i*2,3+i*2),16));
  const wet=(x,z)=>{const p=pick(x,z);return Math.abs(p[0]-wr[0])+Math.abs(p[1]-wr[1])+Math.abs(p[2]-wr[2])<40};
  const geo=K.buildings(D,flat0,{keep:(x,z)=>!clear.some(k=>Math.hypot(x-k[0],z-k[1])<k[2])});if(geo.attributes.position.count){const o=new T.Mesh(geo,K.cityMat('#ffffff'));o.castShadow=o.receiveShadow=true;o.frustumCulled=false;g.add(o)}
  const rl=mat('#9aa0a0');for(const l of D.roads.bridge)for(let i=0;i<l.length-1;i++){const a=l[i],b=l[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<8||Math.hypot(a[0],a[1])>1500)continue;const o=new T.Group();o.position.set((a[0]+b[0])/2,0,(a[1]+b[1])/2);o.rotation.y=-Math.atan2(b[1]-a[1],b[0]-a[0]);for(const s of[-1,1])o.add(box(L,1.1,.35,rl,[0,1.2,s*10]));g.add(o)}
  if(trees){const r=rng(5),tr=[],gr=[0,1,2].map(i=>parseInt(pl.green.slice(1+i*2,3+i*2),16));let n=0;while(tr.length<2600&&n++<60000){const x=(r()-.5)*2500,z=(r()-.5)*2500,p=pick(x,z);if(Math.abs(p[0]-gr[0])+Math.abs(p[1]-gr[1])+Math.abs(p[2]-gr[2])<24&&!clear.some(k=>Math.hypot(x-k[0],z-k[1])<k[2]))tr.push([x,z,.7+r()*.7])}
    if(tr.length){const tm=new T.InstancedMesh(new T.IcosahedronGeometry(4.2,1),mat('#ffffff',{flatShading:true}),tr.length),M=new T.Matrix4,C=new T.Color;tr.forEach(([x,z,s],i)=>{tm.setMatrixAt(i,M.makeScale(s,s*1.15,s).setPosition(x,4.6*s,z));tm.setColorAt(i,C.set(['#58783f','#6b8748','#4c6b3b','#8a8a45'][i%4]))});tm.castShadow=tm.receiveShadow=true;g.add(tm)}}
  return{D,H:flat0,wet,ground:mid}}
// an old wooden town on the same rivers (illustrative layout)
async function oldTown(g,id,{skip=()=>false,gap=()=>false}={}){const{D,H:Hh}=await loadPlace(id),pl=PAL.old,flat0=(x,z)=>Math.max(Math.abs(x),Math.abs(z))<1310?0:Hh(x,z);
  const near=K.groundTex(D,1300,4096,pl),mid=K.groundTex(D,6500,4096,pl),far=K.groundTex(D,26000,2048,pl,{roads:false,far:true}),m=t=>new T.MeshStandardMaterial({map:t.t,roughness:.95});
  const a=new T.Mesh(K.terrain(1300,8,()=>0,0),m(near)),b=new T.Mesh(K.terrain(6500,260,(x,z)=>Math.max(Math.abs(x),Math.abs(z))<1310?Math.min(Hh(x,z),0):Hh(x,z)),m(mid)),c=new T.Mesh(K.terrain(26000,320,Hh,6,6300),m(far));b.position.y=-.25;for(const o of[a,b,c]){o.receiveShadow=true;g.add(o)}
  const wd=mid.c.getContext('2d').getImageData(0,0,mid.px,mid.px).data,wet=(x,z)=>{const o=((mid.S(z)|0)*mid.px+(mid.S(x)|0))*4;return wd[o+2]>wd[o]+8};
  const BR=[];for(const l of D.roads.bridge)for(let i=0;i<l.length-1;i++)BR.push([l[i],l[i+1]]);const onB=(x,z)=>BR.some(([a,b])=>{const dx=b[0]-a[0],dz=b[1]-a[1],t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1));return Math.hypot(x-a[0]-t*dx,z-a[1]-t*dz)<19});
  const o=new T.Mesh(K.oldCity(mid,flat0,{skip:(x,z)=>skip(x,z)||onB(x,z),gap}),K.cityMat('#ffffff',{windows:false,old:true}));o.castShadow=o.receiveShadow=true;o.frustumCulled=false;g.add(o);return{D,H:flat0,wet}}
// open ground to the horizon with low hills, for close-up sets. Everything built on it stands at y = 0.
// cut:true ends the ground at z = 0 so a camera on the +z side can look under it (E.silo and other cutaways).
function stage(g,{color='#a89a6c',hills=1,tufts=true,seed=3,cut=false}={}){const r=rng(seed),geo=new T.PlaneGeometry(24000,cut?12000:24000,160,cut?80:160);geo.rotateX(-Math.PI/2);if(cut)geo.translate(0,0,-6000);const p=geo.attributes.position,s=[r()*9,r()*9,r()*9];
  for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),d=Math.hypot(x,z);p.setY(i,-.02+ss(500,4200,d)*hills*(70+60*Math.sin(x/900+s[0])*Math.cos(z/1100+s[1])+45*Math.sin(x/390+z/520+s[2])))}geo.computeVertexNormals();
  const o=new T.Mesh(geo,mat(color,{roughness:1}));o.receiveShadow=true;g.add(o);
  if(tufts){const n=900,m=new T.InstancedMesh(new T.IcosahedronGeometry(.5,0),mat('#ffffff',{flatShading:true}),n),M=new T.Matrix4,C=new T.Color,b=new T.Color(color);for(let i=0;i<n;i++){const a=cut?Math.PI+.02+r()*3.1:r()*6.283,d=30+r()*r()*700,k=.4+r()*1.1;m.setMatrixAt(i,M.makeScale(k*1.6,k*.6,k*1.6).setPosition(Math.cos(a)*d,.05,Math.sin(a)*d));m.setColorAt(i,C.copy(b).multiplyScalar(.72+r()*.3))}g.add(m)}return o}
// the Earth, radius 100, NASA imagery. ll(lon,lat,up) gives a point on it.
let world110=null;
async function globe(g){const tl=new T.TextureLoader(),tx=await tl.loadAsync('tex/day_4k.jpg');tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;const ball=new T.Mesh(new T.SphereGeometry(100,160,80),new T.MeshStandardMaterial({map:tx,roughness:.9}));ball.rotation.y=-Math.PI/2;g.add(ball);
  const at=new T.Mesh(new T.SphereGeometry(102.6,96,48),new T.ShaderMaterial({transparent:true,side:T.BackSide,depthWrite:false,fog:false,blending:T.AdditiveBlending,vertexShader:'varying vec3 n,p;void main(){n=normalize(normalMatrix*normal);vec4 m=modelViewMatrix*vec4(position,1.);p=normalize(m.xyz);gl_Position=projectionMatrix*m;}',fragmentShader:'varying vec3 n,p;void main(){float f=pow(clamp(dot(n,p),0.,1.),3.2);gl_FragColor=vec4(.32,.6,1.,1.)*f*1.6;}'}));g.add(at);
  world110??=await json('nm/world-atlas/countries-50m.json');
  const outline=(iso,color='#3ED6C8',w=.16)=>{const f=feature(world110,world110.objects.countries).features.find(f=>String(+f.id)===String(+iso));if(!f)throw Error('no country with ISO number '+iso);const o=new T.Group(),pts=[];for(const poly of f.geometry.type=='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates)for(const ring of poly){if(ring.length<12)continue;for(let i=0;i<ring.length-1;i++){const a=ring[i],b=ring[i+1];if(Math.abs(a[0]-b[0])>90)continue;pts.push(ll(a[0],a[1],.35),ll(b[0],b[1],.35))}}
    const n=pts.length/2,m=new T.InstancedMesh(new T.CylinderGeometry(w/2,w/2,1,4),new T.MeshBasicMaterial({color,transparent:true,fog:false}),n),M=new T.Matrix4,Q=new T.Quaternion,d=V(0,0,0);for(let i=0;i<n;i++){const a=pts[2*i],b=pts[2*i+1];d.subVectors(b,a);const L=d.length();Q.setFromUnitVectors(V(0,1,0),d.normalize());M.compose(a.clone().add(b).multiplyScalar(.5),Q,V(1,L+.04,1));m.setMatrixAt(i,M)}m.frustumCulled=false;o.add(m);o.mat=m.material;return hide(attach(o,g))};
  return{outline}}
const attach=(o,g)=>{g.add(o);return o};
const ll=(lon,lat,up=0)=>{const a=lon*Math.PI/180,b=lat*Math.PI/180,r=100+up,v=V(r*Math.cos(b)*Math.sin(a),r*Math.sin(b),r*Math.cos(b)*Math.cos(a));v.globe=true;return v};
// a missile path on the globe. set(k0,k1): show the part from k0 to k1 (0 launch, 1 arrival)
function arc(g,from,to,{color='#ff3b3b',loft=.14,w=.35}={}){const a=ll(...from).normalize(),b=ll(...to).normalize(),an=a.angleTo(b),pt=k=>{const s=Math.sin(an)||1e-6,v=a.clone().multiplyScalar(Math.sin((1-k)*an)/s).addScaledVector(b,Math.sin(k*an)/s).normalize();return v.multiplyScalar(100.4+Math.sin(k*Math.PI)*loft*100*Math.min(1,an))};
  class C extends T.Curve{getPoint(t){return pt(t)}}const N=140,geo=new T.TubeGeometry(new C,N,w/2,6),o=new T.Group(),m=new T.Mesh(geo,new T.MeshBasicMaterial({color,fog:false,transparent:true})),head=new T.Mesh(new T.SphereGeometry(w*1.9,16,12),new T.MeshBasicMaterial({color:'#fff',fog:false}));o.add(m,head);g.add(o);hide(o);o.at=pt;
  o.set=(k0,k1)=>{k0=clamp(k0);k1=clamp(k1);o.visible=k1>0;const i0=Math.floor(k0*N)*36,i1=Math.ceil(k1*N)*36;geo.setDrawRange(i0,Math.max(0,i1-i0));head.position.copy(pt(k1));head.visible=k1<.995;return o};return o}
// a flat ring marker lying on the globe
function mark(g,lonlat,{color='#f2b01e',r=1.2}={}){const p=ll(...lonlat,.25),o=new T.Group();o.position.copy(p);o.quaternion.setFromUnitVectors(V(0,0,1),p.clone().normalize());const m=new T.MeshBasicMaterial({color,fog:false,transparent:true,side:T.DoubleSide});o.add(new T.Mesh(new T.CircleGeometry(r*.42,24),m),new T.Mesh(new T.RingGeometry(r*.72,r,40),m));g.add(o);hide(o);o.set=(k,pulse=0)=>{o.visible=k>.01;o.scale.setScalar(Math.max(.01,k)*(1+.12*Math.sin(pulse*6)));return o};return o}

// ---------- effects ----------
const fireTex=K.radial([[0,'rgba(255,225,150,1)'],[.3,'rgba(255,140,40,.8)'],[.65,'rgba(230,60,10,.3)'],[1,'rgba(120,20,0,0)']],128),puffTex=c=>K.radial([[0,`rgba(${c},.85)`],[.5,`rgba(${c},.45)`],[1,`rgba(${c},0)`]],128);
const SMOKE={dark:puffTex('60,44,36'),white:puffTex('236,236,232'),dust:puffTex('196,176,146')};
// drifting smoke, steam or dust. set(t,{at:[x,y,z],spread,rise,size,op}) every frame it should show
function smoke(g,{kind='dark',n=40,seed=1}={}){const r=rng(seed),o=new T.Group(),L=[...Array(n)].map(()=>{const s=K.sprite(SMOKE[kind],1,{blending:T.NormalBlending,fog:true,toneMapped:true});s.p=[r()-.5,r()-.5,r(),r()];o.add(s);return s});g.add(o);hide(o);
  o.set=(t,{at=[0,0,0],spread=10,rise=30,size=8,op=.6,speed=.12,wind=[0,0]}={})=>{o.visible=op>.01;L.forEach(s=>{const k=(t*speed+s.p[2])%1;s.position.set(at[0]+s.p[0]*spread*(.4+k)+wind[0]*k,at[1]+k*rise,at[2]+s.p[1]*spread*(.4+k)+wind[1]*k);s.scale.setScalar(size*(.45+k*1.2)*(.7+.6*s.p[3]));s.material.opacity=op*Math.sin(Math.min(1,k*1.02)*Math.PI)});return o};return o}
function fire(g,{n=24,seed=2}={}){const r=rng(seed),o=new T.Group(),L=[...Array(n)].map(()=>{const s=K.sprite(fireTex,1);s.p=[r()-.5,r()-.5,r(),r()];o.add(s);return s});g.add(o);hide(o);
  o.set=(t,{at=[0,0,0],spread=6,size=3,op=.6,dir=[0,1,0],len=0}={})=>{o.visible=op>.01;L.forEach((s,i)=>{const fl=.75+.25*Math.sin(t*12+i*1.7),k=len?(t*3+s.p[2])%1:0;s.position.set(at[0]+s.p[0]*spread+dir[0]*len*k,at[1]+(len?0:s.p[3]*size*.4)+dir[1]*len*k,at[2]+s.p[1]*spread+dir[2]*len*k);s.scale.set(size*(1-k*.6),size*(len?1:1.35)*fl*(1-k*.6),1);s.material.opacity=op*(1-k*.8)});return o};return o}
const fade=(o,k)=>{o.visible=k>.02;o.traverse(m=>{if(m.isMesh){if(!m.material.transparent){m.material.transparent=true;m.material.needsUpdate=true}m.material.opacity=k;m.castShadow=k>.6}})};
const B=K.burst();scene.add(B);B.visible=false;
// the burst. st: seconds since the flash. Fireball drawn to the scenario's size.
let flashAt=null;
function blast(st,{at=[0,0,0],up=600,fireball=.18,homes=1.67,cloud=.6,ground=false}={}){B.visible=true;const s=fireball/.18;B.scale.setScalar(s);B.position.set(at[0],ground?600*s*.12:up,at[2]);const fr=B.set(st,st*cloud);U.homes.value=homes*1000;U.front.value=st<0?-1:Math.min(homes*1000+400,fr*s);U.scorch.value=1;flashL.position.set(at[0],up+20,at[2]);flashL.intensity=st<0?0:9*Math.exp(-st*1.1)+.5*Math.exp(-st*.25);const d=ss(.15,1.6,st);sun.intensity*=1-.5*d;hemi.intensity*=1-.42*d;return fr*s}
const strike=id=>{const s=pack.strikes.find(s=>s.id===id);if(!s)throw Error('no strike '+id+'; have '+pack.strikes.map(s=>s.id).join(', '));return s};
// a measured ring. Sizes only by name from the episode's scenario: km(strikeId,'psi5_km')
const km=(id,key)=>{const v=strike(id).effects[key];if(typeof v!=='number'||!/^(fireball|psi5|psi1|thermal3)_km$/.test(key))throw Error('no ring size '+key);return v};
function ring(color='#ff3b3b'){const o=K.ring(color);o.geometry=new T.BufferGeometry;scene.add(o);hide(o);return o}
function beam(color='#ff3b3b'){const m=mesh(new T.CylinderGeometry(1,1,1,8),new T.MeshBasicMaterial({color,fog:false,depthTest:false,transparent:true}),[0,0,0],undefined,false);m.renderOrder=8;scene.add(m);hide(m);m.set=(a,b,w,op=1)=>{const d=b.clone().sub(a),l=d.length();m.visible=op>.01&&l>.01;if(!m.visible)return m;m.position.copy(a).addScaledVector(d,.5);m.scale.set(w,l,w);m.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());m.material.opacity=op;return m};return m}
function dot(color='#ff3b3b'){const m=mesh(new T.SphereGeometry(1,16,12),new T.MeshBasicMaterial({color,fog:false,depthTest:false,transparent:true}),[0,0,0],undefined,false);m.renderOrder=9;scene.add(m);hide(m);m.set=(p,s)=>{m.visible=s>.001;m.position.copy(p);m.scale.setScalar(Math.max(.001,s));return m};return m}

// ---------- HUD ----------
const $=i=>document.getElementById(i),labs=[...Array(6)].map(()=>{const d=document.createElement('div');d.className='lab';$('labs').append(d);return d}),svg=$('svg');let LB=[];
const lab=(text,p,{c='#fff',t=0,dx=0,dy=null,big=0,out=1e9,pin=true,sub='',pl=0}={})=>{dy??=p.isVector3?-90:0;LB.push({text,p,c,t,dx,dy,big,out,pin,sub,pl})};
const title=(text,o={})=>lab(text,[960,170],{big:Math.min(96,Math.floor(1120/(text.length*.43))),pin:false,t:.1,...o});
const cueAt=t=>pack.shots.find(s=>t>=s.start&&t<s.end)||pack.shots.at(-1);
function clockAt(c,t){if(!c.clock)return'';const m=/^(T[+-])?([\d:]+)$/.exec(c.clock);if(!m||!c.clockRate)return c.clock;const n=m[2].split(':').map(Number),s=n.reduce((a,b)=>a*60+b,0),v=Math.max(0,Math.floor(s+(m[1]=='T-'?-1:1)*(t-c.start)*c.clockRate));let r=v,o=[];for(let i=0;i<n.length;i++){o.unshift(i==n.length-1?r:r%60);r=Math.floor(r/60)}return(m[1]||'')+o.map(x=>String(x).padStart(2,'0')).join(':')}
const TAGC={SIMULATION:'#ff3b3b','REAL HISTORY':'#f2b01e','REAL DATA':'#3ed6c8'};
function hud(s,st,t){const c=cueAt(t+.02);$('tag').textContent=c.tag;$('tag').style.setProperty('--c',TAGC[c.tag]);const ck=clockAt(c,t);$('clock').style.display=ck?'block':'none';if(ck){$('ck').textContent=ck;$('cl').textContent=c.clockLabel||'';$('ck').style.color=c.tag=='SIMULATION'?'#ff5a4d':'#ffd98a'}
  const src=[c.source,s.note].filter(Boolean).join('. ');$('src').textContent=src;$('src').style.display=src?'block':'none';const b=pack.banner;$('banner').style.opacity=b&&t>b.start&&t<b.end?Math.min(1,(t-b.start)*8,(b.end-t)*5):0;
  let lines='';labs.forEach((d,i)=>{const L=LB[i];d.used=false;if(!L||st<L.t||st>L.out){d.style.opacity=0;return}let v=null;if(L.p.isVector3){if(L.p.globe&&L.p.clone().normalize().dot(cam.position.clone().sub(L.p).normalize())<.05){d.style.opacity=0;return}v=L.p.clone().project(cam);if(v.z>1){d.style.opacity=0;return}}
    const x=v?(v.x*.5+.5)*W:L.p[0],y=v?(.5-v.y*.5)*H:L.p[1],k=eo((st-L.t)/.28),X=clamp(x+L.dx,60,W-60),Y=clamp(y+L.dy,120,H-110);
    d.textContent=L.text;if(L.sub){const m=document.createElement('small');m.textContent=L.sub;d.append(m)}d.className='lab'+(L.big?' big':'')+(L.pl?' pl':'')+(L.pin&&v?'':' nop');d.style.cssText=`opacity:${k};color:${L.c};font-size:${L.big||54}px;left:${X}px;top:${Y+(1-k)*14}px;border-color:${L.c}`;d.used=k>.5;
    const w=d.offsetWidth/2,cx=clamp(X,w+50,W-w-50);d.style.left=cx+'px';const Yt=Math.max(Y,d.offsetHeight+44);if(Yt>Y)d.style.top=Yt+'px';d.anchor=v?[x,y]:null;
    if(L.pin&&v){const hy=Yt+(L.dy<0?6:-d.offsetHeight-6);lines+=`<line x1="${cx}" y1="${hy}" x2="${lerp(cx,x,k)}" y2="${lerp(hy,y,k)}" stroke="${L.c}" stroke-width="3" opacity="${k*.9}"/><circle cx="${x}" cy="${y}" r="${6*k}" fill="${L.c}"/>`}});svg.innerHTML=lines}

// ---------- camera ----------
const path=(A,Q,fov=[35,35])=>u=>{const f=(L,k)=>{const p=L.map(p=>p.isVector3?p:V(...p));if(p.length<3)return p[0].clone().lerp(p[p.length-1],k);return new T.CatmullRomCurve3(p,false,'centripetal').getPoint(k)};cam.position.copy(f(A,u));cam.fov=lerp(fov[0],fov[1],u);cam.up.set(0,1,0);cam.updateProjectionMatrix();cam.lookAt(f(Q,u));cam.updateMatrixWorld()};
// camera above a point of the globe: over([lon,lat],height,{tilt}) returns a position; aim at ll(lon,lat)
const over=(lonlat,height,south=0)=>ll(lonlat[0],lonlat[1]-south,height);
const io=u=>{u=clamp(u);return u*.55+.45*(u*u*(3-2*u))};

// a texture drawn by code: canvas(512,512,g=>{...}) gives a map for a material
const canvas=(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const E={canvas,T,V,clamp,lerp,ss,eo,rng,mat,flat,mesh,box,cyl,U,sprite:K.sprite,radial:K.radial,fireTex,smokeTex:SMOKE,person:K.person,tram:K.tram,dome:K.dome,...P,world,hide,city,oldTown,stage,globe,ll,arc,mark,outlineReady:true,smoke,fire,fade,blast,burst:B,flash:t=>{flashAt=t},strike,km,ring,beam,dot,lab,title,path,over,io,cam,sun,hemi,flashL,scene};
const mod=await import(`./scenes/${EP}/scenes.js`),S=await mod.default(E);
if(!Array.isArray(S)||!S.length)throw Error('scenes.js must return a list of shots');
const wOf=s=>[s.w,...(s.ex?[].concat(s.ex):[])];for(const s of S){for(const w of wOf(s))if(!G[w])throw Error(`shot ${s.id}: unknown world "${w}"`);for(const k of['id','a','b','cam','f'])if(s[k]==null)throw Error(`shot ${s.id||'?'}: missing ${k}`)}
window.shots=S.map(s=>({id:s.id,a:s.a,b:s.b,w:wOf(s),say:s.say||''}));
if(!LIST){const need=new Set((q.get('w')||'').split(',').filter(Boolean));for(const n of need){await builders[n](G[n]);built.add(n)}
  const gl=R.getContext();scene.traverse(o=>{for(const m of[].concat(o.material||[]))if(m.map){R.initTexture(m.map);gl.finish()}})}
const baseV=new Map;let last=null;
window.renderAt=t=>{const s=S.find(x=>t>=x.a&&t<x.b)||S.at(-1),st=t-s.a,u=(s.io||(x=>io(x/(s.b-s.a))))(st);for(const w of wOf(s))if(!built.has(w))throw Error('world not built: '+w);
  LB=[];flashAt=null;B.visible=false;U.front.value=-1;U.homes.value=1670;U.scorch.value=0;U.fire.value=0;U.t.value=t;U.lit.value=.18;flashL.intensity=0;for(const o of hidden)o.visible=false;for(const k in G)G[k].visible=wOf(s).includes(k);
  mood(s.mood||'day',s.light);s.cam(u);sun.castShadow=s.mood!=='space';if(s.mood==='space'&&!s.light?.dir){const c=cam.position.clone().normalize(),e=V(0,1,0).cross(c).normalize();sunDir.copy(c).addScaledVector(e,.75).addScaledVector(V(0,1,0),.35).normalize()}cam.near=s.near??(s.live?.5:12);cam.far=70000;cam.updateProjectionMatrix();s.f(st,u);
  if(last!==s.id||s.live||s.moving){shad(...(s.sh||[0,0,1500]));R.shadowMap.needsUpdate=true;last=s.id}
  const d=flashAt==null?-1:st-flashAt;$('white').style.opacity=d<0?0:d<.05?1:Math.exp(-(d-.05)*3.4);R.render(scene,cam);hud(s,st,t);return s.id};

// ---------- what the checks read ----------
const th=document.createElement('canvas');th.width=64;th.height=36;const tg=th.getContext('2d',{willReadFrequently:true});
window.inspect=()=>{const bx=e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.right,r.bottom].map(Math.round)},L=labs.filter(d=>d.used).map(d=>({text:d.firstChild.textContent,sub:d.children[0]?.textContent||'',box:bx(d),anchor:d.anchor,pinned:!d.classList.contains('nop')})),fixed=[];for(const i of['tag','clock','src','banner'])if($(i).style.display!='none'&&(i!='banner'||+$(i).style.opacity>.3)&&$(i).textContent.trim())fixed.push({text:'#'+i,box:bx($(i))});
  tg.drawImage(R.domElement,0,0,64,36);const p=tg.getImageData(0,0,64,36).data,g=[];for(let i=0;i<p.length;i+=4)g.push(p[i]*.3+p[i+1]*.59+p[i+2]*.11);const m=g.reduce((a,b)=>a+b)/g.length,sd=Math.sqrt(g.reduce((a,b)=>a+(b-m)**2,0)/g.length);let ed=0;for(let y=0;y<35;y++)for(let x=0;x<63;x++){const i=y*64+x;ed+=Math.abs(g[i]-g[i+1])+Math.abs(g[i]-g[i+64])}return{labels:L,fixed,mean:m,sd,edges:ed/(63*35),thumb:g.map(v=>Math.round(v)),lost:!!window.lost,white:+$('white').style.opacity}};
if(!LIST)window.renderAt(+(q.get('t')||0));window.ready=true;
