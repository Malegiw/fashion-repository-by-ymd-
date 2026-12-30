import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from geo import *; from pose import *
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Kit:
    def __init__(k,g):
        b=Body(g); k.g=g;k.b=b; k.m=g=='male'; k.cm=1/90.6 if k.m else 1/86.6 # satuan model per cm pada tinggi rata-rata
        k.Rf=b.flatR(); k.Rd=b.dispR(); k.Gf,k.Pf=b.pose(k.Rf); k.Gd,k.Pd=b.pose(k.Rd)
        T=tri([f for f,q in zip(b.F,b.G) if q=='helper-tights'])
        V,F,W=compact(b.skin(b.V,b.W,k.Rf),T,b.W)
        ms=pymeshlab.MeshSet(verbose=False); ms.add_mesh(pymeshlab.Mesh(V,F)); ms.meshing_surface_subdivision_loop(iterations=2,threshold=pymeshlab.PureValue(0)); m=ms.current_mesh()
        V2,F2=m.vertex_matrix().copy(),m.face_matrix().copy().astype(int); (W2,),_=transfer(V,F,[W],V2)
        k.V,k.F,k.W=V2,F2,W2/W2.sum(1,keepdims=True); k.W=sm_attr(k.W,k.F,6)
        k.N=normals(k.V,k.F); k.Ns=lap_smooth(k.N,k.F,12); k.Ns/=np.linalg.norm(k.Ns,axis=1,keepdims=True)
        BT=tri([f for f,q in zip(b.F,b.G) if q=='body']); k.Bd=b.skin(b.V,b.W,k.Rd); k.BF=BT
        v,f=compact(k.Bd,BT); k.bv,k.bf=v,f; k.sdf=SDF(v,f); yy=k.sdf.o[1]+k.sdf.h*np.arange(k.sdf.n[1]); k.sdf.g=(k.sdf.g-(.012*(1-ss(.07,.13,yy)))[None,:,None]).astype(np.float32)
        i=lambda n:RED.index(n); k.i=i
        k.arm={}
        for S,sg in(('L',1),('R',-1)):
            o=k.Pf['arm'+S]; h=k.Pf['hand'+S]; d=(h-o); L_=np.linalg.norm(d); k.arm[S]=(o,d/L_,L_)
        k.aw=k.W[:,[i('armL'),i('foreL'),i('handL')]].sum(1),k.W[:,[i('armR'),i('foreR'),i('handR')]].sum(1)
        a=k.aw[0]+k.aw[1]; q=(a>.35)&(a<.65); k.armpit=k.V[q][:,1].min(); 
        k.leg={}
        for S,sg in(('L',1),('R',-1)):
            o=k.Pf['leg'+S]; h=k.Pf['foot'+S]; d=(h-o); L_=np.linalg.norm(d); k.leg[S]=(o,d/L_,L_)
        t=k.V[np.abs(k.V[:,0])<.004]; t=t[(t[:,1]<k.Pf['legL'][1]+.02)]; k.crotch=t[:,1].min()
        k.neckY=k.Pf['neck'][1]; q=np.abs(k.V[:,1]-k.neckY)<.01; q&=np.abs(k.V[:,0])<.03; k.nz=(k.V[q][:,2].min(),k.V[q][:,2].max())
        # torso hull table
        k.ys=np.arange(.12,k.armpit+.03,.01); k.th=np.linspace(-np.pi,np.pi,181)[:-1]; k.zc=np.zeros(len(k.ys)); k.Rb=np.zeros((len(k.ys),180))
        tor=k.V[a<.12]
        for n,y in enumerate(k.ys):
            p=tor[np.abs(tor[:,1]-y)<.012][:,[0,2]]; h=p[ConvexHull(p).vertices]; c=np.array([0,(h[:,1].min()+h[:,1].max())/2]); k.zc[n]=c[1]
            q=h-c; u=np.stack([np.sin(k.th),np.cos(k.th)],1)
            r=np.zeros(180)
            for j in range(len(q)):
                A,B=q[j],q[(j+1)%len(q)]; e=B-A; den=u[:,0]*e[1]-u[:,1]*e[0]; t_=(A[0]*e[1]-A[1]*e[0])/np.where(np.abs(den)<1e-9,1e-9,den); s_=(A[0]*u[:,1]-A[1]*u[:,0])/np.where(np.abs(den)<1e-9,1e-9,den)
                ok=(t_>0)&(s_>=-1e-6)&(s_<=1+1e-6); r[ok]=np.maximum(r[ok],t_[ok])
            k.Rb[n]=r
        from scipy.ndimage import gaussian_filter1d as gf
        k.zc=gf(k.zc,3); k.Rb=gf(gf(k.Rb,1.5,axis=0),2,axis=1,mode='wrap')
        yy=(k.ys>k.crotch+.1)&(k.ys<k.armpit-.03); k.waist=k.ys[yy][k.Rb[yy][:,[45,135]].sum(1).argmin()]
        print(g,'neck',k.neckY,'armpit',k.armpit,'crotch',k.crotch,'waist',k.waist,'nz',k.nz)
    def polar(k,P,zc=None):
        z=np.interp(P[:,1],k.ys,k.zc); return np.arctan2(P[:,0],P[:,2]-z),np.hypot(P[:,0],P[:,2]-z),z
    def lookup(k,R,th,y):
        from scipy.ndimage import map_coordinates
        n=np.clip((y-k.ys[0])/.01,0,len(k.ys)-1.001); j=(th+np.pi)/(2*np.pi)*180; return map_coordinates(R,[n,j],order=1,mode='grid-wrap')
    def hang(k,ease,top,drop=0.0,flare=0.0,folds=None):
        """radius table: hangs from `top` downward. ease(y,th)->m; drop = allowed inward slope; flare = outward slope"""
        R=np.zeros_like(k.Rb); Y=k.ys; n0=min(np.searchsorted(Y,top),len(Y)-1)
        for n in range(len(Y)-1,-1,-1):
            e=ease(Y[n],k.th) if callable(ease) else ease; b=k.Rb[n]+e
            R[n]=b if n>=n0 else np.maximum(b,R[n+1]+((flare(Y[n]) if callable(flare) else flare)-(0 if (flare(Y[n]) if callable(flare) else flare)>0 else drop))*.01)
        from scipy.ndimage import gaussian_filter1d as gf
        R=gf(gf(R,2.,axis=0,mode='nearest'),3,axis=1,mode='wrap')
        return R
    def f2d(k,V,W):  # flat -> display
        out=np.zeros_like(V)
        for j,b in enumerate(RED):
            w=W[:,j:j+1]
            if w.max()<=0: continue
            out+=w*(((V-k.Pf[b])@k.Gf[b])@k.Gd[b].T+k.Pd[b])
        return out
    def armt(k,P):
        """arm params: signed side, t along, axis point, radial vec"""
        S=np.where(P[:,0]>=0,0,1); o=np.stack([k.arm['L'][0],k.arm['R'][0]])[S]; d=np.stack([k.arm['L'][1],k.arm['R'][1]])[S]
        t=((P-o)*d).sum(1); a=o+d*t[:,None]; return t,a,P-a
    def legt(k,P,side=None):
        S=np.where((P[:,0] if side is None else side)>=0,0,1); o=np.stack([k.leg['L'][0],k.leg['R'][0]])[S]; d=np.stack([k.leg['L'][1],k.leg['R'][1]])[S]
        t=((P-o)*d).sum(1); a=o+d*t[:,None]; return t,a,P-a
    def upper(k,ease,R,sl_len,sl_ease,sl_r0,sl_taper,neck,ycut):
        """yoke+sleeves shell in flat pose, open at ycut, sleeve end and neck"""
        V=k.V.copy();W=k.W;aw=k.aw[0]+k.aw[1]
        t,ax,rv=k.armt(V); L_=k.arm['L'][2]
        P=V+k.Ns*(ease if np.isscalar(ease) else ease(V))[...,None] if not np.isscalar(ease) else V+k.Ns*ease
        # sleeve
        t,ax,rv=k.armt(P); rho=np.linalg.norm(rv,axis=1); g=ss(.02,.12,t)*ss(.3,.85,aw)
        tgt=np.maximum(rho+sl_ease*ss(0,.12,t),sl_r0-sl_taper*np.maximum(t-.10,0))
        P=np.where(g[:,None]>0,ax+rv/np.maximum(rho,1e-6)[:,None]*(rho+(tgt-rho)*g)[:,None],P)
        # torso hang
        th,r,z=k.polar(P); s=(1-ss(k.armpit-.03,k.armpit+.07,P[:,1]))*(1-ss(.05,.3,aw))
        r2=r+(k.lookup(R,th,P[:,1])-r)*s; P[:,0]=np.where(s>0,np.sin(th)*r2,P[:,0]); P[:,2]=np.where(s>0,z+np.cos(th)*r2,P[:,2])
        A=(W,V)
        P,F,W,V=cut(P,k.F,np.where((V[:,1]>ycut)|(aw>.5),P[:,1]-ycut,P[:,1]-ycut) if sl_len is None else np.maximum(P[:,1]-ycut,-1+2*(k.aw[0]+k.aw[1]>.6)),A); print('u',len(P),P[:,0].max()) if 0 else None
        P,F,W,V=biggest(P,F,W,V)
        if sl_len is not None:
            t,_,_=k.armt(P); aw=W[:,[k.i(x+s) for x in('arm','fore','hand') for s in 'LR']].sum(1)
            P,F,W,V=cut(P,F,np.where(aw>.25,sl_len*L_-t,1.),(W,V)); P,F,W,V=biggest(P,F,W,V)
        P,F,W,V=cut(P,F,neck(P),(W,V)); P,F,W,V=biggest(P,F,W,V)
        return P,F,W
    def neckplane(k,back,front):
        zb,zf=k.nz
        def f(P): 
            h=k.neckY+back+(front-back)*(P[:,2]-zb)/(zf-zb); return np.where(P[:,1]>k.armpit-.02,h-P[:,1],1.)
        return f
    def vneck(k,back,front,depth,width=.07):
        b=k.neckplane(back,front); 
        def f(P):
            a=b(P); y1=k.neckY+front; w=np.clip((P[:,1]-(y1-depth))/depth,0,3)*width-np.abs(P[:,0]); fr=P[:,2]>np.interp(P[:,1],[k.armpit,k.neckY],[k.zc[-1],np.mean(k.nz)])+.0
            return np.where(fr&(P[:,1]>y1-depth-.05),np.minimum(a,-w),a)
        return f
    def scoop(k,back,front,depth,width):
        b=k.neckplane(back,front)
        def f(P):
            a=b(P); y1=k.neckY+front+.012; fr=P[:,2]>np.interp(P[:,1],[k.armpit,k.neckY],[k.zc[-1],np.mean(k.nz)]); e=(np.sqrt((P[:,0]/width)**2+(np.minimum(P[:,1]-y1,0)/depth)**2)-1)*min(width,depth)
            return np.where(fr&(P[:,1]>y1-depth-.05),np.minimum(a,e),a)
        return f
    def loft(k,P,F,W,R,hem,step=.012,folds=None,zoff=0):
        """extend from lowest boundary loop down to hem(th)"""
        lp=min([l for l in loops(F) if abs(P[l][:,0].mean())<.05 and len(l)>20],key=lambda l:P[l][:,1].mean()); 
        q=P[lp]; th,r,z=k.polar(q); y0=q[:,1].mean(); K=max(2,int(round((y0-np.mean([hem(t) for t in th]))/step)))
        rows=[lp]; NV=[P]; n=len(P); NF=[F]
        h=np.array([hem(t) for t in th])
        # evenly spread theta going down
        for i in range(1,K+1):
            y=q[:,1]+(h-q[:,1])*i/K; rr=k.lookup(R,th,np.maximum(y,k.ys[0])); 
            if folds: rr=rr+folds(th,y)
            zz=np.interp(y,k.ys,k.zc); NV.append(np.stack([np.sin(th)*rr,y,zz+np.cos(th)*rr],1)); rows.append(np.arange(n,n+len(lp))); n+=len(lp)
        for a,b in zip(rows[:-1],rows[1:]):
            a2=np.roll(a,-1);b2=np.roll(b,-1); NF.append(np.stack([a,b,a2],1)[:, ::-1]*0+np.stack([a2,a,b],1)); NF.append(np.stack([a2,b,b2],1))
        V=np.concatenate(NV);F2=np.concatenate(NF)
        return V,F2
    def weights(k,P,legs=True):
        (W,),_=transfer(k.V,k.F,[k.W],P); W/=W.sum(1,keepdims=True)
        if not legs:
            for b in('legL','shinL','footL','legR','shinR','footR'): W[:,k.i('hips')]+=W[:,k.i(b)]; W[:,k.i(b)]=0
        return W
def orient(V,F,c):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); m=V[F].mean(1)-c(V[F].mean(1)); return F if (n*m).sum()>0 else F[:,::-1]
