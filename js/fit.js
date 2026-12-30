// Pas foto ke pola: kontur siluet, titik pas otomatis, padanan tepi rapat, kerah depan, dan analisis warna kain
import {cv,toHex} from './tex.js';
const N0=320;
export function grid(m,n=N0){ // siluet biner komponen terbesar
 const k=Math.min(1,n/Math.max(m.width,m.height)),w=Math.max(8,Math.round(m.width*k)),h=Math.max(8,Math.round(m.height*k)),c=cv(w,h),q=c.getContext('2d',{willReadFrequently:true});q.imageSmoothingQuality='high';q.drawImage(m,0,0,w,h);const d=q.getImageData(0,0,w,h).data,M=new Uint8Array(w*h);for(let i=0;i<M.length;i++)M[i]=d[4*i+3]>128?1:0;return clean(M,w,h)}
export function clean(M,w,h){const L=new Int32Array(w*h);let best=0,bn=0,id=0;for(let i=0;i<M.length;i++)if(M[i]&&!L[i]){id++;const s=[i];let n=0;L[i]=id;while(s.length){const j=s.pop();n++;const x=j%w;for(const t of[x?j-1:-1,x<w-1?j+1:-1,j-w,j+w])if(t>=0&&t<M.length&&M[t]&&!L[t]){L[t]=id;s.push(t)}}if(n>bn){bn=n;best=id}}
 let a=w,b=h,e=-1,f=-1;for(let i=0;i<M.length;i++){M[i]=M[i]&&L[i]===best?1:0;if(M[i]){const x=i%w,y=i/w|0;if(x<a)a=x;if(x>e)e=x;if(y<b)b=y;if(y>f)f=y}}
 if(e<a){M.fill(1);a=b=0;e=w-1;f=h-1}return{M,w,h,x0:a,y0:b,x1:e+1,y1:f+1,n:bn}}
export function contour(B){ // telusur tepi luar (Moore), hasil titik px pada grid, searah jarum jam
 const{M,w,h}=B,at=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&M[y*w+x];let s=-1;for(let i=0;i<M.length;i++)if(M[i]){s=i;break}if(s<0)return[];
 const D=[[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1]],P=[];let x=s%w,y=s/w|0,d=6;const sx=x,sy=y;for(let g=0;g<w*h;g++){P.push([x+.5,y+.5]);let k=0;for(;k<8;k++){const t=(d+6+k)%8,[a,b]=D[t];if(at(x+a,y+b)){x+=a;y+=b;d=t;break}}if(k===8)break;if(x===sx&&y===sy&&P.length>3)break}
 const n=P.length,O=P.map((_,i)=>{let a=0,b=0;for(let j=-2;j<3;j++){const p=P[(i+j+n)%n];a+=p[0];b+=p[1]}return[a/5,b/5]});return O}
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const near=(C,p)=>{let k=0,d=1e9;for(let i=0;i<C.length;i++){const e=dist(C[i],p);if(e<d){d=e;k=i}}return[k,d]};
export function resamp(L,n){ // n titik di dalam lintasan (tanpa ujung)
 const s=[0];for(let i=1;i<L.length;i++)s.push(s[i-1]+dist(L[i],L[i-1]));const T=s[s.length-1]||1,o=[];let j=1;for(let k=1;k<=n;k++){const t=T*k/(n+1);while(j<L.length-1&&s[j]<t)j++;const u=(t-s[j-1])/((s[j]-s[j-1])||1);o.push([L[j-1][0]+(L[j][0]-L[j-1][0])*u,L[j-1][1]+(L[j][1]-L[j-1][1])*u])}return o}
const arc=(C,a,b)=>{const o=[C[a]];for(let i=a;i!==b;){i=(i+1)%C.length;o.push(C[i])}return o};
const orient=C=>{let s=0;for(let i=0;i<C.length;i++){const a=C[i],b=C[(i+1)%C.length];s+=a[0]*b[1]-b[0]*a[1]}return s};
export const cloth=lm=>!!(lm&&(lm.hemL||lm.crotch||lm.waistL));
// di pola datar, kain ketiak sedikit tumpang tindih dengan sisi badan. Titik ketiak yang tampak adalah tempat kedua tepi bersilangan
function lipat(O,s,m,e){const A=arc(O,s,m),B=arc(O,m,e),N=O.length;for(let i=0;i<A.length-1;i++)for(let j=B.length-2;j>=0;j--){if(A.length-1-i+j<6)continue;const[a,b,c,d]=[A[i],A[i+1],B[j],B[j+1]],rx=b[0]-a[0],ry=b[1]-a[1],sx=d[0]-c[0],sy=d[1]-c[1],k=rx*sy-ry*sx;if(!k)continue;const t=((c[0]-a[0])*sy-(c[1]-a[1])*sx)/k,u=((c[0]-a[0])*ry-(c[1]-a[1])*rx)/k;if(t>=0&&t<=1&&u>=0&&u<=1)return[[a[0]+rx*t,a[1]+ry*t],(s+i)%N,(m+j+1)%N]}return null}
// pasangan titik template→foto. T:{lm,outline:[[..]]}, lm foto 0..1, C kontur foto 0..1
// asp: lebar per tinggi foto. Bagian tengah dada dan perut dijaga skalanya sama di dua arah supaya sablon tidak gepeng; selisihnya diserap tepi kain
export function pairs(T,lm,C,asp=0){const src=[],dst=[],ks=Object.keys(T.lm).filter(k=>lm[k]);for(const k of ks){src.push(T.lm[k]);dst.push(lm[k])}
 if(!C||C.length<20||!cloth(T.lm))return{src,dst};
 let O=T.outline[0];O=orient(O)<0?[...O].reverse():O;C=orient(C)<0?[...C].reverse():C;const per=L=>{let s=0;for(let i=0;i<L.length;i++)s+=dist(L[i],L[(i+1)%L.length]);return s};
 const fine=(L,n)=>resamp([...L,L[0]],n);O=fine(O,500);const Cf=fine(C,600);
 const J=ks.filter(k=>k!=='neckC').map(k=>{const[a,da]=near(O,T.lm[k]),[b,db]=near(Cf,lm[k]);return{k,a,b,ok:da<.05&&db<.035}}).sort((p,q)=>p.a-q.a),n=J.length;
 for(const j of J)j.a0=j.a1=j.a;for(let i=0;i<n;i++){const j=J[i];if(!/^arm/.test(j.k))continue;const x=lipat(O,J[(i+n-1)%n].a,j.a,J[(i+1)%n].a);if(x&&dist(x[0],T.lm[j.k])<.12&&J.every(q=>q===j||dist(x[0],O[q.a])>.06)){j.a0=x[1];j.a1=x[2];src[ks.indexOf(j.k)]=x[0]}}
 for(let i=0;i<n;i++){const p=J[i],q=J[(i+1)%n];if(!p.ok||!q.ok)continue;const nk=T.lm.neckC&&lm.neckC&&/^neck/.test(p.k)&&/^neck/.test(q.k);const A=arc(O,p.a1,q.a0);
  if(nk){const a=T.lm[p.k],b=T.lm[q.k],c=T.lm.neckC,a2=lm[p.k],b2=lm[q.k],c2=lm.neckC,fr=(P,a,b,c)=>{const ux=b[0]-a[0],uy=b[1]-a[1],l=ux*ux+uy*uy,t=((P[0]-a[0])*ux+(P[1]-a[1])*uy)/l,h=((P[0]-a[0])*uy-(P[1]-a[1])*ux);return[t,h]},hc=fr(c,a,b)[1]||1e-6,h2=fr(c2,a2,b2)[1];const ux=b2[0]-a2[0],uy=b2[1]-a2[1],l2=ux*ux+uy*uy;for(const P of resamp(A,4)){const[t,h]=fr(P,a,b),g=h/hc*h2/l2;src.push(P);dst.push([a2[0]+ux*t+uy*g,a2[1]+uy*t-ux*g])}continue}
  const Bc=arc(Cf,p.b,q.b),la=A.length/O.length,lb=Bc.length/Cf.length;if(lb>la*2.6+.05||la>lb*2.6+.05)continue; // busur tak sepadan
  const m=Math.max(1,Math.min(7,Math.round(la*42)));src.push(...resamp(A,m));dst.push(...resamp(Bc,m))}
 if(asp&&T.lm.armL&&T.lm.armR&&T.lm.neckC&&T.lm.hemL&&T.lm.hemR&&['armL','armR','neckC','hemL','hemR'].every(k=>lm[k])){const A=src[ks.indexOf('armL')],B=src[ks.indexOf('armR')],md=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2],px=p=>[p[0]*asp,p[1]],hT=md(T.lm.hemL,T.lm.hemR),nT=T.lm.neckC,hP=px(md(lm.hemL,lm.hemR)),nP=px(lm.neckC),wT=Math.min(Math.abs(A[0]-B[0]),Math.abs(T.lm.hemL[0]-T.lm.hemR[0])),wP=Math.min(dist(px(lm.armL),px(lm.armR)),dist(px(lm.hemL),px(lm.hemR))),lT=hT[1]-nT[1],ux=(hP[0]-nP[0])/dist(hP,nP),uy=(hP[1]-nP[1])/dist(hP,nP),fl=(lm.armL[0]-lm.armR[0])*(A[0]-B[0])<0?-1:1,sx=wP/wT,sy=dist(hP,nP)/lT,s=Math.max(sx*.8,Math.min(sx*1.45,Math.sqrt(sx*sy))),r=sx/sy;if(r<.93||r>1.07){const cT=[(nT[0]+hT[0])/2,nT[1]+lT*.40],cP=[nP[0]+ux*lT*.40*sy,nP[1]+uy*lT*.40*sy];for(const a of[-.21,0,.21])for(const b of[-.17,0,.17]){const x=a*wT*s*fl,y=b*lT*s;src.push([cT[0]+a*wT,cT[1]+b*lT]);dst.push([(cP[0]+uy*x+ux*y)/asp,cP[1]-ux*x+uy*y])}}}
 return{src,dst}}
export const contour01=(m,ero=1)=>{const B=grid(m);if(ero){const{M,w,h}=B,E=new Uint8Array(w*h);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;E[i]=M[i]&&(x===0||M[i-1])&&(x===w-1||M[i+1])&&(y===0||M[i-w])&&(y===h-1||M[i+w])?1:0}Object.assign(B,clean(E,w,h))}return contour(B).map(p=>[p[0]/B.w,p[1]/B.h])};
// lengan: jalur ketiak → b → t → bahu → leher didekati garis patah 4 ruas
export function sleeve(C,arm,neck){ // C kontur grid px; kembalikan [slB,slT] atau null
 const[i]=near(C,arm),[j]=near(C,neck),A=arc(C,i,j),B=arc(C,j,i),L=A.length<B.length?A:B.reverse(),n=72,P=[L[0],...resamp(L,n),L[L.length-1]],S=[[0,0,0,0,0,0]];
 for(const[x,y]of P){const s=S[S.length-1];S.push([s[0]+1,s[1]+x,s[2]+y,s[3]+x*x,s[4]+y*y,s[5]+x*y])}
 const cost=(a,b)=>{const s=S[b+1],r=S[a],[m,sx,sy,xx,yy,xy]=s.map((v,k)=>v-r[k]),p=P[a],q=P[b],dx=q[0]-p[0],dy=q[1]-p[1],l=dx*dx+dy*dy||1e-6;const nx=dy,ny=-dx,c=-(nx*p[0]+ny*p[1]);return(nx*nx*xx+ny*ny*yy+2*nx*ny*xy+2*c*nx*sx+2*c*ny*sy+c*c*m)/l};
 const e=P.length-1,K=[...Array(e+1)].map(()=>new Float64Array(e+1));for(let a=0;a<e;a++)for(let b=a+1;b<=e;b++)K[a][b]=cost(a,b);const tl=[...Array(e+1)].map((_,t)=>{let b=K[t][e],s=e;for(let u=t+2;u<e;u++){const v=K[t][u]+K[u][e];if(v<b){b=v;s=u}}return b});
 const T=dist(P[0],P[e]);let best=1e18,r=null;for(let b=3;b<e-6;b++)for(let t=b+2;t<e-3;t++){const cu=dist(P[b],P[t]);if(cu<T*.10||cu>T*1.5||b<4)continue;const v=K[0][b]*1.6+K[b][t]*1.6+tl[t];if(v<best){best=v;r=[P[b],P[t]]}}return r}
// tepi atas kerah depan: cari kedalaman parabola leher dengan tepi paling tegas
export function collar(img,lm){const a=lm.neckR,b=lm.neckL;if(!a||!b)return null;const W=img.width,H=img.height,k=Math.min(1,900/Math.max(W,H)),w=Math.round(W*k),h=Math.round(H*k),c=cv(w,h),q=c.getContext('2d',{willReadFrequently:true});q.imageSmoothingQuality='high';q.drawImage(img,0,0,w,h);const d=q.getImageData(0,0,w,h).data,A=[a[0]*w,a[1]*h],B=[b[0]*w,b[1]*h],nw=dist(A,B),ux=(B[0]-A[0])/nw,uy=(B[1]-A[1])/nw,sg=ux>0?1:-1,nx=-uy*sg,ny=ux*sg;
 const px=(x,y)=>{x=Math.round(x);y=Math.round(y);if(x<0||y<0||x>=w||y>=h)return null;const i=4*(y*w+x);return d[i+3]>200?[d[i],d[i+1],d[i+2]]:null};
 const E=[];for(let D=nw*.16;D<nw*.80;D+=1){let bst=0;for(const ex of[1.9,2.4,3.1]){const g=[];for(let s=0;s<=32;s++){const t=.09+.82*s/32,v=1-Math.abs(2*t-1)**ex,x=A[0]+ux*nw*t+nx*D*v,y=A[1]+uy*nw*t+ny*D*v,p=px(x-nx*1.6,y-ny*1.6),r=px(x+nx*1.6,y+ny*1.6);if(p&&r)g.push(Math.min(60,Math.hypot(p[0]-r[0],p[1]-r[1],p[2]-r[2])))}g.sort((m,n)=>m-n);if(g.length>20)bst=Math.max(bst,g[g.length*.42|0])}E.push([D,bst])}
 const mx=Math.max(...E.map(e=>e[1]));if(mx<5)return null;const pk=E.filter((e,i)=>e[1]>=Math.max(5,mx*.55)&&e[1]>=(E[i-1]?.[1]??0)&&e[1]>=(E[i+1]?.[1]??0));if(!pk.length)return null;const D=pk[pk.length-1][0]+1.5,x=(A[0]+B[0])/2+nx*D,y=(A[1]+B[1])/2+ny*D;return[x/w,y/h]}
// ---- warna kain, cahaya lokal, dan apakah bermotif
const lin=v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4},srgb=v=>255*(v<=.0031308?v*12.92:1.055*v**(1/2.4)-.055),LUM=(r,g,b)=>.2126*r+.7152*g+.0722*b;
export function analyse(img,n=200){const k=n/Math.max(img.width,img.height),w=Math.max(4,Math.round(img.width*k)),h=Math.max(4,Math.round(img.height*k)),c=cv(w,h),q=c.getContext('2d',{willReadFrequently:true});q.imageSmoothingQuality='high';q.drawImage(img,0,0,w,h);const d=q.getImageData(0,0,w,h).data,m=w*h,R=new Float32Array(m*3),Y=new Float32Array(m),ok=new Uint8Array(m);
 for(let i=0;i<m;i++){ok[i]=d[4*i+3]>245?1:0;for(let j=0;j<3;j++)R[3*i+j]=lin(d[4*i+j]);Y[i]=LUM(R[3*i],R[3*i+1],R[3*i+2])}
 {const e=ok.slice();for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;if(ok[i]&&!(x>1&&x<w-2&&y>1&&y<h-2&&e[i-2]&&e[i+2]&&e[i-2*w]&&e[i+2*w]))ok[i]=0}}
 // modus kroma + log terang
 const H=new Map(),key=i=>{const l=Y[i]+.02,a=Math.round(R[3*i]/l*4),b=Math.round(R[3*i+2]/l*4),g=Math.round(Math.log2(Y[i]+.02)*1.6);return a*10000+b*100+g+50};for(let i=0;i<m;i++)if(ok[i]){const t=key(i);H.set(t,(H.get(t)||0)+1)}let bk=0,bn=-1;for(const[t,v]of H){let s=v;for(const u of[1,-1,100,-100,10000,-10000])s+=.6*(H.get(t+u)||0);if(s>bn){bn=s;bk=t}}
 let b0=[0,0,0],nb=0;for(let i=0;i<m;i++)if(ok[i]&&key(i)===bk){for(let j=0;j<3;j++)b0[j]+=R[3*i+j];nb++}b0=b0.map(v=>v/(nb||1));
 const kk=.035,isP=(i,il)=>{const y=Y[i]/il,yb=LUM(...b0),r=Math.log2((y+kk)/(yb+kk));let e=0;for(let j=0;j<3;j++){const u=R[3*i+j]/il/(y+kk)-b0[j]/(yb+kk);e+=u*u}return Math.sqrt(e)>.30||r>.62||r<-1.05};
 let il=new Float32Array(m).fill(1),fb=new Uint8Array(m);const yb=LUM(...b0),rad=Math.max(3,Math.round(Math.max(w,h)*.045));
 for(let it=0;it<3;it++){const S=new Float32Array(m),Q=new Float32Array(m);for(let i=0;i<m;i++){fb[i]=ok[i]&&!isP(i,il[i])?1:0;if(fb[i]){S[i]=Y[i]/yb;Q[i]=1}}let a=S,b=Q;for(let p=0;p<3;p++){a=blur(a,w,h,rad);b=blur(b,w,h,rad)}const W1=blur(blur(a,w,h,rad*4),w,h,rad*4),W2=blur(blur(b,w,h,rad*4),w,h,rad*4);for(let i=0;i<m;i++){const t=b[i],v=(a[i]+W1[i]*.02+1e-4)/(t+W2[i]*.02+1e-4);il[i]=Math.max(.35,Math.min(2.4,v))}}
 let no=0,np=0;for(let i=0;i<m;i++)if(ok[i]){no++;if(!fb[i])np++}const frac=np/(no||1);
 // warna kain = median pada area kain setelah cahaya diratakan
 const med=[[],[],[]];for(let i=0;i<m;i+=2)if(fb[i])for(let j=0;j<3;j++)med[j].push(R[3*i+j]/il[i]);if(med[0].length>30)b0=med.map(a=>a.sort((x,y)=>x-y)[a.length>>1]);
 // eksposur: putih sablon/kain mendekati putih wajar
 const W_=[];for(let i=0;i<m;i++)if(ok[i]){const y=Y[i]/il[i],mx=Math.max(R[3*i],R[3*i+1],R[3*i+2]),mn=Math.min(R[3*i],R[3*i+1],R[3*i+2]);if((mx-mn)/(mx+.01)<.28&&y>.3)W_.push(y)}let gain=1;if(W_.length>m*.0006){W_.sort((a,b)=>a-b);gain=Math.max(1,Math.min(1.45,.86/W_[W_.length*.9|0]))}
 const ic=cv(w,h),iq=ic.getContext('2d'),I=iq.createImageData(w,h);for(let i=0;i<m;i++){const v=Math.max(0,Math.min(255,255*Math.sqrt(il[i]/2.56)));I.data[4*i]=I.data[4*i+1]=I.data[4*i+2]=v;I.data[4*i+3]=255}iq.putImageData(I,0,0);
 return{base:b0,hex:toHex(b0.map(srgb)),frac,gain,ill:ic,pattern:frac>.40}}
function blur(a,w,h,r){const t=new Float32Array(w*h),o=new Float32Array(w*h),n=2*r+1;for(let y=0;y<h;y++){let s=0;for(let x=-r;x<w+r;x++){if(x+r<w&&x+r>=0)s+=a[y*w+x+r];if(x-r-1>=0)s-=a[y*w+x-r-1];if(x>=0&&x<w)t[y*w+x]=s/n}}for(let x=0;x<w;x++){let s=0;for(let y=-r;y<h+r;y++){if(y+r<h&&y+r>=0)s+=t[(y+r)*w+x];if(y-r-1>=0)s-=t[(y-r-1)*w+x];if(y>=0&&y<h)o[y*w+x]=s/n}}return o}
// pola belakang (sel kanan atlas): tepi dan titik diturunkan dari segitiga model
const bk=new Map();
export function backTpl(g){if(bk.has(g.name))return bk.get(g.name);const n=420,c=cv(n,n),q=c.getContext('2d',{willReadFrequently:true}),U=g.uv,I=g.idx;q.fillStyle=q.strokeStyle='#000';q.lineWidth=1.5;q.beginPath();for(const[k,s,ct]of g.m.groups){if(k>1)continue;for(let i=s;i<s+ct;i+=3){const a=I[i],b=I[i+1],d=I[i+2];if(U[2*a]<33000)continue;const p=j=>[(U[2*j]/65535*2-1)*n,U[2*j+1]/65535*n];q.moveTo(...p(a));q.lineTo(...p(b));q.lineTo(...p(d));q.closePath()}}q.fill();q.stroke();
 const O=contour(grid(c,n)).map(p=>[p[0]/n,p[1]/n]),L=O.length,lm={},f=g.m.lm;for(const k in f){if(k==='neckC')continue;const[i]=near(O,f[k]);let b=i,bs=-1;const corner=!/^(mid|knee)/.test(k);if(corner)for(let d=-34;d<=34;d++){const j=(i+d+L)%L,p=O[j],a=O[(j-16+L)%L],e=O[(j+16)%L],h=Math.hypot(p[0]-(a[0]+e[0])/2,p[1]-(a[1]+e[1])/2)-dist(p,f[k])*.35;if(h>bs){bs=h;b=j}}lm[k]=O[b].slice()}
 if(f.neckC){const x=(lm.neckL[0]+lm.neckR[0])/2;let y=2;for(const p of O)if(Math.abs(p[0]-x)<.006&&p[1]<y)y=p[1];lm.neckC=[x,y]}
 const r={lm,outline:[O.filter((_,i)=>i%3===0)]};bk.set(g.name,r);return r}
