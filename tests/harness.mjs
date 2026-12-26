// Menjalankan app dari folder repo di Chrome headless.
// CHROME: letak Chrome/Chromium. HASIL: folder tangkapan layar (bawaan tests/hasil).
import {chromium} from 'playwright-core';import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
export const TESTS=path.dirname(fileURLToPath(import.meta.url)),ROOT=path.dirname(TESTS),FOTO=path.join(TESTS,'foto'),OUT=process.env.HASIL||path.join(TESTS,'hasil');
const mt={'.html':'text/html','.js':'text/javascript','.json':'application/json','.webp':'image/webp','.woff2':'font/woff2'};
const exe=process.env.CHROME||['/usr/bin/google-chrome','/usr/bin/chromium','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(f=>fs.existsSync(f));
export async function run(fn,{w=1440,h=900,mobile=false,theme='light'}={}){
 fs.mkdirSync(OUT,{recursive:true});
 const sv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),p=path.join(ROOT,u==='/'?'index.html':u);if(!p.startsWith(ROOT)){r.writeHead(403);r.end();return}fs.readFile(p,(e,b)=>{r.writeHead(e?404:200,{'content-type':mt[path.extname(p)]||'application/octet-stream'});r.end(e?'':b)})}).listen(0);
 const b=await chromium.launch({executablePath:exe,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const errs=[];
 try{const cx=await b.newContext({viewport:{width:w,height:h},hasTouch:mobile,isMobile:mobile,colorScheme:theme,deviceScaleFactor:1}),p=await cx.newPage();
  p.on('pageerror',e=>{errs.push(e.message);console.log('GALAT',e.message)});p.on('response',r=>{if(r.status()>=400&&!r.url().endsWith('favicon.ico')){errs.push(r.status()+' '+r.url());console.log('GALAT',r.status(),r.url())}});
  const ready=()=>p.waitForFunction(()=>document.querySelector('#load')?.classList.contains('off'),null,{timeout:180000});
  await p.goto(`http://localhost:${sv.address().port}/?test`);await ready();
  await fn(p,{cx,ready,shot:n=>p.screenshot({path:path.join(OUT,n+'.jpg'),type:'jpeg',quality:86})})
 }finally{await b.close();sv.close()}
 if(errs.length)throw new Error(errs.length+' galat di halaman')}
export const must=(ok,t)=>{if(!ok)throw new Error('GAGAL: '+t);console.log('ok',t)};
