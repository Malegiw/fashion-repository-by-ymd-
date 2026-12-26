"""Kepala model (MakeHuman) dibentuk mengikuti kepala foto, tekstur foto dipanggang ke atlas kepala"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from mh import *
import json,igl,scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lm3(V,T,cy,half,f,W=900):
    P=front(V,T,W=W,cy=cy,half=half); id,b,z=rast(P,W,W); L=np.array(json.load(open(f))); X=(V[T][id]*b[...,None]).sum(2); o=np.full((468,3),np.nan); fin=[]
    for i,(x,y,_) in enumerate(L):
        x_,y_=int(np.clip(x,0,W-1)),int(np.clip(y,0,W-1))
        if id[y_,x_]>=0: o[i]=X[y_,x_]
    # bila loncat ke belakang (tepi), buang
    return o,L
def weld(V,F):
    _,fi,w=np.unique(np.round(V*16000).astype(np.int64),axis=0,return_index=True,return_inverse=True); return fi,w.reshape(-1)
def lap(F,n):
    i=np.r_[F[:,0],F[:,1],F[:,2]]; j=np.r_[F[:,1],F[:,2],F[:,0]]; A=sp.coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),(n,n)).tocsr(); A.data[:]=1; d=np.asarray(A.sum(1)).ravel(); return sp.diags(1/np.maximum(d,1))@A
def rbf(src,dst,X,lam=1e-3):
    D=np.linalg.norm(src[:,None]-src[None],axis=2); n=len(src); K=np.block([[D+lam*np.eye(n)*-1,np.c_[np.ones(n),src]],[np.c_[np.ones(n),src].T,np.zeros((4,4))]]); C=np.linalg.solve(K,np.r_[dst,np.zeros((4,3))]); return np.linalg.norm(X[:,None]-src[None],axis=2)@C[:n]+np.c_[np.ones(len(X)),X]@C[n:]
def head(g):
    d,G=body(g); V=d['pos'].astype(float); f=d['m']['face']; ey=np.array(f['eyes'][0]); T=grp(d,0); cut=ey[1]-.235 if g=='m' else ey[1]-.225
    X=V[T].mean(1); k=(X[:,1]>cut)&(np.abs(X[:,0])<.11); T=T[k]; u=np.unique(T); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); F=mp[T]; fi,w=weld(V[u],F); Fw=w[F]; Fw=Fw[(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2])]
    # komponen utama
    n=len(fi); lab=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(Fw)*2),(np.r_[Fw[:,0],Fw[:,1]],np.r_[Fw[:,1],Fw[:,2]])),(n,n)),False)[1]; print(g,'kepala',len(u),n,np.bincount(lab)[:6])
    return dict(d=d,ids=u,F=F,w=w,fi=fi,Vw=V[u][fi],Fw=Fw,ey=ey,cut=cut)
def atlas(h):
    V=h['Vw'].copy(); L=lap(h['Fw'],len(V)); ey=h['ey']; c=np.array([0,ey[1]-.03,ey[2]-.105]); bd=np.unique(np.concatenate([np.asarray(b) for b in igl.boundary_loop(h['Fw'].astype(np.int64)) ]) if isinstance(igl.boundary_loop(h['Fw'].astype(np.int64)),list) else igl.boundary_loop(h['Fw'].astype(np.int64))); S=V.copy()
    for _ in range(26): Sn=L@S; Sn[bd]=S[bd]; S=Sn
    D=nz((S-c)*[1.12,.80,1]); a=nz(np.array([0,-.10,1.])); r=np.cross(np.array([0,1.,0]),a); r=nz(r); up=np.cross(a,r); th=np.arccos(np.clip(D@a,-1,1)); x=D@r; y=D@up; q=np.hypot(x,y)+1e-9; R=np.sin(th/2)**.94; uv=np.stack([.5+.5*R*x/q*.985,.5-.5*R*y/q*.985],1); return uv
if __name__=='__main__':
    for g in 'mf':
        h=head(g); uv=atlas(h); F=h['Fw']; a=uv[F]; ar=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]); print('balik',(np.sign(ar)!=np.sign(np.median(ar))).mean())
        P=np.dstack([a*1000,np.zeros(a.shape[:2])]); im=np.full((1000,1000,3),255,np.uint8)
        for t in a: cv2.polylines(im,[(t*1000*8).astype(int)],True,(60,60,60),1,cv2.LINE_AA,3)
        cv2.imwrite(f'at_{g}.png',im)
