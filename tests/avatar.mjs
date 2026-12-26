// Wajah dari swafoto: buat, simpan, muat ulang, hapus, dan foto tanpa wajah.
// Swafoto uji adalah render avatar Rocketbox, bukan orang sungguhan.
import path from 'node:path';import {run,must,FOTO,ROOT} from './harness.mjs';
const hp=process.argv.includes('--hp');
await run(async(p,{ready,shot})=>{
 const lihat=async()=>{await p.click('#look');await p.waitForTimeout(500)};
 await lihat();await p.click('#model [data-f="saya"]');await p.setInputFiles('#fileM',path.join(FOTO,'swafoto-pria.jpg'));await p.waitForSelector('#mok',{timeout:400000});await shot('avatar-1-hasil');await p.click('#mok');await p.waitForFunction(()=>!document.querySelector('#dlg').open,null,{timeout:120000});await p.waitForTimeout(1500);
 must(await p.evaluate(()=>!!app.me.m),'avatar dari swafoto tersimpan');
 await p.reload();await ready();await p.waitForFunction(()=>app.me.m&&app.stage.hd?.me,null,{timeout:120000});await p.waitForTimeout(1500);await shot('avatar-2-muat-ulang');must(true,'avatar kembali setelah muat ulang');
 await lihat();await p.click('#model [data-a="del"]');await p.click('#mdl');await p.waitForFunction(()=>!app.stage.hd?.me,null,{timeout:60000});must(await p.evaluate(()=>app.S.face.m!=='saya'),'avatar terhapus');
 await p.click('#model [data-f="saya"]');await p.setInputFiles('#fileM',path.join(ROOT,'t/b-01.webp'));await p.waitForSelector('#mre',{timeout:240000});must((await p.textContent('#dlg p')).length>10,'foto tanpa wajah ditolak dengan penjelasan');
},hp?{w:390,h:844,mobile:true}:{w:1200,h:850});
