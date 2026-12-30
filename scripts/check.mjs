// Cek cepat sebelum deploy: sintaks semua modul, berkas model lengkap,
// catatan lisensi masih ada, dan tidak ada jalur komputer pribadi atau kunci yang ikut masuk.
import {readFileSync,readdirSync,existsSync,statSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {gunzipSync} from 'node:zlib';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url))),at=(...p)=>path.join(root,...p),fail=t=>{throw new Error(t)};

const html=readFileSync(at('index.html'),'utf8');
for(const need of['<!DOCTYPE html>','<title>Fashion Repository by YMD</title>','"three":"./lib/three.module.min.js"'])if(!html.toLowerCase().includes(need.toLowerCase()))fail(`index.html kehilangan: ${need}`);

const mods=readdirSync(at('js')).filter(f=>f.endsWith('.js'));
for(const f of mods){execFileSync(process.execPath,['--input-type=module','--check'],{input:readFileSync(at('js',f))});
 for(const m of readFileSync(at('js',f),'utf8').matchAll(/(?:from|import)\s*\(?\s*['"](\.\/[^'"]+)['"]/g))if(!existsSync(at('js',m[1]))&&!existsSync(at(m[1])))fail(`js/${f} mengimpor ${m[1]} yang tidak ada`)}

const{STARTER}=await import(at('js/data.js'));
const thumbs=new Set(readdirSync(at('t')).map(f=>f.replace(/\.\w+$/,'')));
for(const i of STARTER)if(!thumbs.has(i.id))fail(`gambar kecil t/${i.id} tidak ada`);
let json=0;for(const d of['m','h','s','face'])for(const f of readdirSync(at(d)).filter(f=>f.endsWith('.json'))){JSON.parse(readFileSync(at(d,f),'utf8'));json++}
for(const id of['m1','m2','m3','f1','f2','f3'])for(const s of['.webp','.json','_k.json','_t.webp'])if(!existsSync(at('h',id+s)))fail(`berkas kepala h/${id+s} tidak ada`);
for(const f of['m/body_m','m/body_f','m/gerak','h/gnm','h/mir'])if(!existsSync(at(f+'.json')))fail(`${f}.json tidak ada`);

for(const f of['kamar.json','kamar_lm.webp','catwalk.json','catwalk_lm.webp','kota.json','kota.webp','toko.webp','orang.webp','manekin.webp','sprite.webp','daun.webp',...['studio','kamar','catwalk','kota'].map(k=>`t_${k}.webp`),...['kayu','linen','karpet','batu','lantai'].flatMap(k=>[k+'.webp',k+'_n.webp']),'plester_n.webp'])if(!existsSync(at('s',f)))fail(`berkas suasana s/${f} tidak ada`);

// foto baju dilengkungkan mengikuti garis tepi pola, jadi tiap pakaian harus punya garis itu
for(const f of readdirSync(at('m')).filter(f=>/_[mf]\.json$/.test(f)&&!/^(body|s_)/.test(f))){const b=gunzipSync(Buffer.from(JSON.parse(readFileSync(at('m',f),'utf8')).z,'base64')),h=JSON.parse(b.subarray(4,4+b.readUInt32LE(0)).toString());if(!h.outline?.length||h.outline[0].length<20||!Object.keys(h.lm||{}).length)fail(`m/${f} tidak punya garis tepi pola`)}

const notice=readFileSync(at('THIRD_PARTY.md'),'utf8');
for(const n of['three.js','TensorFlow.js','Rocketbox','MakeHuman','Archivo','MediaPipe','GNM','U²-Net','Damir Sokolovsky'])if(!notice.includes(n))fail(`THIRD_PARTY.md kehilangan: ${n}`);
for(const f of['three-MIT','Apache-2.0','archivo-OFL-1.1','human-MIT','microsoft-rocketbox-MIT','makehuman-CC0-1.0'])if(!existsSync(at('licenses',f+'.txt')))fail(`licenses/${f}.txt tidak ada`);

let bytes=0,files=0;const skip=new Set(['.git','node_modules','_site','.ref','.work','hasil']);
(function walk(d){for(const f of readdirSync(d)){if(skip.has(f))continue;const p=path.join(d,f),s=statSync(p);if(s.isDirectory()){walk(p);continue}files++;bytes+=s.size;if(s.size>50e6)fail(`${f} lebih dari 50 MB`);
 if(/\.(js|mjs|py|sh|html|md|yml)$/.test(f)&&!p.includes('/lib/')){const t=readFileSync(p,'utf8');if(/\/(?:home|Users)\/[a-z]\w+\/|gh[pousr]_[A-Za-z0-9]{20}|sk-ant-[\w-]{10}/.test(t))fail(`${path.relative(root,p)} memuat jalur pribadi atau kunci`)}}})(root);
console.log(`ok: ${mods.length} modul, ${STARTER.length} pakaian contoh, ${json} model, ${files} berkas, ${(bytes/1e6).toFixed(1)} MB`);
