import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from fit import *; import pickle,igl
def run(g):
    p=pickle.load(open(f'patch_{g}.pkl','rb')); X,F=p['X'],p['F'].astype(np.int64); n=len(X); L_=[np.asarray(l) for l in igl.boundary_loop_all(F)]; L_.sort(key=len,reverse=True); print([len(l) for l in L_]); b=L_[0]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X[np.r_[b,b[:1]]],axis=0),axis=1))]; t=s[:-1]/s[-1]*2*np.pi; bc=np.stack([np.cos(t),np.sin(t)],1)
    m_=L_[1]; Fo=F; XF=np.r_[X,[X[m_].mean(0)]]; F=np.r_[F,np.stack([np.roll(m_,-1),m_,np.full(len(m_),n)],1)]; n+=1
    A=lap(F,n); M=(sp.eye(n)-A).tolil(); M[b]=0; 
    for i in b: M[i,i]=1
    rh=np.zeros((n,2)); rh[b]=bc; U=sl.spsolve(M.tocsc(),rh)
    ar=lambda U,F=F:(U[F[:,1],0]-U[F[:,0],0])*(U[F[:,2],1]-U[F[:,0],1])-(U[F[:,2],0]-U[F[:,0],0])*(U[F[:,1],1]-U[F[:,0],1])
    if np.median(ar(U))<0: U[:,0]*=-1
    print('balik awal',(ar(U)<=0).sum()); A3=np.linalg.norm(np.cross(XF[F[:,1]]-XF[F[:,0]],XF[F[:,2]]-XF[F[:,0]]),axis=1).sum(); U*=np.sqrt(A3/ar(U).sum())
    dt=igl.slim_precompute(np.asfortranarray(XF),np.asfortranarray(F.astype(np.int32)),np.asfortranarray(U),igl.MappingEnergyType.SYMMETRIC_DIRICHLET,np.zeros(0,np.int32),np.zeros((0,2),order='F'),0.)
    U=np.asarray(igl.slim_solve(dt,40))[:,:2]; print('balik',(ar(U)<=0).sum()); U=U[:-1]; F=Fo; ar_=ar; ar=lambda U:ar_(U,Fo)
    # arahkan: hidung di tengah, ke atas = +v
    d,_=body(g); ey=np.array(d['m']['face']['eyes'][0]); no=np.argmin(np.linalg.norm(X-[0,ey[1]-.04,ey[2]+.05],axis=1)); fo=np.argmin(np.linalg.norm(X-[0,ey[1]+.06,ey[2]+.02],axis=1)); q=nz(U[fo]-U[no]); R=np.array([[q[1],-q[0]],[q[0],q[1]]]); U=(U-U[no])@R.T
    if U[np.argmax(X[:,0])][0]<0: print('cermin'); U[:,0]*=-1
    # simetri: rata2 dgn pasangan cermin
    tr=cKDTree(X); dm,j=tr.query(X*[-1,1,1]); print('cermin maks',dm.max()); c=np.abs(X[:,0])<1e-5; 
    U2=U.copy(); ok=~c; U2[ok]=(U[ok]+U[j[ok]]*[-1,1])/2; q=c&(np.abs(U[:,0])<.03); U2[q,0]=0; U=U2; print('balik sim',(ar(U)<=0).sum())
    return p,U,ar
if __name__=='__main__':
    for g in 'mf':
        p,U,ar=run(g); r=np.hypot(*U.T); print(U.min(0),U.max(0)); np.save(f'slim_{g}.npy',U); a=U-U.min(0); a/=a.max(); im=np.full((1200,1200,3),255,np.uint8)
        for t in p['F']: cv2.polylines(im,[((a[t]*[1,-1]+[0,1])*1190*8).astype(int)],True,(60,60,60),1,cv2.LINE_AA,3)
        cv2.imwrite(f'at_{g}.png',im)
