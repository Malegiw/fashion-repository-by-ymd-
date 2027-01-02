// Dua roda meteran jahit. Atasan berjejer di roda atas, bawahan di roda bawah; keduanya bertemu di garis pinggang.
// Semua ukuran memakai satuan model (1 satuan = 91,1 cm), jadi baju dan celana pas saat bertumpuk di tengah.
const PINGGANG={m:1.075,f:1.015},CM=1/91.1,TAU=Math.PI*2,PITA=.068;
const JARI={atas:2.5,bawah:2.1},PUSAT={atas:-.21,bawah:-.52}; // jari-jari pita, letak tengah pakaian dari garis pinggang
const mod=(a,n)=>((a%n)+n)%n;
const kanvas=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,w|0);c.height=Math.max(1,h|0);return c};

export class Roda{
 constructor(c,{diam=false,lewat,tiba,ketuk}){this.c=c;this.q=c.getContext('2d');this.diam=diam;Object.assign(this,{lewat,tiba,ketuk});this.r={};for(const k of['atas','bawah'])this.r[k]={p:0,L:[],v:0,ke:null};this.g='m';this.tepi={l:0,r:0,t:0,b:0};this.img=new Map();this.sentuh();new ResizeObserver(()=>this.ukur()).observe(c);this.ukur()}
 // isi roda: [{id,src|kanvas,kotak,kotor}], pos = indeks yang di tengah
 isi(k,L,pos,g){const r=this.r[k];r.L=L;r.ke=null;r.v=0;r.p=pos;if(g)this.g=g;this.gambar()}
 // gambar pakaian plus bayangan jatuh dan versi pudarnya, dibuat sekali
 siap(i){const key=i.id+(i.kunci||'');let o=this.img.get(key);if(o)return o;o={};this.img.set(key,o);
  const jadi=im=>{const s=Math.min(1,1000/Math.max(im.width,im.height)),p=34,w=im.width*s|0,h=im.height*s|0,c=kanvas(w+2*p,h+2*p),q=c.getContext('2d');q.shadowColor='rgba(38,32,20,.30)';q.shadowBlur=24;q.shadowOffsetY=12;q.drawImage(im,p,p,w,h);
   const d=kanvas(c.width,c.height),z=d.getContext('2d');z.drawImage(c,0,0);z.globalCompositeOperation='saturation';z.fillStyle='#888';z.fillRect(0,0,d.width,d.height);z.globalCompositeOperation='destination-in';z.drawImage(c,0,0);Object.assign(o,{c,d,p,w,h,siap:true});this.gambar()};
  if(i.muat)i.muat().then(jadi).catch(e=>console.warn(i.id,e));else{const im=new Image();im.onload=()=>jadi(im);im.src=i.src}return o}
 lupakan(id){for(const k of this.img.keys())if(k.startsWith(id))this.img.delete(k)}
 ukur(){const w=this.c.clientWidth,h=this.c.clientHeight,d=Math.min(2,devicePixelRatio||1);if(!w||!h)return;this.w=w;this.h=h;this.d=d;this.c.width=w*d;this.c.height=h*d;this.gambar()}
 sisi(t){this.tepi=t;this.gambar()}
 tata(){const t=this.tepi,fw=this.w-t.l-t.r,fh=this.h-t.t-t.b,s=Math.min(fh/1.70,fw/.80);return{s,cx:t.l+fw/2,yp:t.t+(fh-1.70*s)/2+(1.715-PINGGANG[this.g])*s,fw}}
 langkah(k){const{s,fw}=this.tata(),jarak=k==='atas'?.80:.60,min=fw/s*.5;return Math.max(jarak,Math.min(min,jarak*1.12))/(k==='atas'?JARI.atas+PUSAT.atas+.42:JARI.bawah+PUSAT.bawah+.2)}
 gambar(){if(!this.raf)this.raf=requestAnimationFrame(t=>{this.raf=0;this.lukis(t)})}
 lukis(t){if(!this.w)return;const q=this.q,d=this.d;q.setTransform(d,0,0,d,0,0);q.clearRect(0,0,this.w,this.h);const L=this.tata();let gerak=false;
  for(const k of['atas','bawah'])gerak=this.maju(k,t)||gerak;this.pita('bawah',L);this.pita('atas',L);this.baju('bawah',L);this.baju('atas',L);if(gerak)this.gambar()}
 // ---- meteran: garis tiap 1 cm, lebih panjang tiap 5 cm, angka tiap 10 cm
 pita(k,{s,cx,yp}){const q=this.q,up=k==='atas',R=JARI[k]*s,b=PITA*s,cy=up?yp-R:yp+R,sg=up?1:-1,r=this.r[k],put=-r.p*this.langkah(k),sp=Math.asin(Math.min(1,(Math.max(cx,this.w-cx)+60)/(R-b)));
  const arc=(rr,lw,st)=>{q.beginPath();up?q.arc(cx,cy,rr,Math.PI/2-sp,Math.PI/2+sp):q.arc(cx,cy,rr,-Math.PI/2-sp,-Math.PI/2+sp);q.lineWidth=lw;q.strokeStyle=st;q.stroke()};
  arc(R-b/2+2,b+7,'rgba(60,45,10,.07)');arc(R-b/2,b,'#f2c230');arc(R-1,2,'#d9a51c');arc(R-b+1,2,'#d9a51c');
  const st=CM/JARI[k],a0=Math.ceil((-sp-put)/st),a1=Math.floor((sp-put)/st);const P=[new Path2D,new Path2D];
  const ti=(a,r0,r1,w)=>{const x=Math.sin(a),y=Math.cos(a)*sg;w.moveTo(cx+x*r0,cy+y*r0);w.lineTo(cx+x*r1,cy+y*r1)};const rapat=s*CM<4;
  for(let i=a0;i<=a1;i++){const a=i*st+put,m=mod(i,10);if(rapat&&m%5)continue;ti(a,R,R-b*(m===0?1:m===5?.52:.30),P[m%5?0:1])}
  q.strokeStyle='#2a2412';q.lineWidth=.8;q.stroke(P[0]);q.lineWidth=1.4;q.stroke(P[1]);
  q.font=`640 ${Math.max(9,b*.48)}px Archivo,sans-serif`;q.textAlign='left';q.textBaseline='middle';for(let i=Math.ceil(a0/10)*10;i<=a1;i+=10){const a=i*st+put,n=mod(i,150)||150;q.save();q.translate(cx,cy);q.rotate(up?-a:a);q.translate(b*.10,sg*(R-b*.70));q.fillStyle=n%50?'#2a2412':'#b3261a';q.fillText(n,0,0);q.restore()}}
 // ---- pakaian
 baju(k,{s,cx,yp}){const q=this.q,up=k==='atas',r=this.r[k],N=r.L.length;if(!N)return;const st=this.langkah(k),R=JARI[k]*s,cy=up?yp-R:yp+R,sp=Math.min(1.35,Math.asin(Math.min(1,(Math.max(cx,this.w-cx)+.45*s)/(R+(up?-.2:-.5)*s)))),n=Math.ceil(sp/st),c=Math.round(r.p),U=[];for(let i=c-n;i<=c+n;i++)U.push(i);U.sort((a,b)=>Math.abs(b-r.p)-Math.abs(a-r.p));r.kena=[];
  for(const i of U){const o=r.L[mod(i,N)],g=this.siap(o);const a=(i-r.p)*st,j=Math.min(1,Math.abs(i-r.p)),sk=1-.10*j*j*(3-2*j);q.save();q.translate(cx,cy);q.rotate(up?-a:a);q.translate(0,yp-cy);
   const[x0,y0,x1,y1]=o.kotak,W0=PINGGANG[this.g],w=(x1-x0)*s*sk,h=(y1-y0)*s*sk,y=-((up?y0:y1)-W0)*s-(up?h:0)+(1-sk)*s*(up?-.1:.06);
   if(g.siap){const e=w/g.w;q.globalAlpha=o.kotor?.42:1;q.drawImage(o.kotor?g.d:g.c,-w/2-g.p*e,y-g.p*e,w+2*g.p*e,h+2*g.p*e)}else{q.globalAlpha=.5;q.fillStyle='#dcdad3';q.beginPath();q.roundRect(-w*.3,y,w*.6,h,12);q.fill()}q.globalAlpha=1;
   if(j<.5&&r.tahan){const px=-w*.13,py=y+h*(up?.27:.10);q.fillStyle='rgba(40,20,10,.28)';q.beginPath();q.ellipse(px+5,py+7,8,5,.5,0,TAU);q.fill();const gr=q.createRadialGradient(px-3,py-3,1,px,py,9);gr.addColorStop(0,'#ff8d7c');gr.addColorStop(.45,'#cf3527');gr.addColorStop(1,'#8d1b12');q.fillStyle=gr;q.beginPath();q.arc(px,py,8.5,0,TAU);q.fill()}
   if(o.kotor){q.font='600 13px Archivo,sans-serif';q.textAlign='center';q.textBaseline='middle';const ty=y+h*(up?.52:.34);q.fillStyle='#f6f5f1';q.beginPath();q.roundRect(-29,ty-13,58,26,8);q.fill();q.fillStyle='#b3261a';q.fillText('Kotor',0,ty+1)}
   r.kena.push({i,a:up?-a:a,x:-w/2,y,w,h,cy});q.restore()}}
 // ---- gerak
 maju(k,t){const r=this.r[k],p0=r.p;if(r.ke){const e=r.ke,u=Math.min(1,(t-e.t0)/e.d);r.p=e.a+(e.b-e.a)*e.f(u);if(Math.round(p0)!==Math.round(r.p))this.lewat?.(k);if(u>=1){r.p=Math.round(e.b);r.ke=null;this.tiba?.(k,mod(r.p,r.L.length||1));e.ok?.()}return true}return false}
 // putar ke indeks b (boleh di luar 0..N supaya berputar beberapa kali)
 menuju(k,b,d=420,f=u=>1-(1-u)**3){const r=this.r[k];if(!r.L.length)return Promise.resolve();if(this.diam)d=1;return new Promise(ok=>{r.ke?.ok?.();r.ke={a:r.p,b,d,f,t0:performance.now(),ok};this.gambar()})}
 geser(k,n){const r=this.r[k];return this.menuju(k,Math.round(r.ke?r.ke.b:r.p)+n)}
 ke(k,i){const r=this.r[k],N=r.L.length,c=Math.round(r.p);let d=mod(i-c,N);if(d>N/2)d-=N;return this.menuju(k,c+d,420+Math.min(8,Math.abs(d))*60)}
 // melaju cepat lalu melambat seperti roda undian, berhenti tepat di pakaian i
 undi(k,i,d){const r=this.r[k],N=r.L.length,c=Math.round(r.p),min=k==='atas'?15:19;let b=c+mod(i-c,N);while(b-c<min)b+=N;return this.menuju(k,b,d,u=>1-(1-u)**3.6)}
 sentuh(){const c=this.c;let g=null;c.style.touchAction='none';
  const kena=e=>{const b=c.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top,{cx,yp}=this.tata();for(const k of['atas','bawah'])for(const o of[...(this.r[k].kena||[])].reverse()){const dx=x-cx,dy=y-o.cy,s=Math.sin(-o.a),q=Math.cos(-o.a),u=dx*q-dy*s,v=dx*s+dy*q+o.cy-yp;if(u>o.x+o.w*.1&&u<o.x+o.w*.9&&v>o.y&&v<o.y+o.h)return{k,i:o.i}}return{k:y<yp?'atas':'bawah',i:null}};
  c.addEventListener('pointerdown',e=>{if(g||this.kunci)return;const h=kena(e),r=this.r[h.k];if(!r.L.length)return;r.ke?.ok?.();r.ke=null;g={id:e.pointerId,...h,x:e.clientX,x0:e.clientX,y0:e.clientY,t:performance.now(),v:0,m:0};c.setPointerCapture(e.pointerId);c.classList.add('tarik')});
  c.addEventListener('pointermove',e=>{if(!g||e.pointerId!==g.id)return;const r=this.r[g.k],{s}=this.tata(),J=(JARI[g.k]+PUSAT[g.k])*s,dx=e.clientX-g.x,n=performance.now(),dp=-dx/J/this.langkah(g.k); g.m=Math.max(g.m,Math.hypot(e.clientX-g.x0,e.clientY-g.y0));g.x=e.clientX;g.v=g.v*.6+dp/Math.max(8,n-g.t)*.4;g.t=n;const a=Math.round(r.p);r.p+=dp;if(a!==Math.round(r.p))this.lewat?.(g.k);this.gambar()});
  const up=e=>{if(!g||e.pointerId!==g.id)return;const o=g,r=this.r[o.k];g=null;c.classList.remove('tarik');if(o.m<7&&e.type==='pointerup'){if(o.i!=null){if(o.i===Math.round(r.p)){this.menuju(o.k,o.i,120);this.ketuk?.(o.k)}else this.menuju(o.k,o.i,460)}return}const l=performance.now()-o.t>90?0:o.v*190;this.menuju(o.k,Math.round(r.p+Math.max(-5,Math.min(5,l))),360+Math.min(5,Math.abs(l))*130)};
  c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);
  let ak=0,tk=0;c.addEventListener('wheel',e=>{e.preventDefault();if(this.kunci)return;const k=kena(e).k,d=Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY,n=performance.now();if(n-tk>260)ak=0;tk=n;ak+=d;if(Math.abs(ak)>50){this.geser(k,Math.sign(ak));ak=0}},{passive:false})}
}
