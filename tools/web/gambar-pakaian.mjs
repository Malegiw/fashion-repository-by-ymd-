// Render gambar pakaian contoh untuk roda: node tools/web/gambar-pakaian.mjs [id ...]
// Hasil t/<id>-<m|f>.webp dan t/ukuran.json (kotak tiap gambar dalam satuan model).
import {run,ROOT} from '../../tests/harness.mjs';import fs from 'node:fs';
const only=process.argv.slice(2),KE=`${ROOT}/t/ukuran.json`,uk=fs.existsSync(KE)?JSON.parse(fs.readFileSync(KE,'utf8')):{};
await run(async p=>{
 await p.evaluate(async()=>{const c=document.createElement('canvas');c.style.cssText='position:fixed;inset:0;width:600px;height:600px;z-index:99';document.body.append(c);window.D=await import('/js/data.js');window.PG=new(await import('/js/tiga.js')).Panggung(c,{diam:true})});
 const L=await p.evaluate(()=>D.STARTER.flatMap(i=>(i.g==='u'?['m','f']:[i.g]).map(g=>[i.id,g])));
 for(const[id,g]of L){if(only.length&&!only.includes(id))continue;
  const r=await p.evaluate(async([id,g])=>{const i=D.STARTER.find(x=>x.id===id),k=D.rodaOf(i);await PG.setelan({[k]:i},g);const{c,kotak}=PG.potret({ppu:520,n:96});return{u:c.toDataURL('image/webp',.86),kotak,tpl:D.tplOf(i)}},[id,g]);
  fs.writeFileSync(`${ROOT}/t/${id}-${g}.webp`,Buffer.from(r.u.split(',')[1],'base64'));uk[`${id}-${g}`]=r.kotak;uk[`${r.tpl}_${g}`]=r.kotak;console.log(id,g,r.kotak.join(' '),(r.u.length*.75/1024|0)+' KB')}
},{w:900,h:700});
fs.writeFileSync(KE,JSON.stringify(Object.fromEntries(Object.entries(uk).sort(([a],[b])=>a<b?-1:1))));
