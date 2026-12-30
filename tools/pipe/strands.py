"""Helai rambut, alis, dan bulu mata sebagai pita tipis (arah tumbuh mengikuti model rambut)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import numpy as np,igl,json,gzip,base64,pickle,sys
from rd import load
nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
OUT=f'{SITE}/m/'
def enc(a,dt): # beda antar baris, bidang byte
    a=np.asarray(np.round(a)).astype(np.int64); d=np.diff(a,axis=0,prepend=0).astype(dt); b=d.T.copy().reshape(-1).view(np.uint8).reshape(-1,np.dtype(dt).itemsize).T; return b.tobytes()
def save(name,P,W,R,meta,base=None):
    # P: n×K×3, W lebar mm n, R acak/kedalaman n×2 ; simpan akar + delta segmen
    n,K=P.shape[:2]; o=np.lexsort((P[:,0,2],P[:,0,0],np.round(P[:,0,1],2))); P,W,R=P[o],W[o],R[o]; Q=np.round(P*16000).astype(np.int64); parts=[enc(Q[:,0],np.int16)]
    for i in range(1,K): D=Q[:,i]-Q[:,i-1]; assert np.abs(D).max()<32000; parts.append(D.astype(np.int16).T.copy().view(np.uint8).reshape(-1,2).T.tobytes())
    parts.append((np.clip(W*100,0,255)).astype(np.uint8).tobytes()); parts.append(np.clip(R*255,0,255).astype(np.uint8).T.tobytes())
    if base is not None:
        bV,bN,bF=base; parts+=[enc(bV*16000,np.int16),enc(bN*127,np.int8),enc(bF.reshape(-1,1),np.int32)]
    h=json.dumps(dict(n=n,K=K,**meta)).encode(); json.dump({'z':base64.b64encode(gzip.compress(len(h).to_bytes(4,'little')+h+b''.join(parts),9)).decode()},open(OUT+name+'.json','w')); import os; print(name,n,K,os.path.getsize(OUT+name+'.json')//1024,'KB')
def smp(V,F,n,rng,w=None):
    a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); a=a if w is None else a*w; f=rng.choice(len(F),n,p=a/a.sum()); r=rng.random((n,2)); s=np.sqrt(r[:,:1]); b=np.concatenate([1-s,s*(1-r[:,1:]),s*r[:,1:]],1); return (V[F[f]]*b[:,:,None]).sum(1),f
def noise3(X,fr,seed,k=5):
    r=np.random.default_rng(seed); o=0
    for i in range(k): d=nz(r.normal(size=3))*fr*(.6+r.random()); o=o+np.sin(X@d+r.uniform(0,6.28))
    return o/k**.5
def biggest_out(V,F,out):
    # bersihkan bercak: suara mayoritas tetangga
    adj=igl.triangle_triangle_adjacency(F)[0] if isinstance(igl.triangle_triangle_adjacency(F),tuple) else igl.triangle_triangle_adjacency(F)
    o=out.astype(float)
    for _ in range(12): o=np.where(np.arange(len(o))>=0,((o[adj]*(adj>=0)).sum(1)+o)/((adj>=0).sum(1)+1),o); o=(o>.5).astype(float)
    return o>.5
class Surf:
    def __init__(s,V,F): s.V=V;s.F=F.astype(np.int64); a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n=np.zeros_like(V); [np.add.at(n,F[:,i],a) for i in range(3)]; s.N=nz(n)
    def proj(s,P):
        d,f,c=igl.point_mesh_squared_distance(P,s.V,s.F); T=s.V[s.F[f]]; b=np.asarray(igl.barycentric_coordinates(np.ascontiguousarray(c),np.ascontiguousarray(T[:,0]),np.ascontiguousarray(T[:,1]),np.ascontiguousarray(T[:,2]))); return c,nz((s.N[s.F[f]]*b[:,:,None]).sum(1)),np.sqrt(d)
def kepala(g): # tanpa hasil lash0.py: patokan kepala dari berkas badan
    b=load('body_'+g); f=b['m']['face']; e=f['eyes'][0]; X=b['pos'][:b['idx'][:b['m']['groups'][0][2]//3].max()+1]; q=X[X[:,1]>e[1]-.02]; return dict(face=f,T=f['top'],zz=(q[:,2].min(),q[:,2].max()))
def pendek(sk,ey,H,zc,T):
    """samping pendek menipis, atas 5 cm disapu ke kiri pemakai: tiap helai tumbuh langsung dari kulit kepala"""
    rng=np.random.default_rng(11); K=6; q,_=smp(sk.V,sk.F[(sk.V[sk.F].mean(1)[:,1]>ey-.09)],240000,rng); c,N,_=sk.proj(q); x,y,z=q.T; ax=np.abs(x); d=z-zc; j=noise3(q,170,3)*.0022+rng.normal(size=len(q))*.0011
    garis=ey+.0815-.010*ss(.030,.056,ax)+j # garis dahi
    depan=y>garis; samping=d<.036+.031*ss(ey+.005,ey+.078,y)+j*.9; bawah=np.where(d>.021,ey-.014,np.where(d>-.024,ey+.018,np.interp(-d,[.024,.045,.075],[ey-.022,ey-.052,ey-.062])))+j*1.4
    telinga=((d>-.024)&(d<.021)&(y<ey+.018)&(ax>.060))|(ax>.0785); ok=(depan|samping)&(y>bawah)&~telinga
    q,N=q[ok],N[ok]; x,y,z=q.T; ax=np.abs(x); d=z-zc; h=(y-ey)/H; atas=ss(.36,.66,N[:,1]+.10*ss(0,.06,d)+.03*noise3(q,60,5)); tipis=ss(ey-.055,ey+.055,y-.030*ss(0,-.06,d)*0)
    peluang=np.where(atas>.35,.62,.17+.55*tipis); k=rng.random(len(q))<peluang; q,N,atas,tipis,d,h=[a[k] for a in(q,N,atas,tipis,d,h)]
    n1=np.where(atas>.35)[0][:9000]; n2=np.where(atas<=.35)[0][:12500]; i=np.r_[n1,n2]; q,N,atas,tipis,d,h=[a[i] for a in(q,N,atas,tipis,d,h)]; n=len(q); x=q[:,0]
    L=.0022+.0062*tipis+atas*(.034+.014*ss(-.05,.05,d))*(.70+.45*rng.random(n)); vol=.0012+.0022*tipis+atas*(.0085+.0095*ss(-.03,.055,d)+.0045*ss(-.03,.045,x))*(.25+.85*rng.random(n))
    klp=np.stack([noise3(q,55,a) for a in(21,22,23)],1); hl=rng.normal(size=(n,3)); o=np.ones(n)
    arah=np.stack([1.0*o,.10*o,-.42*o+.55*ss(.035,.075,d)*ss(.02,-.045,x)],1)*atas[:,None]+np.stack([0*o,-.9*o,-.55*o],1)*(1-atas)[:,None]+klp*(.10+.20*atas)[:,None]+hl*(.05+.05*atas)[:,None]
    P=np.zeros((n,K,3)); P[:,0]=q-N*.0006; p=q.copy(); t=np.linspace(0,1,K)
    for a in range(1,K):
        for _ in range(2): c,Nn,_d=sk.proj(p); v=nz(arah-(arah*Nn).sum(1,keepdims=True)*Nn); p=p+v*(L*(.80 if a>1 else .45)/(K-1)/2)[:,None]
        c,Nn,_d=sk.proj(p); p=c; angkat=vol*(1-(1-t[a])**2.1)*(1-.22*atas*ss(.65,1,t[a]))+.0006; P[:,a]=c+Nn*angkat[:,None]+hl*(.0008+.0022*atas*t[a]**2)[:,None]
    W=np.where(atas>.35,.98,.62)*(.7+.6*rng.random(n)); dl=np.clip(1-vol/np.maximum(vol.max(),1e-6)*1.1,0,1)*atas+.25*(1-atas); print('  pendek',len(n1),len(n2)); return P,W,np.stack([rng.random(n),dl],1)
def run(g,only=None):
    m=g=='m'; p_=f'{WORK}/face_{g}.pkl'; fc=pickle.load(open(p_,'rb')) if os.path.exists(p_) else kepala(g); e=np.array(fc['face']['eyes']); ey=e[0,1]; T=fc['T']; H=T-ey; zz=fc['zz']; zc=(zz[0]+zz[1])/2-.005
    B=load('body_'+g); sk=Surf(B['pos'].astype(float),B['idx'][:B['m']['groups'][0][2]//3]); q=sk.V[:,1]>ey-.16; f=sk.F[q[sk.F].all(1)]; u,inv=np.unique(f,return_inverse=True); sk=Surf(sk.V[u],inv.reshape(-1,3))
    up=np.array([0,1.,0])
    def flow(name,X):
        x,y,z=X.T; h=(y-ey)/H; s=np.sign(x+1e-6); o=np.ones(len(X))
        if name=='hair1_m':
            top=np.maximum(ss(.50,.86,h),ss(.035,.075,z-zc)*ss(.30,.45,h)); fr=ss(-.01,.07,z-zc); px=.032; d=np.where(x>px,1,-1); t=np.stack([d*1.0,-.25*o+.35*fr,-.55*o-.35*fr],1); sd=np.stack([0*o,-.85*o,-.75*o+.3*ss(.0,.05,z-zc)],1); bk=np.stack([.0*o,-1.*o,-.1*o],1); w=ss(-.02,-.07,z-zc)[:,None]; v=t*top[:,None]+(sd*(1-w)+bk*w)*(1-top)[:,None]; return v+.22*np.stack([noise3(X,60,1),noise3(X,60,2),noise3(X,60,3)],1)*top[:,None]+.08*np.stack([noise3(X,90,4),0*o,noise3(X,90,5)],1)
        if name=='hair2_m': c=np.array([.008,T,zc-.035]); r=X-c; return nz(r)+np.array([0,-.25,.1])+.25*np.stack([noise3(X,70,1),noise3(X,70,2),noise3(X,70,3)],1)
        if name=='hair3_m': c=np.array([-.015,T+.01,zc-.03]); r=nz(X-c); return r+np.array([0,-.15,.12])+.75*np.stack([noise3(X,75,1),noise3(X,75,2),noise3(X,75,3)],1)
        if name=='hair2_f':
            c=np.array([0,ey+.045,zz[0]-.022]); isb=np.linalg.norm((X-c)*[1,1,1.3],axis=1)<.050; v=nz(c+np.array([0,0,.03])-X)+.06*np.stack([noise3(X,60,1),noise3(X,60,2),noise3(X,60,3)],1); r=X-c; sw=np.cross(np.array([.25,.15,1.]),r); return np.where(isb[:,None],nz(sw)+.12*nz(r),v)
        top=np.maximum(ss(.55,.95,h),ss(.062,.030,np.abs(x))*ss(.015,.05,z-zc)*ss(.2,.4,h))[:,None]; t=np.stack([s*1.,-.42*o,-.34*o],1); dn=np.stack([.05*noise3(X*[1,.4,1],50,1),-1.*o,.05*noise3(X*[1,.4,1],50,2)],1); return t*top+dn*(1-top)
    cfg={'m':{'hair1':(8200,7,.058,1.1,.0030),'hair2':(27000,3,.0105,.50,.0014),'hair3':(8200,8,.052,1.15,.0035)},'f':{'hair1':(6200,11,.26,1.35,.0030),'hair2':(6800,8,.095,1.1,.0018),'hair3':(6600,9,.15,1.3,.0032)}}[g]
    if m and (not only or 'hair4' in only): P,W,RR=pendek(sk,ey,H,zc,T); save('s_hair4_m',P,W,RR,dict(kind='hair'))
    if only: return
    for hn,(n,K,Ln,wd,dep) in cfg.items():
        name=f'{hn}_{g}'; d=load(name); V=d['pos'].astype(float); F=d['idx'].astype(np.int64); V_all=V; rng=np.random.default_rng(7)
        if hn=='hair1' and g=='f': pass
        _,fi,w=np.unique(np.round(V*16000).astype(int),axis=0,return_index=True,return_inverse=True); V=V[fi];F=w.reshape(-1)[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        # permukaan luar saja: normal menjauh dari pusat kepala dan bukan sisi dalam
        S=Surf(V,F); fc_=V[F].mean(1); fn=nz(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])); ax=np.stack([0*fc_[:,0],np.minimum(fc_[:,1],ey+.03),0*fc_[:,0]+zc],1); 
        if hn=='hair2' and not m: c=np.array([0,ey+.045,zz[0]-.022]); near=np.linalg.norm(fc_-c,axis=1)<.055; ax=np.where(near[:,None],c,ax)
        out=(fn*nz(fc_-ax)).sum(1)>.0; out=biggest_out(V,F,out)
        # singkirkan lapisan dalam: sinar keluar mengenai permukaan lain
        O=Surf(V,F[out]); be=np.sort(O.F[:,[0,1,1,2,2,0]].reshape(-1,2),1); ue,ct=np.unique(be,axis=0,return_counts=True); bv=O.V[np.unique(ue[ct==1])]; cm=O.V[O.F].mean(1); from_=np.min(np.linalg.norm(cm[:,None]-bv[None,::2],axis=2),axis=1) if len(bv) else np.ones(len(cm)); fw=1+(2.6 if hn!='hair2' or not m else 1.)*np.exp(-(from_/.012)**2)*ss(ey-.02,ey+.02,cm[:,1])
        P0,_=smp(O.V,O.F,n,rng,fw); L=Ln*(.55+.75*rng.random(n)); dl=rng.random(n)**1.3; 
        bd=igl.boundary_loop(O.F) if False else None
        half=(K-1)//2; st=(L/(K-1))[:,None]; pts=np.zeros((n,K,3)); pts[:,half]=P0; dead=np.zeros((n,K))
        for sg in(1,-1):
            P=P0.copy(); stop=np.zeros(n,bool)
            for i in range(half+sg,K if sg>0 else -1,sg):
                for _ in range(2): v=flow(name,P); c,N,_d=O.proj(P); v=nz(v-(v*N).sum(1,keepdims=True)*N); P=P+v*sg*st/2*(~stop)[:,None]
                c,N,dd=O.proj(P); # di luar tepi: jarak menyamping besar
                off=np.linalg.norm((P-c)-((P-c)*N).sum(1,keepdims=True)*N,axis=1)>.0015; 
                if sg<0: # akar: menyusup ke kulit kepala
                    P=np.where(stop[:,None],P,c); stop=stop|off
                else:
                    fall=off&~stop; P=np.where(fall[:,None],P,np.where(stop[:,None],P,c)); stop=stop|(off&(rng.random(n)<(.95 if name=='hair3_m' else .6)))
                pts[:,i]=P
        # kedalaman lapisan, akar turun, ujung lepas
        C,N,_=O.proj(pts.reshape(-1,3)); N=N.reshape(n,K,3); t=np.linspace(0,1,K)[None]; root=ss(.30,0,t); tip=ss(.55,1,t); depth=(1-dl)[:,None]
        fly=(rng.random(n)<.10)[:,None]*rng.random((n,1)); amp=dict(hair1_m=.0022,hair2_m=.0030,hair3_m=.0050,hair1_f=.0016,hair2_f=.0010,hair3_f=.0022)[name]
        lift=-dep*depth-root*(.0055 if name!='hair2_m' else .004)+tip*amp*(rng.random((n,1))-.15)*(1+1.6*fly)+.0006
        X=pts+N*lift[:,:,None]
        if hn=='hair3' and m: # ikal
            ph=rng.uniform(0,6.28,(n,1)); D=nz(np.gradient(pts,axis=1)); Bn=np.cross(D,N); cl=np.round(noise3(P0,26,8)*3)/3*4; X=X+Bn*(np.sin(t*9+cl[:,None])*.0042*ss(0,.4,t))[:,:,None]+N*((np.cos(t*9+cl[:,None])+1)*.0034*ss(0,.4,t))[:,:,None]
        if g=='f' and hn!='hair2': ph=noise3(P0*[1,.2,1],45,9)*2; D=nz(np.gradient(pts,axis=1)); Bn=np.cross(D,N); X=X+Bn*(np.sin(pts[:,:,1]*38+ph[:,None])*.0035*ss(.1,.6,t))[:,:,None]
        # garis rambut: tambahan helai halus yang berakar di kulit
        by=O.V[O.F].mean(1); 
        # jangan masuk ke kulit kepala
        c,Nn,dd=sk.proj(X.reshape(-1,3)); sgn=((X.reshape(-1,3)-c)*Nn).sum(1); low=np.where((np.tile(t,(n,1)).ravel()<.12),-.002,.0008); push=np.clip(low-sgn,0,.02)*(np.abs(dd)<.03); X=(X.reshape(-1,3)+Nn*push[:,None]).reshape(n,K,3)
        if name=='hair2_m': # cepak: tumbuh langsung dari kulit kepala
            q0,_=smp(sk.V,sk.F[(sk.V[sk.F].mean(1)[:,1]>ey-.10)],130000,rng); c,No,dd=O.proj(q0); db=np.sqrt(igl.point_mesh_squared_distance(c,bv,np.stack([np.arange(len(bv))]*3,1))[0]); sd2=np.linalg.norm((q0-c)-((q0-c)*No).sum(1,keepdims=True)*No,axis=1); keep=(dd<.024)&(sd2<.0010+.0045*rng.random(len(c))**2.2); q0=q0[keep][:n]; print('  cepak',keep.sum()); n=len(q0); dl=dl[:n]; _c,Nq_,_=sk.proj(q0); fl=flow(name,q0); fl=nz(fl-(fl*Nq_).sum(1,keepdims=True)*Nq_)*np.array([1,1,1]); h_=(q0[:,1]-ey)/H; Lb=(.0045+.0065*ss(.1,.8,h_))*(.75+.5*rng.random(n)); dr=nz(Nq_*.62+fl*.75+rng.normal(size=(n,3))*.13); X=np.stack([q0-Nq_*.0005,q0+dr*(Lb*.5)[:,None],q0+nz(dr+fl*.35)*Lb[:,None]],1)
        Wd=wd*(.7+.6*rng.random(n)); RR=np.stack([rng.random(n),dl],1)
        # helai garis rambut: berakar di kulit lalu naik ke permukaan rambut
        if name!='hair2_m' and len(bv):
            fb=bv[(bv[:,1]>ey-.045)&(bv[:,2]>zc-.055 if m else bv[:,2]>zc-.01)]; 
            if len(fb):
                nh=2600 if m else 2300; b=fb[rng.integers(0,len(fb),nh)]+rng.normal(size=(nh,3))*.0022; c,Nb,_=O.proj(b); f0=flow(name,c); 
                if m: sd_=ss(.050,.064,np.abs(c[:,0]))[:,None]; f0=f0*(1-sd_)+sd_*np.stack([0*c[:,0],-.55*np.ones(nh),-1.*np.ones(nh)],1)
                f0=nz(f0-(f0*Nb).sum(1,keepdims=True)*Nb); sc_,Ns,_=sk.proj(c); out_=nz(np.stack([c[:,0]*.35,ss(ey+.02,ey+.06,c[:,1])*-1.0-.02,np.full(nh,.35)],1) if m else np.stack([-np.sign(c[:,0])*ss(ey+.08,ey+.03,c[:,1])*.9,-ss(ey+.02,ey+.08,c[:,1])*1.0,.4*np.ones(nh)],1)); u=(rng.random(nh)**1.5*.0105-.0035)[:,None]; r0,Nr,_=sk.proj(sc_+out_*u); LL=(.030+.030*rng.random(nh))[:,None]*(1 if m else 1.5); q=c.copy()
                for _ in range(6): v=flow(name,q); cc,N_,_d=O.proj(q); v=nz(v-(v*N_).sum(1,keepdims=True)*N_); q=O.proj(q+v*LL/6)[0]
                Nq=O.proj(q)[1]; q=q+Nq*(rng.random((nh,1))*.0016); ctl=c+Nb*(.0015+.0035*rng.random((nh,1)))+f0*.004; tt=np.linspace(0,1,K)[None,:,None]; H_=(1-tt)**2*(r0-Nr*.001)[:,None]+2*tt*(1-tt)*ctl[:,None]+tt**2*q[:,None]; c2,N2,_=sk.proj(H_.reshape(-1,3)); g2=((H_.reshape(-1,3)-c2)*N2).sum(1); H_=(H_.reshape(-1,3)+N2*np.clip(.0007-g2,0,.02)[:,None]).reshape(nh,K,3)
                X=np.concatenate([X,H_]); Wd=np.concatenate([Wd,.62*wd*(.6+.6*rng.random(nh))]); RR=np.concatenate([RR,np.stack([rng.random(nh),.15*rng.random(nh)],1)])
        # model dasar: permukaan luar yang disusutkan supaya tepinya hilang di balik helai
        ex={}
        if name!='hair2_m':
            uo,io=np.unique(O.F,return_inverse=True); bV=O.V[uo].copy(); bF=io.reshape(-1,3); bN=O.N[uo]
            for _ in range(3): # normal halus
                a_=np.zeros_like(bN); [np.add.at(a_,bF[:,q_],bN[bF[:,(q_+1)%3]]+bN[bF[:,(q_+2)%3]]) for q_ in range(3)]; bN=nz(bN+a_)
            dd=np.sqrt(igl.point_mesh_squared_distance(bV,bv,np.stack([np.arange(len(bv))]*3,1))[0]); ins=.0050+.013*np.exp(-(dd/.013)**2)*ss(ey-.06,ey-.01,bV[:,1])+.003*np.exp(-(dd/.012)**2); bV=bV-bN*ins[:,None]; hc_=np.stack([0*bV[:,0],np.clip(bV[:,1],ey-.03,ey+.03),0*bV[:,0]+zc],1)
            ex=dict(bn=len(bV),bf=len(bF)); BASE=(bV,bN,bF)
        else: BASE=None
        def push(P):
            y=P[...,1]; b_=ss(.035,-.03,P[...,2]-zc); q_=P.copy()
            if name=='hair1_f': q_[...,2]-=b_*(.036*ss(ey-.085,ey-.150,y)-.012*ss(ey-.20,ey-.30,y)); q_[...,0]*=(1+.16*ss(ey-.085,ey-.15,y)*(1-b_))*(1-.42*ss(ey-.13,ey-.22,y)*b_)
            if g=='f' and hn!='hair2': w_=np.exp(-((y-ey+.012)/.040)**2)*ss(.052,.068,np.abs(P[...,0])); q_[...,0]+=np.sign(P[...,0])*w_*.0065
            return q_
        X=push(X)
        if BASE is not None: BASE=(push(BASE[0]),BASE[1],BASE[2])
        save('s_'+name,X,Wd,RR,dict(kind='hair',**ex),BASE)
    # ---- garis rambut halus pada kulit depan
    # ---- alis
    J=fc['face']['J']; rng=np.random.default_rng(3); BR=[];BW=[]; LA=[];LW=[]
    for s in(1,-1):
        a,mm,z_=[np.array(J[k])*[s,1,1] for k in('oculi01.Ltail','oculi01.Lhead','oculi02.Lhead')]; nb=420 if m else 330
        u=rng.random(nb)**.9; mid=lambda u:((1-u)**2)[:,None]*(a+[s*-.0008,-.0072 if m else -.0075,0])+(2*u*(1-u))[:,None]*(mm+[s*.0012,.0008 if m else .0022,0])+(u**2)[:,None]*(z_+[-s*.0006,.0004,0])
        c0=mid(u); d=nz(mid(np.minimum(u+.02,1.02))-mid(u-.02)); hw=(.0052 if m else .0036)*(1-.78*u**1.5)*np.where(u<.1,.72+2.8*u,1); v=(rng.random(nb)-.5)*2; c0=c0+up*(v*hw)[:,None]
        ang=np.radians(62*(1-ss(0,.35,u))+10)-v*np.radians(24)*ss(.1,.5,u); L=(.0082 if m else .0072)*(.7+.5*rng.random(nb))*(1-.35*u); dir_=d*np.cos(ang)[:,None]+up*np.sin(ang)[:,None]+rng.normal(size=(nb,3))*.10
        P=[c0-dir_*L[:,None]*.35]
        for i in range(3): dir_=nz(dir_*(1-.0)+d*.35); P.append(P[-1]+dir_*(L/3)[:,None])
        P=np.stack(P,1); c,N,_=sk.proj(P.reshape(-1,3)); lf=np.tile(np.array([-.0004,.0005,.0008,.0009]),nb); BR.append((c+N*lf[:,None]).reshape(nb,4,3)); BW.append(np.full(nb,.26 if m else .20)*(.7+.6*rng.random(nb)))
        ec=e[0]*[s,1,1]
        for up_ in(1,0):
            V=fc[f"helper-{'l' if s>0 else 'r'}-eyelashes-{2 if up_ else 1}"][0]-ec; V=V*[s,1,1]; r=np.linalg.norm(V-np.array([0,0,.002]),axis=1); o=np.argsort(r)[:22 if up_ else 24]; R=V[o]; px=np.polyfit(R[:,0],R[:,1],4); pz=np.polyfit(R[:,0],R[:,2],4); x0,x1=np.percentile(R[:,0],[2,98]); nl=(88 if not m else 64) if up_ else (34 if not m else 30)
            x=np.linspace(x0,x1,nl)+rng.normal(size=nl)*.0002; u=(x-x0)/(x1-x0); y=np.polyval(px,x); z=np.polyval(pz,x); r0=np.stack([x,y,z],1); L=(.0080 if not m else .0056)*(.55+.6*np.sin(np.clip(u*.9+.1,0,1)*np.pi)**.7)*(.75+.4*rng.random(nl))*(1 if up_ else .52); out_=np.stack([(u-.42)*1.15,np.full(nl,.10 if up_ else -.45),np.full(nl,1.)],1); out_=nz(out_); P=[r0]
            for i in range(4): out_=nz(out_+np.array([0,.34 if up_ else -.05,0])); P.append(P[-1]+out_*(L/4)[:,None])
            P=np.stack(P,1); LA.append(P*[s,1,1]+ec); LW.append(np.full(nl,.17 if up_ else .10)*(1.15 if not m else .9))
    save('s_brow_'+g,np.concatenate(BR),np.concatenate(BW),rng.random((sum(map(len,BR)),2)),dict(kind='brow')); save('s_lash_'+g,np.concatenate(LA),np.concatenate(LW),rng.random((sum(map(len,LA)),2)),dict(kind='lash'))
if __name__=='__main__':
  for g in([a for a in sys.argv[1:] if a in 'mf'] or 'mf'): run(g,[a for a in sys.argv[1:] if a not in 'mf'])
