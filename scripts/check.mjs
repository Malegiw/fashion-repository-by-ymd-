// Cek cepat sebelum deploy: sintaks semua modul, berkas pakaian lengkap,
// catatan lisensi masih ada, dan tidak ada jalur komputer pribadi atau kunci yang ikut masuk.
import {readFileSync,readdirSync,existsSync,statSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {gunzipSync} from 'node:zlib';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url))),at=(...p)=>path.join(root,...p),fail=t=>{throw new Error(t)};

const html=readFileSync(at('index.html'),'utf8');
for(const need of['<!doctype html>','<title>fashion repository by ymd</title>','"three":"./lib/three.module.min.js"'])if(!html.toLowerCase().includes(need))fail(`index.html kehilangan: ${need}`);

const mods=readdirSync(at('js')).filter(f=>f.endsWith('.js'));
for(const f of mods){const s=readFileSync(at('js',f),'utf8');execFileSync(process.execPath,['--input-type=module','--check'],{input:s});
 for(const m of s.matchAll(/(?:from|import)\s*\(?\s*['"](\.\/[^'"]+)['"]/g))if(!existsSync(at('js',m[1])))fail(`js/${f} mengimpor ${m[1]} yang tidak ada`)}

// tiap pakaian contoh punya gambar dan ukuran untuk pria dan/atau wanita, tiap kategori punya model dan kerutan
const{STARTER,CATS,tplOf}=await import(at('js/data.js')),uk=JSON.parse(readFileSync(at('t/ukuran.json'),'utf8')),model=new Set;
for(const i of STARTER)for(const g of i.g==='u'?['m','f']:[i.g]){if(!existsSync(at('t',`${i.id}-${g}.webp`))||uk[`${i.id}-${g}`]?.length!==4)fail(`gambar t/${i.id}-${g} tidak lengkap`);model.add(`${tplOf(i)}_${g}`)}
for(const c of CATS)for(const g of c.g)model.add(`${c.tpl}_${g}`);
for(const n of model){if(uk[n]?.length!==4)fail(`ukuran ${n} tidak ada di t/ukuran.json`);if(!existsSync(at('w',n+'.webp')))fail(`w/${n}.webp tidak ada`);
 // foto baju dilengkungkan mengikuti garis tepi pola, jadi tiap pakaian harus punya garis itu
 const b=gunzipSync(Buffer.from(JSON.parse(readFileSync(at('m',n+'.json'),'utf8')).z,'base64')),h=JSON.parse(b.subarray(4,4+b.readUInt32LE(0)).toString());if(!h.outline?.length||h.outline[0].length<20||!Object.keys(h.lm||{}).length)fail(`m/${n} tidak punya garis tepi pola`)}
for(const f of readdirSync(at('m')))if(!model.has(f.replace('.json','')))fail(`m/${f} tidak dipakai kategori mana pun`);

const notice=readFileSync(at('THIRD_PARTY.md'),'utf8');
for(const n of['three.js','TensorFlow.js','MakeHuman','Archivo','U²-Net','Damir Sokolovsky'])if(!notice.includes(n))fail(`THIRD_PARTY.md kehilangan: ${n}`);
for(const f of['three-MIT','Apache-2.0','archivo-OFL-1.1','makehuman-CC0-1.0'])if(!existsSync(at('licenses',f+'.txt')))fail(`licenses/${f}.txt tidak ada`);

let bytes=0,files=0;const skip=new Set(['.git','node_modules','_site','.ref','.work','hasil','__pycache__']);
(function walk(d){for(const f of readdirSync(d)){if(skip.has(f))continue;const p=path.join(d,f),s=statSync(p);if(s.isDirectory()){walk(p);continue}files++;bytes+=s.size;if(s.size>50e6)fail(`${f} lebih dari 50 MB`);
 if(/\.(js|mjs|py|sh|html|md|yml)$/.test(f)&&!p.includes('/lib/')){const t=readFileSync(p,'utf8');if(/\/(?:home|Users)\/[a-z]\w+\/|gh[pousr]_[A-Za-z0-9]{20}|sk-ant-[\w-]{10}/.test(t))fail(`${path.relative(root,p)} memuat jalur pribadi atau kunci`)}}})(root);
console.log(`ok: ${mods.length} modul, ${STARTER.length} pakaian contoh, ${model.size} model, ${files} berkas, ${(bytes/1e6).toFixed(1)} MB`);
