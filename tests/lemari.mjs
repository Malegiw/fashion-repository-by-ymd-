// Unggah pakaian dari foto, simpan outfit, muat ulang, ubah, hapus.
import path from 'node:path';import {run,must,FOTO} from './harness.mjs';
await run(async(p,{ready,shot})=>{
 const cut=s=>p.waitForFunction(s=>app.ed?.S[s].lm&&!document.querySelector('.busy'),s,{timeout:240000}),done=()=>p.waitForFunction(()=>!app.ed,null,{timeout:120000}),n0=await p.evaluate(()=>app.store.items.size);
 await p.click('#add');await p.waitForTimeout(700);await p.setInputFiles('#file',path.join(FOTO,'kaos.jpg'));await cut('f');await p.waitForTimeout(2000);await p.fill('#en','Kaos uji');await shot('lemari-1-foto');await p.click('#esv');await done();await p.waitForTimeout(2000);
 must(await p.evaluate(n=>app.store.items.size===n+1,n0),'pakaian dari foto tersimpan');
 await p.evaluate(()=>document.querySelector('[data-a=keep]').click());await p.waitForTimeout(500);await p.evaluate(()=>document.querySelector('#of').requestSubmit());await p.waitForFunction(()=>app.store.outfits.size===1,null,{timeout:180000});must(true,'outfit tersimpan');
 await p.reload();await ready();await p.waitForTimeout(4000);await shot('lemari-2-muat-ulang');
 must(await p.evaluate(n=>app.store.items.size===n+1&&app.store.outfits.size===1,n0),'pakaian dan outfit kembali setelah muat ulang');
 await p.click('#nav [data-v=lemari]');await p.waitForTimeout(1000);await p.fill('#q','uji');await p.waitForTimeout(800);await p.click('#grid [data-a=info]');await p.waitForTimeout(700);await p.evaluate(()=>app.stage.pause(true));await p.click('#dd');await p.waitForTimeout(200);await p.click('#dd');await p.waitForTimeout(1500);
 must(await p.evaluate(n=>app.store.items.size===n,n0),'pakaian terhapus');
},{w:1280,h:820});
