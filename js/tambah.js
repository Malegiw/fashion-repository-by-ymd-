// Tambah dan ubah pakaian dari foto: potong latar otomatis, rapikan dengan usapan, pilih roda dan kategori
import {CATS,CAT,LAMA,rodaOf,tplOf} from './data.js';
import {store} from './store.js';
import {namaWarna} from './warna.js';
import {$,$$,E,I,S,pesan,gagal,bunyi,foto3d,selesaiUbah} from './app.js';
import * as P from './photo.js';
import {cv,fillOut} from './tex.js';
import {model} from './tiga.js';
import {backTpl} from './fit.js';

const dlg=$('#dlg');let u=null,claude=null,tanya;
const salin=c=>{const o=cv(c.width,c.height);o.getContext('2d').drawImage(c,0,0);return o};
const pendek=c=>CAT[c].name.replace(/ \(.*/,'');

// o: {files} untuk pakaian baru, {lama} untuk mengubah
export async function buka({files,lama}={}){
 tanya??=(async()=>{try{claude=await self.claude?.use?.('sample')??null}catch{claude=null}})();
 const k=lama?rodaOf(lama):'atas';u={antre:[...(files||[])],ke:0,jml:files?.length||0,lama,d:lama?{...lama}:{cat:'kaos',g:S.g,name:''},alat:'hapus',sisi:'f',f:{},b:{},roda:k||'atas'};
 gambar();if(!dlg.open)dlg.showModal();
 if(lama&&k){sibuk('Membuka foto');const me=u;try{const p=await foto3d(lama);if(u!==me)return;if(p){u.f={cut:salin(p.front.cut),lm:lama.lm};if(p.back)u.b={cut:salin(p.back.cut),lm:lama.lmBack}}gambar()}catch(e){gagal(e);sibuk()}}
 else if(u.antre.length)berikut()}
const tutup=()=>{u=null;dlg.close()};dlg.addEventListener('close',()=>{u=null});
const berikut=async()=>{const f=u.antre.shift();if(!f)return;u.ke++;Object.assign(u,{f:{},b:{},sisi:'f',lama:null,d:{cat:u.d.cat,g:u.d.g,name:''}});await olah(f,'f')};
async function olah(f,sisi){const me=u,o=u[sisi]={};u.sisi=sisi;try{o.img=await P.readPhoto(f);if(u!==me)return;gambar();sibuk('Memotong latar foto');await potong(o,sisi,me)}catch(e){gagal(e);if(u===me){u[sisi]={};u.sisi='f';gambar()}}}
async function potong(o,sisi,me=u){const raw=o.raw||o.img,r=await P.mask(raw,CAT[u.d.cat].slot);if(u!==me||u[sisi]!==o)return;const t=P.trim(raw,r.mask,.05),x=t.x|0,y=t.y|0,w=t.w|0,h=t.h|0,c=s=>{const n=cv(w,h);n.getContext('2d').drawImage(s,-x,-y);return n};o.raw=raw;o.img=c(raw);o.mask=c(r.mask);o.cut=P.cut(o.img,o.mask);o.baru=true;if(sisi==='f'){const b=P.bbox(o.mask);u.d.color=P.mainColor(o.cut);if(!u.pasti)tebak(b)}gambar();if(r.how==='flood')pesan('Latar dipotong dengan cara sederhana. Rapikan dengan Hapus bila perlu.')}
// tebakan awal: dua kaki terpisah di bagian bawah berarti celana
function tebak(b){let n=0,m=0;for(let y=Math.round(b.y0+(b.y1-b.y0)*.72);y<b.y1-2;y++){let s=0,p=0;for(let x=b.x0;x<b.x1;x++){const v=b.M[y*b.w+x];if(v&&!p)s++;p=v}n+=s===2;m++}const t=(b.y1-b.y0)/(b.x1-b.x0);if(m&&n/m>.6&&t>1.05){u.roda='bawah';u.d.cat=t>1.55?'jeans':'pendek'}}
const sibuk=t=>{const k=$('#kerja');if(!k)return;$('.sb',k)?.remove();if(t)k.insertAdjacentHTML('beforeend',`<div class="sb">${E(t)}</div>`)};

function gambar(){const d=u.d,F=u.f,o=u[u.sisi],lamaKat=u.lama&&!CAT[d.cat],ada=F.img||F.cut||u.lama;
 const kepala=`<div class="dh"><h2>${u.lama?'Ubah pakaian':u.jml>1&&u.ke?`Foto ${u.ke} dari ${u.jml}`:'Tambah pakaian'}</h2><button type="button" class="sq" id="d-x" aria-label="Tutup">${I('x')}</button></div>`;
 if(!ada){dlg.innerHTML=kepala+`<div class="di"><div class="jt" id="jt" role="button" tabindex="0">${I('photo')}<b>Pilih foto pakaian</b><p>Gelar rata di lantai atau kasur, atau gantung, lalu foto lurus dari depan. Latarnya dipotong otomatis di perangkat ini. Bisa beberapa foto sekaligus.</p></div></div>`;const z=$('#jt');z.onclick=()=>$('#berkas').click();z.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();$('#berkas').click()}};z.ondragenter=()=>z.classList.add('atas');z.ondragleave=()=>z.classList.remove('atas');$('#d-x').onclick=tutup;return}
 if(lamaKat){kecilUrl(u.lama).then(s=>{const i=$('#kerja');if(i)i.innerHTML=`<img src="${E(s)}" alt="" style="max-width:90%;max-height:90%">`});dlg.innerHTML=kepala+`<div class="di"><div class="ld"><div id="kerja"></div></div><div class="ff"><p><b>${E(d.name)}</b><br>${E(LAMA[d.cat]||'Lainnya')}</p><p>Kategori ini tidak ikut diputar di roda. Fotonya tetap tersimpan sampai Anda menghapusnya.</p></div></div><div class="df"><p></p>${hapusB()}<button type="button" class="btn ut" id="d-b">Tutup</button></div>`;$('#d-x').onclick=$('#d-b').onclick=tutup;pasangHapus();return}
 const L=CATS.filter(c=>(c.slot==='celana')===(u.roda==='bawah')),wan=CAT[d.cat].g==='f',bk=u.sisi==='b';
 dlg.innerHTML=kepala+`<div class="di"><div class="ld"><div id="kerja" data-t="${u.alat}"></div><div class="alat">${o.mask||o.cut?`<div class="seg" id="alat"><button type="button" data-t="hapus" aria-pressed="${u.alat==='hapus'}">Hapus</button><button type="button" data-t="kembali" aria-pressed="${u.alat==='kembali'}"${o.img?'':' disabled'}>Kembalikan</button></div>${o.raw?`<button type="button" class="sq" id="ulang" aria-label="Potong ulang otomatis" title="Potong ulang otomatis">${I('redo')}</button>`:''}`:''}<button type="button" class="btn" id="ganti">Ganti foto</button></div><small>Usap foto untuk menghapus sisa latar atau mengembalikan bagian yang ikut terpotong.</small></div>
 <form class="ff" id="df"><div><span class="l">Roda</span><div class="seg"><label><input type="radio" name="roda" value="atas"${u.roda==='atas'?' checked':''}>Atasan</label><label><input type="radio" name="roda" value="bawah"${u.roda==='bawah'?' checked':''}>Bawahan</label></div></div>
 <div><label class="l" for="d-c">Kategori</label><select id="d-c">${L.map(c=>`<option value="${c.id}"${c.id===d.cat?' selected':''}>${c.name}</option>`).join('')}</select></div>
 <div><label class="l" for="d-n">Nama</label><input type="text" id="d-n" maxlength="80" autocomplete="off" placeholder="${E(namaOto())}" value="${E(d.name)}"></div>
 <div><span class="l">Untuk</span><div class="seg">${(wan?[['f','Wanita']]:[['m','Pria'],['f','Wanita'],['u','Keduanya']]).map(([v,t])=>`<label><input type="radio" name="g" value="${v}"${(wan?'f':d.g)===v?' checked':''}>${t}</label>`).join('')}</div></div>
 <div><span class="l">Foto belakang untuk 3D</span><div class="blk">${u.b.cut?'<span id="mb"></span>':''}<button type="button" class="btn" id="bb">${u.b.cut?(bk?'Kembali ke depan':'Rapikan belakang'):'Tambah foto belakang'}</button>${u.b.cut?`<button type="button" class="sq" id="bx" aria-label="Hapus foto belakang">${I('trash')}</button>`:'<small>Boleh kosong</small>'}</div></div>
 ${claude?`<button type="button" class="btn" id="oto">${I('spark')}Isi otomatis dengan Claude</button>`:''}</form></div>
 <div class="df"><p>${u.antre.length?`${u.antre.length} foto lagi menunggu`:''}</p>${u.lama?hapusB():''}<button type="button" class="btn ut" id="d-s"${F.cut?'':' disabled'}>${u.antre.length?'Simpan, lanjut foto berikutnya':'Simpan ke lemari'}</button></div>`;
 kanvasUi();$('#d-x').onclick=tutup;$('#d-s').onclick=simpan;$('#df').onsubmit=e=>{e.preventDefault();simpan()};pasangHapus();
 $$('#alat button').forEach(b=>b.onclick=()=>{u.alat=b.dataset.t;gambar()});if($('#ulang'))$('#ulang').onclick=()=>{sibuk('Memotong ulang');potong(o,u.sisi).catch(e=>{gagal(e);sibuk()})};
 $('#ganti').onclick=()=>$(bk?'#berkasB':'#berkas').click();$('#bb').onclick=()=>{if(!u.b.cut)return $('#berkasB').click();u.sisi=bk?'f':'b';gambar()};if($('#bx'))$('#bx').onclick=()=>{u.b={};u.sisi='f';gambar()};
 if(u.b.cut){const c=cv(104,120),k=Math.min(104/u.b.cut.width,120/u.b.cut.height);c.getContext('2d').drawImage(u.b.cut,(104-u.b.cut.width*k)/2,(120-u.b.cut.height*k)/2,u.b.cut.width*k,u.b.cut.height*k);$('#mb').append(c)}
 $('#d-n').oninput=e=>{d.name=e.target.value};$('#d-c').onchange=e=>{u.pasti=true;d.cat=e.target.value;delete d.tpl;if(CAT[d.cat].g==='f')d.g='f';gambar()};
 $$('[name=roda]').forEach(r=>r.onchange=()=>{u.pasti=true;u.roda=r.value;d.cat=r.value==='atas'?'kaos':'jeans';delete d.tpl;gambar()});$$('[name=g]').forEach(r=>r.onchange=()=>{d.g=r.value});if($('#oto'))$('#oto').onclick=otomatis}
const namaOto=()=>`${pendek(u.d.cat)}${u.d.color?' '+namaWarna(u.d.color).toLowerCase():''}`;
const kecilUrl=i=>store.url(i.photo||i.cut||i.thumb);
const hapusB=()=>`<button type="button" class="btn" id="d-h">${I('trash')}Hapus</button>`;
function pasangHapus(){const b=$('#d-h');if(!b)return;let y=false;b.onclick=async()=>{if(!y){y=true;b.lastChild.textContent='Ya, hapus permanen';b.style.color='var(--merah)';setTimeout(()=>{if(b.isConnected){y=false;b.lastChild.textContent='Hapus';b.style.color=''}},6000);return}const i=u.lama;b.disabled=true;try{await store.del('items',i.id);tutup();selesaiUbah({...i,hapus:true});pesan(`${i.name} dihapus`)}catch(e){b.disabled=false;gagal(e)}}}

// usapan: mengubah topeng potongan
function kanvasUi(){const w=$('#kerja'),o=u[u.sisi];if(!w||!(o.cut||o.img))return;const src=o.cut||o.img,D=cv(src.width,src.height),q=D.getContext('2d');const lukis=()=>{q.clearRect(0,0,D.width,D.height);if(o.img&&o.mask&&u.alat==='kembali'){q.globalAlpha=.3;q.drawImage(o.img,0,0);q.globalAlpha=1}q.drawImage(o.cut||o.img,0,0)};lukis();w.replaceChildren(D);if(!o.cut)return;
 D.onpointerdown=e=>{e.preventDefault();D.setPointerCapture(e.pointerId);if(!o.mask)o.mask=salin(o.cut);if(!o.img)o.img=salin(o.cut);const m=o.mask.getContext('2d'),r=D.getBoundingClientRect(),pt=v=>[(v.clientX-r.left)/r.width*D.width,(v.clientY-r.top)/r.height*D.height];let l=pt(e);const gores=p=>{m.globalCompositeOperation=u.alat==='hapus'?'destination-out':'source-over';m.strokeStyle='#000';m.lineCap='round';m.lineWidth=D.width*.05;m.beginPath();m.moveTo(...l);m.lineTo(p[0]+.1,p[1]);m.stroke();m.globalCompositeOperation='source-over';l=p;o.cut=P.cut(o.img,o.mask);o.baru=true;o.lm=null;lukis()};gores(l);D.onpointermove=v=>gores(pt(v));D.onpointerup=D.onpointercancel=()=>{D.onpointermove=D.onpointerup=null;if(u?.sisi==='f')u.d.color=P.mainColor(o.cut)}}}

// satu sisi disimpan rapat: warna di atas dan topeng di bawah dalam satu JPEG (kecil dan tajam di semua browser)
async function bungkus(o){const r=P.trim(o.cut,o.mask||o.cut),k=Math.min(1,1800/Math.max(r.w,r.h)),w=Math.max(2,Math.round(r.w*k)),h=Math.max(2,Math.round(r.h*k)),c=cv(w,h),q=c.getContext('2d',{willReadFrequently:true});q.imageSmoothingQuality='high';q.drawImage(o.cut,r.x,r.y,r.w,r.h,0,0,w,h);
 const W=o.cut.width,H=o.cut.height,lm={};for(const a in o.lm)lm[a]=[+((o.lm[a][0]*W-r.x)/r.w).toFixed(4),+((o.lm[a][1]*H-r.y)/r.h).toFixed(4)];
 const p=cv(w,h*2),z=p.getContext('2d');z.drawImage(fillOut(c),0,0);const d=q.getImageData(0,0,w,h),D=d.data;for(let i=0;i<D.length;i+=4){D[i]=D[i+1]=D[i+2]=D[i+3];D[i+3]=255}z.putImageData(d,0,h);const t=Math.min(1,420/Math.max(w,h)),th=cv(Math.round(w*t),Math.round(h*t)),y=th.getContext('2d');y.imageSmoothingQuality='high';y.drawImage(o.cut,r.x,r.y,r.w,r.h,0,0,th.width,th.height);
 const[cut,thumb,photo]=await Promise.all([P.blob(p,'image/jpeg',.92).then(b=>store.putImg(b)),P.blob(th,'image/webp',.88).then(b=>store.putImg(b)),o.raw?P.blob(o.raw,'image/jpeg',.86).then(b=>store.putImg(b)):null]);return{cut,thumb,photo,lm}}
async function simpan(){if(!u?.f.cut)return;const b=$('#d-s'),t=b.textContent,me=u,{d,lama:o,f:F,b:B}=u;b.disabled=true;b.textContent='Menyimpan';
 try{const g=CAT[d.cat].g==='f'?'f':d.g,tpl=tplOf(d),slot=CAT[d.cat].slot,M=await model(`${tpl}_${g==='f'?'f':'m'}`),pindah=o&&(o.cat!==d.cat||tplOf(o)!==tpl);
  if(!F.lm||pindah)F.lm=P.autoLm(F.mask||F.cut,M.m,slot,F.cut);if(B.cut&&(!B.lm||pindah))B.lm=P.autoLm(B.mask||B.cut,backTpl(M),slot,null);
  const it={...(o||{}),id:o?.id||'i'+Date.now().toString(36)+Math.random().toString(36).slice(2,5),name:d.name.trim()||namaOto(),cat:d.cat,tpl,g,color:d.color||o?.color||'#888888',back:o?.back||(['kaos','tanktop','hoodie','sweater','kaos-panjang','polo'].includes(d.cat)?'polos':'cermin'),look:o?.look||'rapi',fit:2,created:o?.created||Date.now()};
  if(F.baru||!o){const r=await bungkus(F);Object.assign(it,{cut:r.cut,thumb:r.thumb,lm:r.lm,pack:1});if(r.photo)it.photo=r.photo}else it.lm=F.lm;
  if(B.cut){if(B.baru||!o?.cutB){const r=await bungkus(B);Object.assign(it,{cutB:r.cut,thumbB:r.thumb,lmBack:r.lm,packB:1});if(r.photo)it.photoB=r.photo}else it.lmBack=B.lm}else for(const k of['cutB','thumbB','lmBack','packB','photoB'])delete it[k];
  await store.save('items',it);if(o)for(const k of['cut','thumb','photo','cutB','thumbB','photoB'])if(o[k]&&o[k]!==it[k])store.delImg(o[k]);
  bunyi('ok');selesaiUbah(it);pesan(`${it.name} masuk lemari`);if(u===me){if(u.antre.length)berikut();else tutup()}}
 catch(e){gagal(e);if(b.isConnected){b.disabled=false;b.textContent=t}}}
async function otomatis(){const b=$('#oto'),me=u;b.disabled=true;b.lastChild.textContent='Claude melihat foto';try{const c=cv(512,512),q=c.getContext('2d'),s=u.f.cut,k=Math.min(512/s.width,512/s.height);q.fillStyle='#fff';q.fillRect(0,0,512,512);q.drawImage(s,(512-s.width*k)/2,(512-s.height*k)/2,s.width*k,s.height*k);
  const r=await claude.json(`Foto ini satu pakaian. Jawab JSON saja: {"name":"nama pendek Bahasa Indonesia, maksimal 5 kata","cat":"salah satu id","g":"m|f|u"}. id kategori: ${CATS.map(c=>c.id+'='+c.name).join('; ')}.`,{images:[await P.blob(c,'image/jpeg',.85)],modelTier:'default'});if(u!==me||!r)return;if(CAT[r.cat]){if(r.cat!==u.d.cat)delete u.d.tpl;u.d.cat=r.cat;u.roda=CAT[r.cat].slot==='celana'?'bawah':'atas'}if(['m','f','u'].includes(r.g))u.d.g=r.g;u.pasti=true;u.d.name=String(r.name||'').slice(0,80);gambar()}
 catch(e){if(e?.code==='not_granted')claude=null;pesan('Claude belum bisa membaca foto ini. Isi kolomnya manual.');if(b.isConnected){b.disabled=false;b.lastChild.textContent='Isi otomatis dengan Claude'}}}
$('#berkas').onchange=e=>{const f=[...e.target.files];e.target.value='';if(!f.length||!u)return;if(u.f.cut||u.lama){olah(f[0],'f');return}u.antre=f;u.jml=f.length;berikut()};
$('#berkasB').onchange=e=>{const f=e.target.files[0];e.target.value='';if(f&&u)olah(f,'b')};
