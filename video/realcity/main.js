import * as K from './kit.js';
const {T,clamp,lerp,ss,eo,rng,mat,flat,mesh,box,cyl,U,PAL}=K;
const q=new URLSearchParams(location.search),W=1920,H=1080;
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setPixelRatio(1);R.setSize(W,H);document.body.prepend(R.domElement);
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.outputColorSpace=T.SRGBColorSpace;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(35,W/H,1,70000);
await document.fonts.load('800 80px "Barlow Condensed"');await document.fonts.load('600 20px "IBM Plex Mono"');await Promise.all([...document.fonts].map(f=>f.load()));await document.fonts.ready;
const D=await(await fetch('data/city.json')).json(),Hh=await K.loadDEM();
const V=(x,y,z)=>new T.Vector3(x,y,z);

// ---------- light and sky: 8:15 in October, sun low in the east-south-east ----------
const sunDir=V(.80,.46,.42).normalize(),sun=new T.DirectionalLight('#ffe2b8',3.1);sun.castShadow=true;sun.shadow.mapSize.set(3072,3072);sun.shadow.bias=-.0004;scene.add(sun,sun.target);
const hemi=new T.HemisphereLight('#cfe2f2','#8a7b66',1.35);scene.add(hemi);
const flashL=new T.PointLight('#ffd7a0',0,0,0);flashL.position.set(0,620,0);scene.add(flashL);
const skyM=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{a:{value:new T.Color()},b:{value:new T.Color()},c:{value:new T.Color()},s:{value:sunDir}},vertexShader:'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}',
 fragmentShader:'varying vec3 d;uniform vec3 a,b,c,s;void main(){vec3 n=normalize(d);float h=clamp(n.y,0.,1.);vec3 k=mix(b,a,smoothstep(0.,.42,h));float g=max(dot(n,s),0.);k+=c*(pow(g,8.)*.45+pow(g,60.)*.6)*(1.-h*.6);gl_FragColor=vec4(k,1.);\n#include <colorspace_fragment>\n}'});
const sky=new T.Mesh(new T.SphereGeometry(100,32,16),skyM);sky.frustumCulled=false;sky.renderOrder=-10;scene.add(sky);
const MOOD={now:{a:'#5f93bd',b:'#d6dfe0',c:'#ffd9a0',fog:'#c9d5d8',f:.000062,sun:3.2,hemi:1.4,sc:'#ffe4bd'},old:{a:'#8b9a9b',b:'#e4d3b0',c:'#ffd08a',fog:'#d8c6a4',f:.00011,sun:3.1,hemi:1.25,sc:'#ffddab'},
 smoke:{a:'#241a18',b:'#7a3f22',c:'#7a3512',fog:'#4a2c1f',f:.00020,sun:.7,hemi:.7,sc:'#ffb070'},hall:{a:'#77878c',b:'#d8c9aa',c:'#ffd08a',fog:'#d8c6a4',f:0,sun:2.5,hemi:2.1,sc:'#ffe8c4'},in:{a:'#14181c',b:'#1c2126',c:'#000000',fog:'#1a1f24',f:.0,sun:1.5,hemi:.9,sc:'#ffe4bd'}};
scene.fog=new T.FogExp2('#c9d5d8',.00006);
const mood=m=>{const o=MOOD[m];skyM.uniforms.a.value.set(o.a);skyM.uniforms.b.value.set(o.b);skyM.uniforms.c.value.set(o.c);scene.fog.color.set(o.fog);scene.fog.density=o.f;sun.intensity=o.sun;sun.color.set(o.sc);hemi.intensity=o.hemi};

// ---------- worlds ----------
const G={};for(const k of['now','old','hall','kids','under','street'])scene.add(G[k]=new T.Group());
function ground(k){const pal=PAL[k],near=K.groundTex(D,1300,4096,pal),mid=K.groundTex(D,6500,4096,pal),far=K.groundTex(D,26000,2048,pal,{roads:false,far:true});
  const m=t=>new T.MeshStandardMaterial({map:t.t,roughness:.95});
  // near patch over mid over far: each lower one is dropped a little and has a hole
  const a=new T.Mesh(K.terrain(1300,8,()=>0,0),m(near)),b=new T.Mesh(K.terrain(6500,260,(x,z)=>Math.max(Math.abs(x),Math.abs(z))<1310?Math.min(Hh(x,z),0)-0.0:Hh(x,z)),m(mid)),c=new T.Mesh(K.terrain(26000,320,Hh,6,6300),m(far));
  b.position.y=-.25;for(const o of[a,b,c]){o.receiveShadow=true;G[k].add(o)}return mid}
const flatH=(x,z)=>Math.max(Math.abs(x),Math.abs(z))<1310?0:Hh(x,z);
const need=new Set((q.get('w')||'now,old').split(','));
const BR=[];for(const l of D.roads.bridge)for(let i=0;i<l.length-1;i++)BR.push([l[i],l[i+1]]);const onBridge=(x,z)=>BR.some(([a,b])=>{const dx=b[0]-a[0],dz=b[1]-a[1],t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1));return Math.hypot(x-a[0]-t*dx,z-a[1]-t*dz)<19});
let WET=()=>false,cityN,cityO,HALL=[-138,92];
if(need.has('now')){ground('now');
  const area=1;let g=K.buildings(D,flatH,{keep:(x,z,a)=>!(Math.hypot(x+118,z+97)<30)&&!(Math.hypot(x+170,z+212)<0)});cityN=new T.Mesh(g,K.cityMat('#ffffff'));cityN.castShadow=cityN.receiveShadow=true;cityN.frustumCulled=false;G.now.add(cityN);console.log('now verts',g.attributes.position.count);
  const dm=K.dome();dm.position.set(-118,0,-97);dm.rotation.y=.35;G.now.add(dm);
  // bridge decks near the centre
  const dk=mat('#c9c3b4'),rl=mat('#9aa0a0');for(const l of D.roads.bridge)for(let i=0;i<l.length-1;i++){const a=l[i],b=l[i+1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<8||Math.hypot(a[0],a[1])>1500)continue;const o=new T.Group();o.position.set((a[0]+b[0])/2,0,(a[1]+b[1])/2);o.rotation.y=-Math.atan2(b[1]-a[1],b[0]-a[0]);for(const s of[-1,1])o.add(box(L,1.1,.35,rl,[0,1.2,s*10]));G.now.add(o)}
  const r=rng(5),tr=[];let n=0;const img=(()=>{const G2=K.groundTex(D,1300,1024,PAL.now,{roads:false});const d=G2.c.getContext('2d').getImageData(0,0,1024,1024).data;return(x,z)=>{const o=((G2.S(z)|0)*1024+(G2.S(x)|0))*4;return d[o+1]>d[o]+15&&d[o+2]<d[o+1]}})();
  while(tr.length<2600&&n++<60000){const x=(r()-.5)*2500,z=(r()-.5)*2500;if(img(x,z))tr.push([x,z,.7+r()*.7])}
  const tm=new T.InstancedMesh(new T.IcosahedronGeometry(4.2,1),mat('#ffffff',{flatShading:true}),tr.length),M=new T.Matrix4,C=new T.Color;tr.forEach(([x,z,s],i)=>{tm.setMatrixAt(i,M.makeScale(s,s*1.15,s).setPosition(x,4.6*s,z));tm.setColorAt(i,C.set(['#58783f','#6b8748','#4c6b3b','#8a8a45'][i%4]))});tm.castShadow=tm.receiveShadow=true;G.now.add(tm)}
const TP=[[-722.6,-312],[-364.8,-247],[-268.7,-225.7],[-150.5,-192.3],[-20,-166],[260,-108]].map(p=>V(p[0],.9,p[1])),tc=new T.CatmullRomCurve3(TP,false,'centripetal');
const tram=K.tram(),tram2=K.tram();G.now.add(tram,tram2);const putTram=(o,k,s=1)=>{const p=tc.getPointAt(clamp(k)),d=tc.getTangentAt(clamp(k));o.position.copy(p);o.rotation.y=-Math.atan2(d.z,d.x)+(s<0?Math.PI:0);if(s<0)o.position.add(V(-d.z,0,d.x).multiplyScalar(4))};
{const rm=mat('#6f7476',{metalness:.5,roughness:.4});for(const off of[-.75,.75,3.25,4.75]){const p=tc.getPoints(80).map((v,i)=>{const d=tc.getTangent(i/80);return V(v.x-d.z*off,.35,v.z+d.x*off)});G.now.add(mesh(new T.TubeGeometry(new T.CatmullRomCurve3(p),200,.12,4),rm))}}

if(need.has('old')){const g2=ground('old'),wd=g2.c.getContext('2d').getImageData(0,0,g2.px,g2.px).data;WET=(x,z)=>{const o=((g2.S(z)|0)*g2.px+(g2.S(x)|0))*4;return wd[o+2]>wd[o]+8};const g=K.oldCity(g2,flatH,{skip:(x,z)=>Math.hypot(x-236,z-604)<40||onBridge(x,z),gap:(x,z)=>Math.abs(z-560)<38||Math.hypot(x-HALL[0],z-HALL[1])<27});cityO=new T.Mesh(g,K.cityMat('#ffffff',{windows:false,old:true}));cityO.castShadow=cityO.receiveShadow=true;cityO.frustumCulled=false;G.old.add(cityO);console.log('old houses',g.userData.n);
  const dm=K.dome();dm.position.set(-118,0,-97);// 1945 Industrial Promotion Hall: same place, whole dome roof
  dm.add(mesh(new T.SphereGeometry(6.4,24,12,0,7,0,1.57),mat('#6d8a78'),[0,17,0]));G.old.add(dm)}

// the Fuel Hall, cut open. Local units metres, centred at origin.
function hall(cut){const g=new T.Group(),c=mat('#cfc6b2'),c2=mat('#b8ae98'),dk=mat('#39424a'),W2=24,D2=15,F=4.1;g.F=F;
  const back=[];for(let f=0;f<3;f++){const y=f*F;
    g.add(box(W2,.4,D2,c2,[0,y+.0,0]));const wl=(x,z,w,ry)=>{const o=new T.Group();o.position.set(x,y,z);o.rotation.y=ry;const n=Math.round(w/4),s=w/n;for(let i=0;i<n;i++){const X=-w/2+s*(i+.5);o.add(box(.9,F,.5,c,[X-s/2+.45,F/2,0]),box(.9,F,.5,c,[X+s/2-.45,F/2,0]),box(s,f?1.1:.5,.5,c,[X,(f?1.1:.5)/2,0]),box(s,.8,.5,c,[X,F-.4,0]),box(s-1.6,.12,.3,dk,[X,F*.58,0]),box(.12,F-1.7,.3,dk,[X,F/2+.1,0]));if(!cut)o.add(box(s-1.6,F-1.6,.1,mat('#26323a',{roughness:.25}),[X,F/2+.1,0]))}g.add(o)};
    wl(0,-D2/2,W2,0);wl(-W2/2,0,D2,Math.PI/2);wl(W2/2,0,D2,Math.PI/2);if(!cut)wl(0,D2/2,W2,0)}
  g.roof=new T.Group();g.roof.position.y=3*F;const N=6;for(let i=0;i<N;i++)for(let k=0;k<4;k++){const o=box(W2/N-.05,.45,D2/4-.05,c2,[-W2/2+W2/N*(i+.5),.2,-D2/2+D2/4*(k+.5)]);o.u=[i,k];g.roof.add(o)}for(const[x,z,w,d]of[[0,-D2/2,W2+1,.6],[0,D2/2,W2+1,.6],[-W2/2,0,.6,D2],[W2/2,0,.6,D2]]){if(cut&&z>0)continue;g.add(box(w,.9,d,c,[x,3*F+.5,z]))}g.add(g.roof);
  return g}
const hallO=hall(false);hallO.position.set(HALL[0],0,HALL[1]);G.old.add(hallO);
const hc=hall(true),bs=new T.Group();G.hall.add(hc,bs);{const e=mat('#6e5a44'),w=mat('#8f8673');
  bs.add(box(24,.4,15,w,[0,-4.3,0]),box(24,4.2,.5,w,[0,-2.1,-7.5]),box(.5,4.2,15,w,[-12,-2.1,0]),box(.5,4.2,15,w,[12,-2.1,0]));
  G.hall.add(box(26,9,30,e,[-25.3,-4.6,0]),box(26,9,30,e,[25.3,-4.6,0]),box(76,9,8,e,[0,-4.6,-11.8]),box(76,4,30,e,[0,-6.6,0]),box(26,.15,30,mat('#b39d78'),[-25.3,.0,0]),box(26,.15,30,mat('#b39d78'),[25.3,.0,0]));
  for(let i=0;i<9;i++)bs.add(box(.46,.45*(i+1)-.1,1.8,w,[6+i*.46,-4.1+(.45*(i+1)-.1)/2,-6.4]));bs.add(cyl(.03,.03,.7,mat('#2a2520'),[-6.8,-.35,-3.5],undefined,6));
  for(const x of[-10,-7.6,-5.2]){bs.add(box(2,2.4,.7,mat('#5c4630'),[x,-2.9,-6.8]));for(let y=0;y<3;y++)for(let k=0;k<5;k++)bs.add(box(.28,.5,.5,mat(['#d8cba6','#b79f6d','#9c5f43'][(k+y)%3]),[x-.7+k*.34,-3.7+y*.75,-6.55]))}
  const dkM=mat('#6b4d32');for(let f=0;f<3;f++)for(let i=0;i<4;i++){const x=-8.5+i*5.6,z=f%2?-3:-2;G.hall.add(box(2.2,.12,1.1,dkM,[x,f*4.1+1,z]),box(.1,.8,.9,dkM,[x-1,f*4.1+.6,z]),box(.1,.8,.9,dkM,[x+1,f*4.1+.6,z]),box(.5,.12,.35,mat('#e8dcc0'),[x+.3,f*4.1+1.12,z]))}}
const lampB=new T.PointLight('#ffd49a',0,26,1.4);lampB.position.set(-6.8,-1.2,-3.5);const fireL=[0,1,2].map(f=>{const l=new T.PointLight('#ff6a1e',0,f?9:7.2,1.2);l.position.set(f%2?5:-5,f*4.1+(f?2:3.2),-3);G.hall.add(l);return l});G.hall.add(lampB,mesh(new T.SphereGeometry(.16,12,8),flat('#ffe6b8'),[-6.8,-.7,-3.5],undefined,false));
// 37 figures: 36 on the three floors, 1 in the basement. Eight get out, one of them from the basement.
const F37=[];{const r=rng(21);for(let i=0;i<36;i++){const f=i/12|0,c=i%12,p=K.person({top:['#6f7a64','#7f7257','#5f6d78','#85786a'][i%4],leg:'#3d3a33',skin:i,s:1.12});p.position.set(-10.4+c*1.88+(r()-.5)*.5,f*4.1+.2,1.4+(c%3)*1.5+(r()-.5)*.5);p.rotation.y=(r()-.5)*1.6;p.home=p.position.clone();p.out=[1,3,7,10,14,17,20].includes(i);p.oi=[1,3,7,10,14,17,20].indexOf(i);p.f=f;G.hall.add(p);F37.push(p)}}
const man=K.person({top:'#7d8a70',leg:'#3d3a33',s:1.12});G.hall.add(man);man.L[1].rotation.x=man.L[3].rotation.x=-1.25;man.add(box(.42,.3,.3,mat('#c9ab74'),[0,1.28,.48]),box(.34,.05,.24,mat('#f3ead2'),[0,1.45,.48]));
const greyM=new T.Color('#6b6863');F37.forEach(p=>p.traverse(o=>{if(o.isMesh)o.base=o.material.color.clone()}));
const sprF=K.radial([[0,'rgba(255,225,150,1)'],[.3,'rgba(255,140,40,.8)'],[.65,'rgba(230,60,10,.3)'],[1,'rgba(120,20,0,0)']],128);
const flames=[];for(let i=0;i<54;i++){const s=K.sprite(sprF,2);s.i=i;G.hall.add(s);flames.push(s)}

// firebreak set, placed in the cleared strip of the 1945 city
const KD=[260,560],kids=[];{const g=G.kids;g.position.set(KD[0],0,KD[1]);const wd=mat('#8c6a43'),w2=mat('#a37f54'),r=rng(9);
  for(let i=0;i<60;i++)g.add(box(3+r()*3,.18,.22,r()<.5?wd:w2,[-14+r()*7,.15+r()*1.5,-14.5+r()*7],[r()*.3,r()*3,r()*.25]));
  const fr=new T.Group();fr.position.set(9,0,-9);for(const x of[-5,-1.7,1.7,5])for(const z of[-3.5,3.5])fr.add(box(.26,4.2,.26,wd,[x,2.1,z]));for(const z of[-3.5,3.5])fr.add(box(10.6,.26,.26,wd,[0,4.2,z]));for(const x of[-5,-1.7,1.7])fr.add(box(.22,.22,7.2,wd,[x,4.3,0]));for(let i=0;i<5;i++)fr.add(box(.16,.16,4.4,w2,[-5+i*1.7,5.2,1.9],[-.55,0,0]));fr.add(box(10.8,.22,.22,wd,[0,6.3,0]));fr.add(box(3.2,2.2,.12,mat('#b9a37c'),[-3.3,1.2,-3.5]));g.add(fr);
  for(let i=0;i<10;i++){const p=K.person({top:i%2?'#e2dccb':'#7a7a5c',leg:'#4b4a3c',skin:i,s:i<8?.72:1.02});g.add(p);kids.push(p)}
  for(let i=0;i<4;i++){const b=box(4.6,.2,.2,w2,[0,0,0]);g.add(b);kids.push(b)}}
// siren mast, street clock (1945)
const SX=70,SZ=215,siren=new T.Group();{const m=mat('#5d5a50');siren.add(cyl(.35,.5,22,m,[0,11,0]),cyl(1.7,1.7,.4,m,[0,22,0]),cyl(1.5,1.5,1.4,mat('#8a3b2c'),[0,23.2,0]),cyl(1.9,.4,.8,m,[0,24.3,0]));for(let i=0;i<8;i++)siren.add(box(.15,1.4,.5,m,[Math.sin(i*.785)*1.5,23.2,Math.cos(i*.785)*1.5],[0,i*.785,0]));siren.position.set(SX,0,SZ);G.old.add(siren)}
const clock=new T.Group();const face=(()=>{const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.fillStyle='#f3ead4';g.beginPath();g.arc(256,256,252,0,7);g.fill();g.fillStyle='#2a2520';for(let i=0;i<12;i++){g.save();g.translate(256,256);g.rotate(i*.5236);g.fillRect(-7,-236,14,i%3?26:50);g.restore()}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t})();
const hands=[];{const ir=mat('#3c3a35');clock.add(cyl(.16,.24,7,ir,[0,3.5,0]),mesh(new T.CylinderGeometry(1.75,1.75,.6,40),ir,[0,8.2,0],[Math.PI/2,0,0]),mesh(new T.CircleGeometry(1.58,40),new T.MeshStandardMaterial({map:face,emissive:'#fff',emissiveMap:face,emissiveIntensity:.25}),[0,8.2,.32]));for(const[w,l]of[[.15,.85],[.1,1.3]]){const p=new T.Group();p.position.set(0,8.2,.38);p.add(box(w,l,.05,ir,[0,l/2-.12,0]));clock.add(p);hands.push(p)}clock.position.set(70,0,574);G.old.add(clock)}
// 15,000 one-tonne crates: 25 x 25 x 24 = 15,000
const CR=[25,25,24],crates=new T.InstancedMesh(new T.BoxGeometry(.94,.94,.94),mat('#ffffff'),15000);{const c=new T.Color,r=rng(3);for(let i=0;i<15000;i++)crates.setColorAt(i,c.set('#b98a45').multiplyScalar(.75+r()*.4));crates.castShadow=crates.receiveShadow=true;crates.frustumCulled=false;crates.position.set(200,0,560);G.old.add(crates)}
const crMan=K.person({top:'#5f6d78'});crMan.position.set(200+17.5,0,560+15);crMan.rotation.y=-.5;G.old.add(crMan);

// street set and underground hall (modern)
const walkers=[],offices=[];{const g=G.street,r=rng(14),as=mat('#7b7f82'),pv=mat('#c6c0b2');g.add(box(400,.2,400,pv,[0,-.1,0]),box(400,.06,17,as,[0,.03,0]));for(let i=-14;i<15;i++)g.add(box(3,.02,.25,flat('#e8e4d8'),[i*7,.08,0]));for(let i=0;i<11;i++)g.add(box(.55,.02,8,flat('#eeeade'),[13+i*1.1,.085,0]).rotateY(0));
  const cols=['#d9d2c2','#b9c0c4','#cbbfa8','#a7b2b8','#e3dccb','#bdb09c'];let x=-78;for(let i=0;x<92;i++){const w=17+r()*9,h=[34,52,41,60,37,48,31][i%7],m=mat(cols[i%6]);g.add(box(w-.8,h,20,m,[x+w/2,h/2,-26]));const nx=Math.floor((w-3)/2.9),ny=Math.floor((h-5)/3.7);for(let a=0;a<nx;a++)for(let b=0;b<ny;b++)offices.push([x+1.9+a*2.9+1.2,5.6+b*3.7,-15.95,r()]);g.add(box(w-2.4,3,.3,mat('#2d3a42',{roughness:.2}),[x+w/2,1.7,-15.95]),box(w-1.6,.35,1.8,m,[x+w/2,3.7,-15.2]));x+=w}
  const wi=new T.InstancedMesh(new T.BoxGeometry(2.2,2.3,.12),new T.MeshBasicMaterial({color:'#fff'}),offices.length),M=new T.Matrix4;offices.forEach((o,i)=>{wi.setMatrixAt(i,M.makeTranslation(o[0],o[1],o[2]));wi.setColorAt(i,new T.Color('#3b4a54'))});g.add(wi);G.street.win=wi;
  for(let i=0;i<34;i++){const p=K.person({top:['#2f4058','#e6e2d8','#6d4a4a','#4d5b4a','#8a8f96','#c2a15a'][i%6],leg:i%3?'#23272d':'#5a5247',skin:i,s:1});p.z0=i<24?-10.4-r()*3.2:0;p.x0=(r()-.5)*70;p.v=(r()<.5?-1:1)*(1.15+r()*.5);p.cross=i>=24;p.ph=r()*6;p.off=r();g.add(p);walkers.push(p)}
  for(let i=-5;i<6;i++){const x=i*14+4;g.add(cyl(.16,.22,3.4,mat('#5d4b38'),[x,1.7,-9.4]),mesh(new T.IcosahedronGeometry(2.1,1),mat(i%2?'#6f8c48':'#9a9246',{flatShading:true}),[x,4.6,-9.4]))}
  const u=G.under,ti=mat('#d9d4c8'),wl=mat('#b9c4c6'),ea=mat('#75624c');u.add(box(90,5.6,10,ea,[-52.5,-2.95,-9]),box(90,1,7.6,mat('#c6c0b2'),[52.4,-.5,-5]),box(90,.4,26,mat('#c6c0b2'),[-52.5,.02,-1]),box(120,.4,16,ti,[20,-6,-1]),box(120,6,.5,wl,[20,-3,-8.6]),box(120,3,20,ea,[20,-7.8,-1]));
  for(let i=0;i<16;i++)u.add(box(.62,.4,6,ti,[-7+i*.66,-.2-i*.36,-3]),box(.62,6,6,ea,[-7+i*.66,-3.6-i*.36,-3]));
  for(const z of[-6.1,.1])u.add(box(.12,1.05,.12,mat('#8fa0a6'),[-7.4,.7,z]));u.add(box(.2,4.4,.2,mat('#4b5a62'),[-8.4,2.2,-6.4]),box(3.4,1.5,.24,mat('#1f7f78',{emissive:'#1f7f78',emissiveIntensity:.4}),[-7.4,4.1,-6.4]));
  // down arrow on the sign
  u.add(box(.22,.8,.06,flat('#ffffff'),[-7.4,4.2,-6.25]),box(.2,.55,.06,flat('#ffffff'),[-7.57,3.88,-6.25],[0,0,.78]),box(.2,.55,.06,flat('#ffffff'),[-7.23,3.88,-6.25],[0,0,-.78]));
  for(let i=0;i<6;i++){const x=9+i*8;u.add(box(6.6,3.3,.3,mat(['#c65f45','#3f7f8c','#c9973f','#5b7a52','#8a5b7d','#5d6f93'][i]),[x,-4.1,-8.3]),box(5.6,2.2,.34,flat('#ffe9bd'),[x,-4.6,-8.25]),box(3.4,.12,.8,flat('#fff6df'),[x,-1.3,-3]))}
  for(let i=0;i<9;i++){const p=K.person({top:['#2f4058','#e6e2d8','#6d4a4a','#4d5b4a','#c2a15a'][i%5],skin:i,s:1.05});u.add(p);p.i=i;walkers.push(p)}
  const l1=new T.PointLight('#ffe3b0',38,34,1.4),l2=l1.clone();l1.position.set(12,-1.6,0);l2.position.set(30,-1.6,0);u.add(l1,l2)}
G.street.position.y=G.under.position.y=0;

// ---------- blast, rings, markers ----------
const B=K.burst();scene.add(B);const rHome=K.ring('#ff3b3b'),rWin=K.ring('#ffd23f'),rScan=K.ring('#ffd23f'),rScan2=K.ring('#ffd23f'),rA=K.ring('#d23b24'),rB=K.ring('#d23b24');for(const r of[rHome,rWin,rScan,rScan2,rA,rB]){r.geometry=new T.BufferGeometry;r.visible=false;scene.add(r)}
const ball=c=>{const g=new T.Group();g.add(mesh(new T.SphereGeometry(180,40,24),new T.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:.55,transparent:true,opacity:.8,fog:false}),[0,0,0],undefined,false));g.halo=K.sprite(sprF,760,{opacity:.55});g.add(g.halo);scene.add(g);return g};
const b1=ball('#f2a51e'),b2=ball('#ff5238');
const bar=(c)=>{const m=mesh(new T.CylinderGeometry(1,1,1,8),new T.MeshBasicMaterial({color:c,fog:false,depthTest:false,transparent:true}),[0,0,0],undefined,false);m.renderOrder=8;scene.add(m);m.set=(a,b,w,op=1)=>{const d=b.clone().sub(a),l=d.length();m.visible=op>.01&&l>.5;if(!m.visible)return;m.position.copy(a).addScaledVector(d,.5);m.scale.set(w,l,w);m.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());m.material.opacity=op};return m};
const vLine=bar('#ff3b3b'),hLine=bar('#f2b01e');const dot=c=>{const m=mesh(new T.SphereGeometry(1,16,12),new T.MeshBasicMaterial({color:c,fog:false,depthTest:false,transparent:true}),[0,0,0],undefined,false);m.renderOrder=9;scene.add(m);return m};const dG=dot('#ff3b3b'),dH=dot('#f2b01e');
const FX=[];{const r=rng(31);for(let i=0;i<420;i++){const s=K.sprite(sprF,60,{fog:false});let x,z;do{const a=r()*6.283,d=Math.sqrt(r())*1900;x=Math.cos(a)*d;z=Math.sin(a)*d}while(WET(x,z)||WET(x+25,z)||WET(x-25,z)||WET(x,z+25)||WET(x,z-25));s.p=[x,z,r(),r()];s.visible=false;scene.add(s);FX.push(s)}}
const HZ=[];{const r=rng(5);for(let i=0;i<46;i++){const s=K.sprite(sprF,600);const a=r()*6.283,d=Math.sqrt(r())*1650;s.p=[Math.cos(a)*d,Math.sin(a)*d,r()];s.visible=false;scene.add(s);HZ.push(s)}}
const smokeT=K.radial([[0,'rgba(60,42,34,.85)'],[.5,'rgba(52,36,30,.45)'],[1,'rgba(40,28,24,0)']],128),SM=[];{const r=rng(77);for(let i=0;i<70;i++){const s=K.sprite(smokeT,500,{blending:T.NormalBlending,opacity:.6});const a=r()*6.283,d=Math.sqrt(r())*1800;s.p=[Math.cos(a)*d,Math.sin(a)*d,r(),r()];s.visible=false;scene.add(s);SM.push(s)}}

// ---------- HUD ----------
const $=i=>document.getElementById(i),labs=[...Array(6)].map(()=>{const d=document.createElement('div');d.className='lab';$('labs').append(d);return d}),svg=$('svg');
let LB=[];const lab=(text,p,{c='#fff',t=0,dx=0,dy=null,big=0,out=1e9,pin=true,sub='',pl=0}={})=>{dy??=p.isVector3?-90:0;LB.push({text,p,c,t,dx,dy,big,out,pin,sub,pl})};
function hud(s,st){$('tag').textContent=s.tag;$('tag').style.setProperty('--c',s.tag=='SIMULATION'?'#ff3b3b':'#f2b01e');$('clock').style.display=s.clock?'block':'none';if(s.clock){const v=typeof s.clock=='function'?s.clock(st):s.clock;$('ck').textContent=v;$('cl').textContent=s.cl||'HIROSHIMA (SIM)';$('ck').style.color=s.tag=='SIMULATION'?'#ff5a4d':'#ffd98a'}
  $('src').textContent=s.src||'';$('src').style.display=s.src?'block':'none';
  const tt=s.a+st,bn=tt>3.95&&tt<7.4;$('banner').style.opacity=bn?Math.min(1,(tt-3.95)*8,(7.4-tt)*5):0;
  let lines='';labs.forEach((d,i)=>{const L=LB[i];if(!L||st<L.t||st>L.out){d.style.opacity=0;return}const v=(L.p.isVector3?L.p.clone().project(cam):null);let x=v?(v.x*.5+.5)*W:L.p[0],y=v?(.5-v.y*.5)*H:L.p[1];const k=eo((st-L.t)/.28),X=clamp(x+L.dx,60+0,W-60),Y=clamp(y+L.dy,120,H-110);
    d.innerHTML=L.text+(L.sub?`<small>${L.sub}</small>`:'');d.style.cssText=`opacity:${k};color:${L.c};font-size:${L.big||54}px;left:${X}px;top:${Y+(1-k)*14}px;border-color:${L.c}`;d.className='lab'+(L.big?' big':'')+(L.pl?' pl':'')+(L.pin&&v?'':' nop');
    const w=d.offsetWidth/2;const cx=clamp(X,w+50,W-w-50);d.style.left=cx+'px';const Yt=Math.max(Y,d.offsetHeight+44);if(Yt>Y)d.style.top=Yt+'px';if(L.pin&&v&&v.z<1){const hy=Y+(L.dy<0?6:-d.offsetHeight-6);lines+=`<line x1="${cx}" y1="${hy}" x2="${lerp(cx,x,k)}" y2="${lerp(hy,y,k)}" stroke="${L.c}" stroke-width="3" opacity="${k*.9}"/><circle cx="${x}" cy="${y}" r="${6*k}" fill="${L.c}"/>`}});svg.innerHTML=lines}

// ---------- camera helpers ----------
const path=(P,Q,fov=[35,35])=>u=>{const f=(L,k)=>{if(L.length<3)return[0,1,2].map(i=>lerp(L[0][i],L[1][i],k));const c=new T.CatmullRomCurve3(L.map(p=>V(...p)),false,'centripetal');return c.getPoint(k).toArray()};cam.position.set(...f(P,u));cam.fov=lerp(fov[0],fov[1],u);cam.updateProjectionMatrix();cam.lookAt(...f(Q,u));cam.updateMatrixWorld()};
const io=u=>{u=clamp(u);return u*.55+.45*(u*u*(3-2*u))};
const shad=(x,z,r,sz=4096)=>{sun.target.position.set(x,0,z);sun.position.set(x,0,z).addScaledVector(sunDir,6000);const c=sun.shadow.camera;sun.shadow.bias=-(r<150?.12:1.6)/8500;c.left=-r;c.right=r;c.top=r;c.bottom=-r;c.near=1000;c.far=9500;c.updateProjectionMatrix();sun.target.updateMatrixWorld()};
const T0=s=>{const v=Math.max(0,Math.floor(s));return`T-0${Math.floor(v/60)}:${String(v%60).padStart(2,'0')}`};
const smooth=(a,b)=>s=>ss(a,b,s);
const show=(...n)=>{for(const k in G)G[k].visible=n.includes(k)};

function blast(st,{old=false,cool=1}={}){const fr=B.set(st,st*cool);U.front.value=st<0?-1:fr;U.scorch.value=1;flashL.intensity=st<0?0:9*Math.exp(-st*1.1)+.5*Math.exp(-st*.25);
  const dim=ss(.15,1.6,st);sun.intensity*=1-.5*dim;hemi.intensity*=1-.42*dim;return fr}

// ---------- shots: same words, voice and cut times as the finished episode ----------
const S=[
{id:'lead',a:0,b:4.03,tag:'SIMULATION',clock:s=>`08:14:${String(56+Math.min(3,Math.floor(s))).padStart(2,'0')}`,w:'now',sh:[-60,-40,1150],
 cam:path([[-470,190,640],[-330,150,470],[-225,118,330]],[[-60,20,-150],[-70,28,-110],[-60,34,-90]],[38,36]),
 f(s){putTram(tram,.44+s*.012);putTram(tram2,.72-s*.012,-1);lab('HIROSHIMA, TODAY',[960,190],{c:'#fff',t:.35,out:3.8,big:92,pin:false,sub:'8:15 in the morning'})}},
{id:'flash',a:4.03,b:10.12,tag:'SIMULATION',src:'Ring sizes: our 15 kt model. Blast and cloud shown faster than real time',clock:s=>`T+00:0${Math.floor(s)}`,w:'now',sh:[0,0,2600],
 cam:path([[-1050,620,2300],[-1500,900,3300],[-2600,2150,6000],[-2900,2500,6900]],[[0,470,0],[0,520,0],[0,330,0],[0,250,100]],[38,40]),
 f(s){const st=s-.06;blast(st,{cool:.55});const h=eo((s-1.45)/.5),w=eo((s-3.75)/.6);rHome.set(1670*h,26,40,h*.95,0);rWin.set(4520*w,46,60,w*.95,0);
  lab('HOMES COLLAPSE',V(1130,60,1230),{c:'#ff6a5e',t:1.7,dx:230,dy:-60,sub:'1.7 km'});lab('WINDOWS BREAK',V(-3300,60,3080),{c:'#ffd23f',t:4,dx:60,dy:-230,sub:'4.5 km'});lab('SIMULATION. IT HAS NOT HAPPENED',[1010,1040],{t:4.2,pin:false,big:64})}},
{id:'tram',a:10.12,b:12.994,tag:'SIMULATION',clock:s=>T0(180-s),w:'now',sh:[-190,-170,260],
 cam:path([[-232,5.2,-246],[-216,6.2,-242]],[[-192,6.2,-198],[-172,7.4,-190]],[48,46]),
 f(s){putTram(tram,.578-s*.0150,-1);putTram(tram2,.2,1);lab('THREE MINUTES EARLIER',[960,170],{c:'#ffd23f',t:.1,big:84,pin:false})}},
{id:'offices',a:12.994,b:17.609,tag:'SIMULATION',clock:s=>T0(177.1-s),w:'street',sh:[0,-8,70],live:1,
 cam:path([[-9,2.4,13],[-1,2.6,9],[7,2.5,4.5]],[[-3,9.5,-16],[4,6,-16],[13.5,2.3,-11]],[50,46]),
 f(s){const c=new T.Color,on=new T.Color('#ffdf9c').multiplyScalar(.92),of=new T.Color('#34444e');offices.forEach((o,i)=>{const k=clamp((s*1.15+.15-o[1]/24-o[3]*1.4)*4);G.street.win.setColorAt(i,c.copy(of).lerp(on,o[3]>.86?0:k))});G.street.win.instanceColor.needsUpdate=true;
  walkers.slice(0,34).forEach(p=>{if(p.cross){const x=13.6+p.off*10,z=(p.v>0?-8:8)+p.v*(s+p.off*4);p.position.set(x,.08,clamp(z,-12,12));p.rotation.y=p.v>0?0:Math.PI}else{p.position.set(p.x0+p.v*s,.02,p.z0);p.rotation.y=p.v>0?Math.PI/2:-Math.PI/2}p.walk(p.ph+s*7.4)});
  lab('OFFICES OPENING',[960,170],{t:.1,big:84,pin:false,out:2.45});lab('NOBODY HAS BEEN WARNED',[960,170],{c:'#ffb04d',t:2.6,big:84,pin:false})}},
{id:'same',a:17.609,b:25.377,tag:'SIMULATION',clock:s=>T0(172.5-s),w:'now',sh:[0,0,2200],
 cam:path([[-250,720,2500],[60,640,2250]],[[0,430,0],[0,440,0]],[36,35]),
 f(s){const g=eo((s-1.5)/.7),k=eo((s-2.9)/.7);b1.visible=g>.01;b2.visible=k>.01;b1.position.set(-330,600,0);b2.position.set(330,600,0);b1.scale.setScalar(Math.max(.01,g));b2.scale.setScalar(Math.max(.01,k));const m=ss(5.0,5.9,s);b1.position.x=lerp(-330,0,m);b2.position.x=lerp(330,0,m);b1.children[0].material.opacity=lerp(.85,.55,m);b2.children[0].material.opacity=lerp(.85,.55,m);
  vLine.set(V(0,2,0),V(0,lerp(2,600,eo((s-4.8)/.8)),0),4,ss(4.8,5,s));dG.visible=s>4.7;dG.position.set(0,4,0);dG.scale.setScalar(16);
  lab('1945',V(-330,600,0),{c:'#ffc55a',t:1.6,out:5,dy:-250,dx:-40,big:96,pin:false,sub:'about 360 m wide'});lab('THIS SIMULATION',V(330,600,0),{c:'#ff7d6e',t:3,out:5,dy:-250,dx:60,big:96,pin:false,sub:'about 360 m wide'});lab('THE SAME SIZE, THE SAME PLACE',V(0,600,0),{t:5.5,dy:-265,big:88,pin:false})}},
{id:'reach',a:25.377,b:29.298,tag:'SIMULATION',clock:s=>T0(164.7-s),w:'now',sh:[0,0,3000],
 cam:path([[420,250,760],[1300,800,2100],[2700,1800,4500]],[[0,30,-40],[0,40,0],[0,0,-200]],[42,38]),
 f(s){dG.visible=true;dG.position.set(0,10,0);dG.scale.setScalar(lerp(9,30,ss(0,3.6,s)));for(const[r,o]of[[rScan,0],[rScan2,1.25]]){const k=((s+.35-o)%2.5)/2.5,v=s+.35-o>0;r.set(v?4200*eo(k*1.02):0,18+16*k,45,v?(1-ss(.55,1,k))*.95:0,0)}
  lab('HOW FAR WOULD IT REACH?',[960,180],{c:'#ffd23f',t:.1,big:92,pin:false,sub:'the rebuilt city'})}},
{id:'warn',a:29.298,b:32.011,tag:'SIMULATION',clock:s=>T0(160.8-s),w:'under',sh:[5,-2,40],live:1,
 cam:path([[4,3.4,22],[9.5,-1,20.5]],[[-1,-1,-4],[7.5,-3.4,-4]],[46,46]),
 f(s){walkers.slice(34).forEach(p=>{const k=p.i<6?(s*1.4+p.i*2.35-3.6):99;let x=-11+k*1.0;const z=-1.2-(p.i%3)*1.7;if(p.i>=6){x=14+(p.i-6)*7+s*.7}const y=x<-7?.22:x>3.2?-5.8:-(x+7)/.66*.36-.0;p.position.set(x,y,p.i>=6?-3-(p.i%2)*2:z);p.rotation.y=Math.PI/2;p.walk(p.i+s*8)});
  lab('A FEW MINUTES OF WARNING',[960,170],{c:'#ffd23f',t:.15,big:84,pin:false,out:1.5});lab('WHAT COULD IT CHANGE?',[960,170],{t:1.6,big:84,pin:false})}},
{id:'card',a:32.011,b:34.411,tag:'REAL HISTORY',w:'old',sh:[-60,0,1500],src:'Old city layout illustrative; rivers and hills: OpenStreetMap, AWS Terrain Tiles',
 cam:path([[-820,330,1500],[-760,300,1380]],[[-40,60,-200],[-40,60,-200]],[36,36]),
 f(s){lab('THE FIRST MORNING',[960,470],{t:.1,big:170,pin:false,sub:'CHAPTER 01'})}},
{id:'date',a:34.411,b:37.21,tag:'REAL HISTORY',w:'old',sh:[-60,0,1200],src:'Old city layout illustrative',
 cam:path([[-430,150,620],[-300,96,410]],[[-60,20,-150],[-90,22,-100]],[38,36]),
 f(s){lab('6 AUGUST 1945',[960,190],{c:'#ffd23f',t:.1,big:130,pin:false,sub:'Hiroshima'})}},
{id:'alert',a:37.21,b:40.104,tag:'REAL HISTORY',w:'old',sh:[70,190,420],src:'Old city layout illustrative',
 cam:path([[SX-48,17,SZ+46],[SX-40,22,SZ+38]],[[SX+2,20.5,SZ],[SX+2,21,SZ]],[42,40]),
 f(s){const off=ss(1.75,2.2,s);for(const[r,o]of[[rA,0],[rB,.55]]){const k=((s+o)%1.1)/1.1;r.set(3+k*30,.9*(1-k*.5),23.2,(1-k)*(1-off)*.95,0);r.position.set(SX,0,SZ)}
  lab('AIR RAID ALERT',V(SX,25,SZ),{c:'#ffb04d',t:.1,out:1.75,dx:430,dy:-60,big:96});lab('CALLED OFF',V(SX,25,SZ),{t:1.76,dx:400,dy:-60,big:110})}},
{id:'kids',a:40.104,b:46.336,tag:'REAL HISTORY',w:'old',ex:'kids',sh:[260,560,90],live:1,src:'City of Hiroshima; scene illustrative',
 cam:path([[KD[0]-13,2.5,KD[1]+17],[KD[0]+6,3.7,KD[1]+15.5]],[[KD[0]-1,2,KD[1]-6],[KD[0]+2,2.4,KD[1]-7]],[46,44]),
 f(s){for(let i=0;i<8;i++){const pr=i>>1,p=kids[i],sd=i%2?1:-1,x=9-pr*6.2-s*1.05,z=.5+pr%2*3.4;p.position.set(x+sd*1.7,.02,z);p.rotation.y=-Math.PI/2;p.walk(pr*1.4+s*6.6+i%2*1.6);p.L[1].rotation.x=p.L[3].rotation.x=-1.05;const b=kids[10+pr];b.position.set(x,1.0,z+.02);b.rotation.set(0,0,Math.sin(s*6.6+pr)*.012)}
  kids[8].position.set(5,.02,-4);kids[8].rotation.y=.6;kids[8].L[1].rotation.x=-2.5+Math.sin(s*3)*.25;kids[8].L[3].rotation.x=-2.5+Math.sin(s*3)*.25;kids[9].position.set(12,.02,-3.6);kids[9].rotation.y=-.7;kids[9].L[1].rotation.x=-1.3+Math.sin(s*3.4)*.3;
  lab('MANY PEOPLE OUTDOORS',[960,170],{t:.1,big:84,pin:false,out:2.7});lab('SCHOOLCHILDREN, CLEARING FIREBREAKS',[960,170],{c:'#ffd23f',t:2.85,big:84,pin:false})}},
{id:'first',a:46.336,b:50.19,tag:'REAL HISTORY',clock:'08:15',cl:'HIROSHIMA 1945',w:'old',sh:[40,520,260],src:'Old city layout illustrative',
 cam:path([[66,6.2,585.5],[69,7.6,580.6]],[[70.4,8.75,574],[70.1,8.72,574]],[43,42]),
 f(s){const m=lerp(12.6,15,ss(0,1.15,s));hands[1].rotation.z=-m/60*6.28319;hands[0].rotation.z=-(8+m/60)/12*6.28319;lab('THE FIRST NUCLEAR WEAPON',[960,170],{t:1.75,big:88,pin:false,sub:'used in war'})}},
{id:'flash45',a:50.19,b:54.486,tag:'REAL HISTORY',clock:'08:15',cl:'HIROSHIMA 1945',w:'old',sh:[0,0,2400],src:'US Department of Energy; City of Hiroshima. Old city layout illustrative. Blast and cloud sped up',
 cam:path([[-1500,240,2300],[-1750,420,2900]],[[60,430,0],[60,430,0]],[38,38]),
 f(s){blast(s-.08,{old:true,cool:.8});const k=eo((s-1.1)/.6);vLine.set(V(0,2,0),V(0,2+598*k,0),5,k);dG.visible=k>.01;dG.position.set(0,6,0);dG.scale.setScalar(18);lab('ABOUT 600 M UP',V(0,600,0),{c:'#ffd23f',t:1.2,dx:560,dy:20,big:84,pl:1});lab('ABOVE THE CITY CENTRE',V(0,6,0),{t:2.45,dx:470,dy:-30,big:70})}},
{id:'yield',a:54.486,b:58.136,tag:'REAL HISTORY',w:'old',sh:[210,560,120],live:1,src:'US Department of Energy; City of Hiroshima. 15,000 crates of one tonne each',
 cam:path([[252,9,622],[246,15,612]],[[205,10,560],[206,12,560]],[44,42]),
 f(s){const n=15000*eo((s+.25)/2.1),M=new T.Matrix4;crates.count=15000;const[a,b,c]=CR;if(!crates.ok){for(let i=0;i<15000;i++){const y=i/(a*b)|0,r=i%(a*b);crates.setMatrixAt(i,M.makeTranslation(r%a-a/2+.5,y+.5,(r/a|0)-b/2+.5))}crates.instanceMatrix.needsUpdate=true;crates.ok=1}crates.count=Math.max(1,n|0);
  lab('ABOUT 15 KILOTONS',[960,170],{c:'#ffd23f',t:.2,big:120,pin:false,sub:'as much energy as 15,000 tonnes of TNT'});lab('1 PERSON',V(217.5,1.9,575),{t:.8,dx:150,dy:-60,big:44})}},
{id:'behind',a:58.136,b:63.552,tag:'SIMULATION',clock:'08:15',cl:'HIROSHIMA (SIM)',src:'Fireball size: our 15 kt model',w:'now',sh:[0,0,1300],
 cam:path([[-980,620,2050],[-800,540,1750]],[[0,330,0],[0,345,0]],[38,37]),
 f(s){const k=eo((s-.2)/.6);dG.visible=true;dG.position.set(0,6,0);dG.scale.setScalar(12);b2.visible=true;b2.position.set(0,600,0);b2.scale.setScalar(eo((s-2.35)/.5)*1+.001);vLine.set(V(0,2,0),V(0,600*k+2,0),4,k);
  lab('TIME: 8:15',[430,330],{c:'#ffd23f',t:.45,big:88,pin:false});lab('PLACE: THE SAME POINT',V(0,6,0),{t:1.55,dx:-420,dy:-90,big:66});lab('SIZE: ABOUT 15 KT',[1480,430],{c:'#ff9a8d',t:2.6,big:80,pin:false,pl:1})}},
{id:'rest',a:63.552,b:71.167,tag:'REAL HISTORY',w:'old',sh:[-70,40,360],src:'City of Hiroshima. Old city layout illustrative',
 cam:path([[-70,175,330],[-150,60,215],[-168,24,148]],[[-60,0,30],[-120,6,82],[-138,7.5,92]],[38,38]),io:s=>ss(.3,5.4,s)*.94+s*.008,
 f(s){const k=eo((s-.9)/1.5);dG.visible=dH.visible=true;dG.position.set(0,1.5,0);dG.scale.setScalar(2.6*(1+.15*Math.sin(s*6)));const a=V(0,1.5,0),b=V(HALL[0]+9,1.5,HALL[1]-6);hLine.set(a,a.clone().lerp(b,k),.8,k>0?1-ss(4.4,5,s):0);dH.position.copy(a).lerp(b,k);dH.scale.setScalar(2*(1-ss(4.4,5,s))+.001);
  lab('POINT BELOW THE BURST',V(0,1.5,0),{c:'#ff8d7f',t:.15,out:3.6,dx:250,dy:-70,big:56});lab('ABOUT 170 M',V(-68,1.5,43),{c:'#ffd23f',t:1.3,out:4,dx:-330,dy:-90,big:88});lab('A CONCRETE BUILDING',V(HALL[0],13,HALL[1]),{t:4.2,out:5.6,dy:-130,big:80});lab('TODAY: THE REST HOUSE',V(HALL[0],13,HALL[1]),{c:'#ffd23f',t:5.7,dy:-130,big:80})}},
{id:'roof',a:71.167,b:76.193,tag:'REAL HISTORY',w:'hall',sh:[0,0,32],live:1,src:'City of Hiroshima. Cutaway illustrative',
 cam:path([[-15,13,36],[-7,6.5,35]],[[0,5.4,0],[0,3.2,0]],[36,36]),
 f(s){hallState(s,'burn');lab('ROOF CRUSHED',V(1,12.4,2),{t:.5,out:1.75,dx:330,dy:-70,big:84});lab('INSIDE BURNED',V(6,7,5),{c:'#ff9a4d',t:1.85,out:3.2,dx:420,dy:-60,big:76,pl:1});lab('BASEMENT: NOT BURNED',V(4,-2.2,4),{c:'#6fe3d6',t:3.25,dx:430,dy:-60,big:68,pl:1})}},
{id:'thirty7',a:76.193,b:79.73,tag:'REAL HISTORY',w:'hall',sh:[0,0,32],live:1,src:'City of Hiroshima. Figures illustrative',
 cam:path([[4,6.6,36],[9,5.6,37]],[[.5,4.2,0],[6.2,3.7,0]],[36,36]),
 f(s){hallState(s,'people');lab('37 PEOPLE WORKING HERE',[960,150],{t:.1,big:92,pin:false,out:2.3,sub:'just before 8:15'});lab('8 GOT OUT',[1640,440],{c:'#ffd23f',t:2.4,big:100,pin:false,pl:1})}},
{id:'one',a:79.73,b:82.95,tag:'REAL HISTORY',w:'hall',sh:[0,0,32],live:1,src:'City of Hiroshima. Figure illustrative',
 cam:path([[14.5,3.4,24],[15.8,2.5,15.5]],[[16.2,2.2,4],[16.6,1.6,4.6]],[36,34]),
 f(s){hallState(s,'left');lab('1 REPORTED TO SURVIVE',[960,150],{t:.6,big:92,pin:false,sub:'in the long run'})}},
{id:'base',a:82.95,b:86.481,tag:'REAL HISTORY',w:'hall',sh:[0,0,32],live:1,src:'City of Hiroshima. Figure illustrative',
 cam:path([[-1.5,1.4,24],[-4.8,-1.2,11],[-5.7,-1.9,5.6]],[[-3.5,.6,-1],[-6,-1.7,-2],[-6.8,-2.3,-3]],[36,38]),
 f(s){hallState(s,'base');lab('HE WAS IN THE BASEMENT',[960,150],{c:'#6fe3d6',t:.35,big:92,pin:false,sub:'just before 8:15'})}},
{id:'fires',a:86.481,b:89.75,tag:'REAL HISTORY',w:'old',m:'smoke',sh:[0,0,2400],src:'US Strategic Bombing Survey, 1946. Old city layout illustrative',
 cam:path([[-1100,420,1900],[-1700,900,3000]],[[0,30,0],[0,60,0]],[38,38]),
 f(s){U.front.value=9000;U.homes.value=2350;U.scorch.value=1;const k=lerp(.10,1,ss(.1,1.9,s));U.fire.value=k;flashL.intensity=1.1*k;FX.forEach((e,i)=>{const[x,z,a,b]=e.p,on=ss(a*.85,a*.85+.15,k);e.visible=on>.01;const fl=.8+.2*Math.sin(s*11+i*2.1);e.position.set(x,24+16*fl,z);e.scale.set((34+b*60)*on*lerp(.8,1.5,k),(60+b*120)*on*fl*lerp(.8,1.5,k),1);e.material.opacity=lerp(.6,.4,k)*on});
  HZ.forEach((e,i)=>{const[x,z,a]=e.p,o=ss(.35,1,k);e.visible=o>.01;e.position.set(x,70+a*60,z);e.scale.set(620+a*420,300+a*260+30*Math.sin(s*5+i),1);e.material.opacity=.17*o});
  SM.forEach((e,i)=>{const[x,z,a,b]=e.p;e.visible=true;const y=((s*.09+a)%1);e.position.set(x-y*260,120+y*900,z-y*260);e.scale.setScalar(260+y*620);e.material.opacity=.55*Math.sin(y*3.14)*ss(0,.6,k+.2)});
  lab('FIRES MERGED',[960,170],{c:'#ffb070',t:.3,big:100,pin:false,out:1.65});lab('INTO A FIRESTORM',[960,170],{c:'#ff8a4a',t:1.7,big:120,pin:false})}},
];
const setOp=(p,o)=>p.traverse(q=>{if(q.isMesh){if(!q.material.transparent){q.material.transparent=true;q.material.needsUpdate=true}q.material.opacity=o;q.castShadow=o>.6}});
// neighbouring wooden houses behind and beside the cutaway: standing before, flattened after
const ctx=[];{const r=rng(44),wa=['#8a7354','#a08a66','#75603f'],ro=['#5b5650','#66604f','#4e4a47'];for(let i=0;i<46;i++){const back=i<30,x=back?-66+(i%10)*14.5+(r()-.5)*3:(i%2?1:-1)*(33+r()*30),z=back?-25-(i/10|0)*13:-9+((i-30)>>1)*4.5-12,h=new T.Group(),w=10+r()*2,d=7.5,hh=3.4+(r()<.5?2.4:0);h.add(box(w,hh,d,mat(wa[i%3]),[0,hh/2,0]));for(const s of[-1,1])h.add(box(w+1.4,.25,d*.66,mat(ro[i%3]),[0,hh+1,s*d*.27],[s*.5,0,0]));h.position.set(x,.1,z);h.rotation.y=(r()-.5)*.2;h.f=.12+r()*.1;G.hall.add(h);ctx.push(h)}
  G.hall.add(box(260,.3,70,mat('#b39d78'),[0,-.1,-50.5]),box(70,.3,30,mat('#b39d78'),[-73,-.1,0]),box(70,.3,30,mat('#b39d78'),[73,-.1,0]))}
function hallState(s,m){const T1=m=='burn'?s:99,cr=ss(.45,.95,T1),fi=m=='burn'?ss(1.7,2.5,s)*(1-.25*ss(4,5,s)):m=='people'?0:0;const before=(m=='people'&&s<2.3)||m=='base';
  hc.roof.children.forEach(o=>{const[i,k]=o.u,c=before?0:cr,dd=(1-Math.abs(i-2.5)/3.2)*(1-Math.abs(k-1.3)/3.4);o.position.y=.2-c*dd*3.1;o.rotation.x=c*(k-1.4)*.16;o.rotation.z=-c*(i-2.5)*.13});
  fireL.forEach((l,i)=>l.intensity=fi*(60+18*Math.sin(s*13+i*2)));lampB.intensity=m=='base'?34:m=='burn'?26*ss(3,3.5,s)+8:14;
  flames.forEach(e=>{const i=e.i,f=i%3,x=-10.6+((i*7.3)%21.2),fl=.75+.25*Math.sin(s*12+i*1.7);e.visible=fi>.02;e.position.set(x,f*4.1+1+fl*.5,-5.5+(i*3.1)%8);e.scale.set(2.4*fi,3.2*fi*fl,1);e.material.opacity=.5*fi});
  const ch=before?0:(m=='burn'?ss(2,4,s)*.75:.75);hc.traverse(o=>{if(o.isMesh){if(!o.b0){o.material=o.material.clone();o.b0=o.material.color.clone()}o.material.color.copy(o.b0).lerp(greyD,ch*.8)}});
  const after=(m=='people'&&s>2.3)||m=='left',k=m=='left'?1.24+s:s-2.3;ctx.forEach(h=>{h.scale.y=before?1:m=='burn'?lerp(1,h.f,cr):h.f});
  const slow=(p,x,z,w,o)=>{p.visible=o>.02;setOp(p,o);dust(p,.55);p.position.set(x+k*.75,.16,z);p.rotation.set(.2+.04*Math.sin(w*1.3),Math.PI/2,0);p.walk(w);p.L[1].rotation.x*=.35;p.L[3].rotation.x*=.35};
  F37.forEach((p,i)=>{p.visible=before;if(before){setOp(p,1);dust(p,0);p.position.copy(p.home);p.ry??=[.4,2.7,-.9,3.4,1.5,-2.2][i%6]+p.rotation.y*.3;p.rotation.set(0,p.ry+.18*Math.sin(s*1.1+i*2.4),0);p.walk(0);const w=i%3;p.L[1].rotation.x=w==0?-1.15+.12*Math.sin(s*3+i):w==1?-.35:.05;p.L[3].rotation.x=w==0?-1.05+.12*Math.sin(s*3.6+i):w==1?-1.5+.2*Math.sin(s*2.2+i):.05;if(w==2)p.position.x+=.25*Math.sin(s*.8+i)}
    else if(after&&p.out)slow(p,14.6+p.oi*1.25,6.8-(p.oi%3)*1.5,p.oi*1.3+s*2.7,m=='left'?1-ss(.9,2.1,s):1)});
  RS.forEach((e,i)=>{e.visible=after||m=='burn'&&s>2.2;const y=(s*.07+e.p[2])%1;e.position.set(e.p[0]-y*7,1+e.p[3]*6+y*17,e.p[1]);e.scale.setScalar(5+y*13);e.material.opacity=.5*Math.sin(y*3.14)});
  man.visible=m!='burn';if(after){slow(man,13.3,6.2,s*2.7+.6,1);man.L[1].rotation.x=man.L[3].rotation.x=-1.25}
  else{setOp(man,1);dust(man,0);man.position.set(-6.9,-4.1,-2.6);man.rotation.set(0,.9-.75*ss(.6,1.8,s),0);man.walk(0);man.L[1].rotation.x=man.L[3].rotation.x=-1.25-.12*Math.sin(s*1.6)}}
const dustC=new T.Color('#8d8375'),dust=(p,k)=>p.traverse(o=>{if(o.isMesh){o.c0??=o.material.color.clone();o.material.color.copy(o.c0).lerp(dustC,k)}});
const RS=[];{const r=rng(12);for(let i=0;i<26;i++){const e=K.sprite(smokeT,8,{blending:T.NormalBlending});e.p=[-13+r()*27,-7+r()*9,r(),r()];G.hall.add(e);RS.push(e)}}
const greyD=new T.Color('#2b2622');

let last=null,frozen=null;
window.renderAt=t=>{const s=S.find(x=>t>=x.a&&t<x.b)||S[S.length-1],st=t-s.a,u=(s.io||(x=>io(x/(s.b-s.a))))(st);
  LB=[];B.visible=false;U.front.value=-1;U.homes.value=1670;U.fire.value=0;U.t.value=t;U.lit.value=.18;flashL.intensity=0;for(const o of[rHome,rWin,rScan,rScan2,rA,rB,b1,b2,vLine,hLine,dG,dH,...FX,...SM,...HZ])o.visible=false;
  const old=s.w=='old'||s.w=='hall';mood(s.m||(s.w=='under'?'now':s.w=='hall'?'hall':old?'old':'now'));show(s.w,s.ex||'');if(cityO)cityO.visible=true;
  crates.visible=crMan.visible=s.id=='yield';clock.visible=s.id=='first';siren.visible=s.id=='alert';sky.position.copy(cam.position);
  s.cam(u);sky.position.set(0,0,0);s.f(st);cam.near=s.w=='street'||s.w=='under'||s.w=='hall'||s.live||s.id=='tram'||s.id=='first'||s.id=='alert'?.5:12;cam.updateProjectionMatrix();
  if(last!==s.id||s.live){shad(...s.sh);const keep=[U.front.value,U.fire.value];R.shadowMap.autoUpdate=false;R.shadowMap.needsUpdate=true;last=s.id}
  if(s.id=='tram'||s.id=='lead')R.shadowMap.needsUpdate=true;
  const fl=(a,p=1)=>{const d=t-a;return d<0?0:d<.05?1:Math.exp(-(d-.05)*3.4)*p};$('white').style.opacity=Math.max(fl(4.09),fl(50.27))*(t<49?1:1);if(t<4.09||(t>10&&t<50.27))$('white').style.opacity=0;
  R.render(scene,cam);hud(s,st);return s.id};
{const gl=R.getContext();R.domElement.addEventListener('webglcontextlost',()=>{window.lost=1;console.log('CONTEXT LOST')});scene.traverse(o=>{for(const m of[].concat(o.material||[]))if(m.map){R.initTexture(m.map);gl.finish()}})}
window.shots=S.map(s=>[s.id,s.a,s.b,s.w]);window.renderAt(+(q.get('t')||0));window.ready=true;
