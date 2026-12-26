import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from warp import *
from PIL import Image
N=2048
def uvatlas(g):
    U=np.load(f'slim_{g}.npy'); R=np.abs(U).max(); r=np.linalg.norm(U,axis=1); a=1.1; R2=r.max()*1.001; k=(1+a)/(1+a*r/R2); V=U*k[:,None]; lo,hi=V.min(0),V.max(0); s=(hi-lo).max()*1.012; c=(lo+hi)/2; return .5+(V-c)/s
def dil(im,mask,it=40):
    im=im.astype(np.float32); m=mask.astype(np.float32); k=np.ones((3,3),np.float32)
    for _ in range(it):
        s=cv2.filter2D(im*m[...,None],-1,k); w=cv2.filter2D(m,-1,k); n=(m<.5)&(w>0); im[n]=s[n]/w[n][:,None]; m[n]=1
    return im,m
def pyr(im,mask): # isi lubang halus
    if min(im.shape[:2])<4: return np.where(mask[...,None]>0,im,(im*mask[...,None]).sum((0,1))/(mask.sum()+1e-6))
    h,w=im.shape[:2]; m=cv2.resize(mask,(w//2,h//2),interpolation=cv2.INTER_AREA); d=cv2.resize(im*mask[...,None],(w//2,h//2),interpolation=cv2.INTER_AREA)/np.maximum(m,1e-6)[...,None]; lo=pyr(d,(m>0).astype(np.float32)*np.minimum(1,m*4)); up=cv2.resize(lo.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR); return im*mask[...,None]+up*(1-mask[...,None])
def bake(r,n=N):
    g=r['g']; uv=uvatlas(g); F=r['Fp']; wl=r['wl']; X=r['X']; P=np.zeros((len(F),3,3)); P[...,0]=uv[F][...,0]*n; P[...,1]=(1-uv[F][...,1])*n; P[...,2]=0
    id,b,_=rast(P,n,n); m=id>=0; Fx=wl[F]; pos=(X[Fx][id]*b[...,None]).sum(2)[m]; nrm=vn(X,Fx); nn=nz((nrm[Fx][id]*b[...,None]).sum(2)[m]); at=lambda A:(A[Fx][id]*b[...,None] if A.ndim>1 else A[Fx][id]*b).sum(2)
    uc=r['UVr'].mean(1); el=lambda u:((uc[:,0]-u)/.056)**2+((uc[:,1]-.648)/.082)**2<1
    kt=r['comp']&~r['eb']&(((uc[:,1]>.30)&~((uc[:,0]<.15)&(uc[:,1]<.42)))|((uc[:,1]>.20)&(np.abs(uc[:,0]-.5)<.12)))&~el(.25)&~el(.75); idx=np.where(kt)[0]; Tr=r['Tr'][idx]; Vr=r['Vr']
    out=np.zeros((len(pos),2)); fr=np.zeros(len(pos),int); dd=np.zeros(len(pos)); bb=np.zeros((len(pos),3))
    for s in range(0,len(pos),400000):
        q=slice(s,s+400000); dist,i,c=cp(pos[q],Vr,Tr); t=Vr[Tr[i]]; bc=np.clip(bary(c,t[:,0],t[:,1],t[:,2]),0,1); out[q]=(r['UVr'][idx[i]]*bc[...,None]).sum(1); fr[q]=idx[i]; dd[q]=dist; bb[q]=bc
    col=np.zeros((n,n,3),np.float32); src=r['im']; ss2=cv2.GaussianBlur(src,(0,0),.5); mx=np.zeros((n,n),np.float32); my_=mx.copy(); mx[m]=out[:,0]*src.shape[1]-.5; my_[m]=(1-out[:,1])*src.shape[0]-.5; col=cv2.remap(ss2,mx,my_,cv2.INTER_CUBIC).astype(np.float32); col[~m]=0
    return dict(uv=uv,id=id,b=b,m=m,col=col,pos=pos,nn=nn,fr=fr,suv=out,dd=dd,bb=bb,ear=at(r['ear']),inner=at(r['inner']),Fx=Fx)
if __name__=='__main__':
    o=[];p=[]
    for g,t in(('m','Male_10'),('f','Female_11')):
        r=fitrb(g,t); k=bake(r); c=np.clip(k['col'],0,255).astype(np.uint8); Image.fromarray(c).save(f'raw_{t}.png'); o.append(cv2.resize(c,(900,900),interpolation=cv2.INTER_AREA)); u=k['uv'][r['Fp']]
        for rot in(0,.7,1.4): p.append(cv2.resize(shade(r['X'],k['Fx'],None,r['ey'][1],rot=rot,uv=u,im=np.clip(dil(k['col'],k['m'],6)[0],0,255).astype(np.uint8),half=.15,flat=False),(600,600)))
    Image.fromarray(np.vstack([np.hstack(o)[:, :1800],np.hstack(p[:3]),np.hstack(p[3:])])).save(f'{WORK}/v.jpg')
