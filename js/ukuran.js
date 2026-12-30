// Ukuran pakaian pasaran Indonesia (cm). Model 3D dijahit pada ukuran M di badan rata-rata;
// ukuran lain melebarkan, menyempitkan, dan mengubah panjang kain di model.
// Sumber tabel: README, bagian Ukuran Indonesia
const HR=['S','M','L','XL','XXL'];
const TB={
 m:{kaos:{dada:[94,100,106,112,118],panjang:[65,67,70,72,76],longgar:5},
    kemeja:{dada:[102,106,110,114,119],panjang:[70,72,72,74,76],lengan:[60,62,62,63,64],bahu:[43,44,46,46,48],longgar:10},
    celana:{no:['28','30','32','34','36','38','40'],pinggang:[78,82,86,90,95,100,105],paha:[54,56,58,60,64,66,68],panjang:[102,102,104,104,105,105,108],ujung:[36,36,38,40,42,44,46]}},
 f:{kaos:{dada:[78,84,90,96,102],panjang:[55,58,61,64,67],longgar:2},
    kemeja:{dada:[90,94,98,102,107],longgar:10}}};
const KIND={tee:'kaos',tank:'kaos',polo:'kaos',shirt:'kemeja',shirts:'kemeja',blouse:'kemeja',sweater:'kemeja',hoodie:'kemeja',jacket:'kemeja',blazer:'kemeja',cardigan:'kemeja',dress:'kemeja',gamis:'kemeja',slim:'celana',straight:'celana',wide:'celana',jogger:'celana',shorts:'celana'};
export const jenis=(g,tpl)=>TB[g][KIND[tpl]]?KIND[tpl]:null;
export const daftar=(g,k)=>k==='celana'?TB[g][k].no:HR;
// ukuran terkecil yang masih longgar wajar untuk badan ini
export function saran(g,k,cm){const t=TB[g][k];if(k==='celana'){const i=t.pinggang.findIndex(v=>v>=cm.perut-1);return i<0?t.no.length-1:i}const i=t.dada.findIndex(v=>v>=cm.dada+t.longgar);return i<0?4:i}
export function baca(g,k,s){s=String(s||'').trim().toUpperCase().replace('2XL','XXL').replace(/^3XL$/,'XXL').replace(/^XS$/,'S');const i=daftar(g,k).indexOf(s);if(i>=0||k!=='celana')return i;const n=parseInt(s);return n>=27&&n<=42?Math.min(6,Math.max(0,Math.round((n-28)/2))):-1}
export function teks(g,k,i){const t=TB[g][k];if(k==='celana')return`Lingkar pinggang ${t.pinggang[i]}, paha ${t.paha[i]}, panjang ${t.panjang[i]} cm`;return[`Lebar dada ${String(t.dada[i]/2).replace('.',',')}`,t.panjang&&`panjang ${t.panjang[i]}`,t.lengan&&`lengan ${t.lengan[i]}`].filter(Boolean).join(', ')+' cm'}
// beda ukuran terpilih dari ukuran yang pas, dalam cm: keliling, panjang, lengan
export function beda(g,k,i,s){const t=TB[g][k],d=a=>a?a[i]-a[s]:0;return k==='celana'?{keliling:d(t.pinggang),kaki:d(t.paha)*.8,panjang:d(t.panjang),lengan:0}:{keliling:d(t.dada),panjang:t.panjang?d(t.panjang):(i-s)*2.2,lengan:t.lengan?d(t.lengan):(i-s)*1}}
