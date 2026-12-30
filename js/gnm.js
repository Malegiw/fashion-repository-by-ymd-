// Bentuk kepala dari foto memakai GNM, model statistik kepala manusia dari Google (Apache-2.0).
// Titik wajah 2D dari satu atau beberapa foto dicocokkan ke bentuk, ekspresi, arah, dan jarak kamera sekaligus.
let kp;const b64=(s,A)=>new A(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);
export const gnm=()=>kp??=fetch('h/gnm.json').then(r=>{if(!r.ok)throw Error('Data bentuk kepala tidak termuat');return r.json()}).then(j=>{const n=j.n+j.x,A=Float64Array.from(b64(j.a,Int16Array),v=>v/60000),q=b64(j.q,Int8Array),B=j.sc.map((s,k)=>{const o=new Float64Array(n*3);for(let i=0;i<n*3;i++)o[i]=q[k*n*3+i]*s/127;return o});return{n,lm:j.n,k:j.k,e:j.e,A,B,w:j.w,base:j.base}}).catch(e=>{kp=null;throw e});
// titik model untuk identitas b dan ekspresi e
export function points(K,b,e){const o=K.A.slice();const add=(B,v)=>{if(v)for(let i=0;i<o.length;i++)o[i]+=B[i]*v};for(let k=0;k<K.k;k++)add(K.B[k],b[k]);for(let k=0;k<K.e;k++)add(K.B[K.k+k],e[k]);return o}
export const rot=v=>{const t=Math.hypot(v[0],v[1],v[2])||1e-12,x=v[0]/t,y=v[1]/t,z=v[2]/t,c=Math.cos(t),s=Math.sin(t),C=1-c;return[c+x*x*C,x*y*C-z*s,x*z*C+y*s,y*x*C+z*s,c+y*y*C,y*z*C-x*s,z*x*C-y*s,z*y*C+x*s,c+z*z*C]};
const CEN=[0,.27,.06];
// kamera q = [putar x3, geser x2, log skala, 1/jarak]
export function project(q,R,p){const a=p[0]-CEN[0],b=p[1]-CEN[1],c=p[2]-CEN[2],X=R[0]*a+R[1]*b+R[2]*c,Y=R[3]*a+R[4]*b+R[5]*c,Z=R[6]*a+R[7]*b+R[8]*c,d=1-q[6]*Z,s=Math.exp(q[5]);return[s*X/d+q[3],-s*Y/d+q[4],Z,d]}
function chol(H,g,n){for(let j=0;j<n;j++){let d=H[j*n+j];for(let k=0;k<j;k++)d-=H[j*n+k]**2;d=Math.sqrt(Math.max(d,1e-12));H[j*n+j]=d;for(let i=j+1;i<n;i++){let s=H[i*n+j];for(let k=0;k<j;k++)s-=H[i*n+k]*H[j*n+k];H[i*n+j]=s/d}}for(let i=0;i<n;i++){let s=g[i];for(let k=0;k<i;k++)s-=H[i*n+k]*g[k];g[i]=s/H[i*n+i]}for(let i=n-1;i>=0;i--){let s=g[i];for(let k=i+1;k<n;k++)s-=H[k*n+i]*g[k];g[i]=s/H[i*n+i]}return g}
// PS: daftar titik FaceMesh (piksel) tiap foto; OV: titik tepi wajah yang kurang pasti letaknya
export function fit(K,PS,OV,it=24){const m=PS.length,nb=K.k,ne=K.e,N=nb+m*(ne+7),L=K.lm,b=new Float64Array(nb),e=PS.map(()=>new Float64Array(ne)),sg=.0016,k0=1.3,wb=K.w.slice();for(const i of OV)wb[i]*=.45;
 const q=PS.map(P=>{let a=1e9,c=-1e9;for(const i of OV){a=Math.min(a,P[i][0]);c=Math.max(c,P[i][0])}return[0,0,0,P[1][0],P[1][1],Math.log((c-a)/.145),k0]});let er=[];
 for(let t=0;t<it;t++){const H=new Float64Array(N*N),g=new Float64Array(N),row=new Float64Array(N);er=[];
  const acc=(idx,r,w)=>{const w2=w*w;for(const i of idx){const a=row[i]*w2;if(!a)continue;g[i]+=a*r;for(const j of idx)if(j<=i)H[i*N+j]+=a*row[j]}};
  for(let k=0;k<nb;k++){H[k*N+k]+=1;g[k]-=b[k]}for(let j=0;j<m;j++)for(let k=0;k<ne;k++){const o=nb+j*ne+k;H[o*N+o]+=4.84;g[o]-=4.84*e[j][k]}
  for(let j=0;j<m;j++){const P=PS[j],Q=q[j],X=points(K,b,e[j]),R=rot(Q),s=Math.exp(Q[5]),oe=nb+j*ne,oq=nb+m*ne+j*7,idx=[];for(let k=0;k<nb;k++)idx.push(k);for(let k=0;k<ne;k++)idx.push(oe+k);for(let k=0;k<7;k++)idx.push(oq+k);
   const h=1e-5,Rh=[0,1,2].map(c=>{const v=Q.slice();v[c]+=h;return rot(v)}),eq=[];let sz=0,szm=0,nm=0;const Zs=new Float64Array(L);for(let i=0;i<L;i++){Zs[i]=project(Q,R,[X[3*i],X[3*i+1],X[3*i+2]])[2];if(wb[i]>.4){sz-=P[i][2]/s;szm+=Zs[i];nm++}}sz/=nm;szm/=nm;
   const mz=new Float64Array(nb);for(let k=0;k<nb;k++){let a=0;const B=K.B[k];for(let i=0;i<L;i++)if(wb[i]>.4)a+=R[6]*B[3*i]+R[7]*B[3*i+1]+R[8]*B[3*i+2];mz[k]=a/nm}
   for(let i=0;i<L;i++){const p=[X[3*i],X[3*i+1],X[3*i+2]],u=project(Q,R,p),r=[(P[i][0]-u[0])/s,(P[i][1]-u[1])/s],l=Math.hypot(...r),w=wb[i]*Math.sqrt(Math.min(1,.004/Math.max(l,1e-9)))/sg,d=u[3],x=(u[0]-Q[3])/s,y=(u[1]-Q[4])/s;eq.push(l);
    const jb=(B,c)=>{const a=B[3*i],f=B[3*i+1],z=B[3*i+2],Z=R[6]*a+R[7]*f+R[8]*z;return c?-(R[3]*a+R[4]*f+R[5]*z)/d+y*Q[6]*Z/d:(R[0]*a+R[1]*f+R[2]*z)/d+x*Q[6]*Z/d},dr=Rh.map(Rq=>project(Q,Rq,p));
    for(let c=0;c<2;c++){for(let k=0;k<nb;k++)row[k]=jb(K.B[k],c);for(let k=0;k<ne;k++)row[oe+k]=jb(K.B[nb+k],c);for(let k=0;k<3;k++)row[oq+k]=(dr[k][c]-u[c])/s/h;row[oq+3]=c?0:1/s;row[oq+4]=c?1/s:0;row[oq+5]=c?y:x;row[oq+6]=(c?y:x)*u[2]/d;acc(idx,r[c],w)}
    if(wb[i]>.4){const rz=(-P[i][2]/s-sz)-(u[2]-szm);for(let k=0;k<nb;k++){const B=K.B[k];row[k]=R[6]*B[3*i]+R[7]*B[3*i+1]+R[8]*B[3*i+2]-mz[k]}acc(idx.slice(0,nb),rz,50)}}
   const o=oq+6;H[o*N+o]+=1/.2025;g[o]+=(k0-Q[6])/.2025;eq.sort((a,c)=>a-c);er.push(eq[L>>1])}
  for(let i=0;i<N;i++)H[i*N+i]+=1e-6;const dx=chol(H,g,N),st=t>2?1:.7;for(let k=0;k<nb;k++)b[k]+=st*dx[k];for(let j=0;j<m;j++){for(let k=0;k<ne;k++)e[j][k]+=st*dx[nb+j*ne+k];for(let k=0;k<7;k++)q[j][k]+=st*dx[nb+m*ne+j*7+k];q[j][6]=Math.max(0,Math.min(3,q[j][6]))}}
 return{b,e,q,err:er}}
