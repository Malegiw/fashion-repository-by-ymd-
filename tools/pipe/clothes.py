import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import bpy
from build import *
def base_body(k):
    b=k.b; fl=b.skin(b.V,b.W,k.Rf); d=k.Bd
    nk=k.scoop(.012,-.024,.135,.088 if k.m else .070)
    AR=[RED.index(x+y) for x in('arm','fore','hand') for y in 'LR']
    def reg(V,Wt): # >0 = under base layer
        aw=np.abs(V[:,0]); y=V[:,1]
        strap=.128 if k.m else .108; w=np.where(y>k.armpit-.03, strap+ (k.armpit-.03-y)*.10+np.clip(k.armpit+.02-y,0,.05)*1.0, 9)
        t=np.minimum.reduce([nk(V),w-aw,np.where(y>k.armpit+.03,9.,(.45-Wt[:,AR].sum(1))*.1)]); 
        legt=k.legt(V)[0]; return np.minimum(t,np.where(y<k.crotch+.1,.24-legt,9.))
    P=k.V+k.Ns*.0012; W=k.W; U,F,V,WW=cut(P,k.F,reg(k.V,k.W),(k.V,W)); U,F,V,WW=biggest(U,F,V,WW); U2,F2=remesh(U,F,.0165); (WW,),_=transfer(U,F,[WW],U2); U,F=U2,F2
    X=k.f2d(U,WW); 
    n=len(X); Xs,Fs,src,_=hemroll(X,F,normals(X,F),depth=.004,th=.0016); WU=WW[src]
    r=reg(fl,b.W); drop=r>.012
    BT=tri([f for f,q in zip(b.F,b.G) if q=='body']); BT=BT[~drop[BT].all(1)]
    ET=tri([f for f,q in zip(b.F,b.G) if q in('helper-l-eye','helper-r-eye')])
    v1,f1,w1=compact(d,BT,b.W); v2,f2,w2=compact(d,ET,b.W); N1=normals(v1,f1); N2=normals(v2,f2); NU=normals(Xs,Fs)
    X=np.concatenate([v1,Xs,v2]);F=np.concatenate([f1,Fs+len(v1),f2+len(v1)+len(Xs)]);N=np.concatenate([N1,NU,N2]);W=np.concatenate([w1,WU,w2])
    BD[k.g]=(X,F)
    J={b_:k.Pd[b_].round(5).tolist() for b_ in RED}
    meta=dict(groups=[[0,0,3*len(f1)],[1,3*len(f1),3*len(Fs)],[2,3*(len(f1)+len(Fs)),3*len(f2)]],bones=RED,parent=[PAR[x] for x in RED],joints=J,top=float(X[:,1].max()),waist=float(k.waist),crotch=float(k.crotch),armpit=float(k.armpit),neck=float(k.neckY))
    # keep order (cover bits index faces): write with identity ordering of faces
    uv=np.stack([X[:,0]+1,X[:,1]],1)/3
    write('body_'+k.g[0],meta,X,N,uv,uv,np.zeros_like(X),W,F); print('  body',len(X),len(F))
def pakai_badan(k):
    """badan yang sudah jadi di situs dipakai sebagai patokan penutup kulit; berkasnya tidak ditulis ulang"""
    from rd import load
    b=load('body_'+k.g[0]); F=np.asarray(b['idx']).reshape(-1,3); BD[k.g]=(b['pos'],F); A=np.isin(b['si'],[RED.index(x+q) for x in('arm','fore','hand') for q in 'LR']); BA[k.g]=(np.where(A,b['sw'],0).sum(1))[F].mean(1); return b
FR=lambda k,V,kind,m=.02: V[:,2]-seamz(k,V,kind)-m
def smloop(V,F,it=14):
    V=V.copy()
    for l in loops(F):
        if len(l)<120: continue
        P=V[l]; keep=P[:,1]<P[:,1].min()+.012
        for _ in range(it): Q=.5*P+.25*(np.roll(P,1,0)+np.roll(P,-1,0)); P=np.where(keep[:,None],P,Q)
        V[l]=P
    return V
def keliling(k,C,emin=.006):
    """kelonggaran radial supaya keliling kain di badan = C cm (angka atau fungsi tinggi), minimal emin dari kulit"""
    u=np.stack([np.sin(k.th),np.cos(k.th)],1); P=[]
    for r in k.Rb: q=u*r[:,None]; P.append(np.linalg.norm(q-np.roll(q,1,0),axis=1).sum())
    f=C if callable(C) else (lambda y:C)
    return lambda y,th:max(emin,(f(y)*k.cm-np.interp(y,k.ys,P))/6.283)+0*th
def top(k,sp):
    m=k.m; R=k.hang(keliling(k,sp['C'],sp.get('emin',.006)) if 'C' in sp else sp['hease'],k.armpit-.03,drop=sp.get('drop',.05),flare=sp.get('flare',0)); yc=k.armpit-.035
    P,F,W=k.upper(sp.get('ease',.010),R,sp.get('sl'),sp.get('sle',.012),sp.get('slr',.07),sp.get('slt',0.),sp['neck'],yc)
    if sp.get('armhole'):
        P,F,W=cut(P,F,sp['armhole'](P),(W,)); P,F,W=biggest(P,F,W)
    V,F=k.loft(P,F,W,R,sp['hem'],folds=sp.get('folds'))
    h=sp.get('h',.0118); V,F=remesh(V,F,h)
    if sp.get('open'):
        z=FR(k,V,'top',.0); f=np.where(z>0,np.abs(V[:,0])-sp['open'](V[:,1]),1.); V,F=cut(V,F,f,())[:2]; V,F=biggest(V,F)[:2]; V,F=remesh(V,F,h,it=4,feat=180); V=smloop(V,F)
    W=k.weights(V,legs=sp.get('legs',False)); W=sm_attr(W,F,8)
    nk=sp['neck'](V)
    def pin(V,X):
        d=np.abs(nk); s=(V[:,1]>k.armpit)*(np.abs(V[:,0])<.16)*np.clip(1-d/.022,0,1)*.6
        if sp.get('open'): s=np.maximum(s,(FR(k,V,'top',.0)>0)*np.clip(1-(np.abs(V[:,0])-sp['open'](V[:,1]))/.02,0,1)*sp.get('edgepin',.02))
        if sp.get('chest'): s=np.maximum(s,(FR(k,V,'top',-.02)>0)*(np.abs(V[:,0])<.15)*np.clip((V[:,1]-(k.armpit-.01))/.05,0,1)*sp['chest'])
        if 'pin' in sp: s=np.maximum(s,sp['pin'](V))
        return s
    X=settle(k,V,F,W,pin,thick=sp.get('thick',.006),bend=sp.get('bend',2e-6),frames=sp.get('frames',80),scale=sp.get('scale',1.0),grav=sp.get('grav'),selfr=sp.get('selfr',.008))
    return G(k,V,F,W,X,sp.get('kind','top'))
def cuffs(g,w=.05,off=.0016,grp=MAIN,L_=None):
    k=g.k; t=k.armt(g.V)[0]; aw=g.W[:,[k.i(x+s) for x in('arm','fore','hand') for s in 'LR']].sum(1); e=max(t[aw>.5]); g.patch(lambda V:np.where((np.abs(V[:,0])>.15)&(np.linalg.norm(k.armt(V)[2],axis=1)<.13)&(V[:,1]>k.crotch-.05),k.armt(V)[0]-(e-w),-1.),off,grp)
def ribneck(g,w=.018,th=.0032,grp=RIB,cols=110,lean=.35,n=None):
    l=g.neckloop(); P,N,T,s,Lg=g.resloop(l,cols); up=-T*(1-lean)+np.array([0,1,0])*lean; up/=np.linalg.norm(up,axis=1,keepdims=True)
    prof=[(-.003,.0008),(-.001,th*.9),(w*.5,th),(w-.002,th*.95),(w,0),(w-.002,-th*.5),(-.004,-th*.6)]
    g.grid(np.stack([P+up*a+N*b for a,b in prof]),grp,uv2=np.stack([np.stack([s,np.full(cols,a)],1) for a,b in prof]))
def ribhem(g,w=.05,off=.0014):
    k=g.k; y0=g.V[:,1].min(); g.patch(lambda V:np.where(np.abs(V[:,0])<.30,y0+w-V[:,1],-1.),off,RIB)
def collar(g,stand=(.022,.031),leaf=(.058,.037),point=.030,gap=.004,roll=.0045,cols=121,mode='chest',grp=MAIN,open_=0.,buka=None):
    k=g.k; l=g.neckloop(); P,N,T,s,Lg=g.resloop(l,cols*3)
    if buka is not None: # kancing atas terbuka: kerah mulai di ujung belahan, bukan di tengah
        j=np.where(P[:,1]>=buka)[0]; open_=max(j[0],cols*3-j[-1])/(cols*3)
    a=np.linspace(gap/Lg+open_,1-gap/Lg-open_,cols); i=a*cols*3; wrap=lambda A:np.stack([np.interp(i,np.arange(cols*3+1),np.r_[A[:,c],A[0,c]]) for c in range(3)],1)
    P,N,T=wrap(P),wrap(N),wrap(T); c=P.mean(0); f=np.abs(a-.5)*2 # 1 front, 0 back
    rad=P-c;rad[:,1]=0;rad/=np.linalg.norm(rad,axis=1,keepdims=True); U=np.array([0,1.,0]); ax=k.Pd['neck']; 
    hs=stand[1]+(stand[0]-stand[1])*ss(.4,1,f); fl=leaf[1]+(leaf[0]-leaf[1])*ss(.5,1,f)**1.3
    side=np.sign(P[:,0]);side[side==0]=1; 
    top=P+U*hs[:,None]-rad*((.10+.34*np.abs(rad[:,0]))*hs)[:,None]
    E=P+T*fl[:,None]+N*.007; fr=ss(.80,1,f); E[:,0]+=side*point*fr; E[:,1]-=.004*fr
    rows=[P-N*.001+rad*.0005]
    for t in(.33,.66,1.): rows.append(P+(top-P)*t+rad*.0006)
    for an in(60,120,180): x=np.radians(an); rows.append(top+rad*(roll*(1-np.cos(x)))+U*(roll*np.sin(x)))
    q0=rows[-1]; ctrl=(q0+E)/2+N*.008+rad*.004
    for t in np.linspace(.15,1,9): rows.append(q0*(1-t)**2+2*ctrl*t*(1-t)+E*t*t)
    R=np.stack(rows)
    tr=cKDTree(g.X)
    for r in range(7,len(R)):
        d,j=tr.query(R[r]); h=((R[r]-g.X[j])*g.N[j]).sum(1); R[r]+=g.N[j]*np.clip(.0055-h,0,.05)[:,None]
    from scipy.ndimage import gaussian_filter1d as gf
    R[7:]=gf(R[7:],1.5,axis=1,mode='nearest')
    un=R[-1]-N*.002; un2=R[-1]*.5+R[-4]*.5-N*.003; R=np.concatenate([R,[un,un2]])
    w=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R[:,cols//2],axis=0),axis=1))]; uv2=np.stack([np.stack([a*Lg,np.full(cols,x)],1) for x in w])
    g.grid(R,grp,closed=False,uv2=uv2,mode=mode)
def placket(g,y1,y0,w=.016,off=.0016,n=6,grp=MAIN,btn=True,first=0.02,belah=None):
    k=g.k; lb=belah or (lambda y:0*y); g.patch(lambda V:np.minimum.reduce([w+lb(V[:,1])-np.abs(V[:,0]),FR(k,V,g.kind,.0),y1-V[:,1],V[:,1]-y0]),off,grp)
    if btn:
        for y in np.linspace(y1-first,y0+.07 if n>3 else y0+.018,n):
            P,N=g.surf([[0,y]]); g.button(P[0]+N[0]*off,N[0])
def ukur(g):
    """ukuran jadi dalam cm, diukur di baju yang sudah jatuh di badan"""
    k=g.k; cm=k.cm; aw=g.W[:,[k.i(x+q) for x in('arm','fore','hand') for q in 'LR']].sum(1); F=g.F; X=g.X; E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); r={}
    def seg(a,o,n,m=None): # panjang irisan bidang
        d=(X-o)@n; t=F if m is None else F[m[F].all(1)]; c=(d[t]>0).sum(1); q=t[(c==1)|(c==2)]; L_=0
        for f in q:
            p=[X[f[i]]+(X[f[(i+1)%3]]-X[f[i]])*d[f[i]]/(d[f[i]]-d[f[(i+1)%3]]) for i in range(3) if (d[f[i]]>0)!=(d[f[(i+1)%3]]>0)]
            if a is None or a(np.mean(p,0)): L_+=np.linalg.norm(p[0]-p[1])
        return L_
    Y=np.array([0,1.,0]); ax=k.Pd['armL']
    if g.kind in('top','dress'):
        X=g.V; r['dada']=min(seg(None,np.array([0,k.armpit-q,0]),Y,aw<.15) for q in(.045,.06,.075))/2; X=g.X; xh=.075 if k.m else .068; zt=np.interp(k.neckY-.05,k.ys,k.zc); r['panjang']=seg(lambda p:p[2]>k.zc[-1]*.5+np.mean(k.nz)*.5-.01,np.array([xh,0,0]),np.array([1.,0,0])); y0=X[(np.abs(X[:,0]-xh)<.02)][:,1]; r['hemY']=y0.min(); r['kelim']=max(seg(None,np.array([0,y0.min()+q,0]),Y,aw<.5) for q in(.03,.05))/2
        t,_,rv=k.armt(g.V); q=(aw>.6)&(g.V[:,0]>0)
        if q.sum()>40: tm=t[q].max(); r['lengan']=tm+4.7*cm; z=q&(t>tm-.012); r['lubang']=np.pi*np.linalg.norm(rv[z],axis=1).mean()
    else:
        t,_,rv=k.legt(g.V); q=(g.V[:,0]>0); Lg=k.leg['L'][2]; r['pinggang']=seg(None,np.array([0,X[:,1].max()-.05,0]),Y)/2; r['tinggi']=X[:,1].max(); r['bawah']=X[:,1].min()
        if g.kind=='legs':
            for n,a in(('paha',.12),('lutut',.50),('ujung',t[q].max()/Lg-.02)): z=q&(np.abs(t-a*Lg)<.010); r[n]=np.pi*np.linalg.norm(rv[z],axis=1).mean() if z.any() else 0
    if g.kind in('top','dress'): l=g.neckloop(); q=X[l]; r['leher']=np.linalg.norm(q-np.roll(q,-1,0),axis=1).sum()
    r={a:float(b) for a,b in r.items()}; print('    cm:',{a:round(b/cm,1) for a,b in r.items()}); return {a:round(b/cm,1) for a,b in r.items()}
_fin=finish
def finish(g,name,*a,**kw):
    if g.kind in('top','dress','legs','skirt') and '_' in name: kw.setdefault('extra_meta',{}); kw['extra_meta']={**kw['extra_meta'],'cm':ukur(g)}
    return _fin(g,name,*a,**kw)
def tops(k,only=None):
    """ukuran M pasaran Indonesia. e(x): kelonggaran keliling x cm dari lingkar dada (pria 93, wanita 81)"""
    m=k.m; c=k.crotch; cm=k.cm; e=lambda x:x/6.283*cm; crew=k.neckplane(*((.018,-.023) if m else (.016,-.027)))
    def do(n): return only is None or n in only
    tag='_'+k.g[0]
    sr=dict(slr=.0530 if m else .0470,sle=.0034,slt=-.006)
    lsl=dict(sl=1.045,sle=.006,slr=.0615 if m else .0535,slt=.050 if m else .041)
    if do('tee'):
        g=top(k,dict(ease=.007,C=97 if m else 84,sl=.335 if m else .27,**sr,neck=crew,thick=.005,hem=lambda th:c+.002 if m else c+.055)); ribneck(g); finish(g,'tee'+tag,rollskip=lambda l:len(l)<0 or np.allclose(l[0],-1))
    if do('tank'):
        nk=k.scoop(.012,-.022,.080 if m else .085,.078 if m else .064); w=.130 if m else .118
        g=top(k,dict(ease=.005,C=95 if m else 84,emin=.005,sl=None,neck=nk,thick=.0045,armhole=lambda P:np.where(P[:,1]>k.armpit-.045,w+np.clip(k.armpit+.045-P[:,1],0,.09)*1.7-np.abs(P[:,0]),1.),hem=lambda th:c+.002 if m else c+.06)); ribneck(g,w=.010,th=.0026)
        finish(g,'tank'+tag)
    if do('polo'):
        g=top(k,dict(ease=.007,C=100 if m else 88,sl=.33 if m else .25,**sr,thick=.005,neck=k.neckplane(.020,-.008),hem=lambda th:c+.0 if m else c+.055)); y=k.neckY-.016
        placket(g,y,y-.15,.0155,n=3,first=.022); collar(g,stand=(.018,.028),leaf=(.058,.040),point=.026,mode='near',grp=RIB,gap=.010); cuffs(g,.022,.0014,RIB); finish(g,'polo'+tag)
    tail=lambda b:(lambda th:b+.042*np.sin(th)**2)
    # kancing paling atas dibuka: belahan V sedalam bd cm, setengah lebar bl cm
    bd,bl=(6.6*cm,2.7*cm) if m else (7.2*cm,2.8*cm); yv=k.neckY+.002-bd; vk=k.vneck(.028,.002,bd,bl); lv=lambda y:np.clip((y-yv)/bd,0,1.2)*bl
    if do('shirt'):
        g=top(k,dict(ease=.0065,C=106 if m else 94,neck=vk,hem=tail(c-.052 if m else c-.0),thick=.0055,**lsl)); y=k.neckY-.014
        placket(g,y,c-.065 if m else c-.02,.016,n=6,first=y-yv+.016,belah=lv); collar(g,buka=k.neckY-.012); cuffs(g,.058); 
        P=lambda V:np.minimum.reduce([FR(k,V,'top',.0),.052-np.abs(V[:,0]-.090),.062-np.abs(V[:,1]-(k.armpit-.005)),(.062+(k.armpit-.005)-V[:,1])*1])
        if m: g.patch(P,.0015)
        finish(g,'shirt'+tag)
    if do('shirts'):
        g=top(k,dict(ease=.0065,C=106 if m else 95,sl=.37 if m else .29,sle=.007,slr=.0610 if m else .0520,thick=.0055,neck=vk,hem=lambda th:c-.02 if m else c+.035)); y=k.neckY-.014
        placket(g,y,c-.035 if m else c+.02,.016,n=5,first=y-yv+.016,belah=lv); collar(g,buka=k.neckY-.012); cuffs(g,.022,.0014); finish(g,'shirts'+tag)
    def cinch(b,lo,hi,w=.10): return lambda y:lo+(hi-lo)*ss(b+.02,b+w,y)
    if do('sweater'):
        b=c+.020 if m else c+.058
        g=top(k,dict(ease=.009,C=cinch(b,*((94,106) if m else (84,96))),drop=.6,sl=1.04,sle=.008,slr=.0645 if m else .0555,slt=.050 if m else .042,neck=crew,hem=lambda th:b,bend=6e-7,scale=1.012,thick=.007,h=.0125)); ribneck(g,.022,.004); ribhem(g,.058,.002); cuffs(g,.058,.002,RIB); finish(g,'sweater'+tag)
    if do('hoodie'):
        b=c+.026 if m else c+.055
        g=top(k,dict(ease=.010,C=cinch(b,*((96,111) if m else (87,101))),drop=.6,sl=1.04,sle=.010,slr=.0685 if m else .0585,slt=.056 if m else .047,neck=k.neckplane(.020,-.012),hem=lambda th:b,bend=6e-7,scale=1.012,thick=.0075,h=.0128))
        ribhem(g,.062,.002); cuffs(g,.062,.002,RIB); hood(g)
        yk=b+.075; g.patch(lambda V:np.minimum.reduce([FR(k,V,'top',.0),yk+.17-V[:,1],V[:,1]-yk,.150-np.clip(V[:,1]-(yk+.050),0,1)*.62-np.abs(V[:,0])]),.004)
        finish(g,'hoodie'+tag)
    if not m and do('blouse'):
        g=top(k,dict(ease=.008,C=91,flare=.09,sl=.80,sle=.013,slr=.056,slt=-.006,neck=k.vneck(.008,-.02,.10,.055),hem=lambda th:c+.055,bend=6e-6,chest=.35)); ribneck(g,.008,.0022,MAIN,lean=.1); finish(g,'blouse'+tag)
def hood(g,cols=120):
    k=g.k; P,N,T,s,Lg=g.resloop(g.neckloop(),cols); a=np.arange(cols)/cols; f=np.abs(a-.5)*2; c=P.mean(0); rad=P-c;rad[:,1]=0;rad/=np.linalg.norm(rad,axis=1,keepdims=True); U=np.array([0,1.,0])
    b=1-ss(.15,.92,f); r=(.010+.032*b**1.3)*(1 if k.m else .86); rr=np.random.default_rng(3)
    rows=[];n=18
    for j in range(n+1):
        x=-np.pi*.42+ (np.pi*1.62)*j/n # roll from outside bottom, over top, into inside
        ctr=P+T*(r*.55)[:,None]+U*(r*.85+.004)[:,None]+rad*(b*.006)[:,None]
        wr=1+.05*np.sin(a*2*np.pi*3+j*.5)*b+.03*np.sin(a*2*np.pi*5-j*.6)*b
        rows.append(ctr+(rad*np.cos(x)[None] if 0 else rad*np.cos(x))*(r*1.05*wr)[:,None]+U*(np.sin(x)*r*(1.15)*wr)[:,None]-U*(b*max(0,.65-j/n)*.13)[:,None]-rad*(b*ss(.5,1,j/n)*.010)[:,None])
    R=np.stack(rows); tr=cKDTree(g.X)
    for i in range(0,6): d,j=tr.query(R[i]); h=((R[i]-g.X[j])*g.N[j]).sum(1); R[i]+=g.N[j]*np.clip(.003-h,0,.05)[:,None]
    w=np.arange(n+1)*.012; g.grid(R,MAIN,uv2=np.stack([np.stack([s,np.full(cols,x)],1) for x in w]),mode='chest')
    for sg in(1,-1):
        q,nn=g.surf([[sg*.030,k.neckY-.055+.0-.004*i] for i in range(0,42,2)]); q=q+nn*.0045; q[:,0]+=sg*np.linspace(0,.012,len(q)); g.tube(q,.0024,HARD+0*1,seg=6)

def pants(k,sp):
    """trousers from tights: offset, leg tube target radius, waist and hem cut"""
    m=k.m; V=k.V;W=k.W; P=V+k.Ns*sp.get('ease',.006); yt=sp['top']; Lg=k.leg['L'][2]
    keep=cut(P,k.F,yt+.06-P[:,1],(W,V)); P,F,W,V=biggest(*keep)
    t,ax,rv=k.legt(P,V[:,0]); rho0=np.linalg.norm(rv,axis=1); g=ss(.02,.17,t)
    r=sp['leg'](t/Lg); rho=np.where(t/Lg>.90,np.minimum(rho0,r-.004),rho0); e=sp.get('ease',.006); tgt=np.maximum(rho+sp.get('le',.004),r) if not sp.get('cinch') else np.where(t/Lg>sp['cinch'],np.maximum(rho+.004,r),np.maximum(rho+.004,r))
    P=ax+rv/np.maximum(rho0,1e-6)[:,None]*(rho+(tgt-rho)*g)[:,None]
    sg=np.sign(V[:,0]); P[:,0]+=sg*sp.get('out',0)*ss(.05,.4,t/Lg); inn=t>.05; P[:,0]=np.where(inn&(np.abs(V[:,0])>.004)&(P[:,0]*sg<.006),.006*sg,P[:,0])
    # hang of the seat
    P,F,W,V=cut(P,F,sp['hem']*Lg-k.legt(P,V[:,0])[0],(W,V)); P,F,W,V=biggest(P,F,W,V)
    P,F,W,V=cut(P,F,yt+.018*ss(.05,-.10,P[:,2]-.0)-P[:,1] if False else yt-(P[:,2]-k.zc[-1])*.10-P[:,1],(W,V)); P,F,W,V=biggest(P,F,W,V)
    side0=V
    P=lap_smooth(P,F,6,uniform='taubin'); V,F=remesh(P,F,sp.get('h',.0125)); W=k.weights(V); W=sm_attr(W,F,6)
    t=k.legt(V)[0]; side=np.where((t>.10),np.sign(V[:,0]),0.)
    def pin(V,X): 
        d=yt-(V[:,2]-k.zc[-1])*.10-V[:,1]; p=np.clip(1-d/.045,0,1)*.6
        if sp.get('hempin'): p=np.maximum(p,np.clip(1-(sp['hem']*Lg-t)/.05,0,1)*.4)
        return p
    X=settle(k,V,F,W,pin,thick=sp.get('thick',.0045),bend=sp.get('bend',8e-7),frames=sp.get('frames',80),scale=sp.get('scale',1.0),side=side,selfr=0)
    return G(k,V,F,W,X,'legs')
def waistband(g,yt,w=.036,btn=True,loops_=True,grp=MAIN,off=.0018):
    k=g.k; f=lambda V:yt-(V[:,2]-k.zc[-1])*.10-V[:,1]
    g.patch(lambda V:w-f(V),off,grp)
    if loops_:
        for x,fr in((.085,1),(-.085,1),(.10,0),(-.10,0),(0,0)): g.patch(lambda V:np.minimum.reduce([.006-np.abs(V[:,0]-x),(FR(k,V,'legs',.03) if fr else -FR(k,V,'legs',-.03)),w+.006-f(V)]),.0045)
    if btn:
        P,N=g.surf([[0,yt-w*.5-.012]]); g.button(P[0]+N[0]*off,N[0],r=.0085,h=.003)
def bottoms(k,only=None):
    m=k.m;c=k.crotch;tag='_'+k.g[0]; do=lambda n:only is None or n in only; yt=c+(.20 if m else .215); A=.075 if m else .064
    # keliling paha, lutut, dan ujung kaki dalam cm: jeans reguler no. 30 pasaran Indonesia 56 / 43 / 37
    R=lambda *p:(lambda t:np.interp(t,[a for a,_ in p],[c_/6.283*k.cm for _,c_ in p]))
    if do('slim'):
        g=pants(k,dict(top=yt-.008,ease=.0045,leg=R((0,56),(.12,54),(.5,39),(1,33.5)) if m else R((0,53),(.12,51),(.5,36),(1,29.5)),hem=.972,thick=.004,scale=1.0)); waistband(g,yt-.008,); finish(g,'slim'+tag)
    if do('straight'):
        g=pants(k,dict(top=yt-.012,ease=.0055,leg=R((0,58),(.12,57),(.5,43.5),(1,37)) if m else R((0,55),(.12,54),(.5,41),(1,36)),hem=.998,thick=.004,scale=1.002)); waistband(g,yt-.012); finish(g,'straight'+tag)
    if do('wide'):
        g=pants(k,dict(top=yt+.004,ease=.006,leg=R((0,60),(.12,60),(.5,54),(1,52)) if m else R((0,57),(.12,58),(.5,57),(1,58)),out=.010,hem=1.0,scale=1.0,bend=4e-6)); waistband(g,yt+.004); finish(g,'wide'+tag)
    if do('jogger'):
        g=pants(k,dict(top=yt-.01,ease=.007,leg=R((0,59),(.12,58),(.5,45),(.86,36),(.94,28),(1,24)) if m else R((0,56),(.12,55),(.5,42),(.86,33),(.94,26),(1,22)),hem=.972,scale=1.008,hempin=1)); waistband(g,yt-.01,.042,False,False,RIB,.0022); L_=k.leg['L'][2]
        g.patch(lambda V:k.legt(V)[0]-(.972*L_-.055),.002,RIB)
        for sg in(1,-1): q,n=g.surf([[sg*.012+sg*.0006*i,yt-.055-.005*i] for i in range(22)]); g.tube(q+n*.004,.0022,HARD,seg=6)
        finish(g,'jogger'+tag)
    if do('shorts'):
        g=pants(k,dict(top=yt-.01,ease=.006,leg=R((0,60),(.12,60),(.5,58)) if m else R((0,57),(.12,57),(.4,56)),hem=.45 if m else .33,out=.004,bend=2e-6)); waistband(g,yt-.01); finish(g,'shorts'+tag)
    if m: return
    def skirt(top_,hem,flare,folds,name,scale=1.0,bend=6e-6,ease=.006,h=.0125,drop=.35):
        P=k.V+k.Ns*ease; P,F,W=cut(P,k.F,top_-P[:,1],(k.W,)); P,F,W=cut(P,F,P[:,1]-(top_-.05),(W,)); P,F,W=biggest(P,F,W)
        R=k.hang(ease,top_-.02,drop=drop,flare=flare); fo=(lambda th,y:folds*np.clip((top_-.03-y)/(top_-hem),0,1)**1.1*np.cos(th*13)) if folds else None
        V,F=k.loft(P,F,W,R,lambda th:hem,folds=fo); V,F=remesh(V,F,h); W=k.weights(V,legs=False); W=sm_attr(W,F,10)
        pin=lambda V,X:np.clip(1-(top_-V[:,1])/.05,0,1)*.6
        X=settle(k,V,F,W,pin,thick=.007,bend=bend,scale=scale,selfr=0,frames=70)
        g=G(k,V,F,W,X,'skirt'); g.patch(lambda V:V[:,1]-(top_-.034),.0018); finish(g,name)
    wy=c+.235
    if do('skirta'): skirt(wy,c-.12,.36,.012,'skirta_f')
    if do('skirtp'): skirt(wy+.01,c-.50,.17,.016,'skirtp_f')
    if do('skirtm'): skirt(wy+.01,.13,.13,.014,'skirtm_f')
    if do('pencil'): skirt(wy,c-.24,0.,0,'pencil_f',bend=1e-6,drop=.02)
def outers(k,only=None):
    m=k.m;c=k.crotch;tag='_'+k.g[0]; do=lambda n:only is None or n in only; ny=k.neckY
    cinch=lambda b,lo,hi,w=.10:(lambda y:lo+(hi-lo)*ss(b+.02,b+w,y))
    if do('jacket'):
        b=c+.035 if m else c+.10
        g=top(k,dict(ease=.012,C=cinch(b,*((99,113) if m else (89,103))),emin=.013,drop=.6,sl=1.045,sle=.012,slr=.0715 if m else .0610,slt=.055 if m else .046,neck=k.neckplane(.006,-.028),hem=lambda th:b,open=lambda y:.018+.030*ss(ny-.05,b,y),bend=2e-7,scale=1.012,thick=.0125,edgepin=.12,h=.0128))
        g.patch(lambda V:b+.052-V[:,1],.0022,RIB); cuffs(g,.055,.0022,RIB)
        jacketcollar(g,.036); 
        for sg in(1,-1):
            g.patch(lambda V:np.minimum.reduce([FR(k,V,'top',.0),.0065-np.abs((V[:,0]*sg-.105)*.9+(V[:,1]-(b+.14))*.42),.065-np.abs(V[:,1]-(b+.14))]),.003)
        zipper(g,lambda y:.018+.030*ss(ny-.05,b,y),b,ny-.03); finish(g,'jacket'+tag)
    if do('blazer'):
        b=c-.03 if m else c+.0; yb=k.waist-.06 if m else k.waist-.03; ng=.052 if m else .045
        def op(y): return np.where(y>yb,ng*np.clip((y-yb)/(ny-yb),0,1.2)**.92-.001,.004+.075*ss(yb,b-.02,y)**1.6)
        g=top(k,dict(ease=.012,C=lambda y:(103-5*np.exp(-((y-k.waist)/.10)**2)) if m else (92-6*np.exp(-((y-k.waist)/.09)**2)),emin=.012,drop=.42,flare=0.,sl=1.0,sle=.010,slr=.0660 if m else .0560,slt=.046 if m else .038,neck=k.neckplane(.012,-.0),hem=lambda th:b,open=lambda y:np.maximum(op(y),.0025),bend=1.2e-7,scale=1.0,thick=.012,edgepin=.35,h=.0125))
        gy=ny-.085 # gorge height
        def lapel(V):
            y=V[:,1]; x=np.abs(V[:,0])-op(y); wl=.004+(.078 if m else .066)*np.clip((y-yb)/(gy-yb),0,1)**.62
            return np.minimum.reduce([FR(k,V,'top',.0),wl-x,y-yb,gy+.012+(x)*.30-y])
        g.patch(lapel,.0042)
        nk=k.neckplane(.012,-.0); 
        def coll(V):
            y=V[:,1];fr=FR(k,V,'top',.0)>0; x=np.abs(V[:,0])-np.where(fr,op(y),0); d=nk(V)
            fa=np.minimum(.050-x,y-(gy+.020+x*.30)); r=np.hypot(V[:,0],V[:,2]-.02); 
            return np.where(fr&(y<ny+.02),fa,np.minimum(.052-d*.9,((.120 if m else .102)-np.abs(V[:,0]))*.6))
        g.patch(coll,.0050)
        for sg in(1,-1): g.patch(lambda V:np.minimum.reduce([FR(k,V,'top',.0),.068-np.abs(V[:,0]*sg-(.115 if m else .100)),.024-np.abs(V[:,1]-(k.waist-.115)+ (V[:,0]*sg-.11)*.12)]),.0030)
        g.patch(lambda V:np.minimum.reduce([FR(k,V,'top',.0),.052-np.abs(V[:,0]-(.105 if m else .09)),.010-np.abs(V[:,1]-(k.armpit-.02)-(V[:,0]-.10)*.12)]),.0024)
        for y in((yb-.006,yb-.105) if m else (yb-.006,)):
            P,N=g.surf([[-.006 if y>yb-.03 else -(op(np.array([y]))[0]+.012),y]]); g.button(P[0]+N[0]*.001,N[0],r=.0095,h=.003)
        cuffb(g); finish(g,'blazer'+tag)
    if do('cardigan'):
        b=c-.02 if m else c-.04; yb=k.waist-.04
        op=lambda y:np.where(y>yb,.012+.052*np.clip((y-yb)/(ny-yb),0,1.2)**1.1,.012+.03*ss(yb,b,y))
        g=top(k,dict(ease=.011,C=cinch(b,*((98,107) if m else (91,98))),emin=.012,drop=.5,sl=1.035,sle=.010,slr=.0670 if m else .0570,slt=.050 if m else .042,neck=k.neckplane(.012,-.0),hem=lambda th:b,open=op,bend=3e-7,scale=1.012,thick=.0115,edgepin=.10,h=.0128))
        fr=lambda V:np.where((FR(k,V,'top',.0)>0)&(V[:,1]<ny+.02),.026-(np.abs(V[:,0])-op(V[:,1])),np.minimum(.026-k.neckplane(.012,-.0)(V)*.9,((.105 if m else .09)-np.abs(V[:,0]))*.6))
        g.patch(fr,.003,RIB); g.patch(lambda V:np.minimum(b+.055-V[:,1],np.where(FR(k,V,'top',.0)>0,(np.abs(V[:,0])-op(V[:,1]))-.028,1.)),.002,RIB); cuffs(g,.055,.002,RIB)
        for y in np.linspace(yb-.01,b+.03,4): P,N=g.surf([[-(op(np.array([y]))[0]+.013),y]]); g.button(P[0]+N[0]*.003,N[0],r=.0085,h=.003)
        finish(g,'cardigan'+tag)
def cuffb(g):
    k=g.k
    for sg in(1,-1):
        aw=g.W[:,[k.i(x+('L' if sg>0 else 'R')) for x in('arm','fore','hand')]].sum(1); t,ax,rv=k.armt(g.V); e=t[aw>.5].max()
        for d in(.018,.032,.046):
            i=np.where((aw>.5))[0]; s=np.abs(t[i]-(e-d))*2+np.abs(rv[i][:,2]+.030)+np.abs(rv[i]@np.array([sg*.7,.7,0])-.012); j=i[s.argmin()]; g.button(g.X[j]+g.N[j]*.0005,g.N[j],r=.006,h=.002)
def frontedge(g):
    """for open garments: loop pieces along the neck, ordered from one front corner around the back to the other"""
def jacketcollar(g,h):
    k=g.k; nk=k.neckplane(.006,-.028); l=max(loops(g.F),key=len); d=np.abs(nk(g.V[l])); q=d<.0035; # contiguous run
    n=len(l); st=[i for i in range(n) if q[i] and not q[i-1]]; best=[]
    for s in st:
        r=[];i=s
        while q[i%n] and len(r)<n: r.append(l[i%n]); i+=1
        if len(r)>len(best): best=r
    r=np.array(best); P=g.X[r];N=g.N[r]; from scipy.ndimage import gaussian_filter1d as gf
    dd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=np.linspace(0,dd[-1],90); it=lambda A:np.stack([np.interp(s,dd,A[:,i]) for i in range(3)],1); P=gf(it(P),1.5,axis=0,mode='nearest'); c=P.mean(0); rad=P-c; rad[:,1]=0; rad/=np.linalg.norm(rad,axis=1,keepdims=True); U=np.array([0,1.,0])
    rows=[P-U*.006+rad*.001]+[P+U*h*t+rad*(.0035-.012*t+ .002*np.sin(t*np.pi)) for t in(.15,.4,.7,.92,1.)]+[P+U*h*t+rad*(-.002-.012*t) for t in(1.,.6,.2,-.1)]
    w=np.r_[0,np.cumsum([np.linalg.norm(rows[i+1][45]-rows[i][45]) for i in range(len(rows)-1)])]; g.grid(np.stack(rows),RIB,closed=False,uv2=np.stack([np.stack([s,np.full(90,x)],1) for x in w]))
def zipper(g,op,y0,y1):
    for sg in(1,-1):
        ys=np.linspace(y1,y0+.004,60); P,N=g.surf(np.stack([sg*(op(ys)+.0035),ys],1)); 
        from scipy.ndimage import gaussian_filter1d as gf
        P=gf(P,2,axis=0,mode='nearest'); P=P+N*.002; P[:,0]-=sg*.004; g.tube(P,.0026,HARD,seg=6)
def dresses(k,only=None):
    if k.m: return
    c=k.crotch; do=lambda n:only is None or n in only; wy=k.waist-.01
    def fl(y): return np.where(y<wy-.02,.30,0.)
    if do('dress'):
        g=top(k,dict(ease=.008,C=lambda y:84+4*ss(wy,wy+.12,y),emin=.0065,drop=lambda y:0,flare=0,sl=.27,sle=.007,slr=.0515,slt=-.008,neck=k.vneck(.008,-.022,.085,.06),chest=.35,hem=lambda th:c-.42,bend=6e-6,kind='dress',legs=False,folds=lambda th,y:.013*np.clip((wy-.02-y)/.5,0,1)*np.cos(th*12),selfr=0,pin=lambda V:np.clip(1-np.abs(V[:,1]-wy)/.03,0,1)*.5) | dict(drop=.55,flare=lambda y:.27 if y<wy-.03 else 0.))
        ribneck(g,.008,.0022,MAIN,lean=.1); g.patch(lambda V:np.where(np.abs(V[:,0])<.2,.011-np.abs(V[:,1]-wy),-1),.0022); finish(g,'dress_f')
    if do('gamis'):
        g=top(k,dict(ease=.010,C=98,drop=.02,flare=lambda y:.045 if y>c else .11,sl=1.03,sle=.012,slr=.0600,slt=.018,neck=k.neckplane(.012,-.022),hem=lambda th:.115,bend=5e-6,chest=.12,kind='dress',legs=False,folds=lambda th,y:.012*np.clip((k.armpit-.1-y)/1.0,0,1)*np.cos(th*11),selfr=0,h=.0135)); ribneck(g,.016,.003,MAIN); placket(g,k.neckY-.025,k.neckY-.26,.011,n=5); cuffs(g,.045); finish(g,'gamis_f')
if __name__=='__main__':
    args=sys.argv[1:]; gs=[x for x in args if x in('male','female')] or ['male','female']; only=[x for x in args if x not in gs and x!='badan'] or None
    for gg in gs:
        k=Kit(gg); base_body(k) if 'badan' in args else pakai_badan(k); tops(k,only); bottoms(k,only); outers(k,only); dresses(k,only)
