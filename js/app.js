// Lemari putar: layar utama, catatan pemakaian, peta padanan, daftar lemari, dan tampilan 3D
import {CATS,CAT,LAMA,STARTER,RODA,rodaOf,tplOf} from './data.js';
import {store} from './store.js';
import {namaWarna} from './warna.js';
import {Roda} from './roda.js';

export const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
export const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const IKON={plus:'M12 5v14M5 12h14',x:'M6 6l12 12M18 6L6 18',on:'M4 10v4h3.500L12 18V6L7.500 10zM15.500 9.200a4 4 0 0 1 0 5.600M18 6.800a7.400 7.400 0 0 1 0 10.400',off:'M4 10v4h3.500L12 18V6L7.500 10zM16 10l4.500 4.500M20.500 10 16 14.500',edit:'M4 20h4L19 9l-4-4L4 16zM13 7l4 4',cuci:'M5 4h14v16H5zM12 9a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM8 6.500h.1M11 6.500h.1',photo:'M4 7h3.500L9 5h6l1.500 2H20v12H4zM12 10a3.200 3.200 0 1 0 0 6.400 3.200 3.200 0 0 0 0-6.400z',redo:'M19 8v4h-4M18.500 12A7 7 0 1 0 17 16.500',trash:'M5 7h14M10 7V4.500h4V7M7 7l1 13h8l1-13',spark:'M12 4l1.800 5.200L19 11l-5.200 1.800L12 18l-1.800-5.200L5 11l5.200-1.800z'};
export const I=n=>`<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${IKON[n]}"/></svg>`;
const diam=matchMedia('(prefers-reduced-motion:reduce)').matches,sempit=()=>innerWidth<1180,mod=(a,n)=>((a%n)+n)%n;

// ---- keadaan layar (kunci penyimpanan sama dengan versi lama)
let ls={};try{ls=JSON.parse(localStorage.getItem('fr-ymd')||'{}')}catch{}
const awal=g=>{const w=ls.worn?.[g]||{};return ls.pilih?.[g]||{atas:w.luaran||w.baju||(g==='m'?'b-14':'b-05'),bawah:w.celana||(g==='m'?'b-38':'b-42')}};
export const S={g:ls.g==='f'?'f':'m',pilih:{m:awal('m'),f:awal('f')},suara:ls.snd!==false,contoh:!ls.hideB,tahan:{atas:false,bawah:false},tab:'peta'};
const ingat=()=>{try{localStorage.setItem('fr-ymd',JSON.stringify({v3:1,g:S.g,pilih:S.pilih,snd:S.suara,hideB:!S.contoh}))}catch{}};

// ---- data
const bawaan=Object.fromEntries(STARTER.map(i=>[i.id,i]));let uk={};
const milik=()=>[...store.items.values()].sort((a,b)=>(b.created||0)-(a.created||0));
export const semua=()=>[...milik(),...(S.contoh?STARTER:[])];
export const ambil=id=>store.items.get(id)||bawaan[id];
const cocok=(i,g=S.g)=>CAT[i.cat]&&(i.g==='u'||i.g===g)&&CAT[i.cat].g.includes(g)&&!!uk[`${tplOf(i)}_${g}`];
const isi=k=>semua().filter(i=>rodaOf(i)===k&&cocok(i));
const kotor=id=>!!store.prefs.kotor?.[id],pakai=id=>store.prefs.log?.[id]||[],hari=()=>store.prefs.hari||{};
const tgl=(d=new Date())=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
const kini=k=>ambil(S.pilih[S.g][k]),pasangan=()=>[kini('atas'),kini('bawah')];

// ---- foto user
// potongan foto: JPEG berlapis (atas warna, bawah topeng) atau gambar transparan lama
async function potongan(id,lapis){const m=await store.img(id),c=document.createElement('canvas');c.width=m.width;c.height=lapis?m.height>>1:m.height;const q=c.getContext('2d',{willReadFrequently:true}),w=c.width,h=c.height;if(!lapis){q.drawImage(m,0,0);return c}q.drawImage(m,0,h,w,h,0,0,w,h);const a=q.getImageData(0,0,w,h).data;q.drawImage(m,0,0,w,h,0,0,w,h);const d=q.getImageData(0,0,w,h),D=d.data;for(let i=0;i<D.length;i+=4){const v=a[i];D[i+3]=v<14?0:v>241?255:v}q.putImageData(d,0,0);return c}
function pangkas(c){const k=Math.min(1,200/Math.max(c.width,c.height)),w=Math.max(1,c.width*k|0),h=Math.max(1,c.height*k|0),t=document.createElement('canvas');t.width=w;t.height=h;const q=t.getContext('2d',{willReadFrequently:true});q.drawImage(c,0,0,w,h);const d=q.getImageData(0,0,w,h).data;let a=w,b=h,e=0,f=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(d[4*(y*w+x)+3]>90){a=Math.min(a,x);b=Math.min(b,y);e=Math.max(e,x);f=Math.max(f,y)}if(e<=a||f<=b)return c;const o=document.createElement('canvas'),W=(e-a+1)/k,H=(f-b+1)/k;o.width=W;o.height=H;o.getContext('2d').drawImage(c,a/k,b/k,W,H,0,0,W,H);return o}
const fotoC=new Map();
export const foto3d=async i=>{if(i.builtin||!i.cut)return null;const k=i.id+i.cut+(i.cutB||'');if(!fotoC.has(k)){if(fotoC.size>5)fotoC.delete(fotoC.keys().next().value);fotoC.set(k,(async()=>({front:{cut:await potongan(i.cut,i.pack)},back:i.cutB?{cut:await potongan(i.cutB,i.packB)}:null}))())}return fotoC.get(k)};
const keRoda=i=>{const T=uk[`${tplOf(i)}_${S.g}`];if(i.builtin)return{id:i.id,kunci:S.g,src:`t/${i.id}-${S.g}.webp`,kotak:uk[`${i.id}-${S.g}`]||T,kotor:kotor(i.id)};
 const o={id:i.id,kunci:S.g+(i.cut||''),kotak:T,kotor:kotor(i.id)};o.muat=async()=>{const c=pangkas(await potongan(i.cut||i.photo,i.cut&&i.pack)),H=T[3]-T[1],W=T[2]-T[0];let h=H,w=h*c.width/c.height;if(w>W*1.32){w=W*1.32;h=w*c.height/c.width}o.kotak=[-w/2,T[3]-h,w/2,T[3]];kotakC.set(o.id+o.kunci,o.kotak);return c};o.kotak=kotakC.get(o.id+o.kunci)||T;return o};
const kotakC=new Map(),kecil=i=>i.builtin?Promise.resolve(`t/${i.id}-${i.g==='f'?'f':cocok(i)?S.g:'m'}.webp`):store.url(i.thumb||i.cut||i.photo);

// ---- suara: detak pengait roda dan ketukan kayu
let ac;const nada=(f,d,g,at=0)=>{const o=ac.createOscillator(),a=ac.createGain(),t=ac.currentTime+.004+at;o.frequency.value=f*(1+(Math.random()-.5)*.03);a.gain.setValueAtTime(0,t);a.gain.linearRampToValueAtTime(g*.16,t+.001);a.gain.exponentialRampToValueAtTime(1e-4,t+d);o.connect(a).connect(ac.destination);o.start(t);o.stop(t+d+.05)};
export const bunyi=k=>{if(!S.suara||!navigator.userActivation?.hasBeenActive)return;try{ac??=new(self.AudioContext||self.webkitAudioContext)();if(ac.state==='suspended')ac.resume();if(k==='detak'){nada(1500,.022,.22);nada(460,.016,.3)}else if(k==='henti'){nada(300,.07,.8);nada(820,.05,.35)}else if(k==='ok'){nada(660,.2,.6);nada(990,.28,.6,.09)}else nada(520,.03,.4)}catch{}};
let tt;export function pesan(m,aksi,fn){const t=$('#pesan');t.innerHTML=`<span>${E(m)}</span>${aksi?`<button type="button">${E(aksi)}</button>`:''}`;if(aksi)$('button',t).onclick=()=>{t.classList.remove('on');fn()};t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),aksi?6500:3200)}
export const gagal=e=>{console.error(e);pesan(e?.message&&e.message.length<140?e.message:'Belum berhasil. Coba sekali lagi.')};

// ---- roda
const roda=new Roda($('#roda'),{diam,lewat:()=>bunyi('detak'),tiba:(k,n)=>{const i=isi(k)[n];if(i&&S.pilih[S.g][k]!==i.id){S.pilih[S.g][k]=i.id;ingat();lukis()}},ketuk:()=>buka3d()});
const nomor=k=>Math.max(0,isi(k).findIndex(i=>i.id===S.pilih[S.g][k]));
function muatRoda(){for(const[k]of RODA){const L=isi(k);if(L.length&&!L.some(i=>i.id===S.pilih[S.g][k]))S.pilih[S.g][k]=L[0].id;roda.isi(k,L.map(keRoda),nomor(k),S.g)}lukis()}
const pilih=(k,id)=>{const n=isi(k).findIndex(i=>i.id===id);if(n<0)return;S.pilih[S.g][k]=id;ingat();lukis();return roda.ke(k,n)};
let berputar=false;
async function putar(){if(berputar)return;const mau=RODA.map(r=>r[0]).filter(k=>!S.tahan[k]&&isi(k).length);if(!mau.length){pesan('Kedua roda sedang ditahan. Lepas salah satu dulu.');return}
 const tuju={};for(const k of mau){const L=isi(k).map((i,n)=>[i,n]).filter(([i])=>!kotor(i.id));if(!L.length){pesan(`Semua ${k==='atas'?'atasan':'bawahan'} sedang kotor.`,'Cucian selesai',cuciSelesai);return}const B=L.length>1?L.filter(([i])=>i.id!==S.pilih[S.g][k]):L;tuju[k]=B[Math.random()*B.length|0][1]}
 berputar=roda.kunci=true;$('#putar').disabled=true;lembar('');await Promise.all(mau.map(k=>roda.undi(k,tuju[k],k==='atas'||mau.length===1?2300:3100).then(()=>bunyi('henti'))));berputar=roda.kunci=false;$('#putar').disabled=false;lukis();$('#kabar').textContent=`Terpilih ${pasangan().map(i=>i?.name).join(' dengan ')}`}

// ---- catatan
const simpanPref=o=>store.pref(o).catch(()=>{});
function tandai(id,v=!kotor(id)){const d={...store.prefs.kotor};v?d[id]=1:delete d[id];simpanPref({kotor:d});bunyi();segar()}
function cuciSelesai(){const n=Object.keys(store.prefs.kotor||{}).length;simpanPref({kotor:{}});bunyi('ok');segar();pesan(n?`${n} pakaian siap dipakai lagi`:'Tidak ada yang kotor')}
// satu setelan per hari; jumlah pakai tiap pakaian ikut dihitung
function catat(batal){const d=tgl(),H={...hari()},L={...store.prefs.log},lama=H[d],buang=id=>{if(L[id]){L[id]=L[id].filter(x=>x!==d);if(!L[id].length)delete L[id]}};if(lama)lama.forEach(buang);if(batal)delete H[d];else{const P=pasangan();if(P.some(i=>!i))return;H[d]=P.map(i=>i.id);for(const i of P)L[i.id]=[...(L[i.id]||[]),d]}simpanPref({hari:H,log:L});bunyi('ok');lukis();pesan(batal?'Catatan hari ini dihapus':lama?'Catatan hari ini diganti':'Dicatat untuk hari ini')}
const samaHariIni=()=>{const h=hari()[tgl()];return!!h&&h[0]===S.pilih[S.g].atas&&h[1]===S.pilih[S.g].bawah};
function segar(){for(const[k]of RODA){const L=isi(k);roda.r[k].L.forEach((o,n)=>{if(L[n])o.kotor=kotor(L[n].id)})}roda.gambar();lukis()}

// ---- panel
const keping=(a,b)=>`<i class="kp" style="--a:${a?.color||'#ccc'};--b:${b?.color||'#ccc'}"></i>`;
const HR=['Minggu','Senin','Selasa','Rabu','Kamis','Jumat','Sabtu'],BL=['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];
function lukis(){const[a,b]=pasangan(),A=isi('atas'),B=isi('bawah'),bersih=L=>L.filter(i=>!kotor(i.id)).length,n=Object.keys(store.prefs.kotor||{}).length;
 for(const[k,i]of[['atas',a],['bawah',b]]){const r=$(`#p-${k}`),kt=i&&kotor(i.id);$('b',r).textContent=i?.name||'Belum ada';$('small',r).textContent=i?`${CAT[i.cat].name.replace(/ \(.*/,'')}${pakai(i.id).length?`, dipakai ${pakai(i.id).length} kali`:''}`:`Tambahkan ${k==='atas'?'atasan':'bawahan'} dari foto`;const[t,d]=$$('.tg',r);t.setAttribute('aria-pressed',S.tahan[k]);t.textContent=S.tahan[k]?'Ditahan':'Tahan';d.setAttribute('aria-pressed',!!kt);d.disabled=t.disabled=!i;roda.r[k].tahan=S.tahan[k]}
 const s=samaHariIni();$('#pakai').textContent=s?'Dipakai hari ini':'Pakai hari ini';$('#pakai').setAttribute('aria-pressed',s);$('#pakai').disabled=$('#b3d').disabled=!a||!b;$('#cuci').hidden=!n;$('#cuci2').hidden=!n;$('#cuci span').textContent=$('#cuci2').textContent=`Cucian selesai (${n})`;
 $$('#gen button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.g===S.g));$('#suara').innerHTML=I(S.suara?'on':'off');$('#suara').setAttribute('aria-label',S.suara?'Matikan suara':'Nyalakan suara');
 // catatan
 const d=new Date();$('#tgl').textContent=`${HR[d.getDay()]}, ${d.getDate()} ${BL[d.getMonth()]} ${d.getFullYear()}`;$('#angka').textContent=bersih(A)*bersih(B);$('#dari').textContent=bersih(A)*bersih(B)<A.length*B.length?`dari ${A.length*B.length}, sisanya menunggu cucian`:`dari ${A.length} atasan dan ${B.length} bawahan`;
 const baris=(x,t,k)=>{const h=hari()[t],P=h&&h.map(ambil);return`<li${k===0?' class="kini"':''}>${h&&P.every(Boolean)?`<button type="button" data-h="${t}"><span>${x}</span>${keping(...P)}<em>${E(P[0].name)}, ${E(P[1].name.toLowerCase())}</em></button>`:`<div><span>${x}</span><em class="ksg">${h?'Pakaian sudah dihapus':k===0?'Belum dicatat':'Kosong'}</em></div>`}</li>`};
 $('#hari').innerHTML=Array.from({length:7},(_,k)=>{const e=new Date(d);e.setDate(d.getDate()-k);return baris(k===0?'Hari ini':k===1?'Kemarin':HR[e.getDay()],tgl(e),k)}).join('');
 const O=[...store.outfits.values()].filter(o=>{const w=o.slots||{};return ambil(w.luaran||w.baju)&&ambil(w.celana)});$('#simpanan').hidden=!O.length;$('#simpanan ul').innerHTML=O.map(o=>`<li><button type="button" data-o="${E(o.id)}">${keping(ambil(o.slots.luaran||o.slots.baju),ambil(o.slots.celana))}<em>${E(o.name)}</em></button></li>`).join('');
 peta(A,B,a,b);if(S.tab==='lemari')daftar()}
function peta(A,B,a,b){const H=Object.values(hari()),K=new Map();for(const[x,y]of H)K.set(x+'|'+y,(K.get(x+'|'+y)||0)+1);const t=hari()[tgl()]?.join('|'),m=$('#peta');m.style.setProperty('--n',B.length);
 m.innerHTML=`<span></span>${B.map(j=>`<i class="kol" style="background:${j.color}" title="${E(j.name)}"${j===b?' data-on':''}></i>`).join('')}`+A.map(i=>`<span class="brs"${i===a?' data-on':''} title="${E(i.name)}">${E(i.name)}</span>`+B.map(j=>{const k=i.id+'|'+j.id,n=K.get(k)||0,c=i===a&&j===b;return`<button type="button" class="sel${n?' dp':''}${k===t?' hr':''}${c?' kn':''}${kotor(i.id)||kotor(j.id)?' kt':''}" style="--a:${i.color};--b:${j.color}" data-k="${E(k)}" tabindex="${c?0:-1}" aria-label="${E(i.name)} dengan ${E(j.name)}${n?`, dipakai ${n} kali`:''}"></button>`}).join('')).join('');
 $('#psum').textContent=K.size?`${K.size} dari ${A.length*B.length} padanan pernah dipakai`:'Belum ada padanan yang dicatat';ket(a,b)}
const ket=(a,b)=>{if(!a||!b)return;const n=Object.values(hari()).filter(h=>h[0]===a.id&&h[1]===b.id).length;$('#pket').innerHTML=`${keping(a,b)}<span>${E(a.name)} dengan ${E(b.name.toLowerCase())}. ${n?`Dipakai ${n} kali.`:'Belum pernah dipakai.'}</span>`};
let dk=0;async function daftar(){const my=++dk,L=semua(),G=[...RODA.map(([k,n])=>[n,L.filter(i=>rodaOf(i)===k&&cocok(i))]),[`Untuk ${S.g==='m'?'wanita':'pria'}`,L.filter(i=>!i.builtin&&CAT[i.cat]&&!cocok(i))],['Kategori lama, tidak ikut roda',L.filter(i=>!CAT[i.cat])]].filter(g=>g[1].length),T=Object.fromEntries(await Promise.all(L.map(async i=>[i.id,await kecil(i).catch(()=>'')])));if(my!==dk)return;const on=S.pilih[S.g];
 $('#daftar').innerHTML=G.map(([n,l])=>`<h3>${n}<span>${l.length}</span></h3><ul>${l.map(i=>{const r=CAT[i.cat]&&cocok(i),p=pakai(i.id).length;return`<li data-id="${E(i.id)}"${Object.values(on).includes(i.id)?' data-on':''}${kotor(i.id)?' data-kt':''}><button type="button" class="ps" data-a="${r?'pilih':'ubah'}"><img src="${E(T[i.id])}" alt="" loading="lazy"><span><b>${E(i.name)}</b><small>${E(CAT[i.cat]?.name.replace(/ \(.*/,'')||LAMA[i.cat]||'Lainnya')}${p?`, ${p} kali`:''}</small></span></button>${i.builtin?'':`<button type="button" class="sq" data-a="ubah" aria-label="Ubah ${E(i.name)}">${I('edit')}</button>`}${r?`<button type="button" class="tg kt" data-a="kotor" aria-pressed="${kotor(i.id)}">Kotor</button>`:''}</li>`}).join('')}</ul>`).join('')+`<div class="urus"><label><input type="checkbox" id="contoh" ${S.contoh?'checked':''}> Tampilkan koleksi contoh</label><p>${{awan:'Foto dan catatan tersimpan di akun Anda dan terbuka juga di perangkat lain.',lokal:'Foto dan catatan tersimpan di browser ini saja. Unduh cadangan sebelum membersihkan data browser.',baca:'Anda membuka lemari ini sebagai pelihat. Perubahan tidak bisa disimpan.',sementara:'Browser ini tidak mengizinkan penyimpanan. Isi lemari hilang saat halaman ditutup.'}[store.mode]}</p><div><button type="button" class="btn" id="unduh">Unduh cadangan</button><button type="button" class="btn" id="pulih">Pulihkan</button></div></div>`}
function tab(t){S.tab=t;$$('#tab button').forEach(b=>b.setAttribute('aria-selected',b.dataset.t===t));$('#v-peta').hidden=t!=='peta';$('#v-lemari').hidden=t!=='lemari';if(t==='lemari')daftar()}
function lembar(n){const b=document.body;if(n&&b.dataset.lembar===n)n='';n?b.dataset.lembar=n:delete b.dataset.lembar;if(n==='peta'||n==='lemari')tab(n);$$('#nav button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.l===n))}
function sisi(){const w=innerWidth,k=$('#papan').getBoundingClientRect(),hd=$('header').offsetHeight;roda.sisi(sempit()?{l:0,r:0,t:hd+10,b:innerHeight-k.top+8}:{l:$('#catatan').offsetWidth,r:$('#kanan').offsetWidth,t:hd+10,b:innerHeight-k.top+14})}

// ---- 3D
let pg,tuk=0;
export async function buka3d(){const[a,b]=pasangan();if(!a||!b||berputar)return;const o=$('#tiga'),my=++tuk;o.hidden=false;o.classList.remove('siap');$('#t-nama').innerHTML=`${E(a.name)}<br>${E(b.name)}`;tombol3d();$('#tutup').focus();
 try{const{Panggung}=await import('./tiga.js');if(my!==tuk)return;pg??=new Panggung($('#kv3'),{diam});pg.sisi({t:sempit()?118:40,b:96});const f={atas:await foto3d(a),bawah:await foto3d(b)};if(my!==tuk||!await pg.setelan({atas:a,bawah:b},S.g,f))return;pg.buka();o.classList.add('siap')}catch(e){tutup3d();gagal(e?.message?.includes('WebGL')?{message:'Browser ini belum bisa menampilkan 3D.'}:e)}}
const tombol3d=()=>{const s=samaHariIni();$('#t-pakai').textContent=s?'Batal pakai':'Pakai hari ini';$('#t-balik').textContent='Lihat belakang'};
function tutup3d(){tuk++;$('#tiga').hidden=true;pg?.tutup();$('#b3d').focus({preventScroll:true})}

// ---- cadangan
const KF=['photo','cut','thumb','photoB','cutB','thumbB'];
async function unduh(b){const t=b.textContent;b.disabled=true;b.textContent='Menyiapkan';try{const im={},baca=async id=>{if(!id||im[id])return;const bl=await(await fetch(await store.url(id))).blob();im[id]=await new Promise(ok=>{const r=new FileReader();r.onload=()=>ok(r.result);r.readAsDataURL(bl)})};for(const i of store.items.values())for(const k of KF)await baca(i[k]);for(const o of store.outfits.values())await baca(o.thumb);
  const data=JSON.stringify({app:'fashion-repository-ymd',v:1,items:[...store.items.values()],outfits:[...store.outfits.values()],prefs:store.prefs,images:im}),fn=`fashion-repository-${tgl()}.json`,dl=await(self.claude?.use?.('downloads').catch(()=>null)??null);if(dl)await dl.save({filename:fn,data});else{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type:'application/json'}));a.download=fn;a.click()}pesan('Cadangan dibuat')}catch(x){gagal(x)}b.disabled=false;b.textContent=t}
$('#berkasJ').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;try{const j=JSON.parse(await f.text());if(j.app!=='fashion-repository-ymd')throw Error('Berkas ini bukan cadangan Fashion Repository.');pesan('Memulihkan cadangan');const m={};for(const[id,u]of Object.entries(j.images||{})){const[h,b]=u.split(','),t=h.match(/data:(.*?);/)[1];m[id]=await store.putImg(new Blob([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],{type:t}))}const tukar=o=>{for(const k of KF)if(o[k])o[k]=m[o[k]]||o[k];return o};for(const i of j.items||[])await store.save('items',tukar(i));for(const o of j.outfits||[])await store.save('outfits',tukar(o));await store.pref({...j.prefs});muatRoda();pesan(`${(j.items||[]).length} pakaian dipulihkan`)}catch(x){gagal(x)}};

// ---- tambah dan ubah
const tambah=async(o={})=>{try{(await import('./tambah.js')).buka(o)}catch(e){gagal(e)}};
export function selesaiUbah(it){roda.lupakan(it.id);fotoC.clear();kotakC.clear();if(it.hapus){muatRoda();return}const k=rodaOf(it);if(!cocok(it)){S.g=it.g==='f'?'f':'m'}S.pilih[S.g][k]=it.id;ingat();muatRoda();if(S.tab==='lemari')daftar()}

// ---- kejadian
$('#tambah').innerHTML=I('plus')+'<span>Tambah pakaian</span>';$('#cuci').innerHTML=I('cuci')+'<span></span>';$('#tambah').onclick=()=>tambah();$('#tambah2').onclick=()=>tambah();$('#cuci').onclick=$('#cuci2').onclick=cuciSelesai;
$('#gen').onclick=e=>{const g=e.target.closest('[data-g]')?.dataset.g;if(g&&g!==S.g&&!berputar){S.g=g;ingat();bunyi();muatRoda()}};
$('#suara').onclick=()=>{S.suara=!S.suara;ingat();lukis();bunyi('ok')};$('#putar').onclick=putar;$('#b3d').onclick=buka3d;$('#pakai').onclick=()=>catat(samaHariIni());
for(const[k]of RODA){const[t,d]=$$('.tg',$(`#p-${k}`));t.onclick=()=>{S.tahan[k]=!S.tahan[k];bunyi();lukis();roda.gambar()};d.onclick=()=>{const i=kini(k);if(i)tandai(i.id)};const[l,r]=$$('.gs',$(`#p-${k}`));l.onclick=()=>!berputar&&roda.geser(k,-1);r.onclick=()=>!berputar&&roda.geser(k,1)}
$('#peta').onclick=e=>{const k=e.target.closest('[data-k]')?.dataset.k;if(k&&!berputar){const[a,b]=k.split('|');bunyi();pilih('atas',a);pilih('bawah',b)}};
const sorot=e=>{const k=e.target.closest?.('[data-k]')?.dataset.k;k?ket(...k.split('|').map(ambil)):ket(...pasangan())};$('#peta').onpointerover=sorot;$('#peta').onpointerleave=()=>ket(...pasangan());
$('#catatan').onclick=e=>{const b=e.target.closest('button');if(!b||berputar)return;const P=b.dataset.h?hari()[b.dataset.h]:(o=>[o?.slots.luaran||o?.slots.baju,o?.slots.celana])(store.outfits.get(b.dataset.o)),I_=P.map(ambil);if(!I_.every(i=>i&&cocok(i))){const g=S.g==='m'?'f':'m';if(!I_.every(i=>i&&cocok(i,g))){pesan('Pakaian ini sedang tidak ada di roda.');return}S.g=g;muatRoda()}pilih('atas',P[0]);pilih('bawah',P[1]);lembar('')};
$('#tab').onclick=e=>{const t=e.target.closest('[data-t]')?.dataset.t;if(t)tab(t)};$('#nav').onclick=e=>{const l=e.target.closest('[data-l]')?.dataset.l;if(l)lembar(l)};$('#tirai').onclick=()=>lembar('');
$('#daftar').onclick=e=>{const b=e.target.closest('button'),id=e.target.closest('li')?.dataset.id;if(!b)return;if(b.id==='unduh')return unduh(b);if(b.id==='pulih')return $('#berkasJ').click();const i=ambil(id);if(!i)return;if(b.dataset.a==='kotor')return tandai(id);if(b.dataset.a==='ubah')return tambah({lama:i});bunyi();pilih(rodaOf(i),id);if(sempit())lembar('')};
$('#daftar').onchange=e=>{if(e.target.id==='contoh'){S.contoh=e.target.checked;ingat();muatRoda();daftar()}};
$('#tutup').onclick=tutup3d;$('#t-pakai').onclick=()=>{catat(samaHariIni());tombol3d()};$('#t-kotor').onclick=()=>{const d={...store.prefs.kotor};for(const i of pasangan())d[i.id]=1;simpanPref({kotor:d});segar();bunyi('ok');tutup3d();pesan('Keduanya masuk cucian')};$('#t-balik').onclick=e=>{const b=e.target.textContent==='Lihat belakang';pg?.hadap(b);e.target.textContent=b?'Lihat depan':'Lihat belakang'};
addEventListener('keydown',e=>{if($('#dlg').open||e.target.matches?.('input,select,textarea')||e.ctrlKey||e.metaKey||e.altKey)return;if(!$('#tiga').hidden){if(e.key==='Escape')tutup3d();return}if(e.key===' '&&!e.target.closest?.('button:not(#putar)')){e.preventDefault();if(!e.repeat)putar()}else if(e.key==='Escape')lembar('');else if(berputar)return;else if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();roda.geser(e.shiftKey?'bawah':'atas',e.key==='ArrowLeft'?-1:1)}});
let jr=0;addEventListener('dragover',e=>{if([...(e.dataTransfer?.types||[])].includes('Files')){e.preventDefault()}});addEventListener('drop',e=>{const f=[...(e.dataTransfer?.files||[])].filter(f=>f.type.startsWith('image/'));if(f.length){e.preventDefault();if(!$('#dlg').open)tambah({files:f})}});
addEventListener('resize',()=>{cancelAnimationFrame(jr);jr=requestAnimationFrame(sisi)});new ResizeObserver(sisi).observe($('#papan'));
export const app={S,store,roda,putar,pilih,muatRoda,buka3d,isi,STARTER,tambah,get pg(){return pg}};self.app=app;
(async()=>{try{[uk]=await Promise.all([fetch('t/ukuran.json').then(r=>r.json()),store.init(),document.fonts?.load('640 14px Archivo').catch(()=>{})]);muatRoda();sisi();let n=0;store.on(()=>{clearTimeout(n);n=setTimeout(()=>{if(!berputar)muatRoda()},60)});const t0=performance.now();while(performance.now()-t0<4000&&!RODA.every(([k])=>{const o=roda.r[k].L[nomor(k)];return!o||roda.siap(o).siap}))await new Promise(r=>setTimeout(r,50))}catch(e){gagal(e)}$('#load').classList.add('off')})();
