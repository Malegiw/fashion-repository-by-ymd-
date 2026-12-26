import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import numpy as np, ctypes, igl, warnings, io, os, contextlib
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree, ConvexHull
from scipy.ndimage import gaussian_filter
_fd=os.dup(1); 
with open(os.devnull,'w') as dn:
    os.dup2(dn.fileno(),1); import pymeshlab; os.dup2(_fd,1)
L=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/cloth.so')
def tri(F):
    T=[]
    for f in F:
        T.append(f[:3])
        if len(f)==4: T.append([f[0],f[2],f[3]])
    return np.array(T)
def compact(V,F,*A):
    u,i=np.unique(F,return_inverse=True); return (V[u],i.reshape(F.shape))+tuple(a[u] for a in A)
def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def edges(F):
    E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); return np.unique(E,axis=0,return_counts=True)
def loops(F):
    """ordered boundary loops (vertex index arrays), following triangle winding"""
    d={}; S=set(map(tuple,np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]).tolist()))
    for a,b in S:
        if (b,a) not in S: d.setdefault(a,[]).append(b)
    out=[]
    while d:
        s=next(iter(d)); L_=[s]; c=d[s].pop()
        if not d[s]: del d[s]
        while c!=s and c in d:
            L_.append(c); n=d[c].pop(); 
            if not d[c]: del d[c]
            c=n
        out.append(np.array(L_))
    return sorted(out,key=len,reverse=True)
def cut(V,F,f,A=(),keep=1,both=False,eps=0.0):
    """cut mesh along f=0, keep f>0 side. Attributes A interpolated. returns V,F,A (or both sides sharing no verts)"""
    f=f.copy(); f[np.abs(f)<eps]=eps if eps else 0
    f[f==0]=1e-9
    nv=len(V); newV=[];newA=[[] for _ in A]; em={}
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k in em: return em[k]
        a,b=k; t=f[a]/(f[a]-f[b]); newV.append(V[a]*(1-t)+V[b]*t)
        for i,x in enumerate(A): newA[i].append(x[a]*(1-t)+x[b]*t)
        em[k]=nv+len(newV)-1; return em[k]
    P=[];Q=[]
    s=f>0; sf=s[F]; c=sf.sum(1)
    P+=F[c==3].tolist(); Q+=F[c==0].tolist()
    for t,m in zip(F[(c>0)&(c<3)],sf[(c>0)&(c<3)]):
        one=1 if m.sum()==1 else 0
        k=int(np.where(m==one)[0][0]); a,b,d=t[k],t[(k+1)%3],t[(k+2)%3]
        x,y=mid(a,b),mid(a,d)
        X=[[a,x,y]]; Y=[[x,b,d],[x,d,y]]
        (P if one else Q).extend(X); (Q if one else P).extend(Y)
    V2=np.concatenate([V,np.array(newV).reshape(-1,3)]); A2=[np.concatenate([x,np.array(n).reshape((-1,)+x.shape[1:])]) for x,n in zip(A,newA)]
    P=np.array(P,int).reshape(-1,3);Q=np.array(Q,int).reshape(-1,3)
    r=compact(V2,P,*A2)
    if both: return r,compact(V2,Q,*A2)
    return r
def remesh(V,F,h,it=8,feat=35):
    ms=pymeshlab.MeshSet(verbose=False); ms.add_mesh(pymeshlab.Mesh(V,F))
    ms.meshing_merge_close_vertices(threshold=pymeshlab.PureValue(h*.02))
    ms.meshing_isotropic_explicit_remeshing(iterations=it,adaptive=False,targetlen=pymeshlab.PureValue(h),featuredeg=feat,checksurfdist=False)
    m=ms.current_mesh(); return m.vertex_matrix().copy(),m.face_matrix().copy().astype(int)
def biggest(V,F,*A):
    n=len(V); G=sparse.coo_matrix((np.ones(len(F)*3),(np.r_[F[:,0],F[:,1],F[:,2]],np.r_[F[:,1],F[:,2],F[:,0]])),(n,n))
    k,l=sparse.csgraph.connected_components(G,False); c=np.bincount(l[F[:,0]]); return compact(V,F[l[F[:,0]]==c.argmax()],*A)
def transfer(Vs,Fs,As,P):
    d,I,C=igl.point_mesh_squared_distance(P,Vs,Fs)[:3]
    a,b,c=Vs[Fs[I,0]],Vs[Fs[I,1]],Vs[Fs[I,2]]
    v0,v1,v2=b-a,c-a,C-a; d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1)
    de=np.maximum(d00*d11-d01*d01,1e-18); v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;u=1-v-w
    B=np.clip(np.stack([u,v,w],1),0,1);B/=B.sum(1,keepdims=True)
    return [ (A[Fs[I]]*B.reshape(B.shape+(1,)*(A.ndim-1))).sum(1) for A in As],np.sqrt(d)
def lap_smooth(V,F,it=5,lam=.5,fix=None,uniform=True):
    E,_=edges(F); n=len(V); A=sparse.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); d=np.maximum(np.asarray(A.sum(1)),1)
    for _ in range(it):
        for l in ((lam,-lam*1.04) if uniform=='taubin' else (lam,)):
            W=V+l*((A@V)/d-V)
            if fix is not None: W[fix]=V[fix]
            V=W
    return V
def sm_attr(a,F,it=5):
    E,_=edges(F); n=len(a); A=sparse.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); d=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(it): a=.5*a+.5*((A@a).T/d).T
    return a
class SDF:
    def __init__(s,V,F,h=.007,pad=.06,sm=.8):
        lo=V.min(0)-pad; hi=V.max(0)+pad; n=np.ceil((hi-lo)/h).astype(int); s.o=lo;s.h=h;s.n=n
        X=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3)
        t=cKDTree(V); d,_=t.query(X,distance_upper_bound=.05); near=np.isfinite(d)
        g=np.full(len(X),.05); 
        r=igl.signed_distance(X[near],V,F,sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]; g[near]=np.clip(r,-.05,.05)
        # deep inside
        far=~near; w=igl.fast_winding_number(V,F,X[far]) if far.any() else np.zeros(0); q=np.where(far)[0]; g[q[w>.5]]=-.05
        s.g=gaussian_filter(g.reshape(n),sm).astype(np.float32)
    def __call__(s,P):
        from scipy.ndimage import map_coordinates
        return map_coordinates(s.g,((P-s.o)/s.h).T,order=1,mode='nearest')
def simulate(X,Rest,F,sdf,pin=None,tgt=None,side=None,grav=None,frames=90,sub=20,stretch=1e-7,bend=2e-5,thick=.005,mu=.35,selfr=0,damp=.995,scale=1.0):
    N=len(X); E,cn=edges(F); el=np.linalg.norm(Rest[E[:,0]]-Rest[E[:,1]],axis=1)*scale
    # bending: opposite vertices
    M={}; B=[]
    for t in F:
        for k in range(3):
            a,b,c=t[k],t[(k+1)%3],t[(k+2)%3]; key=(min(a,b),max(a,b))
            if key in M: B.append((M[key],c))
            else: M[key]=c
    B=np.array(B,np.int32); bl=np.linalg.norm(Rest[B[:,0]]-Rest[B[:,1]],axis=1)*scale
    rng=np.random.default_rng(1); q=rng.permutation(len(E)); E=E[q].astype(np.int32).copy('C'); el=el[q]
    x=X.astype(np.float64).copy('C'); z=lambda a,d:np.ascontiguousarray(np.full(N,d,float) if a is None else a,dtype=np.float64)
    P=lambda a:a.ctypes.data_as(ctypes.c_void_p); D=ctypes.c_double
    pin=z(pin,0);side=z(side,0);grav=z(grav,1);tgt=np.ascontiguousarray(X if tgt is None else tgt,dtype=np.float64);r=np.ascontiguousarray(Rest,dtype=np.float64); gn=np.array(sdf.n,np.int32);go=np.array(sdf.o,float);g=np.ascontiguousarray(sdf.g)
    L.sim(N,P(x),P(r),len(E),P(E),P(el),len(B),P(B),P(bl),P(pin),P(tgt),P(side),P(grav),P(g),P(gn),P(go),D(sdf.h),frames,sub,D(stretch),D(bend),D(thick),D(mu),D(selfr),D(damp))
    return x
def arap_uv(V,F,uv0,it=40):
    n=len(V); e=[(1,2),(2,0),(0,1)]
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    x=b-a; lx=np.linalg.norm(x,axis=1); x=x/lx[:,None]; w=c-a; cx=(w*x).sum(1); cy=np.linalg.norm(w-cx[:,None]*x,axis=1)
    P=np.zeros((len(F),3,2)); P[:,1,0]=lx; P[:,2,0]=cx; P[:,2,1]=np.maximum(cy,1e-7)
    def cot(i,j,k): u=P[:,j]-P[:,i]; v=P[:,k]-P[:,i]; return (u*v).sum(1)/np.maximum(np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]),1e-9)
    C=np.clip(np.stack([cot(0,1,2),cot(1,2,0),cot(2,0,1)],1),.02,20)
    I=[];J=[];W=[]
    for k,(i,j) in enumerate(e): I+=[F[:,i],F[:,j],F[:,i],F[:,j]];J+=[F[:,j],F[:,i],F[:,i],F[:,j]];W+=[-C[:,k],-C[:,k],C[:,k],C[:,k]]
    M=sparse.coo_matrix((np.concatenate(W),(np.concatenate(I),np.concatenate(J))),(n,n)).tocsc()+sparse.identity(n)*1e-9
    ncomp,lab=sparse.csgraph.connected_components(sparse.coo_matrix((np.ones(len(F)*3),(np.r_[F[:,0],F[:,1],F[:,2]],np.r_[F[:,1],F[:,2],F[:,0]])),(n,n)),False)
    pinv=np.array([np.where(lab==c)[0][0] for c in range(ncomp)]); M=M+sparse.coo_matrix((np.ones(ncomp),(pinv,pinv)),(n,n)).tocsc(); lu=splu(M.tocsc()); u=uv0.copy()
    # orientation: uv triangles must match sign of uv0
    sg=np.sign(((u[F[:,1]]-u[F[:,0]])[:,0]*(u[F[:,2]]-u[F[:,0]])[:,1]-(u[F[:,1]]-u[F[:,0]])[:,1]*(u[F[:,2]]-u[F[:,0]])[:,0]).sum())
    if sg<0: P[:,:,1]*=-1
    for _ in range(it):
        S=np.zeros((len(F),2,2))
        for k,(i,j) in enumerate(e): S+=C[:,k,None,None]*np.einsum('ni,nj->nij',u[F[:,i]]-u[F[:,j]],P[:,i]-P[:,j])
        U,_,Vt=np.linalg.svd(S); R=U@Vt; dn=np.linalg.det(R)<0; U[dn,:,1]*=-1; R=U@Vt
        r=np.zeros((n,2))
        for k,(i,j) in enumerate(e):
            q=C[:,k,None]*np.einsum('nij,nj->ni',R,P[:,i]-P[:,j]); np.add.at(r,F[:,i],q); np.add.at(r,F[:,j],-q)
        r[pinv]+=u[pinv]; u=np.stack([lu.solve(r[:,0]),lu.solve(r[:,1])],1)
    for c in range(ncomp): # rigid align each piece to its flat position
        i=lab==c; a=u[i]-u[i].mean(0); b_=uv0[i]-uv0[i].mean(0); U_,_,Vt=np.linalg.svd(a.T@b_); R=U_@Vt
        if np.linalg.det(R)<0: U_[:,1]*=-1; R=U_@Vt
        u[i]=a@R+uv0[i].mean(0)
    return u
