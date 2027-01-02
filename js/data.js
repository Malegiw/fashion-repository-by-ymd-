// Kategori, roda, dan koleksi contoh
// [id, nama, slot, pola 3D, untuk (m pria, f wanita), bahan]
export const CATS=[
 ['kaos','Kaos (T-shirt)','baju','tee','mf','jersey'],
 ['polo','Polo','baju','polo','mf','pique'],
 ['kemeja','Kemeja (Shirt)','baju','shirt','mf','oxford'],
 ['kemeja-pendek','Kemeja pendek','baju','shirts','mf','oxford'],
 ['batik','Batik','baju','shirt','mf','katun'],
 ['kaos-panjang','Kaos panjang','baju','sweater','mf','jersey'],
 ['sweater','Sweater','baju','sweater','mf','rajut'],
 ['hoodie','Hoodie','baju','hoodie','mf','fleece'],
 ['tanktop','Tank top','baju','tank','mf','jersey'],
 ['blus','Blus','baju','blouse','f','satin'],
 ['jaket','Jaket','luaran','jacket','mf','nilon'],
 ['blazer','Blazer','luaran','blazer','mf','wol'],
 ['kardigan','Kardigan','luaran','cardigan','mf','rajut'],
 ['jeans','Jeans','celana','straight','mf','denim'],
 ['chino','Chino','celana','slim','mf','twill'],
 ['formal','Celana formal','celana','slim','mf','wol'],
 ['jogger','Jogger','celana','jogger','mf','fleece'],
 ['kulot','Celana lebar','celana','wide','mf','linen'],
 ['pendek','Celana pendek','celana','shorts','mf','twill'],
 ['rok-mini','Rok mini','celana','skirta','f','denim'],
 ['rok-midi','Rok midi','celana','skirtp','f','satin'],
 ['rok-panjang','Rok panjang','celana','skirtm','f','katun'],
 ['rok-span','Rok span','celana','pencil','f','wol'],
].map(([id,name,slot,tpl,g,fab])=>({id,name,slot,tpl,g,fab}));
export const CAT=Object.fromEntries(CATS.map(c=>[c.id,c]));
export const tplOf=i=>i.tpl||CAT[i.cat]?.tpl;
export const RODA=[['atas','Atasan'],['bawah','Bawahan']];
export const rodaOf=i=>CAT[i.cat]?CAT[i.cat].slot==='celana'?'bawah':'atas':null;
// kategori dari versi lama yang tidak ikut roda; pakaiannya tetap bisa dilihat di Lemari
export const LAMA={dress:'Dress',gamis:'Gamis',sneakers:'Sneakers',boots:'Boots',loafers:'Loafers',sandal:'Sandal',heels:'Heels',topi:'Topi',hijab:'Hijab',kacamata:'Kacamata',kacabaca:'Kacamata bening',tas:'Tas'};
const S=(id,name,cat,g,color,o={})=>({id:'b-'+id,name,cat,g,color,builtin:true,...o});
export const STARTER=[
 S('01','Kaos putih','kaos','u','#efece6'),
 S('02','Kaos hitam','kaos','u','#222124'),
 S('03','Kaos garis pelaut','kaos','u','#efeee9',{c2:'#2c4a86',pat:'stripe'}),
 S('04','Polo hijau botol','polo','u','#1e4b3d'),
 S('05','Kemeja oxford biru','kemeja','u','#a7c1dd'),
 S('06','Kemeja putih','kemeja','u','#f4f4f2'),
 S('07','Flanel merah','kemeja','u','#a2342c',{c2:'#20242f',pat:'plaid'}),
 S('08','Batik kawung','batik','u','#3a2318',{c2:'#d6a557',pat:'kawung'}),
 S('09','Kemeja pantai','kemeja-pendek','u','#0f7075',{c2:'#f1e2c3',pat:'leaf'}),
 S('10','Sweater oat','sweater','u','#cbb48e'),
 S('11','Hoodie abu','hoodie','u','#8f9298'),
 S('12','Tank top sage','tanktop','u','#9fae93'),
 S('13','Blus satin sampanye','blus','f','#dcc2a5'),
 S('14','Kemeja kotak biru','kemeja','u','#2c3650',{c2:'#ece7e4',pat:'kotak'}),
 S('15','Kaos krem','kaos','u','#e9dfca'),
 S('21','Bomber hijau army','jaket','u','#495038'),
 S('22','Jaket denim','jaket','u','#4d6d97',{fab:'denim'}),
 S('23','Blazer navy','blazer','u','#252e46'),
 S('24','Blazer linen bata','blazer','u','#b4654b',{fab:'linen'}),
 S('26','Blazer hitam','blazer','u','#202128'),
 S('25','Kardigan biru','kardigan','u','#88aac5'),
 S('31','Jeans biru','jeans','u','#41618c'),
 S('32','Jeans hitam slim','jeans','u','#27292e',{tpl:'slim'}),
 S('33','Chino khaki','chino','u','#b6976a'),
 S('34','Celana formal arang','formal','u','#3b3d43'),
 S('35','Jogger abu tua','jogger','u','#5f6268'),
 S('36','Celana linen lebar','kulot','u','#e3dccd'),
 S('37','Celana pendek navy','pendek','u','#2a3553'),
 S('38','Jeans biru muda','jeans','u','#86a7c6'),
 S('41','Rok mini denim','rok-mini','f','#5b7fa9'),
 S('42','Rok satin marun','rok-midi','f','#7a3444'),
 S('43','Rok panjang zaitun','rok-panjang','f','#5c6446'),
 S('44','Rok span hitam','rok-span','f','#29292d'),
];
