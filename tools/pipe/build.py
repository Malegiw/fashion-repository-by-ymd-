import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import bpy
from kit import *
import json,gzip,base64,sys,time
import bpy; from mathutils.bvhtree import BVHTree
from mathutils import Vector
OUT=f'{SITE}/m/'
os.makedirs(OUT,exist_ok=True)
MAIN,RIB,HARD,SOLE,SKIN,LINE=0,1,2,3,4,5
UV_LENGAN=float(os.environ.get('UV_LENGAN',24)) # derajat
def seamz(k,P,kind):
    aw=ss(.0,.10,k.armt(P)[0])*(P[:,1]>k.armpit-.25)*(np.abs(P[:,0])>.10)
    z=np.interp(P[:,1],k.ys,k.zc); z=z+(np.mean(k.nz)-.012-z)*ss(k.armpit,k.neckY,P[:,1])
    if kind=='legs':
        l=1-ss(k.crotch-.05,k.crotch+.12,P[:,1]); z=z*(1-l)+k.legt(P)[1][:,2]*l; return z
    if kind in('skirt',): return z
    return z*(1-aw)+k.armt(P)[1][:,2]*aw
class G:
    """garment in flat (V) and display (X) pose with extras"""
    def __init__(g,k,V,F,W,X,kind): g.k,g.V,g.F,g.W,g.X,g.kind=k,V,F,W,X,kind; g.parts=[]; g.grp=None; g.N=normals(X,F)
    def patch(g,f,off=.0015,grp=MAIN,mode='near',wall=True,base=None):
        P,F,V,N,W=cut(g.X,g.F,f(g.V),(g.V,g.N,g.W)); 
        if len(F)<4: return
        N/=np.linalg.norm(N,axis=1,keepdims=True); Q=P+N*off
        n=len(Q); VV=[Q];FF=[F];VF=[V];WW=[W];NN=[N]
        if wall:
            from scipy.ndimage import gaussian_filter1d as gf
            for l in loops(F):
                m_=len(l); Pl,Nl=Q[l],N[l]; D=np.roll(Pl,-1,0)-np.roll(Pl,1,0); D=gf(D,2,axis=0,mode='wrap'); T=np.cross(D,Nl); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9)
                wn=T*.85+Nl*.5; r0=np.arange(n,n+m_); r1=r0+m_; n+=2*m_; VV+=[Pl,P[l]-Nl*.001]; VF+=[V[l]]*2;WW+=[W[l]]*2;NN+=[wn,wn]; a1=np.roll(r0,-1);b1=np.roll(r1,-1); FF+=[np.stack([r0,r1,a1],1),np.stack([a1,r1,b1],1)]
        g.extra(np.concatenate(VV),np.concatenate(FF),grp,np.concatenate(VF),np.concatenate(WW),mode=mode,N=np.concatenate(NN))
    def extra(g,X,F,grp,Vf=None,W=None,uv2=None,mode='near',N=None):
        if W is None: (W,Vq),_=transfer(g.X,g.F,[g.W,g.V],X); Vf=Vq if Vf is None else Vf
        g.parts.append(dict(X=X,F=F,grp=grp,V=Vf,W=W,uv2=uv2,mode=mode,N=N))
    def grid(g,Pts,grp,closed=True,uv2=None,mode='near',flip=False):
        """Pts [rows,cols,3] cols along loop"""
        r,c,_=Pts.shape; I=np.arange(r*c).reshape(r,c); a=I[:-1];b=I[1:]
        if closed: a1=np.roll(a,-1,1);b1=np.roll(b,-1,1)
        else: a1=a[:,1:];b1=b[:,1:];a=a[:,:-1];b=b[:,:-1]
        F=np.concatenate([np.stack([a,b,a1],-1).reshape(-1,3),np.stack([a1,b,b1],-1).reshape(-1,3)])
        if flip: F=F[:,::-1]
        g.extra(Pts.reshape(-1,3),F,grp,uv2=None if uv2 is None else uv2.reshape(-1,2),mode=mode)
    def neckloop(g,which='neck'):
        L_=[l for l in loops(g.F)]; V=g.V
        if which=='neck': l=max([l for l in L_ if len(l)>16 and abs(V[l][:,0].mean())<.05],key=lambda l:V[l][:,1].mean())
        q=g.X[l]; s=np.argmin(np.abs(q[:,0])+ (q[:,2]<q[:,2].mean())*9); return np.roll(l,-s)
    def resloop(g,l,n):
        """smooth, resample loop with normal(outward surface), returns P,N(surface),T(tangent away from opening)"""
        from scipy.ndimage import gaussian_filter1d as gf
        P=g.X[l]; N=g.N[l]; d=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))]; s=np.linspace(0,d[-1],n,endpoint=False)
        it=lambda A:np.stack([np.interp(s,d,np.r_[A[:,i],A[0,i]]) for i in range(3)],1)
        P=gf(it(P),n/90,axis=0,mode='wrap');N=gf(it(N),n/40,axis=0,mode='wrap');N/=np.linalg.norm(N,axis=1,keepdims=True)
        D=gf(np.roll(P,-1,0)-np.roll(P,1,0),n/60,axis=0,mode='wrap');D/=np.linalg.norm(D,axis=1,keepdims=True); T=np.cross(D,N)
        c=P.mean(0); 
        if ((P-c)*T).sum()<0: T=-T
        return P,N,T,s,d[-1]
    def button(g,P,N,r=.0055,h=.0018,grp=HARD,seg=10):
        N=N/np.linalg.norm(N); a=np.cross(N,[0,1,.01]);a/=np.linalg.norm(a);b=np.cross(N,a); t=np.linspace(0,2*np.pi,seg,endpoint=False); c=np.outer(np.cos(t),a)+np.outer(np.sin(t),b)
        R=[P+c*r, P+N*h+c*r, P+N*h*1.35+c*r*.8, P+N*h*.9+c*r*.55, np.repeat((P+N*h*.9)[None],seg,0)]
        g.grid(np.stack(R),grp,flip=True)
    def tube(g,C,r,grp,seg=8,closed=False,caps=True):
        C=np.asarray(C); D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); u=np.cross(D[0],[.1,.3,1]);u/=np.linalg.norm(u); R=[]
        r=np.broadcast_to(r,(len(C),)); t=np.linspace(0,2*np.pi,seg,endpoint=False)
        for i in range(len(C)):
            u=u-D[i]*(u@D[i]);u/=np.linalg.norm(u);w=np.cross(D[i],u); R.append(C[i]+r[i]*(np.outer(np.cos(t),u)+np.outer(np.sin(t),w)))
        if caps: R=[np.repeat(C[:1],seg,0)]+R+[np.repeat(C[-1:],seg,0)]
        g.grid(np.stack(R),grp)
    def surf(g,xy,front=True):
        """point on front surface from flat x,y -> X,N"""
        V=g.V; q=V[:,2]>seamz(g.k,V,g.kind); q=q if front else ~q; i=np.where(q)[0]; t=cKDTree(V[i][:,:2]); d,j=t.query(np.atleast_2d(xy),k=4); w=1/(d+1e-4); w/=w.sum(1,keepdims=True); j=i[j]
        return (g.X[j]*w[...,None]).sum(1),(g.N[j]*w[...,None]).sum(1)
def hemroll(X,F,N,skip=None,depth=.012,th=.0022):
    n=len(X);VV=[X];FF=[F];src=[np.arange(n)];NN=[N]
    for l in loops(F):
        if skip is not None and skip(l): continue
        P=X[l]; D=np.roll(P,-1,0)-np.roll(P,1,0); D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9); T=np.cross(N[l],D) # into or away
        # inward (into garment) direction
        adj={}; 
        ref=np.zeros_like(P); cnt=0
        m=np.isin(F,l); inner=F[m.any(1)]; c=X[inner].mean(1).mean(0)
        t=cKDTree(X[F].mean(1)); _,j=t.query(P,k=3); cc=X[F].mean(1)[j].mean(1); s=np.sign(((cc-P)*T).sum()); T=T*s
        a=np.arange(n,n+len(l)); b=a+len(l); n+=2*len(l)
        VV+= [P-N[l]*th-T*.0004, P-N[l]*(th*.6)+T*depth]; NN+=[-T*.7-N[l]*.7,-N[l]]; src+=[l,l]; l1=np.roll(l,-1);a1=np.roll(a,-1);b1=np.roll(b,-1)
        FF+=[np.stack([l1,l,a],1)[:, ::1],np.stack([l1,a,a1],1),np.stack([a1,a,b],1),np.stack([a1,b,b1],1)]
    return np.concatenate(VV),np.concatenate(FF),np.concatenate(src),np.concatenate(NN)
def finish(g,name,*a,**kw):
    try: return finish_(g,name,*a,**kw)
    except Exception as e:
        import traceback; traceback.print_exc(); print('FAILED',name,[(len(l),classify(g.k,g.V[l],g.kind),g.V[l].mean(0).round(2).tolist()) for l in loops(g.F)])
def angkat(k,V,W,sudut=UV_LENGAN):
    """lengan diangkat di pola datar supaya ketiak terbuka seperti baju yang difoto terhampar. Bentuk 3D tidak berubah"""
    V=V.copy()
    for S,sg in(('L',1),('R',-1)):
        w=W[:,[RED.index(x+S) for x in('arm','fore','hand')]].sum(1); w=np.clip(w,0,1); a=np.radians(sudut)*w*w*(3-2*w)*sg; p=k.Pf['arm'+S]; x,y=V[:,0]-p[0],V[:,1]-p[1]; V[:,0]=p[0]+x*np.cos(a)-y*np.sin(a); V[:,1]=p[1]+x*np.sin(a)+y*np.cos(a)
    return V
def finish_(g,name,ids=None,rollskip=None,extra_meta={},snugt=.003,uvflip=None,cover=True,panels=True):
    k=g.k; out=[]; meta=dict(extra_meta)
    if panels:
        sz=seamz(k,g.V,g.kind); f=g.V[:,2]-sz
        (Xf,Ff,Vf,Wf,Nf),(Xb,Fb,Vb,Wb,Nb)=cut(g.X,g.F,f,(g.V,g.W,g.N),both=True)
        uvs=[];cells=[]
        for (V,F,W,s) in((Vf,Ff,Wf,1),(Vb,Fb,Wb,-1)):
            V=angkat(k,V,W) if g.kind in('top','dress') else V; u=arap_uv(V,F,np.stack([V[:,0]*s,V[:,1]],1),it=30); uvs.append(u)
        sc=max(max(np.ptp(u[:,0]),np.ptp(u[:,1])) for u in uvs); sc=.94/sc
        A=[]
        for c,u in enumerate(uvs):
            m=(u.max(0)+u.min(0))/2; A.append(np.stack([(.5+(u[:,0]-m[0])*sc+c)*.5,.5-(u[:,1]-m[1])*sc],1)); cells.append(m)
        meta.update(mpu=1/sc) # metres per cell unit
        # landmarks in front cell coords
        fu=np.stack([A[0][:,0]*2,A[0][:,1]],1); meta['lm']=landmarks(g,Xf,Ff,Vf,fu); 
        meta['outline']=[]
        for ol in loops(Ff)[:2]:
            if len(ol)<40: continue
            q=fu[ol].copy(); st=max(1,len(q)//120)
            if g.kind=='legs' and 'crotch' in meta['lm']:
                cu_,cv_=meta['lm']['crotch']; sx=np.sign(Vf[ol][:,0]); lo_=q[:,1]>cv_; q[:,0]=np.where(lo_&(sx>0),np.maximum(q[:,0],cu_+.004),np.where(lo_&(sx<0),np.minimum(q[:,0],cu_-.004),q[:,0]))
            meta['outline'].append(q[::st].round(4).tolist())
        pan=[(Xf,Ff,Vf,Wf,Nf,A[0],uvs[0]),(Xb,Fb,Vb,Wb,Nb,A[1],uvs[1])]
        for X,F,V,W,N,a,u in pan: out.append(dict(X=X,F=F,N=N,W=W,uv=a,uv2=u,grp=MAIN,V=V))
        # hems as extras from unsplit mesh
        HX,HF,src,HN=hemroll(g.X,g.F,g.N,rollskip); hf=HF[len(g.F):]
        if len(hf): h,hf2,hs,hn=compact(HX,hf,src.astype(float),HN); hs=hs.astype(int); g.parts.append(dict(X=h,F=hf2,grp=MAIN,V=g.V[hs],W=g.W[hs],uv2=None,mode='near',N=hn))
        t=[cKDTree(p[0]) for p in pan]
        chest=np.array([.075,k.armpit-.02]) if g.kind!='legs' else np.array([.10,k.crotch-.12])
        qi=np.argmin(np.hypot(Vf[:,0]-chest[0],Vf[:,1]-chest[1])); cu=A[0][qi]
        for p in g.parts:
            fz=p['V'][:,2]-seamz(k,p['V'],g.kind); 
            N=p['N'] if p['N'] is not None else normals(p['X'],p['F'])
            if p['mode']=='chest':
                q=p['uv2']; tw=lambda x,w:np.abs((x/w)%2-1)*w; uv=np.stack([cu[0]+(tw(q[:,0],.13)-.065)*sc*.5,cu[1]+(tw(q[:,1],.12)-.06)*sc],1); out.append(dict(X=p['X'],F=p['F'],N=N,W=p['W'],uv=uv,uv2=q,grp=p['grp'],V=p['V'])); continue
            ff=fz[p['F']].mean(1)>0
            for c,sel in((0,ff),(1,~ff)):
                if not sel.any(): continue
                X,F,V,W,N2=compact(p['X'],p['F'][sel],p['V'],p['W'],N)[:5]
                (uv,u2),_=transfer(pan[c][0],pan[c][1],[pan[c][5],pan[c][6]],X)
                if p['uv2'] is not None: u2=compact(p['X'],p['F'][sel],p['uv2'])[2]
                out.append(dict(X=X,F=F,N=N2,W=W,uv=uv,uv2=u2,grp=p['grp'],V=V))
    else:
        for p in g.parts:
            N=p['N'] if p['N'] is not None else normals(p['X'],p['F']); q=p['uv'] if 'uv' in p else np.full((len(X_:=p['X']),2),.25)
            out.append(dict(X=p['X'],F=p['F'],N=N,W=p['W'],uv=q,uv2=p['uv2'] if p['uv2'] is not None else np.stack([p['X'][:,2],p['X'][:,1]],1),grp=p['grp'],V=p['V']))
    out.sort(key=lambda o:o['grp'])
    n=0;FF=[];groups=[]
    for o in out:
        FF.append(o['F']+n); n+=len(o['X']); m=3*len(o['F'])
        if groups and groups[-1][0]==o['grp']: groups[-1][2]+=m
        else: groups.append([o['grp'],0 if not groups else groups[-1][1]+groups[-1][2],m])
    cat=lambda q:np.concatenate([o[q] for o in out]); X=cat('X');N=cat('N');N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);F=np.concatenate(FF)
    # fix orientation so faces agree with normals
    fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); bad=(fn*N[F].sum(1)).sum(1)<0; F[bad]=F[bad][:,::-1]
    W=cat('W'); sn=snug(k,X,N,snugt)-X
    meta['groups']=groups; meta['hem']=float(X[out[0]['F'].ravel()][:,1].min()) if 0 else float(X[:,1].min()); meta['top']=float(X[:,1].max())
    if cover: meta['cover']=base64.b64encode(np.packbits(covered(k,g.X,g.F,g.W))).decode()
    write(name,meta,X,N,cat('uv'),cat('uv2'),sn,W,F)
    print(f"  {name}: {len(X)}v {len(F)}f")
    return X,F
def snug(k,X,N,t):
    P=X.copy(); h=.004
    for it in range(8):
        d=k.sdf(P); gr=np.stack([k.sdf(P+np.eye(3)[i]*h)-k.sdf(P-np.eye(3)[i]*h) for i in range(3)],1); l=np.linalg.norm(gr,axis=1,keepdims=True); gr/=np.maximum(l,1e-6)
        P-=gr*np.clip(d-t,-.02,.045)[:,None]*(l>1e-4)
    far=k.sdf(P)>.015
    if far.any():
        d,j=cKDTree(k.bv).query(P[far]); q=P[far]-k.bv[j]; P[far]=k.bv[j]+q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)*t
    D=P-X; L_=np.linalg.norm(D,axis=1); D[L_>.22]*=0
    # smooth displacement
    tr=cKDTree(X); _,j=tr.query(X,k=9); 
    for _ in range(2): D=D[j].mean(1)
    return X+D
BD={}
def snugraw(k,X,t=.002):
    P=X.copy(); h=.004
    for it in range(8):
        d=k.sdf(P); gr=np.stack([k.sdf(P+np.eye(3)[i]*h)-k.sdf(P-np.eye(3)[i]*h) for i in range(3)],1); l=np.linalg.norm(gr,axis=1,keepdims=True); gr/=np.maximum(l,1e-6); P-=gr*np.clip(d-t,-.02,.045)[:,None]*(l>1e-4)
    return P,(np.linalg.norm(P-X,axis=1)<.075)&(np.abs(k.sdf(P))<.012)
BA={} # bobot lengan tiap segitiga badan
def covered(k,X,F,W):
    """segitiga badan yang tertutup kain. Lengan hanya bisa ditutup lengan baju, badan hanya oleh badan baju"""
    v,f=BD[k.g]; c=v[f].mean(1); P,ok=snugraw(k,X); L_=loops(F); b=np.concatenate(L_); e,_=cKDTree(P[b]).query(c); e2,_=cKDTree(X[b]).query(c)
    gw=W[:,[RED.index(x+q) for x in('arm','fore','hand') for q in 'LR']].sum(1); aw=BA[k.g]; d=np.full(len(c),9.)
    for m,q in((aw>.5,gw>.3),(aw<=.5,gw<.75)):
        if m.any() and (q&ok).sum()>8: d[m]=cKDTree(P[ok&q]).query(c[m])[0]
    return (d<.019)&(e>.026)&(e2>.022)
def landmarks(g,X,F,V,uv):
    k=g.k; L_=np.concatenate(loops(F)); P=V[L_]; U=uv[L_]; r={}
    B={}
    for l in loops(g.F):
        q=g.V[l]
        if g.kind in('top','dress') and np.ptp(q[:,1])>.35:
            B.setdefault('neck',[]).append(q[q[:,1]>k.neckY-.05]); B.setdefault('hem',[]).append(q[q[:,1]<q[:,1].min()+.02])
        else: B.setdefault(classify(k,q,g.kind),[]).append(q)
    def near(nm): t=cKDTree(np.concatenate(B[nm])); d,_=t.query(P); return d<max(.004,d.min()+1e-4)
    pt=lambda m,key,mx: U[np.where(m)[0][(np.argmax if mx else np.argmin)(key[m])]]
    if g.kind in('top','dress'):
        n=near('neck'); r['neckR']=pt(n,P[:,0],0); r['neckL']=pt(n,P[:,0],1); r['neckC']=pt(n,P[:,1],0)
        h=near('hem'); r['hemR']=pt(h,P[:,0],0); r['hemL']=pt(h,P[:,0],1)
        s=near('sleeve') if 'sleeve' in B else near('arm')
        for S,sg in(('L',1),('R',-1)):
            q=s&(P[:,0]*sg>0); r['slT'+S]=pt(q,P[:,1],1); r['slB'+S]=pt(q,P[:,1],0)
            lp=min(loops(F),key=lambda l:np.linalg.norm(uv[l]-r['slB'+S],axis=1).min()-1e-6*len(l)); Ul=uv[lp]; ia=np.argmin(np.linalg.norm(Ul-r['slB'+S],axis=1)); ib=np.argmin(np.linalg.norm(Ul-r['hem'+S],axis=1)); m_=len(lp)
            p1=lp[np.arange(ia,ia+(ib-ia)%m_+1)%m_]; p2=lp[np.arange(ib,ib+(ia-ib)%m_+1)%m_]; path=p1 if V[p1][:,1].max()<V[p2][:,1].max() else p2
            ar=path[V[path][:,1].argmax()]; r['arm'+S]=uv[ar]; yh=V[path][:,1].min(); ym=k.waist if g.kind=='dress' else (V[ar][1]+yh)/2; sd=path[(np.abs(V[path][:,0])<np.abs(V[ar][0])+.12)&(V[path][:,1]<V[ar][1]-.05)]; sd=sd if len(sd) else path; r['mid'+S]=uv[sd[np.abs(V[sd][:,1]-ym).argmin()]]
    elif g.kind=='legs':
        w=near('waist'); r['waistR']=pt(w,P[:,0],0); r['waistL']=pt(w,P[:,0],1)
        s=near('sleeve')
        for S,sg in(('L',1),('R',-1)): q=s&(P[:,0]*sg>0); r['hemO'+S]=pt(q,P[:,0]*sg,1); r['hemI'+S]=pt(q,P[:,0]*sg,0)
        q=np.abs(P[:,0])<.03
        t_=k.legt(P,P[:,0])[0]; tm=t_[s].min()*.52
        for S,sg in(('L',1),('R',-1)):
            z=(P[:,0]*sg>.0)&(np.abs(t_-tm)<.03); mxx=np.median(P[z][:,0]*sg); zo=np.where(z&(P[:,0]*sg>mxx))[0]; zi=np.where(z&(P[:,0]*sg<=mxx))[0]; r['kneeO'+S]=U[zo[np.abs(t_[zo]-tm).argmin()]]; r['kneeI'+S]=U[zi[np.abs(t_[zi]-tm).argmin()]]
        r['crotch']=pt(q&(P[:,1]<k.crotch+.08),P[:,1],1)
    else:
        w=near('waist'); r['waistR']=pt(w,P[:,0],0); r['waistL']=pt(w,P[:,0],1); h=near('hem'); r['hemR']=pt(h,P[:,0],0); r['hemL']=pt(h,P[:,0],1)
        ym=(P[w][:,1].mean()+P[h][:,1].mean())/2
        for S,sg in(('L',1),('R',-1)): z=np.where((P[:,0]*sg>.05)&(np.abs(P[:,1]-ym)<.03))[0]; r['mid'+S]=U[z[(P[z][:,0]*sg).argmax()]]
    return {a:[round(float(x),4) for x in b] for a,b in r.items()}
def classify(k,L_,kind):
    c=L_.mean(0)
    if kind=='legs': return 'waist' if abs(c[0])<.05 else 'sleeve'
    if kind=='skirt': return 'waist' if c[1]>k.crotch else 'hem'
    if abs(c[0])>.05: return 'sleeve'
    return 'neck' if c[1]>k.armpit else 'hem'
def enc(a,dt):
    """delta + byte planes"""
    a=np.asarray(a); q=np.round(a).astype(np.int64); d=np.diff(q,axis=0,prepend=np.zeros((1,)+q.shape[1:],np.int64)).T.astype(dt); b=d.reshape(-1).view(np.uint8).reshape(-1,d.dtype.itemsize); return b.T.tobytes()
def write(name,meta,X,N,uv,uv2,sn,W,F):
    # reorder verts by first use
    u,first=np.unique(F.ravel(),return_index=True); o=u[np.argsort(first)]; r=np.zeros(len(X),int)-1; r[o]=np.arange(len(o)); F=r[F]; X,N,uv,uv2,sn,W=[a[o] for a in(X,N,uv,uv2,sn,W)]
    I=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,I,1); w/=w.sum(1,keepdims=True); w8=np.round(w*255); w8[:,0]+=255-w8.sum(1)
    I[w8==0]=0
    parts=[enc(X*16000,np.int16),enc(N*127,np.int8),enc(uv*65535 % 65536,np.uint16),enc((uv2-uv2.min(0))*16000,np.uint16),enc(sn*16000,np.int16),enc(I,np.uint8),enc(w8,np.uint8),enc(F.reshape(-1,1),np.int32)]
    meta.update(n=len(X),f=len(F)); h=json.dumps(meta,separators=(',',':')).encode(); raw=len(h).to_bytes(4,'little')+h+b''.join(parts)
    json.dump({'z':base64.b64encode(gzip.compress(raw,9)).decode()},open((f'{TOOLS}/pola/' if name.startswith('body_') else OUT)+name+'.json','w'))
def settle(k,V,F,W,pinf,frames=80,thick=.005,bend=3e-6,selfr=.008,scale=1.0,side=None,grav=None,sm=2,X0=None,sub=22,mu=.35):
    X0=k.f2d(V,W) if X0 is None else X0; pin=pinf(V,X0)
    X=simulate(X0,V,F,k.sdf,pin=pin,frames=frames,sub=sub,bend=bend,selfr=selfr,thick=thick,scale=scale,side=side,grav=grav,mu=mu)
    return lap_smooth(X,F,sm,uniform='taubin')
