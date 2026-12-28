// Opens the sealed render page. Scene code runs only in there: no network, no keys, no files beyond the four folders served.
import http from 'http';import fs from 'fs';import path from 'path';import puppeteer from 'puppeteer-core';
export const here=import.meta.dirname,FPS=60;
const type={'.js':'text/javascript','.html':'text/html','.ttf':'font/ttf','.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.css':'text/css'},roots={nm:path.join(here,'node_modules'),tex:path.join(here,'../public/textures')};
const files=new Set(['index.html','engine.js','kit.js','props.js']),dirs=/^(data|pack|scenes)\//;
export async function open(ep,{worlds=[],list=false,t=0,lo=false}={}){
  const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]).slice(1);const top=u.split('/')[0],f=roots[top]?path.join(roots[top],u.slice(top.length+1)):files.has(u)||dirs.test(u)?path.join(here,u):null;
    if(!f||u.includes('..')||!fs.existsSync(f)||!fs.statSync(f).isFile()){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':type[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');
  await new Promise(r=>srv.on('listening',r));const env=Object.fromEntries(['PATH','Path','HOME','TEMP','TMP','TMPDIR','SystemRoot','SYSTEMROOT','USERPROFILE','LOCALAPPDATA','LANG','DISPLAY'].filter(k=>process.env[k]).map(k=>[k,process.env[k]]));
  const b=await puppeteer.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',headless:true,env,timeout:90000,protocolTimeout:300000,args:['--no-sandbox','--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-watchdog','--hide-scrollbars','--mute-audio','--js-flags=--max-old-space-size=8192']});
  const errors=[],p=await b.newPage(),close=async()=>{await b.close().catch(()=>{});srv.close()};await p.setViewport({width:1920,height:1080});p.on('pageerror',e=>errors.push(String(e.stack||e.message).slice(0,600)));p.on('console',m=>{const t=m.text();if(/CONTEXT LOST|Shader Error|THREE\.WebGLProgram|Failed to load|Refused to/.test(t))errors.push(t.slice(0,300))});
  await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?ep=${ep}&t=${t}${list?'&list':`&w=${worlds.join(',')}`}${lo?'&lo':''}`);
  let up=false;try{await Promise.race([p.waitForFunction('window.ready===true',{timeout:240000}),(async()=>{while(!up){await new Promise(r=>setTimeout(r,250));if(!up&&errors.some(e=>!/Failed to load|THREE/.test(e))&&!(await p.evaluate(()=>window.ready).catch(()=>1)))throw Error('page')}})()])}catch(e){await close();throw Error('The page did not start.\n'+errors.join('\n')+(errors.length?'':'\n'+e.message))}finally{up=true}
  return{p,errors,close}}
export async function shots(ep){const o=await open(ep,{list:true});const s=await o.p.evaluate(()=>window.shots);await o.close();return s}
