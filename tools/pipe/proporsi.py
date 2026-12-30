"""Mencari campuran target MakeHuman supaya badan dasar punya ukuran rata-rata orang Indonesia.
Hasilnya disalin ke INDO di body.py. python3 proporsi.py"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import json,numpy as np
from scipy.optimize import least_squares
from pose import *; import body as MB
from geo import tri,ConvexHull
# cm pada tinggi T. Panjang dari survei mahasiswa Indonesia (tinggi, bahu, duduk); lingkar dari berat per tinggi
WANT={'male':dict(T=170,dada=93,perut=79.5,pinggang=79,pinggul=91,deltoid=46,sendi=35,lengan=28.5,siku=25.5,pergelangan=16.4,paha=52.5,lutut=36,betis=34.5,kaki=21.8,selangkang=81.5,bahuY=139.5,tonjol=0.,busung=.7),
 'female':dict(T=157,dada=83,perut=71,pinggang=69.5,pinggul=90.5,deltoid=39.5,sendi=30.5,lengan=25.5,siku=22.3,pergelangan=14.6,paha=49.5,lutut=33.5,betis=33,kaki=20.3,selangkang=75.5,bahuY=128.5)}
par=MB.campuran
def build(g):
    b0=MB.make(g,indo=False); return b0,b0['V'],list(par(g))
def ring(V,E,o,n):
    s=(V-o)@n; a,b=s[E[:,0]],s[E[:,1]]; m=(a*b)<0; t=a[m]/(a[m]-b[m]); P=V[E[m,0]]*(1-t)[:,None]+V[E[m,1]]*t[:,None]; return P
def per(P,n):
    if len(P)<6: return 0
    u=np.cross(n,[.3,.2,1.]);u/=np.linalg.norm(u);v=np.cross(n,u); q=np.stack([P@u,P@v],1); h=q[ConvexHull(q).vertices]; return np.linalg.norm(h-np.roll(h,-1,0),axis=1).sum()
class Ukur:
    def __init__(s,g,b0):
        s.g=g; o=Body.__new__(Body); s.o=o; o.g=g; o.F=b0['F'];o.G=b0['G'];o.sk=b0['sk']; m=redmap(o.sk); n=len(b0['V']); W=np.zeros((n,len(RED)))
        for bn,lst in b0['W'].items(): j=RED.index(m[bn]); a=np.array(lst); W[a[:,0].astype(int),j]+=a[:,1]
        o.W=W/np.maximum(W.sum(1,keepdims=True),1e-9); o.body_ids=np.unique(np.concatenate([np.array(f) for f,q in zip(o.F,o.G) if q=='body']))
        T=tri([f for f,q in zip(o.F,o.G) if q=='body']); E=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0)
        aw=o.W[:,[RED.index(x+q) for x in('arm','fore','hand') for q in 'LR']].sum(1); s.Et=E[(aw[E]<.25).all(1)]; L=o.W[:,[RED.index(x+'L') for x in('arm','fore','hand')]].sum(1); s.Ea=E[(L[E]>.55).all(1)]; K=o.W[:,[RED.index(x+'L') for x in('leg','shin','foot')]].sum(1); s.El=E[(K[E]>.5).all(1)]; s.T=T; s.aw=aw
    def set(s,V):
        o=s.o; V=V/10; y0=V[o.body_ids][:,1].min(); V=V.copy(); V[:,1]-=y0; o.V=V; J={k:V[ix].mean(0) for k,ix in o.sk['joints'].items()}; o.J0=J; o.H={r:J[HEADJ[r]+'____head'] for r in RED}; return o
    def __call__(s,V):
        o=s.set(V); Rd=o.dispR(); X=o.skin(o.V,o.W,Rd); _,P=o.pose(Rd); Xf=o.skin(o.V,o.W,o.flatR()); _,Pf=o.pose(o.flatR()); top=X[o.body_ids][:,1].max(); T=WANT[s.g]['T']; sc=T/top; y=np.array([0,1.,0]); r={}
        sh=P['armL'][1]; lg=P['legL'][1]; sp=sh-lg; t=lambda a:per(ring(X,s.Et,np.array([0,a,0]),y),y)
        r['dada']=max(t(sh-(.17+.09*i/4)*sp/.5) for i in range(5)); r['perut']=t(lg+sp*.37); r['pinggang']=min(t(lg+sp*(.25+.05*i)) for i in range(6)); r['pinggul']=max(t(lg-.09+.02*i) for i in range(8))
        ids=o.body_ids[(X[o.body_ids][:,1]<sh+.03)&(X[o.body_ids][:,1]>sh-.12)]; r['deltoid']=2*X[ids][:,0].max(); r['sendi']=2*P['armL'][0]
        a,b=Pf['armL'],Pf['handL']; d=(b-a); L=np.linalg.norm(d); d/=L; A=lambda f:per(ring(Xf,s.Ea,a+d*L*f,d),d); r['lengan']=A(.32); r['siku']=max(A(.52+.03*i) for i in range(5)); r['pergelangan']=min(A(.90+.03*i) for i in range(4))
        a,b=Pf['legL'],Pf['footL']; d=(b-a); L=np.linalg.norm(d); d/=L; A=lambda f:per(ring(Xf,s.El,a+d*L*f,d),d); r['paha']=A(.22); r['lutut']=A((np.linalg.norm(Pf['shinL']-a))/L); r['betis']=max(A(.62+.03*i) for i in range(5)); r['kaki']=min(A(.90+.02*i) for i in range(4))
        q=X[o.body_ids]; m=(np.abs(q[:,0])<.012)&(q[:,1]<lg+.02)&(q[:,1]>lg-.2); r['selangkang']=q[m][:,1].min(); r['bahuY']=sh+.0
        if s.g=='male': # tonjolan dada: beda sisi dada dengan tulang dada, dan dada dengan perut (cm)
            def depan(a): # garis depan badan di ketinggian a, fungsi x
                P=ring(X,s.Et,np.array([0,a,0]),y); P=P[P[:,2]>np.median(P[:,2])]; i=np.argsort(np.abs(P[:,0])); return lambda x:np.interp(x,np.abs(P[i,0]),P[i,2])
            D=[depan(sh-(.17+.09*i/4)*sp/.5) for i in range(-1,5)]; g_=np.linspace(.04,.12,9); r['tonjol']=max((d(g_)-d(0)).max() for d in D); r['busung']=max(d(np.linspace(0,.12,9)).max() for d in D)-depan(lg+sp*.30)(np.linspace(0,.05,4)).max()
        r={k:v*sc for k,v in r.items()}; v=o.V; F=s.T; a,b,c=v[F[:,0]],v[F[:,1]],v[F[:,2]]; r['kg']=abs(np.einsum('ij,ij->i',a,np.cross(b,c)).sum())/6*1e3*(sc/100)**3; r['top']=top; return r
if __name__=='__main__':
    for g in sys.argv[1:] or('male','female'):
        b0,V0,K=build(g); U=Ukur(g,b0); W=WANT[g]; Z=lambda x:MB.tubuh(V0,b0['F'],b0['G'],b0['sk'],g,dict(zip(K,x))); m0=U(V0); keys=[k for k in W if k!='T']
        def f(x):
            u=U(Z(x)); return np.r_[[(u[q]-W[q])*(6 if q=='tonjol' else 1.6) if q in('tonjol','busung') else (u[q]-W[q])/W[q]*(90 if q=='selangkang' else 30) for q in keys],np.asarray(x)*np.array([1.6 if k=='tbadan' else .16 for k in K])]
        s=least_squares(f,np.full(len(K),.1),bounds=([{'otot':-.2,'ideal':-.2,'dorsi':-.25,'dada':-.7,'pek':0,'buncit':0,'maju':0}.get(k,-1.2) for k in K],[{'otot':.5,'dorsi':.4,'maju':.25}.get(k,1.6) for k in K]),diff_step=.03,max_nfev=16); m1=U(Z(s.x))
        print(g,'berat',round(m0['kg'],1),'->',round(m1['kg'],1),'tinggi dasar',round(m1['top'],3))
        for q in keys: print(f'   {q:12s} lama {m0[q]:6.1f}  baru {m1[q]:6.1f}  sasaran {W[q]}')
        print(repr({k:round(float(w),3) for k,w in zip(K,s.x)}))
