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
FR=lambda k,V,kind,m=.02: V[:,2]-seamz(k,V,kind)-m
def smloop(V,F,it=14):
    V=V.copy()
    for l in loops(F):
        if len(l)<120: continue
        P=V[l]; keep=P[:,1]<P[:,1].min()+.012
        for _ in range(it): Q=.5*P+.25*(np.roll(P,1,0)+np.roll(P,-1,0)); P=np.where(keep[:,None],P,Q)
        V[l]=P
    return V
def top(k,sp):
    m=k.m; R=k.hang(sp['hease'],k.armpit-.03,drop=sp.get('drop',.05),flare=sp.get('flare',0)); yc=k.armpit-.035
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
def collar(g,stand=(.026,.036),leaf=(.066,.040),point=.030,gap=.004,roll=.0045,cols=121,mode='chest',grp=MAIN,open_=0.):
    k=g.k; l=g.neckloop(); P,N,T,s,Lg=g.resloop(l,cols*3)
    a=np.linspace(gap/Lg+open_,1-gap/Lg-open_,cols); i=a*cols*3; wrap=lambda A:np.stack([np.interp(i,np.arange(cols*3+1),np.r_[A[:,c],A[0,c]]) for c in range(3)],1)
    P,N,T=wrap(P),wrap(N),wrap(T); c=P.mean(0); f=np.abs(a-.5)*2 # 1 front, 0 back
    rad=P-c;rad[:,1]=0;rad/=np.linalg.norm(rad,axis=1,keepdims=True); U=np.array([0,1.,0]); ax=k.Pd['neck']; 
    hs=stand[1]+(stand[0]-stand[1])*ss(.4,1,f); fl=leaf[1]+(leaf[0]-leaf[1])*ss(.5,1,f)**1.3
    side=np.sign(P[:,0]);side[side==0]=1; 
    top=P+U*hs[:,None]-rad*(.10*hs[:,None])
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
def placket(g,y1,y0,w=.016,off=.0016,n=6,grp=MAIN,btn=True,first=0.02):
    k=g.k; g.patch(lambda V:np.minimum.reduce([w-np.abs(V[:,0]),FR(k,V,g.kind,.0),y1-V[:,1],V[:,1]-y0]),off,grp)
    if btn:
        for y in np.linspace(y1-first,y0+.07 if n>3 else y0+.018,n):
            P,N=g.surf([[0,y]]); g.button(P[0]+N[0]*off,N[0])
def tops(k,only=None):
    m=k.m; c=k.crotch; crew=k.neckplane(*((.010,-.032) if m else (.014,-.022)))
    U=lambda q,w,h:np.minimum(q,0)
    fit=.018 if m else .010
    def do(n): return only is None or n in only
    tag='_'+k.g[0]
    sr=dict(slr=.064 if m else .052,sle=.010 if m else .008)
    lsl=dict(sl=.985,sle=.011,slr=.066 if m else .052,slt=.050 if m else .040)
    if do('tee'):
        g=top(k,dict(ease=.009,hease=fit,sl=.40 if m else .30,**sr,neck=crew,hem=lambda th:c-.012 if m else c+.05)); ribneck(g); finish(g,'tee'+tag,rollskip=lambda l:len(l)<0 or np.allclose(l[0],-1))
    if do('tank'):
        nk=k.scoop(.012,-.022,.080 if m else .085,.082 if m else .066); w=.140 if m else .124
        g=top(k,dict(ease=.006,hease=fit*.8,sl=None,neck=nk,armhole=lambda P:np.where(P[:,1]>k.armpit-.045,w+np.clip(k.armpit+.045-P[:,1],0,.09)*1.7-np.abs(P[:,0]),1.),hem=lambda th:c-.005 if m else c+.06)); ribneck(g,w=.010,th=.0026)
        finish(g,'tank'+tag)
    if do('polo'):
        g=top(k,dict(ease=.009,hease=fit,sl=.42 if m else .28,**sr,neck=k.neckplane(.008,-.020),hem=lambda th:c-.008 if m else c+.05)); y=k.neckY-.030
        placket(g,y,y-.14,.0155,n=3,first=.022); collar(g,stand=(.018,.028),leaf=(.058,.040),point=.026,mode='near',grp=RIB,gap=.010); cuffs(g,.022,.0014,RIB); finish(g,'polo'+tag)
    tail=lambda b:(lambda th:b+.042*np.sin(th)**2)
    if do('shirt'):
        g=top(k,dict(ease=.010,hease=fit+.003,neck=k.neckplane(.008,-.020),hem=tail(c-.035 if m else c+.01),**lsl)); y=k.neckY-.028
        placket(g,y,c-.05,.016,n=7); collar(g); cuffs(g,.058); 
        P=lambda V:np.minimum.reduce([FR(k,V,'top',.0),.052-np.abs(V[:,0]-.095),.062-np.abs(V[:,1]-(k.armpit-.005)),(.062+(k.armpit-.005)-V[:,1])*1])
        if m: g.patch(P,.0015)
        finish(g,'shirt'+tag)
    if do('shirts'):
        g=top(k,dict(ease=.011,hease=fit+.006,sl=.46 if m else .34,sle=.014,slr=.076 if m else .058,neck=k.neckplane(.008,-.022),hem=lambda th:c-.01 if m else c+.045)); y=k.neckY-.030
        placket(g,y,c-.03,.016,n=6); collar(g); cuffs(g,.022,.0014); finish(g,'shirts'+tag)
    rib=lambda V:np.clip(1-(V[:,1]-V[:,1].min())/.03,0,1)*.0
    def cinch(b,w,big): return lambda y,th:np.where(y<b+w,fit*.6,big)+0*th
    if do('sweater'):
        b=c-.0 if m else c+.05
        g=top(k,dict(ease=.013,hease=lambda y,th:(.012+(fit+.016-.012)*ss(b+.02,b+.09,y))+0*th,drop=.6,sl=.985,sle=.015,slr=.074 if m else .062,slt=.058,neck=crew,hem=lambda th:b,bend=4e-7,scale=1.02,thick=.008,h=.0125)); ribneck(g,.024,.0045); ribhem(g,.058,.002); cuffs(g,.058,.002,RIB); finish(g,'sweater'+tag)
    if do('hoodie'):
        b=c-.01 if m else c+.03
        g=top(k,dict(ease=.015,hease=lambda y,th:(.014+(fit+.022-.014)*ss(b+.02,b+.10,y))+0*th,drop=.6,sl=.985,sle=.018,slr=.080 if m else .068,slt=.062,neck=k.neckplane(.020,-.018),hem=lambda th:b,bend=4e-7,scale=1.025,thick=.009,h=.0128))
        ribhem(g,.062,.002); cuffs(g,.062,.002,RIB); hood(g)
        yk=b+.075; g.patch(lambda V:np.minimum.reduce([FR(k,V,'top',.0),yk+.19-V[:,1],V[:,1]-yk,.165-np.clip(V[:,1]-(yk+.055),0,1)*.62-np.abs(V[:,0])]),.004)
        finish(g,'hoodie'+tag)
    if not m and do('blouse'):
        g=top(k,dict(ease=.009,hease=.014,flare=.12,sl=.80,sle=.016,slr=.062,slt=-.012,neck=k.vneck(.008,-.02,.10,.055),hem=lambda th:c+.055,bend=6e-6,chest=.35)); ribneck(g,.008,.0022,MAIN,lean=.1); finish(g,'blouse'+tag)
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
    t,ax,rv=k.legt(P,V[:,0]); rho=np.linalg.norm(rv,axis=1); g=ss(.02,.17,t)
    r=sp['leg'](t/Lg); e=sp.get('ease',.006); tgt=np.maximum(rho+sp.get('le',.004),r) if not sp.get('cinch') else np.where(t/Lg>sp['cinch'],np.maximum(rho+.004,r),np.maximum(rho+.004,r))
    P=ax+rv/np.maximum(rho,1e-6)[:,None]*(rho+(tgt-rho)*g)[:,None]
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
    if do('slim'):
        g=pants(k,dict(top=yt,ease=.0045,leg=lambda t:np.interp(t,[0,.3,.6,1],[.085 if m else .078,.078 if m else .070,.066 if m else .056,.060 if m else .050]),hem=.995,scale=1.012)); waistband(g,yt-.0,); finish(g,'slim'+tag)
    if do('straight'):
        g=pants(k,dict(top=yt-.01,ease=.006,leg=lambda t:np.interp(t,[0,.3,.6,1],[.095 if m else .086,.090 if m else .080,.084 if m else .074,.082 if m else .074]),hem=1.0,scale=1.02)); waistband(g,yt-.01); finish(g,'straight'+tag)
    if do('wide'):
        g=pants(k,dict(top=yt+.01,ease=.006,leg=lambda t:np.interp(t,[0,.3,1],[.098 if m else .088,.108 if m else .100,.122 if m else .120]),out=.022,hem=1.005,scale=1.0,bend=4e-6)); waistband(g,yt+.01); finish(g,'wide'+tag)
    if do('jogger'):
        g=pants(k,dict(top=yt-.01,ease=.008,leg=lambda t:np.interp(t,[0,.3,.7,.93,1],[.098 if m else .088,.094 if m else .084,.082 if m else .074,.060 if m else .052,.046 if m else .040]),hem=.97,scale=1.03,hempin=1)); waistband(g,yt-.01,.042,False,False,RIB,.0022); L_=k.leg['L'][2]
        g.patch(lambda V:k.legt(V)[0]-(.97*L_-.055),.002,RIB)
        for sg in(1,-1): q,n=g.surf([[sg*.012+sg*.0006*i,yt-.055-.005*i] for i in range(22)]); g.tube(q+n*.004,.0022,HARD,seg=6)
        finish(g,'jogger'+tag)
    if do('shorts'):
        g=pants(k,dict(top=yt-.01,ease=.007,leg=lambda t:np.interp(t,[0,.3,.6],[.100 if m else .092,.108 if m else .100,.112 if m else .106]),hem=.47 if m else .33,out=.006,bend=2e-6)); waistband(g,yt-.01); finish(g,'shorts'+tag)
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
    fit=.030 if m else .022
    if do('jacket'):
        b=c+.02 if m else c+.10
        g=top(k,dict(ease=.017,hease=lambda y,th:(.022+(fit+.010-.022)*ss(b+.02,b+.09,y))+0*th,drop=.6,sl=.985,sle=.020,slr=.082 if m else .070,slt=.058,neck=k.neckplane(.006,-.028),hem=lambda th:b,open=lambda y:.018+.030*ss(ny-.05,b,y),bend=2e-7,scale=1.012,thick=.015,edgepin=.12,h=.0128))
        g.patch(lambda V:b+.052-V[:,1],.0022,RIB); cuffs(g,.055,.0022,RIB)
        jacketcollar(g,.036); 
        for sg in(1,-1):
            g.patch(lambda V:np.minimum.reduce([FR(k,V,'top',.0),.0065-np.abs((V[:,0]*sg-.105)*.9+(V[:,1]-(b+.14))*.42),.065-np.abs(V[:,1]-(b+.14))]),.003)
        zipper(g,lambda y:.018+.030*ss(ny-.05,b,y),b,ny-.03); finish(g,'jacket'+tag)
    if do('blazer'):
        b=c-.03 if m else c+.0; yb=k.waist-.06 if m else k.waist-.03; ng=.052 if m else .045
        def op(y): return np.where(y>yb,ng*np.clip((y-yb)/(ny-yb),0,1.2)**.92-.001,.004+.075*ss(yb,b-.02,y)**1.6)
        g=top(k,dict(ease=.016,hease=lambda y,th:(fit*.75)+0*th,drop=.42,flare=0.,sl=.96,sle=.014,slr=.074 if m else .062,slt=.050,neck=k.neckplane(.012,-.0),hem=lambda th:b,open=lambda y:np.maximum(op(y),.0025),bend=1.2e-7,scale=1.0,thick=.0145,edgepin=.35,h=.0125))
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
        g=top(k,dict(ease=.016,hease=lambda y,th:(.022+(fit+.004-.022)*ss(b+.02,b+.09,y))+0*th,drop=.5,sl=.985,sle=.018,slr=.076 if m else .066,slt=.054,neck=k.neckplane(.012,-.0),hem=lambda th:b,open=op,bend=3e-7,scale=1.012,thick=.014,edgepin=.10,h=.0128))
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
        g=top(k,dict(ease=.008,hease=lambda y,th:.007+.004*ss(wy,wy+.12,y)+0*th,drop=lambda y:0,flare=0,sl=.24,sle=.012,slr=.056,neck=k.vneck(.008,-.022,.085,.06),chest=.35,hem=lambda th:c-.42,bend=6e-6,kind='dress',legs=False,folds=lambda th,y:.013*np.clip((wy-.02-y)/.5,0,1)*np.cos(th*12),selfr=0,pin=lambda V:np.clip(1-np.abs(V[:,1]-wy)/.03,0,1)*.5) | dict(drop=.55,flare=lambda y:.27 if y<wy-.03 else 0.))
        ribneck(g,.008,.0022,MAIN,lean=.1); g.patch(lambda V:np.where(np.abs(V[:,0])<.2,.011-np.abs(V[:,1]-wy),-1),.0022); finish(g,'dress_f')
    if do('gamis'):
        g=top(k,dict(ease=.012,hease=.018,drop=.02,flare=lambda y:.045 if y>c else .11,sl=.985,sle=.016,slr=.064,slt=.018,neck=k.neckplane(.012,-.022),hem=lambda th:.115,bend=5e-6,chest=.12,kind='dress',legs=False,folds=lambda th,y:.012*np.clip((k.armpit-.1-y)/1.0,0,1)*np.cos(th*11),selfr=0,h=.0135)); ribneck(g,.016,.003,MAIN); placket(g,k.neckY-.025,k.neckY-.26,.011,n=5); cuffs(g,.045); finish(g,'gamis_f')
if __name__=='__main__':
    args=sys.argv[1:]; gs=[x for x in args if x in('male','female')] or ['male','female']; only=[x for x in args if x not in gs] or None
    for gg in gs:
        k=Kit(gg); base_body(k); tops(k,only); bottoms(k,only); outers(k,only); dresses(k,only)
