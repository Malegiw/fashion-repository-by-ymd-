import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import bpy
from clothes import *
from skimage.measure import marching_cubes
import sys
def head_info(k):
    b=k.b; I=[np.unique(np.concatenate([np.array(f) for f,q in zip(b.F,b.G) if q==n])) for n in('helper-l-eye','helper-r-eye')]
    e=np.stack([k.Bd[i].mean(0) for i in I]); T=k.bv[:,1].max(); hb=k.bv[k.bv[:,1]>e[0,1]-.02]; return e,T,(hb[:,2].min(),hb[:,2].max())
class HG(G): pass
def simplepart(g,X,F,grp,bone,uv2=None,N=None,uv=None):
    W=np.zeros((len(X),len(RED)));W[:,g.k.i(bone)]=1; p=dict(X=X,F=F,grp=grp,V=X,W=W,uv2=uv2,mode='near',N=N); 
    if uv is not None: p['uv']=uv
    g.parts.append(p)
def headmesh(k,h=.004,off=0.,ybot=None):
    """closed smooth head surface (display pose) via marching cubes of an inflated sdf"""
    s=k.sdf; e,T,zz=head_info(k); lo=np.array([-.13,(ybot or e[0,1]-.16),-.16]); hi=np.array([.13,T+.06,.20]); n=np.ceil((hi-lo)/h).astype(int)
    P=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1); d=s(P.reshape(-1,3)).reshape(n); return P,d,lo,h
def hair(k):
    m=k.m; e,T,zz=head_info(k); ey=e[0,1]; H=T-ey; tag='_'+k.g[0]; zc=(zz[0]+zz[1])/2-.005; print('  head',ey,T,zz,H)
    v,f=k.bv,k.bf; # scalp = head surface remeshed
    q=v[:,1]>ey-.13; F=f[q[f].all(1)]; V,F=compact(v,F); 
    # smooth scalp ignoring ears: use mc of smoothed hull
    P,d,lo,h=headmesh(k,.004); 
    from scipy.ndimage import gaussian_filter
    def surf(off,sm=2.5):
        g_=gaussian_filter(np.clip(d,-.03,.045),sm); vv,ff,_,_=marching_cubes(g_,off); vv=vv*h+lo; return biggest(vv,ff.astype(int))
    def polar(V): p=np.arctan2(np.abs(V[:,0]),V[:,2]-zc); el=np.arctan2(V[:,1]-(ey+.02),np.hypot(V[:,0],V[:,2]-zc)); return np.degrees(p),el
    def line(ph,styl): # lowest hair height by azimuth
        front=ey+H*(.60 if m else .66)
        X=[0,25,48,62,74,84,92,104,118,135,180]; 
        Y=[front,front+.002,front-.006,front-.030,ey+.010,ey-.022 if m else ey-.012,ey+.012,ey+.010,ey-.055,ey-.088,ey-.096]
        return np.interp(ph,X,Y)
    rng=np.random.default_rng(4)
    def shell(name,thick,strand,lineoff=0.,extra=None,base=.003,sm=2.):
        V,F=surf(base,sm); ph,el=polar(V); f=V[:,1]-line(ph,0)-lineoff; V,F,f2=cut(V,F,f,(f[:,None],)); V,F=biggest(V,F); V,F=remesh(V,F,.0042,it=5)
        N=normals(V,F); ph,el=polar(V); f=V[:,1]-line(ph,0)-lineoff
        t=thick(V,ph,el)*ss(-.001,.022,f)
        s=strand(V,ph,el); X=V+N*(t+s*ss(0,.02,f))[:,None]; X=lap_smooth(X,F,1)
        g=HG(k,V,F,None,X,'hair'); simplepart(g,X,F,MAIN,'head'); 
        if extra: extra(g)
        finish(g,name,cover=False,panels=False)
    def groove(u,amp,freq,seed=0): 
        r=np.random.default_rng(seed); out=0
        for i in range(5): out=out+np.sin(u*freq*(1+i*.63)+r.uniform(0,6))/(1+i*.6)
        return out*amp
    if m:
        # side-part crop with volume
        def th(V,ph,el): top=ss(ey+H*.35,ey+H*.95,V[:,1]); fr=ss(-.02,.09,V[:,2]-zc); part=np.exp(-((V[:,0]-.032)/.007)**2)*top*fr; return .004+.017*top+.012*top*fr*(1+.5*ss(.03,-.05,V[:,0]))-.013*part
        shell('hair1_m',th,lambda V,ph,el:groove(V[:,2]*1.0+V[:,1]*.9+.5*V[:,0]*np.where(V[:,0]>.032,-1,1)*0+ (V[:,2]-zc)*.6,.0007,210,1)*ss(ey,ey+.05,V[:,1])+groove(V[:,0]*1.1-V[:,2]*.6,.0006,190,2)*ss(ey+H*.4,ey+H*.8,V[:,1]))
        def th2(V,ph,el): return .0035+.004*ss(ey+H*.2,ey+H*.9,V[:,1])
        shell('hair2_m',th2,lambda V,ph,el:(rng.random(len(V))-.5)*.0012)
        def th3(V,ph,el): top=ss(ey+H*.2,ey+H*.9,V[:,1]); return .007+.013*top+.0035*np.sin(V[:,0]*120+np.sin(V[:,2]*60)*1.5)*top+.003*np.sin(V[:,2]*130+V[:,0]*60)*top
        shell('hair3_m',th3,lambda V,ph,el:groove(V[:,2]+V[:,0]*.7,.0008,180,3),lineoff=-.004)
    else:
        def thb(V,ph,el): part=np.exp(-((V[:,0]-.0)/.0035)**2)*ss(0,.05,V[:,2]-zc)*.004; return .009+.004*ss(ey+H*.4,ey+H,V[:,1])-part
        stb=lambda V,ph,el:groove(np.degrees(np.arctan2(V[:,1]-(ey+.01),V[:,2]-(zc-.05)))*.0174+V[:,0]*2,.00055,60,5)
        def bun(g):
            c=np.array([0,ey+.045,zz[0]-.022]); n1,n2=46,30; u=np.linspace(0,2*np.pi,n1,endpoint=False); w=np.linspace(0.02,np.pi-.02,n2); U,W_=np.meshgrid(u,w); r=.041*(1+.030*np.sin(U*3+W_*5)+.018*np.sin(U*7-W_*4)); X=np.stack([c[0]+r*np.sin(W_)*np.cos(U)*1.05,c[1]+r*np.sin(W_)*np.sin(U),c[2]-r*np.cos(W_)*.72+.0],-1)
            I=np.arange(n1*n2).reshape(n2,n1);a=I[:-1];b=I[1:];a1=np.roll(a,-1,1);b1=np.roll(b,-1,1);F=np.concatenate([np.stack([a,b,a1],-1).reshape(-1,3),np.stack([a1,b,b1],-1).reshape(-1,3)]); X=X.reshape(-1,3); N=X-c;simplepart(g,X,F if (normals(X,F)*N).sum()>0 else F[:,::-1],MAIN,'head',N=None)
        shell('hair2_f',thb,stb,extra=bun)
        # long hair: hang from head hull
        for name,ylen,vol in(('hair1_f',k.armpit+.03,.013),('hair3_f',ey-.112,.017)):
            yy=np.arange(T+.03,ylen-.001,-.004); th=np.radians(np.linspace(-180,180,241)[:-1]); hv=k.bv; R=[];prev=None
            body=k.bv
            for y in yy:
                rr=np.arange(0,.17,.002); ysm=y-(vol*.9)*ss(ey+.03,T,y); Q=np.stack([np.outer(np.sin(th),rr),np.full((240,len(rr)),ysm),zc+np.outer(np.cos(th),rr)],-1); dd=k.sdf(Q.reshape(-1,3)).reshape(240,-1); ins=dd<0
                if y<=ey-.12: ins&=(np.abs(Q[...,0])<.10)&(Q[...,2]<zc+.03)
                r=np.where(ins.any(1),rr[ins.shape[1]-1-ins[:,::-1].argmax(1)],0.)
                R.append(r)
            R=np.array(R); top=yy>ey+.02; Rm=R.copy()
            for i in range(1,len(yy)): 
                if yy[i]<ey+.03: Rm[i]=np.maximum(np.where(yy[i]>ey-.13,R[i]*0,R[i]*np.where(np.abs(np.degrees(th))>60,1,0)),Rm[i-1]-(.0006 if yy[i]<ey-.04 else 0))
            from scipy.ndimage import gaussian_filter1d as gf
            Rm=gf(gf(Rm,3,axis=1,mode='wrap'),2.5,axis=0,mode='nearest')
            dome=T-yy; volu=vol*ss(-.02,.035,dome)+.002; at=np.abs(np.degrees(th)); 
            strand=sum(np.sin(th*fq+ph_)*am for fq,ph_,am in((23,1,.0012),(41,2,.0010),(67,.5,.0007),(9,.3,.002)))
            X=[]
            for i,y in enumerate(yy):
                rad=np.maximum(Rm[i],0.0); d_=T+.010-y; cap_=np.sqrt(np.clip(1-((H+.03-d_)/(H+.03))**2,0,1)) if y>ey+.03 else 1.
                r=(rad+volu[i]+strand*ss(0,.08,d_))
                if y<ey-.05: r=r+.004*np.sin(th*5+y*30)*ss(ey-.05,ey-.16,y)-.012*ss(ylen+.05,ylen,y)*(1 if name=='hair3_f' else .5)
                X.append(np.stack([np.sin(th)*r,np.full(240,y),zc+np.cos(th)*r],1))
            X=np.stack(X); keep=(X[:,0,1]<T+.012); X=X[keep]; n0,n1=X.shape[:2]; I=np.arange(n0*n1).reshape(n0,n1);a=I[:-1];b=I[1:];a1=np.roll(a,-1,1);b1=np.roll(b,-1,1);F=np.concatenate([np.stack([a,b,a1],-1).reshape(-1,3),np.stack([a1,b,b1],-1).reshape(-1,3)]); V=X.reshape(-1,3)
            c0=np.r_[len(V)]; V=np.concatenate([V,[[0,V[:240,1].max()+.004,V[:240,2].mean()]]]); F=np.concatenate([F,np.stack([np.arange(240),np.roll(np.arange(240),-1),np.full(240,len(V)-1)],1)])
            ph=np.degrees(np.arctan2(np.abs(V[:,0]),V[:,2]-zc)); lim=np.interp(V[:,1],[ylen,ey-.10,ey-.02,ey+H*.45,ey+H*.60,ey+H*.78,T+.05],[64,60,58,50,33,0,-9]) if name=='hair3_f' else np.interp(V[:,1],[ylen,k.neckY,ey-.11,ey-.02,ey+H*.45,ey+H*.60,ey+H*.78,T+.05],[128,118,96,70,52,33,0,-9]) # open face
            side=ph-lim; V,F=cut(V,F,side,())[:2]; V,F=biggest(V,F)[:2]
            V=lap_smooth(V,F,2)
            for l in loops(F):
                P_=V[l]; kp=P_[:,1]<P_[:,1].min()+.006
                for _ in range(26): P_=np.where(kp[:,None],P_,.5*P_+.25*(np.roll(P_,1,0)+np.roll(P_,-1,0)))
                V[l]=P_
            V,F=remesh(V,F,.0062,it=4,feat=180); V=smloop(V,F,8); N=normals(V,F); c=np.array([0,ey,zc]); 
            if ((V-c)*N).sum()<0: F=F[:,::-1];N=-N
            XX,FF,src,_=hemroll(V,F,N,depth=.010,th=.004); g=HG(k,V,F,None,V,'hair'); simplepart(g,XX,FF,MAIN,'head'); finish(g,name,cover=False,panels=False)
def facemeta(k):
    b=k.b; J={}
    e,T,zz=head_info(k); dj=lambda n:k.b.skin(np.array([b.J0[n]]),np.eye(len(RED))[[k.i('head')]],k.Rd)[0].round(5).tolist()
    for n in('oculi01.L','oculi02.L','oris03.L','oris05','oris01','oris02','oris04.L','oris06','levator02.L','risorius02.L','special03'):
        for p in('____head','____tail'):
            if n+p in b.J0: J[n+p[4:]]=dj(n+p)
    print({a:[round(x,4) for x in c] for a,c in J.items()}); return dict(eyes=e.round(5).tolist(),top=float(T),J=J)
# ---------- shoes
def footpts(k,pitch=0.,ball=.055):
    """left foot skin mesh (display pose), optionally in high-heel pose. returns V,F,W,mask faces index into body, rise"""
    v,f=BD[k.g]; sel=(v[f][:,:,1]<.20).all(1)&(v[f][:,:,0]>0).all(1); F=f[sel]
    an=k.Pd['footL']; V=v.copy(); rise=0.
    if pitch:
        foot=v[(v[:,0]>0)&(v[:,1]<.03)]; zb=foot[:,2].min()+(np.ptp(foot[:,2]))*.70; c=np.array([0,.012,zb]); 
        t=ss(zb+.018,zb-.022,V[:,2]); a=np.radians(pitch)*t; y=V[:,1]-c[1];z=V[:,2]-c[2]; X=V.copy(); X[:,1]=c[1]+y*np.cos(a)-z*np.sin(a); X[:,2]=c[2]+y*np.sin(a)+z*np.cos(a)
        a=np.radians(pitch); y,z=an[1]-c[1],an[2]-c[2]; an2=np.array([an[0],c[1]+y*np.cos(a)-z*np.sin(a),c[2]+y*np.sin(a)+z*np.cos(a)]); d=an-an2; X+=d; rise=-d[1]
        w=ss(an[1]+.045,an[1]-.02,v[:,1])[:,None]; V=v*(1-w)+X*w
    return V,F,np.where(sel)[0],rise
def mc_sdf(V,F,lo,hi,h=.0025):
    n=np.ceil((hi-lo)/h).astype(int); P=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); d=igl.signed_distance(P,V,F,sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]; return P,d,n
def shoe(k,name,kind):
    m=k.m; pitch=34 if kind=='heel' else 0; V,F,bi,rise=footpts(k,pitch); v0,f0=compact(V,F); an=k.Pd['footL'].copy()
    foot=v0[(v0[:,1]<.09-rise)]; lo=v0.min(0)-.03; hi=v0.max(0)+.03; hi[1]=.215; 
    # closed foot: hull per z-slice below instep
    from scipy.spatial import Delaunay
    P,d,n=mc_sdf(v0,f0,lo,hi)
    fl=v0[v0[:,1]<(.055-rise if not pitch else .30)]
    # toe box hull: slices along z
    zs=np.arange(fl[:,2].min(),fl[:,2].max(),.004); 
    if not pitch:
        hullp=v0[v0[:,1]<.060]; tri_=ConvexHull(hullp); hv=hullp; hd=igl.signed_distance(P,hv,tri_.simplices if 0 else orient(hv,tri_.simplices,lambda p:hv.mean(0)),sign_type=igl.SIGNED_DISTANCE_TYPE_WINDING_NUMBER)[0]
        toe=ss(foot[:,2].max()-.13,foot[:,2].max()-.07,P[:,2]); dd=np.minimum(d,hd+.004+.030*(1-toe))
    else:
        zt=v0[:,2].max(); hp=v0[(v0[:,2]>zt-.095)]; tr=ConvexHull(hp); hd=igl.signed_distance(P,hp,orient(hp,tr.simplices,lambda p:hp.mean(0)),sign_type=igl.SIGNED_DISTANCE_TYPE_WINDING_NUMBER)[0]; dd=np.minimum(d,hd+.02*ss(zt-.06,zt-.095,P[:,2]))
    off={'sneaker':.0085,'boot':.0085,'loafer':.0060,'heel':.0030,'sandal':.0045}[kind]
    if not pitch: dd=np.minimum(dd,.05)-0; 
    from scipy.ndimage import gaussian_filter
    g3=gaussian_filter(np.clip(dd.reshape(n),-.03,.03),2.4 if not pitch else 1.4); X,Fm,_,_=marching_cubes(g3,off); X=X*.0025+lo; X,Fm=biggest(X,Fm.astype(int))
    zt,zh=X[:,2].max(),X[:,2].min(); Ln=zt-zh; u=lambda V:(V[:,2]-zh)/Ln # 0 heel 1 toe
    ybot=X[:,1].min() if pitch else -.004
    if kind=='sneaker': top=lambda V:np.interp(u(V),[0,.10,.30,.42,.52,1],[.094,.088,.078,.102,.108,.12])-V[:,1]
    if kind=='boot': top=lambda V:(.178 if m else .165)-V[:,1]
    if kind=='loafer': top=lambda V:np.interp(u(V),[0,.10,.32,.44,.56,.60,1],[.072,.066,.050,.050,.068,.12,.12])-V[:,1]
    if kind=='heel': 
        lift=lambda V:np.interp(u(V),[0,.25,.45,.62,.70,1],[.052,.036,.022,.018,.02,.10]); bz=np.linspace(zh,zt,60); bb=np.array([X[np.abs(X[:,2]-z)<.004][:,1].min() if (np.abs(X[:,2]-z)<.004).any() else 0 for z in bz]); bot=lambda V:np.interp(V[:,2],bz,bb); top=lambda V:bot(V)+np.interp(u(V),[0,.1,.3,.6,.72,.78,.84,1],[.058,.050,.024,.018,.023,.036,.10,.10])-V[:,1]
    if kind=='sandal': top=lambda V:np.minimum(.036-np.abs(u(V)-.66)*Ln+(V[:,1]-.03)*.1,V[:,1]-.0005)
    X0f=X.copy(); X,Fm=biggest(*cut(X,Fm,top(X),())[:2])[:2]
    if not pitch: X[:,1]=np.maximum(X[:,1],-.001)
    X,Fm=remesh(X,Fm,.0052,it=5); X=lap_smooth(X,Fm,3,uniform='taubin'); N=normals(X,Fm)
    g=HG(k,X,Fm,None,X,'shoe'); parts=[]
    yb=-{'sneaker':.030,'boot':.030,'loafer':.020,'heel':.0,'sandal':.026}[kind]
    uvf=lambda V:np.stack([.06+.88*u(V),np.zeros(len(V))],1)
    def add(X_,F_,grp,N_=None): parts.append((X_,F_,grp,N_))
    HX,HF,_,HN=hemroll(X,Fm,N,depth=.010,th=.0030); add(HX,HF,MAIN,HN)
    def P_(f,o,grp=MAIN):
        q=cut(X,Fm,f(X),(N,)); 
        if len(q[1])<4: return
        a,b,c=q; c=c/np.linalg.norm(c,axis=1,keepdims=True); Q=a+c*o; VV=[Q];FF=[b];n_=len(Q)
        for l in loops(b): l1=np.roll(l,-1);e=np.arange(n_,n_+len(l));e1=np.roll(e,-1);n_+=len(l);VV.append(a[l]-c[l]*.001);FF+=[np.stack([l,e,l1],1),np.stack([l1,e,e1],1)]
        add(np.concatenate(VV),np.concatenate(FF),grp)
    # sole
    ft=(X if kind!='sandal' else X0f)[(X if kind!='sandal' else X0f)[:,1]<.022] if not pitch else X[X[:,2]>zt-.085]; hp=ft[:,[0,2]]; H_=hp[ConvexHull(hp).vertices]; c=H_.mean(0); 
    from matplotlib.path import Path
    if kind!='heel':
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[H_,H_[:1]],axis=0),axis=1))]; s=np.linspace(0,t[-1],120,endpoint=False); O=np.stack([np.interp(s,t,np.r_[H_[:,i],H_[0,i]]) for i in(0,1)],1)
        from scipy.ndimage import gaussian_filter1d as gf
        w=(O[:,1]-zh)/Ln; inner=np.exp(-((w-.42)/.16)**2); O[:,0]+=np.where(O[:,0]<c[0],1,-.35)*.010*inner; O=gf(O,2.2,axis=0,mode='wrap'); nd=np.roll(O,-1,0)-np.roll(O,1,0); nd=np.stack([nd[:,1],-nd[:,0]],1); nd/=np.linalg.norm(nd,axis=1,keepdims=True); 
        if ((O-c)*nd).sum()<0: nd=-nd
        ex={'sneaker':.0045,'boot':.005,'loafer':.003,'sandal':.004}[kind]; spring=.010*ss(.80,1.02,(O[:,1]-zh)/Ln)
        ytop={'sneaker':.012,'boot':.004,'loafer':.002,'sandal':.004}[kind]; rows=[(-.030,ytop-.004),(ex*.3,ytop+.0),(ex,ytop-.003),(ex*1.05,(ytop+yb)/2),(ex*.8,yb+.004),(ex*.2,yb),(-.030,yb)]
        if kind in('loafer','boot'):
            hw=lambda z:ss(.36,.33,(z-zh)/Ln); rows=[(-.03,ytop-.003),(ex*.4,ytop),(ex,ytop-.002),(ex,ytop-.006),(ex*.8,None),(-.03,None)]
        R=[]
        for o_,y in rows:
            q=O+nd*o_; 
            if o_<-.02: q=c+(O-c)*.15
            yy=np.full(120,y if y is not None else 0.)+spring if y is not None else (yb+.010*np.exp(-(((O[:,1]-zh)/Ln-.40)/.055)**2)+spring)
            R.append(np.stack([q[:,0],yy,q[:,1]],1))
        R=np.stack(R);I=np.arange(len(R)*120).reshape(-1,120);a=I[:-1];b=I[1:];a1=np.roll(a,-1,1);b1=np.roll(b,-1,1);SF=np.concatenate([np.stack([a,b,a1],-1).reshape(-1,3),np.stack([a1,b,b1],-1).reshape(-1,3)]); SV=R.reshape(-1,3); SN=normals(SV,SF); 
        if ((SV-np.array([c[0],-.01,c[1]]))*SN).sum()<0: SF=SF[:,::-1];SN=-SN
        add(SV,SF,SOLE,SN)
        if kind=='loafer' or kind=='boot': # sole front lies above ground: drop to touch
            pass
    if kind=='sneaker':
        P_(lambda V:np.minimum(u(V)-.80,.045-V[:,1]*1.0),.0014); P_(lambda V:np.minimum(.20-u(V)+.0,V[:,1]-.018),.0013); P_(lambda V:np.minimum.reduce([.0075-np.abs((u(V)-.48)*Ln*.55+(V[:,1]-.045)*.85),V[:,1]-.016,.068-V[:,1]]),.0015,RIB)
        xc=lambda z:np.interp(z,[zh,zt],[X[X[:,2]<zh+.05][:,0].mean(),X[X[:,2]>zt-.05][:,0].mean()])
        tr=cKDTree(X)
        P_(lambda V:np.minimum.reduce([.0165-np.abs(V[:,0]-xc(V[:,2])),u(V)-.44,.73-u(V),N[:,1]-.2]),-.0006,LINE)
        for i,zz_ in enumerate(np.linspace(.47,.70,6)):
            z=zh+zz_*Ln; q=X[(np.abs(X[:,2]-z)<.007)&(N[:,1]>.15)]; x0=xc(np.array([z]))[0]; xs=np.linspace(-.019,.019,11); pts=[]
            for x in xs: j=np.argmin(np.abs(q[:,0]-(x0+x))+np.abs(q[:,2]-z)*.5); pts.append([x0+x,q[j,1]+.0038,z+ (.004 if i%2 else -.004)*x/.019*0])
            C=np.array(pts); C[[0,-1],1]-=.004; gg=HG(k,X,Fm,None,X,'x'); gg.extra=lambda A,B,gr,**kw:add(A,B,gr); gg.tube(C,.0024,SOLE,seg=6)
    if kind=='boot':
        P_(lambda V:np.minimum.reduce([.021-np.abs(u(V)-.34)*Ln+ (V[:,1]-.10)*.22,V[:,1]-.075,np.abs(V[:,0]-an[0])-.012]),.0006,RIB); 
    if kind=='loafer':
        P_(lambda V:np.minimum.reduce([.012-np.abs(u(V)-.60)*Ln,V[:,1]-.012]),.0022); 
        zc_=zh+.80*Ln; q=X[(np.abs(X[:,2]-(zh+.79*Ln))<.03)]; x0=q[:,0].mean(); P_(lambda V:np.minimum.reduce([.0016-np.abs(np.hypot((V[:,0]-x0)/.027,(V[:,2]-(zh+.68*Ln))/.062)-1)*.027,N[:,1]-.15,u(V)-.63]),.0016)
    if kind=='heel':
        # sole patch + heel column
        P_(lambda V:bot(V)+.0055-V[:,1],.0016,SOLE)
        hp=X[(u(X)<.16)]; cx,cz=hp[:,0].mean(),zh+.022; yt=bb[4]+.006; gr=bb[-12:].min()-.0022
        R=[];
        for t in np.linspace(0,1,8): r=.0215*(1-t)**1.4+.0075+.001*t; a=np.linspace(0,2*np.pi,24,endpoint=False); R.append(np.stack([cx+np.cos(a)*r*.95,np.full(24,yt+(gr-yt)*t),cz+np.sin(a)*r-.004*np.sin(t*np.pi)],1))
        R=[np.repeat(R[0].mean(0)[None],24,0)]+R+[np.repeat(R[-1].mean(0)[None],24,0)]; R=np.stack(R);I=np.arange(R.size//3).reshape(-1,24);a=I[:-1];b=I[1:];a1=np.roll(a,-1,1);b1=np.roll(b,-1,1);SF=np.concatenate([np.stack([a,b,a1],-1).reshape(-1,3),np.stack([a1,b,b1],-1).reshape(-1,3)]);SV=R.reshape(-1,3);SN=normals(SV,SF); 
        if ((SV-SV.mean(0))*SN).sum()<0: SF=SF[:,::-1]
        add(SV,SF,MAIN); yb=gr
        add(v0,f0,SKIN)
    ymin=min(p[0][:,1].min() for p in parts if p[2]!=SKIN); ymax=max(p[0][:,1].max() for p in parts if p[2]!=SKIN); sc=.88/Ln
    b=k.b
    for X_,F_,grp,N_ in parts:
        for sg in(1,-1):
            Q=X_*[sg,1,1]; NN=None if N_ is None else N_*[sg,1,1]; FF=F_ if sg>0 else F_[:,::-1]
            uv=np.stack([(.5+((X_[:,2]-(zh+zt)/2)*sc))*.5,.5-(X_[:,1]-(ymin+ymax)/2)*sc],1)
            if grp==SKIN: W=BDW[k.g][np.unique(F)] if sg>0 else BDW[k.g][np.unique(F)][:,MIR]
            else: W=np.zeros((len(Q),len(RED)));W[:,k.i('footL' if sg>0 else 'footR')]=1
            g.parts.append(dict(X=Q,F=FF,grp=grp,V=Q,W=W,uv2=np.stack([X_[:,2],X_[:,1]],1),mode='near',N=NN,uv=uv))
    v,f=BD[k.g]; yl=.10 if kind=='sandal' else top_cover(kind,m)
    cv=np.zeros(len(f),bool); cc=v[f].mean(1)
    if kind=='heel': cv=(v[f][:,:,1]<.20).all(1)
    elif kind!='sandal':
        d,_=cKDTree(np.concatenate([X,X*[-1,1,1]])).query(cc); cv=(cc[:,1]<.13)&(d<.03)&(top(cc)>(.013 if kind!='boot' else .02)); cv|=(cc[:,1]<.03)
        if kind=='boot': cv|=cc[:,1]<.135
    t=lambda z,y:[round(float(.5+(z-(zh+zt)/2)*sc),4),round(float(.5-(y-(ymin+ymax)/2)*sc),4)]
    xt=X[X[:,2]<zh+.02][:,1].max() if kind!='sandal' else .0; 
    q=X[np.abs(X[:,2]-(zh+.5*Ln))<.012][:,1].max() if kind!='sandal' else X[:,1].max()
    lm=dict(toe=t(zt,ymin+.012),heel=t(zh,ymin+.012),soleF=t(zh+.72*Ln,ymin),soleB=t(zh+.10*Ln,ymin),topB=t(zh+.02*Ln,xt),topF=t(zh+.48*Ln,q))
    ol=silhouette(np.concatenate([np.stack([np.array(t(a[2],a[1])) for a in p[0]]) for p in parts if p[2]!=SKIN]))
    finish(g,name,cover=False,panels=False,extra_meta=dict(lift=float(-ymin),lm=lm,outline=ol,mpu=1/sc,cover=base64.b64encode(np.packbits(cv)).decode()))
def silhouette(P):
    import cv2
    im=np.zeros((512,512),np.uint8); 
    for p in P: cv2.circle(im,(int(p[0]*512),int(p[1]*512)),5,255,-1)
    c,_=cv2.findContours(cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((15,15))),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); c=max(c,key=len)[:,0]/512; return [c[::max(1,len(c)//120)].round(4).tolist()]
def top_cover(a,b): return 0
MIR=[RED.index(r[:-1]+{'L':'R','R':'L'}[r[-1]]) if r[-1] in 'LR' and r!='L' else i for i,r in enumerate(RED)]
BDW={}

def planar(g,name,parts,bone,extra={},box=None,snugt=.003,W=None):
    P=np.concatenate([p[0] for p in parts if p[2]==MAIN]) if box is None else box; lo=P[:,:2].min(0);hi=P[:,:2].max(0);c=(lo+hi)/2;sc=.92/max(hi-lo); T=[]
    for X,F,grp,N in parts:
        uv=np.stack([(.5+(X[:,0]-c[0])*sc)*.5+np.where(X[:,2]<X[:,2].mean(),0,0),.5-(X[:,1]-c[1])*sc],1); w=np.zeros((len(X),len(RED)))
        if callable(bone): w=bone(X)
        else: w[:,g.i(bone)]=1
        T.append(dict(X=X,F=F,grp=grp,V=X,W=w,uv2=np.stack([X[:,0]+X[:,2]*.7,X[:,1]],1),mode='near',N=N,uv=uv))
    q=lambda x,y:[round(float(.5+(x-c[0])*sc),4),round(float(.5-(y-c[1])*sc),4)]
    G_=HG(g,parts[0][0],parts[0][1],None,parts[0][0],'acc'); G_.parts=T
    pts=np.concatenate([np.stack([.5+(X[:,0]-c[0])*sc,.5-(X[:,1]-c[1])*sc],1) for X,F,grp,N in parts if grp==MAIN or not any(p[2]==MAIN for p in parts)])
    finish(G_,name,cover=False,panels=False,extra_meta=dict(mpu=1/sc,lm=dict(tl=q(lo[0],hi[1]),tr=q(hi[0],hi[1]),bl=q(lo[0],lo[1]),br=q(hi[0],lo[1])),outline=silhouette(pts),**extra))
def gridf(R,closed=True):
    n0,n1=R.shape[:2]; I=np.arange(n0*n1).reshape(n0,n1);a=I[:-1];b=I[1:]
    if closed:a1=np.roll(a,-1,1);b1=np.roll(b,-1,1)
    else:a1=a[:,1:];b1=b[:,1:];a=a[:,:-1];b=b[:,:-1]
    F=np.concatenate([np.stack([a,b,a1],-1).reshape(-1,3),np.stack([a1,b,b1],-1).reshape(-1,3)]); X=R.reshape(-1,3); return X,F
def outw(X,F,c):
    N=normals(X,F); return (X,F,N) if ((X-c)*N).sum()>0 else (X,F[:,::-1],-N)
def acc(k,only):
    tag='_'+k.g[0]; e,T,zz=head_info(k); ey=e[0,1]; H=T-ey; zc=(zz[0]+zz[1])/2-.005; do=lambda n:not only or n in only
    from scipy.ndimage import gaussian_filter, gaussian_filter1d as gf
    P,d,lo,h=headmesh(k,.004); g_=gaussian_filter(np.clip(d,-.03,.045),3.2)
    if do('cap'):
        V,F,_,_=marching_cubes(g_,.0135); V=V*h+lo; V,F=biggest(V,F.astype(int)); ln=lambda V:ey+.024+(V[:,2]-zz[0])/(zz[1]-zz[0])*.026
        V[:,1]+=.010*ss(ey+H*.5,T,V[:,1])
        V,F=cut(V,F,V[:,1]-ln(V),())[:2]; V,F=biggest(V,F)[:2]; V,F=remesh(V,F,.006,it=4); V=lap_smooth(V,F,4); N=normals(V,F); X,FF,_,NN=hemroll(V,F,N,depth=.016,th=.0025); parts=[(X,FF,MAIN,NN)]
        ph=np.radians(np.linspace(-68,68,49)); lp=loops(F)[0]; q=V[lp]; a=np.arctan2(q[:,0],q[:,2]-zc); o=np.argsort(a); base=np.stack([np.interp(ph,a[o],q[o][:,i]) for i in range(3)],1); R=[]
        L_=.072*np.cos(ph*1.18).clip(0)**.55
        for t in np.linspace(0,1,9): R.append(base+np.stack([np.sin(ph)*L_*t*.35,-.010*t-.016*t*(np.abs(np.sin(ph)))**1.6*1.0-.004*t*t,np.cos(ph)*L_*t*0+L_*t],1))
        top_=np.stack(R); bot=top_-np.array([0,.0030,0]); G2=np.concatenate([top_,bot[::-1]]); X,F2=gridf(G2,False); X,F2,N=outw(X,F2,X.mean(0)-np.array([0,.03,0])) if 0 else (X,F2,normals(X,F2)); 
        if N[:49*8,1].mean()<0: F2=F2[:,::-1];N=-N
        parts.append((X,F2,MAIN,N))
        tp=V[V[:,1].argmax()]; g0=HG(k,V,F,None,V,'x'); acc_=[]; g0.extra=lambda A,B,gr,**kw:acc_.append((A,B,gr,None)); g0.button(tp-[0,.002,0],np.array([0,1.,0]),r=.007,h=.004,grp=MAIN,seg=14)
        for an in range(6): # seams
            z=np.radians(an*60+30); r=np.linspace(.0,.13,40); pts=[]; t=cKDTree(V)
            c0=tp.copy(); 
        parts+=acc_
        planar(k,'cap'+tag,parts,'head',extra=dict(cap=[float(ey+.024),float(.026/(zz[1]-zz[0])),float(zz[0])]))
    for nm,X0,w,hh,pw,rt,dn in(('glass',.0335,.0265,.0215,.72,.0019,0.),('frame',.0372 if k.m else .0354,.0300 if k.m else .0286,.0205 if k.m else .0196,.50,.0015,.13)):
        if not do(nm): continue
        parts=[]; g0=HG(k,k.bv,k.bf,None,k.bv,'x'); g0.extra=lambda A,B,gr,**kw:parts.append((A,B,gr,None)); zf=float(k.bv[(np.abs(k.bv[:,0])<.004)&(np.abs(k.bv[:,1]-ey+.004)<.006)][:,2].max())+.006
        pr=lambda v:np.sign(v)*np.abs(v)**pw
        for sg in(1,-1):
            t=np.linspace(0,2*np.pi,97); cx,cy=pr(np.cos(t)),pr(np.sin(t))
            if nm=='frame': lw=np.sin(t)<0; cx=np.where(lw,np.sign(np.cos(t))*np.abs(np.cos(t))**.80,cx); cy=np.where(lw,np.sign(np.sin(t))*np.abs(np.sin(t))**.74,cy) # sudut bawah lebih bulat
            x=sg*X0+cx*w*(1-dn*(1-cy)/2); q=np.stack([x,ey-.004+cy*hh,zf-.09*np.abs(x)-(1.1*np.clip(np.abs(x)-.045,0,1)**1.5 if nm=='frame' else 0)],1); g0.tube(q,rt,HARD,seg=8,caps=False)
            c=q.mean(0); X=np.concatenate([[c],q]);F=np.stack([np.zeros(96,int),np.arange(1,97),np.arange(2,98)],1); parts.append((X,F,6,np.tile([0,0,1.],(98,1))))
            sd=k.bv[(k.bv[:,0]*sg>0)&(np.abs(k.bv[:,1]-ey-.010)<.008)&(np.abs(k.bv[:,2]-zc-.035)<.006)]; xs=np.abs(sd[:,0]).max()+.0025 # sisi kepala tepat di depan telinga
            yt=ey+(.004 if nm=='glass' else hh*.45); s0=np.array([sg*(X0+w),yt,q[np.abs(q[:,0]).argmax(),2]]); s1=np.array([sg*(xs+.001),ey+.010,zc+.034]); s2=np.array([sg*xs,ey+.010,zc+.004]);s3=np.array([sg*(xs-.004),ey-.018,zc-.022]); ks=np.array([s0,s0*[1,1,0]+[sg*.0015,0,s0[2]-.012],(s0+s1)/2+[sg*.003,0,0],s1,s2,s3]); u=np.linspace(0,1,36); C=np.stack([np.interp(u,np.linspace(0,1,6),ks[:,i]) for i in range(3)],1); C=gf(C,1.4,axis=0,mode='nearest'); g0.tube(C,rt*.95,HARD,seg=6)
        u=np.linspace(-1,1,14); yb=ey+.002+(.004 if nm=='glass' else hh*.42); g0.tube(np.stack([u*(X0-w+.001),yb+(.004 if nm=='glass' else .0025)*(1-u*u)-(.004 if nm=='glass' else 0),np.full(14,zf-.001)],1),rt*1.05,HARD,seg=6)
        planar(k,nm+tag,parts,'head',box=np.concatenate([p[0] for p in parts]))
    if do('bag'):
        A=np.array([.062 if k.m else .052,k.neckY-.03,.0]); B=np.array([-(.205 if k.m else .178),k.crotch+.10,.085]); ax=(A-B)/np.linalg.norm(A-B); C0=(A+B)/2; zz_=np.array([0,0,1.]); pts=[]
        for t in np.linspace(0,2*np.pi,160,endpoint=False):
            D=ax*np.cos(t)+zz_*np.sin(t); r=np.arange(.02,.5,.003); Q=C0+D*r[:,None]; s=k.sdf(Q); i=np.where((s<.0)&(np.abs(Q[:,0])<(.20 if k.m else .165)+.03))[0]; i=i.max() if len(i) else 0; pts.append(C0+D*(r[i]+.024))
        C=np.array(pts); 
        for _ in range(60): C2=.5*C+.25*(np.roll(C,1,0)+np.roll(C,-1,0)); s=k.sdf(C2); C=C2+ (C2-C0)/np.linalg.norm(C2-C0,axis=1,keepdims=True)*np.clip(.024-s,0,.02)[:,None]
        D=np.roll(C,-1,0)-np.roll(C,1,0);D/=np.linalg.norm(D,axis=1,keepdims=True); O=C-C0; O-=D*(O*D).sum(1,keepdims=True); O/=np.linalg.norm(O,axis=1,keepdims=True); S=np.cross(D,O); w=.013; R=np.stack([C+S*w,C+S*w*.9+O*.0022,C-S*w*.9+O*.0022,C-S*w,C-S*w*.9-O*.0012,C+S*w*.9-O*.0012,C+S*w]); X,F=gridf(R); N=normals(X,F); parts=[(X,F,RIB,N)]
        bx=np.array([.115,.080,.030]); cen=B+np.array([-.010,-.062,.052]); ang=np.radians(-28)
        t=np.linspace(0,2*np.pi,72,endpoint=False); sh=lambda e_:np.stack([np.sign(np.cos(t))*np.abs(np.cos(t))**e_,np.sign(np.sin(t))*np.abs(np.sin(t))**e_],1); R=[]
        for s_,zq in((.0,-1),(.93,-1),(.985,-.88),(1,-.6),(1,.6),(.985,.88),(.93,1),(.5,1.06),(.0,1.08)): p=sh(.34)*s_; R.append(np.stack([p[:,0]*bx[0],p[:,1]*bx[1],np.full(72,zq*bx[2])],1))
        X,F=gridf(np.stack(R)); 
        fl=[]; # flap
        u=np.linspace(-1,1,40)
        for s_,z_ in((1.0,.98),(1.0,1.20),(.4,1.26),(-.15,1.24),(-.19,1.18),(-.19,1.0)): fl.append(np.stack([u*bx[0]*1.01,bx[1]*(s_-.10*np.where(s_<0,u**4*-1.6,0)*1)*np.ones(40),np.full(40,z_*bx[2])],1))
        X2,F2=gridf(np.stack(fl),False); Ry=np.array([[np.cos(ang),0,np.sin(ang)],[0,1,0],[-np.sin(ang),0,np.cos(ang)]]); tr=lambda X:X@Ry.T+cen
        X,F,N=outw(X,F,np.zeros(3)); parts.append((tr(X),F,MAIN,N@Ry.T)); N2=normals(X2,F2); 
        if N2[80:120,2].mean()<0: F2=F2[:,::-1];N2=-N2
        parts.append((tr(X2),F2,MAIN,N2@Ry.T)); g0=HG(k,k.bv,k.bf,None,k.bv,'x'); g0.extra=lambda A,B_,gr,**kw:parts.append((A,B_,gr,None)); g0.button(tr(np.array([[0,-.010,bx[2]*1.24]]))[0],Ry@np.array([0,0,1.]),r=.009,h=.003,seg=16)
        planar(k,'bag'+tag,parts,lambda X:k.weights(X,legs=False)*0+np.eye(len(RED))[k.i('hips')]*(1-ss(k.waist-.05,k.waist+.15,X[:,1]))[:,None]+np.eye(len(RED))[k.i('chest')]*ss(k.waist-.05,k.waist+.15,X[:,1])[:,None],box=np.concatenate([parts[1][0]]))
    if not k.m and do('hijab'):
        yy=np.arange(T+.022,k.armpit+.015,-.010); th=np.radians(np.linspace(-180,180,161)[:-1]); R=[]; rr=np.arange(0,.30,.002)
        for y in yy: Q=np.stack([np.outer(np.sin(th),rr),np.full((160,len(rr)),y),zc-.012+np.outer(np.cos(th),rr)],-1); ins=k.sdf(Q.reshape(-1,3)).reshape(160,-1)<0; r=np.where(ins.any(1),rr[ins.shape[1]-1-ins[:,::-1].argmax(1)],0.); R.append(r)
        R=np.array(R); 
        for i in range(1,len(yy)): R[i]=np.maximum(R[i],R[i-1]-(.0022 if yy[i]<ey-.06 else .0))
        R=gf(gf(R,2.2,axis=1,mode='wrap'),1.0,axis=0,mode='nearest')+.018+.006*np.cos(th*9)[None]*ss(ey-.05,ey-.25,yy)[:,None]
        R*=ss(-.001,.05,T+.024-yy)[:,None]**.5
        X=np.stack([np.stack([np.sin(th)*R[i],np.full(160,y)+.05*0,zc-.012+np.cos(th)*R[i]],1) for i,y in enumerate(yy)]); V,F=gridf(X); V=np.concatenate([V,[X[0].mean(0)+[0,.004,0]]]); F=np.concatenate([F,np.stack([np.arange(160),np.roll(np.arange(160),-1),np.full(160,len(V)-1)],1)])
        cy=ey-.012; face=lambda V:np.where(V[:,2]>zc,(np.hypot(V[:,0]/np.where(V[:,1]>cy,.063,.060),(V[:,1]-cy)/np.where(V[:,1]>cy,.080,.122))-1)*.06,1.)
        V,F=cut(V,F,face(V),())[:2]; V,F=biggest(V,F)[:2]; V,F=cut(V,F,V[:,1]-(k.armpit+.03+.055*np.abs(np.sin(np.arctan2(V[:,0],V[:,2]-zc)))**2-.05*(V[:,2]>zc)*0),())[:2]; V,F=biggest(V,F)[:2]
        V,F=remesh(V,F,.0115); f=np.abs(face(V)); on=(V[:,2]>zc)&(f<.006); tgt=V.copy(); 
        # pull the opening onto the face
        q=V[on]; s=k.sdf(q); 
        for _ in range(5):
            q=tgt[on]; s=k.sdf(q); gr=np.stack([k.sdf(q+np.eye(3)[i]*.004)-k.sdf(q-np.eye(3)[i]*.004) for i in range(3)],1); gr/=np.maximum(np.linalg.norm(gr,axis=1,keepdims=True),1e-6); tgt[on]=q-gr*np.clip(s-.004,-.004,.004)[:,None]*np.array([1,.25,1.])
        pin=np.where(on,.4,0.)+np.where(V[:,1]>ey+H*.55,.03,0)
        body2=k.sdf; g_s=body2.g.copy(); yv=body2.o[1]+body2.h*np.arange(body2.n[1]); 0
        print('hij0',V.min(0),V.max(0)); X=simulate(V,V,F,body2,pin=pin,tgt=tgt,frames=110,sub=22,bend=3e-6,thick=.006,selfr=.0,scale=1.01,mu=.3); print('hij1',X.min(0),X.max(0)); json.dump(dict(a=dict(v=V.ravel().tolist(),f=F.ravel().tolist()),b=dict(v=X.ravel().tolist(),f=F.ravel().tolist())),open(f'{WORK}/h.json','w')); 
        c=np.array([0,k.neckY-.12,.03]); D=(X-c)/np.linalg.norm(X-c,axis=1,keepdims=True); amt=.013*ss(k.neckY+.01,k.neckY-.05,X[:,1]); X=X+D*amt[:,None]; X=lap_smooth(X,F,3,uniform='taubin'); X,F=remesh(X,F,.0095,it=3); N=normals(X,F); XX,FF,_,NN=hemroll(X,F,N,depth=.012,th=.002)
        w=lambda P:(lambda t:np.eye(len(RED))[k.i('head')]*t[:,None]+np.eye(len(RED))[k.i('chest')]*(1-t)[:,None])(ss(k.neckY-.03,ey-.10,P[:,1]))
        planar(k,'hijab_f',[(XX,FF,MAIN,NN)],w)
if __name__=='__main__':
    import build
    args=sys.argv[1:]; gs=[x for x in args if x in('male','female')] or ['male','female']; only=[x for x in args if x not in gs]
    ow=build.write
    for gg in gs:
        k=Kit(gg)
        def cap(name,meta,X,N,uv,uv2,sn,W,F):
            BDW[gg]=W; e,T,zz=head_info(k); meta['face']=facemeta(k); q=X[:,1]>e[0,1]-.13; uv2=np.where(q[:,None],np.stack([(X[:,0]+.12)*1.,(X[:,1]-(e[0,1]-.13))*1.],1),0.); uv2=np.clip(uv2,0,.4); uv2[0]=0; ow(name,meta,X,N,uv,uv2,sn,W,F)
        import clothes; W_=clothes.pakai_badan(k); w_=np.zeros((len(W_['pos']),len(RED))); np.put_along_axis(w_,W_['si'].astype(int)*(W_['sw']>0),W_['sw'],1); BDW[gg]=w_ # 'cap' dipakai kalau badan ditulis ulang
        acc(k,only)
        if not only or 'hair' in only: hair(k)
        for s in ('sneaker','boot','loafer','sandal')+(() if k.m else ('heel',)):
            if not only or s in only: shoe(k,s+'_'+k.g[0],s)
