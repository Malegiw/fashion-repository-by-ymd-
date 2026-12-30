// Suasana, gerakan, efek 3D, ukuran tubuh, dan foto tempat: semuanya jalan, tersimpan, dan ukurannya tepat.
import path from 'node:path';import {run,must,FOTO} from './harness.mjs';
const hp=process.argv.includes('--hp');
await run(async(p,{ready,shot})=>{
 const err=[];p.on('console',m=>/shader|webgl/i.test(m.text())&&['error','warning'].includes(m.type())&&err.push(m.text().slice(0,200)));
 for(const k of['kamar','catwalk','kota','studio']){await p.evaluate(k=>app.place(k),k);await p.waitForTimeout(1500);must(await p.evaluate(k=>app.stage.env.name===k&&app.S.env===k,k),'suasana '+k);await shot('suasana-'+k)}
 await p.evaluate(()=>app.go('scene'));await p.click('#scene [data-p="kamar"]');await p.waitForFunction(()=>app.stage.env.name==='kamar',null,{timeout:60000});
 for(const m of['gaya','pinggang','langkah','jalan'])await p.click(`#sm [data-m="${m}"]`),await p.waitForTimeout(500);must(await p.evaluate(()=>app.stage.move==='jalan'&&app.stage.walk>=0),'gerakan jalan aktif');
 await p.evaluate(()=>document.querySelector('.fx').open=true);const n=await p.locator('#scene [data-fx]').count();must(n===11,'11 sakelar efek');for(let i=0;i<n;i++){await p.locator('#scene [data-fx]').nth(i).click();await p.waitForTimeout(150)}must(await p.evaluate(()=>Object.values(app.S.fx).every(v=>!v)),'semua efek bisa dimatikan');await shot('suasana-efek-mati');for(let i=0;i<n;i++)await p.locator('#scene [data-fx]').nth(i).click();
 // ukuran tubuh: angka di badan 3D harus sama dengan yang diisi
 await p.evaluate(()=>app.makeD());await p.fill('#mfh','168');await p.fill('#mfk','62');await p.click('#mfs');await p.waitForFunction(()=>!document.querySelector('#dlg').open&&document.querySelector('#mr'),null,{timeout:120000});
 const q=await p.evaluate(async()=>{const{cmOf}=await import('/js/measure.js'),s=app.stage,g=app.S.g,sh={...app.S.shape[g],cm:{perut:84,dada:98}};app.S.shape[g]=sh;await app.reshape();const t=s.tp[g],w=cmOf(g,sh),r=t.cm(s.W),b=s.bodyM,Q=16000;let top=0;for(let i=0;i<b.m.n;i++)top=Math.max(top,b.pos[3*i+1]/Q);const j=b.m.joints.head[1];return{beda:Math.max(...Object.keys(w).map(k=>Math.abs(w[k]-r[k]))),tinggi:(j+(top-j)*s.W.hd)*s.bs*100}});
 must(q.beda<.6,`ukuran cm tepat, selisih terbesar ${q.beda.toFixed(2)} cm`);must(Math.abs(q.tinggi-168)<1.5,`tinggi total ${q.tinggi.toFixed(1)} cm dari 168`);
 // foto tempat sendiri
 await p.evaluate(()=>app.go('scene'));await p.setInputFiles('#fileP',path.join(FOTO,'ruang.jpg'));await p.waitForFunction(()=>app.stage.env.name==='foto',null,{timeout:60000});await p.waitForFunction(()=>app.stage.env.photo?.img,null,{timeout:60000});await p.waitForTimeout(2500);await shot('suasana-foto');
 await p.reload();await ready();await p.waitForFunction(()=>app.stage.env.name==='foto'&&app.stage.W,null,{timeout:90000});must(await p.evaluate(()=>app.S.move==='jalan'&&app.S.shape[app.S.g].h===168),'suasana, gerakan, dan ukuran kembali setelah muat ulang');
 const u=await p.evaluate(async()=>{const c=await app.stage.photo({w:300,h:400,n:8});return[c.width,app.stage.env.on]});must(u[0]===300&&u[1],'foto studio di dalam suasana');must(!err.length,'tanpa galat shader '+(err[0]||''));
},hp?{w:390,h:844,mobile:true}:{w:1280,h:820});
