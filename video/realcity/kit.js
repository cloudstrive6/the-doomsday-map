// Real City Diorama kit: real footprints, heights, rivers, terrain. Units: metres. x east, z south, y up. Origin: hypocentre.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
export {T};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ss=(a,b,t)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)};
export const eo=x=>1-Math.pow(1-clamp(x),3);
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.85,metalness:0,...o});
export const flat=(c,o={})=>new T.MeshBasicMaterial({color:c,...o});
export function mesh(g,m,p=[0,0,0],r=[0,0,0],sh=true){const o=new T.Mesh(g,m);o.position.set(...p);o.rotation.set(...r);o.castShadow=o.receiveShadow=sh;return o}
export const box=(w,h,d,m,p,r)=>mesh(new T.BoxGeometry(w,h,d),m,p,r);
export const cyl=(a,b,h,m,p,r,s=16)=>mesh(new T.CylinderGeometry(a,b,h,s),m,p,r);

// ---------- ground texture ----------
const poly=(g,rings,S)=>{g.beginPath();for(const r of rings){r.forEach((p,i)=>i?g.lineTo(S(p[0]),S(p[1])):g.moveTo(S(p[0]),S(p[1])));g.closePath()}g.fill('evenodd')};
const line=(g,l,S)=>{g.beginPath();l.forEach((p,i)=>i?g.lineTo(S(p[0]),S(p[1])):g.moveTo(S(p[0]),S(p[1])));g.stroke()};
export const PAL={now:{land:'#a9a698',green:'#6f8a5a',water:'#2b6f86',minor:'#c9c5b8',sec:'#dcd6c6',pri:'#ece4cf',mot:'#f2dfb4',rail:'#7f7a72',block:'#b6b1a2'},
  old:{old:true,land:'#a08a68',green:'#7d7a4c',water:'#4f6a68',minor:'#bba684',sec:'#c6b28f',pri:'#cdba98',mot:'#a08a68',rail:'#7a6a52',block:'#a08a68'}};
export function groundTex(D,half,px,pal,{roads=true,far=false}={}){
  const c=document.createElement('canvas');c.width=c.height=px;const g=c.getContext('2d'),k=px/(2*half),S=v=>(v+half)*k;
  g.fillStyle=pal.land;g.fillRect(0,0,px,px);
  if(!far){g.fillStyle=pal.green;for(const r of D.green)poly(g,r,S)}
  g.fillStyle=pal.water;for(const r of far?D.wwater:D.water)poly(g,r,S);
  if(roads){g.lineCap=g.lineJoin='round';const R=(L,w,col)=>{g.strokeStyle=col;g.lineWidth=Math.max(w*k,.7);for(const l of L)line(g,l,S)};
    if(!pal.old){R(D.roads.minor,6,pal.minor);R(D.roads.rail,7,pal.rail);R(D.roads.secondary,14,pal.sec);R(D.roads.primary,26,pal.pri);R(D.roads.motorway,20,pal.mot);
      if(k>1){R(D.roads.primary,1,'#fff8e4')}}
    else {R(D.roads.secondary,7,pal.sec);R(D.roads.primary,11,pal.pri)}
    g.strokeStyle=pal.pri;g.lineWidth=20*k;for(const l of D.roads.bridge)line(g,l,S)}
  const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;return {t,c,S,k,half,px}}

// ---------- terrain ----------
export async function loadDEM(base='data/'){const J=await(await fetch(base+'terrain.json')).json(),W=J.nx*256,H=J.ny*256,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});
  await Promise.all([...Array(J.nx*J.ny).keys()].map(async n=>{const i=n%J.nx,k=n/J.nx|0,b=await createImageBitmap(await(await fetch(`${base}t_${i}_${k}.png`)).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'});g.drawImage(b,i*256,k*256)}));
  const a=g.getImageData(0,0,W,H).data,at=(i,k)=>{const o=(clamp(k|0,0,H-1)*W+clamp(i|0,0,W-1))*4;return a[o]*256+a[o+1]+a[o+2]/256-32768};
  return(x,z)=>{const u=(x-J.nw[0])/(J.se[0]-J.nw[0])*W-.5,v=(z-J.nw[1])/(J.se[1]-J.nw[1])*H-.5,i=Math.floor(u),k=Math.floor(v),f=u-i,e=v-k;
    const h=lerp(lerp(at(i,k),at(i+1,k),f),lerp(at(i,k+1),at(i+1,k+1),f),e);return Math.max(0,h-14)*(h<14?0:ss(14,34,h)*.6+.4)}}
export function terrain(half,n,H,tex,drop=0,hole=0){const g=new T.PlaneGeometry(2*half,2*half,n,n);g.rotateX(-Math.PI/2);const p=g.attributes.position;
  for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),inn=hole&&Math.max(Math.abs(x),Math.abs(z))<hole;p.setY(i,inn?-40:H(x,z)-drop)}
  g.computeVertexNormals();return g}

// ---------- shared shader: blast front, facade windows ----------
export const U={front:{value:-1},homes:{value:1670},scorch:{value:0},lit:{value:0},t:{value:0},win:{value:1},hot:{value:0},fire:{value:0}};
export function cityMat(color,{windows=true,old=false}={}){const m=new T.MeshStandardMaterial({color,roughness:.86,vertexColors:true});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
    s.vertexShader='attribute vec4 ctr;uniform float front,homes;varying vec3 vW;flat varying vec4 vC;varying vec3 vN2;varying float vHit;\n'+s.vertexShader
     .replace('#include <begin_vertex>',`vec3 transformed=position;float d0=length(ctr.xy);vC=ctr;vN2=normal;
       float hit=smoothstep(0.,160.,front-d0)*step(d0,homes);vHit=hit;
       float weak=${old?'step(ctr.z,11.)':'step(ctr.z,9.5)'};
       transformed.y=mix(transformed.y,ctr.w+(transformed.y-ctr.w)*(.14+.12*fract(ctr.x*.37)),hit*weak);
       transformed.xz+=normalize(ctr.xy+.01)*hit*weak*(position.y-ctr.w)*.7;
       vW=vec3(transformed.x,position.y-ctr.w,transformed.z);`);
    s.fragmentShader='uniform float scorch,lit,t,win,fire;varying vec3 vW;flat varying vec4 vC;varying vec3 vN2;varying float vHit;\n'+s.fragmentShader
     .replace('#include <color_fragment>',`#include <color_fragment>
       float glowW=0.;${windows?`
       if(abs(vN2.y)<.5&&win>.5){float u=dot(vW.xz,vec2(vN2.z,-vN2.x));vec2 q=vec2(u/3.4,vW.y/3.5);vec2 fw=fwidth(q);float a=1.-smoothstep(.35,1.1,max(fw.x,fw.y));
         vec2 f=fract(q);float w=smoothstep(.16,.22,f.x)*smoothstep(.84,.78,f.x)*smoothstep(.28,.34,f.y)*smoothstep(.86,.8,f.y);
         float id=fract(sin(dot(floor(q)+floor(vC.xy),vec2(12.9,78.2)))*43758.5);w*=step(.5,vW.y);
         diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.16,.23,.29),vec3(.34,.45,.52),id),mix(.32,w,a)*.8);
         glowW=w*a*step(id,lit*.75);}`:''}
       diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.11,.095,.085),vHit*scorch*.9);`)
     .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       totalEmissiveRadiance+=vec3(1.,.72,.36)*glowW*1.1*(1.-vHit);
       float fr=fract(sin(dot(floor(vC.xy),vec2(3.1,7.7)))*999.);float on=smoothstep(fr*.9,fr*.9+.12,fire)*step(length(vC.xy),2150.)*step(fract(fr*7.3),.34);
       totalEmissiveRadiance+=vec3(1.,.27,.04)*on*.22*(.5+.4*sin(t*9.+fr*40.))*smoothstep(-2.,9.,vW.y+3.)*1.5;`)};
  return m}
// depth material twin so shadows flatten with the houses is skipped: shadows are frozen before the blast.

export function buildings(D,H,{max=6600,keep=()=>true,seed=3}={}){const r=rng(seed),geos=[];
  const C1=['#d8d2c4','#c9c3b6','#bfc3c4','#e2dccd','#b3aca0','#cdbfa9','#a9b0b3','#d9cdb8'].map(c=>new T.Color(c));
  let pos=[],nor=[],col=[],ctr=[];
  for(const [rings,h0] of D.b)for(const R0 of rings){if(R0.length<4)continue;let R=R0.slice(0,-1),cx=0,cz=0,ar=0;
    for(let i=0;i<R.length;i++){const a=R[i],b=R[(i+1)%R.length];ar+=a[0]*b[1]-b[0]*a[1];cx+=a[0];cz+=a[1]}cx/=R.length;cz/=R.length;ar/=2;
    if(Math.max(Math.abs(cx),Math.abs(cz))>max||Math.abs(ar)<14||!keep(cx,cz))continue;{const q=Math.hypot(cx,cz),A=Math.abs(ar);if((q>1500&&A<45)||(q>2400&&A<95)||(q>3600&&A<210)||(q>5000&&A<420))continue}
    if(ar<0){continue} // inner ring or reversed: skip holes
    // OpenMapTiles gives 5 m when the height is unknown: vary those by footprint so blocks do not look like a slab
    let h=h0;if(h0<=5)h=ar>900?9+r()*7:ar>260?7+r()*9:5+r()*3.5;const y=H(cx,cz),c=C1[r()*C1.length|0],k=.9+r()*.16;
    const V=R.map(p=>new T.Vector2(p[0],p[1])),tri=T.ShapeUtils.triangulateShape(V,[]);
    const push=(x,yy,z,n,f)=>{pos.push(x,yy,z);nor.push(...n);col.push(c.r*k*f,c.g*k*f,c.b*k*f);ctr.push(cx,cz,h,y)};
    for(const t of tri){const A=V[t[0]],B=V[t[1]],E=V[t[2]],cr=(B.x-A.x)*(E.y-A.y)-(B.y-A.y)*(E.x-A.x);for(const q of cr>0?[t[0],t[2],t[1]]:t)push(V[q].x,y+h,V[q].y,[0,1,0],1.03)}
    for(let i=0;i<R.length;i++){const a=R[i],b=R[(i+1)%R.length],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.2)continue;const n=[dz/l,0,-dx/l];
      push(a[0],y-2,a[1],n,.94);push(a[0],y+h,a[1],n,.94);push(b[0],y+h,b[1],n,.94);push(a[0],y-2,a[1],n,.94);push(b[0],y+h,b[1],n,.94);push(b[0],y-2,b[1],n,.94)}
  }
  const g=new T.BufferGeometry;for(const[n,a,s]of[['position',pos,3],['normal',nor,3],['color',col,3],['ctr',ctr,4]])g.setAttribute(n,new T.Float32BufferAttribute(a,s));return g}

// 1945: low wooden houses on land, rows with lanes, tiled roofs. Layout is illustrative.
export function oldCity(G,H,{R=2700,seed=11,gap=()=>false,skip=()=>false}={}){const r=rng(seed),img=G.c.getContext('2d').getImageData(0,0,G.px,G.px).data,wet=(x,z)=>{const i=(G.S(x)|0),k=(G.S(z)|0),o=(k*G.px+i)*4;return img[o+2]>img[o]+8};
  const pos=[],nor=[],col=[],ctr=[];const roof=['#5b5650','#66604f','#4e4a47','#6d6356'].map(c=>new T.Color(c)),wall=['#8a7354','#a08a66','#75603f','#b09a78'].map(c=>new T.Color(c));
  const quad=(P,n,c,m)=>{for(const i of[0,1,2,0,2,3]){pos.push(...P[i]);nor.push(...n);col.push(c.r,c.g,c.b);ctr.push(...m)}};
  // districts about 330 m wide, each with its own street direction, so it reads as a town and not as a grid
  const cells=[];for(let i=-9;i<=9;i++)for(let k=-9;k<=9;k++)cells.push([i*330+(r()-.5)*230,k*330+(r()-.5)*230,(r()-.5)*.95]);let n=0;
  for(const[ox,oz,an]of cells){if(Math.hypot(ox,oz)>R+300)continue;const ca=Math.cos(an),sa=Math.sin(an),lu=5+(r()*3|0),lv=4+(r()*3|0);
  for(let i=-17;i<=17;i++)for(let k=-23;k<=23;k++){if((i%lu==0&&r()<.8)||(k%lv==0&&r()<.72))continue;const jx=i*15.2+(r()-.5)*3.4,jz=k*11.2+(r()-.5)*2.6,x=ox+jx*ca-jz*sa,z=oz+jx*sa+jz*ca,d=Math.hypot(x,z);if(d>R)continue;const me=(x-ox)**2+(z-oz)**2;if(cells.some(c=>c[0]!==ox&&(x-c[0])**2+(z-c[1])**2<me))continue;if(wet(x,z)||wet(x+10,z)||wet(x-10,z)||wet(x,z+9)||wet(x,z-9)||gap(x,z)||r()<.05)continue;
    const y=H(x,z);if(y>10)continue;const w=(5.2+r()*1.7),dp=(3.7+r()*1),h=r()<.55?5.6+r():3.3+r()*.6,rf=1.7+r()*.6,cR=roof[r()*4|0],cW=wall[r()*4|0],m=[x,z,h+rf,y];if(skip(x,z))continue;
    const P=(a,b,c)=>[x+a*ca-c*sa,y+b,z+a*sa+c*ca],N=(a,b,c)=>[a*ca-c*sa,b,a*sa+c*ca];
    quad([P(-w,-1,dp),P(w,-1,dp),P(w,h,dp),P(-w,h,dp)],N(0,0,1),cW,m);quad([P(w,-1,-dp),P(-w,-1,-dp),P(-w,h,-dp),P(w,h,-dp)],N(0,0,-1),cW,m);
    quad([P(w,-1,dp),P(w,-1,-dp),P(w,h,-dp),P(w,h,dp)],N(1,0,0),cW,m);quad([P(-w,-1,-dp),P(-w,-1,dp),P(-w,h,dp),P(-w,h,-dp)],N(-1,0,0),cW,m);
    const e=.8,L=Math.hypot(rf,dp+e);quad([P(-w-e,h-.3,dp+e),P(w+e,h-.3,dp+e),P(w+e*.4,h+rf,0),P(-w-e*.4,h+rf,0)],N(0,(dp+e)/L,rf/L),cR,m);quad([P(w+e,h-.3,-dp-e),P(-w-e,h-.3,-dp-e),P(-w-e*.4,h+rf,0),P(w+e*.4,h+rf,0)],N(0,(dp+e)/L,-rf/L),cR,m);
    n++}}
  const g=new T.BufferGeometry;for(const[k,a,s]of[['position',pos,3],['normal',nor,3],['color',col,3],['ctr',ctr,4]])g.setAttribute(k,new T.Float32BufferAttribute(a,s));g.userData.n=n;return g}

// ---------- props ----------
export function dome(){const g=new T.Group(),b=mat('#a3785c'),s=mat('#b9aa92'),ir=mat('#5a4a40',{metalness:.3});
  const wall=(w,h,d,x,z,m=b)=>{g.add(box(w,h,d,m,[x,h/2,z]))};
  wall(24,13,2,-2,9);wall(9,9,2,-17,-8);wall(14,6,2,6,-9);wall(2,11,16,-22,1);wall(2,8,12,16,2);wall(8,15,2,-8,-9,s);
  g.add(cyl(6.2,6.6,17,new T.MeshStandardMaterial({color:'#b0967a',roughness:.9,side:T.DoubleSide}),[0,8.5,0],undefined,20));
  for(let y=5;y<17;y+=4)for(let a=0;a<10;a++){const t=a/10*6.283;g.add(box(1.5,2.2,.8,mat('#3a332d'),[Math.sin(t)*6.35,y,Math.cos(t)*6.35],[0,t,0]))}
  for(let i=0;i<10;i++){const c=new T.EllipseCurve(0,0,6,7.5,0,Math.PI/2),p=c.getPoints(14).map(q=>new T.Vector3(q.x,17+q.y,0));const m=mesh(new T.TubeGeometry(new T.CatmullRomCurve3(p),14,.22,5),ir);m.rotation.y=i/10*6.283;g.add(m)}
  for(const[y,R]of[[17,6],[20.2,5.4],[22.6,3.9]]){g.add(mesh(new T.TorusGeometry(R,.2,5,30),ir,[0,y,0],[Math.PI/2,0,0]))}return g}
export function tram(){const g=new T.Group(),w=mat('#eef0ea',{roughness:.5}),gr=mat('#3f8f5c',{roughness:.5}),gl=mat('#22323b',{roughness:.2}),dk=mat('#2b2f33');
  for(const x of[-10.4,0,10.4]){g.add(box(9.6,2.7,2.5,w,[x,2,0]),box(9.7,.5,2.56,gr,[x,1.05,0]),box(9.1,1.05,2.58,gl,[x,2.35,0]),box(8,.35,1.8,dk,[x,3.55,0]),box(7.5,.7,2,dk,[x,.45,0]));for(let i=-3;i<=3;i++)g.add(box(.18,1.05,2.62,w,[x+i*1.35,2.35,0]))}
  for(const x of[-5.2,5.2])g.add(box(1,2.5,2.2,dk,[x,1.95,0]));for(const s of[-1,1])g.add(box(.12,1.2,2.1,gl,[s*15.26,2.35,0]),box(.14,.3,.55,flat(s>0?'#fff2c8':'#a3231c'),[s*15.27,1.35,.75]),box(.14,.3,.55,flat(s>0?'#fff2c8':'#a3231c'),[s*15.27,1.35,-.75]));
  g.add(box(.1,1.4,.1,dk,[1,4.4,0],[0,0,.5]),box(.1,1.2,.1,dk,[.9,5.2,0],[0,0,-.5]),box(.12,.1,1.7,dk,[.6,5.75,0]));return g}
const SK=['#c99a78','#a9785a','#d9b090'];
export function person({top='#46607a',leg='#2c323b',s=1,skin=0,grey=false,hair='#1d1916'}={}){const g=new T.Group(),m=c=>mat(grey?'#77736c':c);
  g.add(mesh(new T.CapsuleGeometry(.23,.42,4,10),m(top),[0,1.18,0]),mesh(new T.SphereGeometry(.16,14,10),m(SK[skin%3]),[0,1.74,0]),mesh(new T.SphereGeometry(.176,16,10,0,7,0,1.5),m(hair),[0,1.765,-.012],[-.62,0,0]));
  const L=[];for(const q of[-1,1]){const l=new T.Group();l.position.set(q*.11,.82,0);l.add(cyl(.09,.075,.8,m(leg),[0,-.4,0],undefined,8));g.add(l);L.push(l);const a=new T.Group();a.position.set(q*.29,1.42,0);a.add(cyl(.062,.055,.56,m(top),[0,-.28,0],undefined,8),mesh(new T.SphereGeometry(.06,8,6),m(SK[skin%3]),[0,-.6,0]));g.add(a);L.push(a)}
  g.scale.setScalar(s);g.L=L;g.walk=p=>{L[0].rotation.x=Math.sin(p)*.5;L[2].rotation.x=-Math.sin(p)*.5;L[1].rotation.x=-Math.sin(p)*.4;L[3].rotation.x=Math.sin(p)*.4};return g}

// ---------- blast ----------
export const radial=(stops,n=256)=>{const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),r=g.createRadialGradient(n/2,n/2,0,n/2,n/2,n/2);stops.forEach(([o,q])=>r.addColorStop(o,q));g.fillStyle=r;g.fillRect(0,0,n,n);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t};
export const sprite=(tex,s,o={})=>{const m=new T.Sprite(new T.SpriteMaterial({map:tex,transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false,toneMapped:false,...o}));m.scale.setScalar(s);return m};
export function burst(){const g=new T.Group();g.position.y=600;
  const core=mesh(new T.IcosahedronGeometry(1,5),new T.MeshBasicMaterial({color:'#fff',fog:false,toneMapped:false}),[0,0,0],undefined,false);
  const halo=sprite(radial([[0,'rgba(255,246,220,1)'],[.18,'rgba(255,205,120,.75)'],[.45,'rgba(255,130,40,.25)'],[1,'rgba(255,90,10,0)']]),1);
  const n=1150,r=rng(8),P=[...Array(n)].map((_,i)=>({a:r()*6.283,b:r(),c:r(),k:i<470?0:i<660?1:3}));
  const puff=new T.InstancedMesh(new T.IcosahedronGeometry(1,2),new T.MeshStandardMaterial({color:'#fff',roughness:1,fog:false}),n);puff.frustumCulled=false;puff.castShadow=false;
  const em=new Float32Array(n);puff.geometry.setAttribute('hot',new T.InstancedBufferAttribute(em,1));
  puff.material.onBeforeCompile=s=>{s.vertexShader='attribute float hot;varying float vH;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvH=hot;');s.fragmentShader='varying float vH;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=mix(vec3(.9,.16,.02),vec3(1.6,1.1,.55),vH)*vH;')};
  const shell=mesh(new T.SphereGeometry(1,48,24),new T.MeshBasicMaterial({color:'#eef6ff',transparent:true,opacity:.2,depthWrite:false,side:T.BackSide,fog:false}),[0,0,0],undefined,false);
  const dt=radial([[0,'rgba(205,184,154,.95)'],[.45,'rgba(188,166,136,.6)'],[1,'rgba(170,148,120,0)']],128),DS=[...Array(190)].map((_,i)=>{const s=sprite(dt,100,{blending:T.NormalBlending,fog:true,toneMapped:true,opacity:0});s.q=[r()*6.283,Math.sqrt(.12+.88*r()),r()];g.add(s);return s});g.add(core,halo,puff,shell);const M=new T.Matrix4,q=new T.Quaternion,v=new T.Vector3,s=new T.Vector3,col=new T.Color,A=new T.Color('#efe3d2'),B=new T.Color('#8f7c6c');
  // age: seconds since burst. fast: look time runs quicker than real for the cloud only, said on screen as SIMULATION
  g.set=(age,cl=age)=>{g.visible=age>=0;if(age<0)return;const R=180*eo(age/.35);const cool=ss(.5,2.6,age);core.scale.setScalar(Math.max(1,R*(1-ss(1.7,3.2,age)*.6)));core.material.color.setRGB(1.0,lerp(1,.62,cool),lerp(.94,.25,cool));core.visible=age<3.1;core.position.y=cl*42;
    halo.scale.setScalar(R*lerp(9,5,cool)+1);halo.material.opacity=lerp(1,.32,ss(.4,5,age));halo.position.y=cl*42;
    const fr=340*age+260*(1-Math.exp(-age*2.2));shell.scale.setScalar(Math.max(1,fr));shell.position.y=0;shell.material.opacity=.26*(1-ss(.4,3.2,age));shell.visible=age<3.2;
    const grow=eo((cl-.55)/4.2),rise=cl*52;const g0=Math.sqrt(Math.max(0,fr*fr-360000));DS.forEach(d=>{const[a,b,c]=d.q,R2=Math.min(1600,g0)*b;d.position.set(Math.cos(a)*R2,-590+c*70*ss(.6,3.5,age),Math.sin(a)*R2);d.scale.set((120+c*210)*ss(.9,2.6,age),(70+c*120)*ss(.9,2.6,age),1);d.material.opacity=.62*ss(.9,2,age)*(1-.35*ss(3,6,age))});
    for(let i=0;i<n;i++){const p=P[i];if(p.k==3){M.makeScale(0,0,0);puff.setMatrixAt(i,M);continue}let x,y,z,S,h;
      if(p.k==0){const th=p.b*6.283+cl*1.3,ma=230*grow+20,mi=(96+40*p.c)*grow+10;x=Math.cos(p.a)*(ma+Math.cos(th)*mi);z=Math.sin(p.a)*(ma+Math.cos(th)*mi);y=rise+Math.sin(th)*mi*.95+30*grow;S=(30+p.c*p.c*62)*grow;h=clamp(1-cl*.17-Math.max(0,Math.sin(th))*.25)}
      else if(p.k==1){const u=p.b;x=Math.cos(p.a)*(46+p.c*34)*(1+.7*Math.pow(1-u,3))*ss(.9,2.6,cl);z=Math.sin(p.a)*(46+p.c*34)*(1+.7*Math.pow(1-u,3))*ss(.9,2.6,cl);y=-600+u*(600+rise)*ss(.8,3.4,cl);S=(20+p.c*30)*ss(1,2.6,cl);h=clamp(.35-cl*.08)}
      else{const R2=Math.min(1560,Math.sqrt(Math.max(0,fr*fr-360000)))*(.62+.38*Math.sqrt(p.b*.999+.001));x=Math.cos(p.a*1.0+i)*R2;z=Math.sin(p.a+i)*R2;y=-600+6+p.c*46*ss(.8,3,cl);S=(13+34*p.c*p.c)*ss(1,2.4,cl);h=0}
      M.compose(v.set(x,y,z),q,s.setScalar(Math.max(.01,S)));puff.setMatrixAt(i,M);puff.setColorAt(i,p.k==2?col.set('#c2ae92').multiplyScalar(.7+.4*p.c):col.copy(A).lerp(B,p.c*.5));em[i]=h}
    puff.instanceMatrix.needsUpdate=true;puff.instanceColor.needsUpdate=true;puff.geometry.attributes.hot.needsUpdate=true;puff.visible=cl>1.0;return Math.sqrt(Math.max(0,fr*fr-360000))};
  g.puff=puff;return g}
export function ring(color,w=1){const m=new T.Mesh(new T.BufferGeometry,new T.MeshBasicMaterial({color,transparent:true,depthTest:true,depthWrite:false,side:T.DoubleSide,fog:false}));m.renderOrder=5;
  m.set=(r,th,y=16,op=1,wallH=0)=>{const n=160,p=[],ix=[];for(let i=0;i<=n;i++){const a=i/n*6.28319,c=Math.cos(a),s=Math.sin(a);p.push(c*(r-th),y,s*(r-th),c*(r+th),y+wallH,s*(r+th));if(i<n){const o=i*2;ix.push(o,o+1,o+2,o+1,o+3,o+2)}}m.geometry.dispose();m.geometry=new T.BufferGeometry;m.geometry.setAttribute('position',new T.Float32BufferAttribute(p,3));m.geometry.setIndex(ix);m.material.opacity=op;m.visible=op>.01&&r>1;return m};return m}
export {mergeGeometries};
