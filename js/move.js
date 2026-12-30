import * as T from 'three';
// Animasi rangka: siklus jalan dari sudut sendi orang berjalan, dan beberapa pose diam
export const MOVES=[['santai','Santai'],['alami','Berdiri alami'],['lihat','Melihat sekitar'],['gaya','Bergaya'],['pinggang','Tangan di pinggang'],['langkah','Melangkah'],['jalan','Jalan']];
const D=Math.PI/180,
 // sudut sendi (derajat) tiap 10% siklus, mulai tumit menyentuh lantai
 HIP=[25,20,12,2,-7,-11,-4,12,24,28],KNEE=[4,15,13,6,4,9,32,58,48,18],ANK=[0,-5,3,7,10,3,-17,-8,0,2],
 cy=(T,p)=>{p=((p%1)+1)%1*10;const i=p|0,t=p-i,g=k=>T[(i+k+10)%10],a=g(-1),b=g(0),c=g(1),d=g(2);return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))};
// hasil: {tulang:[x,y,z]} dalam radian
export function gait(p,{k=1,f=0}={}){const s=Math.sin(2*Math.PI*p),c=Math.cos(2*Math.PI*p),h=q=>-cy(HIP,q)*D*k,n=q=>Math.max(1,cy(KNEE,q)*(.55+.45*k))*D,a=q=>-cy(ANK,q)*D*k,nr=f?.045:.012,tl=(f?5.2:3.0)*D*k,tw=(f?7:5)*D*k,r=p,l=p+.5,sw=(f?17:20)*D*(.4+.6*k);
 // panggul turun di sisi kaki yang melayang; bahu dan lengan berlawanan dengan kaki
 const roll=tl*s,yaw=tw*c;return{hips:[.02,yaw,roll],spine:[.02,-yaw*.55,-roll*.75],chest:[-.015,-yaw*1.05,-roll*.55],neck:[0,yaw*.3,roll*.15],head:[-.01,yaw*.3,roll*.15],
  legR:[h(r),-yaw,-roll+nr],shinR:[n(r),0,0],footR:[a(r),0,-nr*.6],legL:[h(l),-yaw,-roll-nr],shinL:[n(l),0,0],footL:[a(l),0,nr*.6],
  armR:[sw*(c*.95-.12),0,-.035],armL:[sw*(-c*.95-.12),0,.035],foreR:[-(16-9*c)*D,-.12,.05],foreL:[-(16+9*c)*D,.12,-.05],handR:[-.05,-.1,-.02],handL:[-.05,.1,.02]}}
// rekaman gerak orang asli (Microsoft Rocketbox, MIT), sudah dipindah ke rangka app oleh tools/pipe/gerak.py
let MO,mp;export const loadMo=()=>mp??=fetch('m/gerak.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{for(const k in j.c){const c=j.c[k];c.R=new Int16Array(Uint8Array.from(atob(c.r),v=>v.charCodeAt(0)).buffer);c.r=''}return MO=j}).catch(()=>{mp=null});
export const moDur=(n,g)=>{const c=MO?.c[n+'_'+g];return c?c.n/c.fps:0};
// u: 0..1 dalam satu putaran
export function mocap(n,g,u){const c=MO?.c[n+'_'+g];if(!c){loadMo();return null}const N=c.n,B=MO.b.length,f=(((u%1)+1)%1)*N,i=f|0,t=f-i,k=[i-1,i,i+1,i+2].map(v=>(v+N)%N),h=(a,b,d,e)=>b+.5*t*(d-a+t*(2*a-5*b+4*d-e+t*(3*(b-d)+e-a))),o={x:h(...k.map(v=>c.x[v]))};for(let b=0;b<B;b++)o[MO.b[b]]=[0,1,2].map(a=>h(...k.map(v=>c.R[(v*B+b)*3+a]))/8000);return o}
// IK dua ruas: pergelangan tangan tepat di titik t (sumbu badan), siku mengarah ke pole
const V=a=>new T.Vector3(...a),E3=new T.Euler();
export function arm(J,sd,t,pole,hand=[0,0,0]){const a=V(J['arm'+sd]),b=V(J['fore'+sd]),c=V(J['hand'+sd]),d1=b.clone().sub(a),d2=c.clone().sub(b),l1=d1.length(),l2=d2.length(),w=V(t).sub(a),L=Math.min(w.length(),(l1+l2)*.995);w.normalize();const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x)),p=V(pole);p.addScaledVector(w,-p.dot(w)).normalize();const e=w.clone().multiplyScalar(x).addScaledVector(p,h),u1=e.clone().normalize(),u2=w.clone().multiplyScalar(L).sub(e).normalize(),qa=new T.Quaternion().setFromUnitVectors(d1.normalize(),u1),qf=new T.Quaternion().setFromUnitVectors(d2.normalize(),u2.applyQuaternion(qa.clone().invert())),eu=q=>{E3.setFromQuaternion(q);return[E3.x,E3.y,E3.z]};return{['arm'+sd]:eu(qa),['fore'+sd]:eu(qf),['hand'+sd]:hand}}
export function pose(name,f,J,hx=.2,k=0){const hy=J.legL[1];if(name==='langkah')return{...gait(.03,{k:.72,f}),head:[-.01,.05,.01]};
 if(name==='pinggang')return{hips:[0,.05,.055],spine:[0,-.02,-.05],chest:[-.01,-.03,-.03],legR:[0,-.05,-.075],footR:[0,0,.02],legL:[-.10,.12,-.02],shinL:[.17,0,0],footL:[-.07,.12,-.035],...arm(J,'L',[hx+.030,hy+.135,.035],[1,-.05,-.55],[.10,.55,.95]),armR:[.05,0,-.05],foreR:[-.16,-.12,.03],handR:[-.05,-.15,-.03],neck:[0,-.03,.01],head:[0,-.05,.02]};
 if(name==='gaya')return{hips:[0,.09,.075],spine:[.01,-.05,-.07],chest:[-.02,-.08,-.045],legR:[0,-.09,-.095],footR:[0,.02,.02],legL:[-.19,.20,.02],shinL:[.30,0,0],footL:[-.11,.22,-.05],armL:[-.06,.1,.07],foreL:[-.30,.35,-.10],handL:[-.08,.2,.05],armR:[.13,0,-.10],foreR:[-.22,-.15,.06],handR:[-.05,-.15,-.05],neck:[0,-.06,.02],head:[-.01,-.10,.04]};
 // duduk: dipakai untuk penonton catwalk. k = bingkai 0..3 (tangan di paha, condong, tepuk buka, tepuk tutup)
 if(name==='duduk'){const cl=k>1,g=k===2?.13:.045,A=sd=>{const s=sd==='L'?1:-1;return cl?arm(J,sd,[s*g,J.chest[1]+.03,.34],[s*.6,-1,-.1],[-.5,s*.5,s*.2]):arm(J,sd,[s*.135,hy+.075,.30],[s*.7,-.4,-.6],[.1,s*.3,0])};return{hips:[-.06,0,0],spine:[.10+(k===1?.05:0),0,0],chest:[.05,k===1?.10:0,0],neck:[-.03,0,0],head:[-.05,k===1?.15:0,k===1?.05:0],legL:[-1.44,.10,.04],legR:[-1.44,-.10,-.04],shinL:[1.52,0,0],shinR:[1.44,0,0],footL:[-.06,.08,0],footR:[0,-.08,0],...A('L'),...A('R')}}return null}
