"""Ringkas model kepala GNM (google/GNM, Apache-2.0) menjadi h/gnm.json untuk app.

Sumber: gnm_head.npz v3.0 dari riwayat repo resmi https://github.com/google/GNM (commit fdfa4f1).
Basis identitas dan ekspresi kepala v4.0 sama dengan v3.0 menurut README_HEAD.md di repo itu.
Taruh di $FR_REF/gnm/gnm_head_v3.npz, dan klon repo di $FR_REF/gnm/r (untuk daftar 68 titik).

Isi keluaran: 468 titik FaceMesh + titik tambahan (telinga, rahang bawah, pelipis, tengkorak) di permukaan GNM,
basis identitas dan ekspresi di titik itu, dan bentuk GNM tiap kepala dasar app."""
import os,sys,json,base64; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from paths import SITE,REF
import numpy as np
from scipy.spatial import cKDTree
KI=50; EX=list(range(0,8))+list(range(100,108))+list(range(200,220)); NX=150
d=np.load(f'{REF}/gnm/gnm_head_v3.npz',allow_pickle=False)
T=d['template_vertex_positions'].astype(float); IB=d['vertex_identity_basis'][:KI].astype(float); EB=d['expression_basis'][EX].astype(float); F=d['triangles']
vg=[str(v) for v in d['vertex_group_names']]; grp=lambda n:d['vertex_groups'][vg.index(n)]>.5
ext=grp('skin_exterior'); bad=grp('mouth_sock')|grp('eye_sockets')|grp('ears'); Fe=F[ext[F].all(1)&~bad[F].any(1)]
L68=np.loadtxt(f'{REF}/gnm/r/gnm/shape/data/landmarks/head_sparse_68.txt'); I68=L68[:,[0,2,4]].astype(int); W68=L68[:,[1,3,5]]
# padanan 68 titik klasik di FaceMesh
MP68=[162,234,93,58,172,136,149,148,152,377,378,365,397,288,323,454,389,71,63,105,66,107,336,296,334,293,301,168,197,5,4,75,97,2,326,305,33,160,158,133,153,144,362,385,387,263,373,380,61,39,37,0,267,269,291,405,314,17,84,181,78,82,13,312,308,317,14,87]
pt=lambda X,I,W:(X[I]*W[...,None]).sum(-2)
def closest(P,X,F_):
    C=X[F_].mean(1); _,J=cKDTree(C).query(P,k=24); best=np.full(len(P),9.); bi=np.zeros((len(P),3),int); bw=np.zeros((len(P),3))
    for c in range(24):
        f=F_[J[:,c]]; A,B,D=X[f[:,0]],X[f[:,1]],X[f[:,2]]; ab,ac,ap=B-A,D-A,P-A; d1=(ab*ap).sum(1); d2=(ac*ap).sum(1); aa=(ab*ab).sum(1); cc=(ac*ac).sum(1); b=(ab*ac).sum(1); de=np.maximum(aa*cc-b*b,1e-18); v=(cc*d1-b*d2)/de; w=(aa*d2-b*d1)/de
        W=np.clip(np.stack([1-v-w,v,w],1),0,None); W/=W.sum(1,keepdims=True); e=np.linalg.norm(pt(X,f,W)-P,axis=1); m=e<best; best[m]=e[m]; bi[m]=f[m]; bw[m]=W[m]
    return bi,bw,best
def sim(A,B,w):
    w=w/w.sum(); a=(A*w[:,None]).sum(0); b=(B*w[:,None]).sum(0); U,s,Vt=np.linalg.svd(((A-a)*w[:,None]).T@(B-b)); D=np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))]); R=Vt.T@D@U.T; k=(s*np.diag(D)).sum()/((A-a)**2*w[:,None]).sum(); return k,R,b-k*R@a
def fit(P,ok,it=14,lam=1.,sig=.0012):
    """titik kepala app -> bentuk GNM, dengan padanan permukaan yang diperbarui tiap putaran"""
    X=T; I=np.zeros((468,3),int); W=np.zeros((468,3)); use=np.zeros(468,bool); use[MP68]=1; I[MP68]=I68; W[MP68]=W68; ne=len(EX)
    for k in range(it):
        s,R,t=sim(pt(X,I[use],W[use]),P[use],np.where(ok[use],1.,.25)); Q=(P-t)@R/s
        if k>=2: I,W,e=closest(Q,X,Fe); use=e<(.02 if k<6 else .008)
        a0=pt(T,I[use],W[use]); J=np.concatenate([np.stack([pt(b,I[use],W[use]) for b in IB]),np.stack([pt(b,I[use],W[use]) for b in EB])]).reshape(KI+ne,-1).T; w=np.repeat(np.where(ok[use],1.,.3),3)/(.004 if k<4 else sig)
        J=J*w[:,None]; x=np.linalg.solve(J.T@J+np.diag(np.r_[np.full(KI,lam),np.full(ne,lam*2.5)]**2),J.T@((Q[use]-a0).ravel()*w)); X=T+np.tensordot(x[:KI],IB,1)+np.tensordot(x[KI:],EB,1)
    return dict(b=x[:KI],e=x[KI:],s=s,R=R,t=t,I=I,W=W,X=X,err=np.linalg.norm(pt(X,I,W)-Q,axis=1),use=use)
if __name__=='__main__':
    res={}; LM={}
    for n in('m1','m2','m3','f1','f2','f3'):
        k=json.load(open(f'{SITE}/h/{n}_k.json')); P=np.frombuffer(base64.b64decode(k['lm']),'<i2').reshape(3,468).T/16000.; ok=np.array([c=='1' for c in k['ok']]); r=res[n]=fit(P,ok); LM[n]=P
        print(n,'skala %.4f'%r['s'],'galat rata-rata %.2f mm'%(r['err'][ok].mean()*1e3))
    B=np.stack([pt(T,r['I'],r['W']) for r in res.values()]); M=np.median(B,0); sd=np.linalg.norm(B-M,axis=2).mean(0); I,W,_=closest(M,T,Fe)
    # titik tambahan: menyebar di telinga, rahang bawah, pelipis, tengkorak; tidak di dekat 468 titik
    L=pt(T,I,W); eye=pt(T,I[[33,133,362,263]],W[[33,133,362,263]]).mean(0); c=np.where(ext&~grp('mouth_sock')&~grp('eye_sockets'))[0]; Y=T[c]-eye; far=cKDTree(L).query(T[c])[0]>.012
    # lubang hidung dan mata bukan titik luar
    c=c[far&(Y[:,1]>-.155)&(Y[:,1]<.15)&~((np.abs(Y[:,0])<.03)&(Y[:,2]>-.03)&(Y[:,1]<.02)&(Y[:,1]>-.09))]; ear=grp('ears')[c]; S=[c[np.argmin(np.abs(T[c]-L[10]).sum(1))]]; D=np.linalg.norm(T[c]-T[S[0]],axis=1)
    for _ in range(NX-1): j=np.argmax(D*np.where(ear,1.6,1.)); S.append(c[j]); D=np.minimum(D,np.linalg.norm(T[c]-T[c[j]],axis=1))
    S=np.array(S); I=np.concatenate([I,np.repeat(S[:,None],3,1)]); W=np.concatenate([W,np.tile([1.,0,0],(NX,1))]); A=pt(T,I,W); BB=np.concatenate([np.stack([pt(b,I,W) for b in IB]),np.stack([pt(b,I,W) for b in EB])])
    sc=np.abs(BB).max((1,2)); q=np.round(BB/sc[:,None,None]*127).astype(np.int8); print('galat bulat maks mm',np.abs(q/127*sc[:,None,None]-BB).max()*1e3)
    b64=lambda a:base64.b64encode(a.tobytes()).decode(); R5=lambda a:[round(float(v),5) for v in np.ravel(a)]
    json.dump(dict(n=468,x=NX,k=KI,e=len(EX),a=b64(np.round(A*60000).astype('<i2')),sc=[float('%.4g'%v) for v in sc],q=b64(q),w=R5(np.clip(.0008/np.clip(sd,.0008,.006),.15,1)),base={n:dict(b=R5(r['b']),e=R5(r['e']),s=round(float(r['s']),5),R=R5(r['R']),t=R5(r['t'])) for n,r in res.items()}),open(f'{SITE}/h/gnm.json','w'),separators=(',',':')); print('h/gnm.json',os.path.getsize(f'{SITE}/h/gnm.json')//1024,'KB')
