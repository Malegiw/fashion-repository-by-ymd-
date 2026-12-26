"""Cocokkan kepala model ke kepala foto: landmark -> RBF -> ICP halus; lalu panggang tekstur"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from fit import *; import pickle,igl
def smooth_target(V,F):
    u,w=np.unique(np.round(V,5),axis=0,return_inverse=True); w=w.reshape(-1); F=w[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; return u,F
def sphere(P):
    A=np.c_[2*P,np.ones(len(P))]; s=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0]; return s[:3],np.sqrt(s[3]+s[:3]@s[:3])
def cp(P,V,F): # titik terdekat + bary
    d,i,c=igl.point_mesh_squared_distance(np.asfortranarray(P),np.asfortranarray(V),np.asfortranarray(F.astype(np.int32)))[:3]; return np.sqrt(d),i,c
def bary(p,a,b,c):
    v0,v1,v2=b-a,c-a,p-a; d=lambda x,y:(x*y).sum(-1); d00,d01,d11,d20,d21=d(v0,v0),d(v0,v1),d(v1,v1),d(v2,v0),d(v2,v1); q=d00*d11-d01*d01+1e-20; v=(d11*d20-d01*d21)/q; w=(d00*d21-d01*d20)/q; return np.stack([1-v-w,v,w],-1)
def fitrb(g,tag,vb=1):
    d,_=body(g); V=d['pos'].astype(float); T0=grp(d,0); f=d['m']['face']; ey=np.array(f['eyes'][0]); p=pickle.load(open(f'patch_{g}.pkl','rb')); X0,Fp=p['X'],p['F']
    lm,_=lm3(V,np.concatenate([T0,grp(d,2)]),ey[1],.17,f'mh_{g}.lm.json')
    Vr,Tr,UVr,im,r=rbhead(tag); top=Vr[np.unique(Tr)][:,1].max(); lr,_=lm3(Vr,Tr,top-.135,.17,f'{tag}_front.lm.json')
    Nm=vn(V,T0); Nr=vn(Vr,Tr); ok=~np.isnan(lm[:,0])&~np.isnan(lr[:,0]); 
    im_=cp(np.nan_to_num(lm),V,T0)[1]; ir_=cp(np.nan_to_num(lr),Vr,Tr)[1]; zc=lambda V,T,i:nz(np.cross(V[T[i,1]]-V[T[i,0]],V[T[i,2]]-V[T[i,0]]))[:,2]; zm,zr=zc(V,T0,im_),zc(Vr,Tr,ir_); ok&=(zm>.18)&(zr>.18)
    # iris tak dipakai (468 titik saja). similarity
    A,B=lr[ok],lm[ok]; ca,cb=A.mean(0),B.mean(0); U,S,Wt=np.linalg.svd((A-ca).T@(B-cb)); D=np.diag([1,1,np.sign(np.linalg.det(U@Wt))]); R=(U@D@Wt).T; s=(S*np.diag(D)).sum()/((A-ca)**2).sum(); tf=lambda P:(P-ca)@R.T*s+cb; Vr=tf(Vr); lr=tf(lr)
    # bola mata
    eb=(np.linalg.norm(UVr.mean(1)-[.263,.068],axis=1)<.0605)&(np.abs(np.linalg.norm(Vr[Tr].mean(1)-np.array([0,lr[168][1],lr[168][2]]),axis=1))<.06); er=[]
    for sg in(1,-1): q=np.unique(Tr[eb&(Vr[Tr].mean(1)[:,0]*sg>0)]); er.append(sphere(Vr[q]))
    my=grp(d,2); ev=np.unique(my); em=[sphere(V[ev[V[ev][:,0]*sg>0]]) for sg in(1,-1)]
    if vb: print(tag,'skala %.3f'%s,'lm',ok.sum(),'mata foto',er[0][0].round(4),er[0][1].round(4),'model',em[0][0].round(4),em[0][1].round(4),'geser lm %.1f mm'%(1e3*np.linalg.norm(lr[ok]-lm[ok],axis=1).mean()))
    # permukaan sasaran: kulit utama tanpa telinga, mata, mulut, rambut lepas
    uc=UVr.mean(1); el=lambda u:((uc[:,0]-u)/.056)**2+((uc[:,1]-.648)/.082)**2<1; main=((uc[:,1]>.30)&~((uc[:,0]<.15)&(uc[:,1]<.42)))|((uc[:,1]>.20)&(np.abs(uc[:,0]-.5)<.12)); u,w=np.unique(np.round(Vr,6),axis=0,return_inverse=True); w=w.reshape(-1); Fw=w[Tr]; l=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(Fw)*2),(np.r_[Fw[:,0],Fw[:,1]],np.r_[Fw[:,1],Fw[:,2]])),(len(u),)*2),False)[1]; nose=np.argmin(np.linalg.norm(Vr[Tr].mean(1)-lr[4],axis=1)); comp=l[Fw[:,0]]==l[Fw[nose,0]]
    # rambut bervolume bukan kulit: warnanya jauh lebih gelap/pucat dari kulit wajah
    tc=np.stack([tex(im,(UVr*b).sum(1)[None])[0].astype(float) for b in np.array([[[.8],[.1],[.1]],[[.1],[.8],[.1]],[[.1],[.1],[.8]],[[.34],[.33],[.33]]])]).mean(0); sk=np.median(tc[(np.abs(uc[:,0]-.5)<.12)&(np.abs(uc[:,1]-.70)<.12)],0); lum=tc@[.3,.59,.11]; ls=sk@[.3,.59,.11]; hue=(tc[:,0]-tc[:,2])/(tc.sum(1)+1); hs=(sk[0]-sk[2])/sk.sum(); hair=((lum<.62*ls)|(hue<hs*.45)|((r['V'][Tr][:,:,2].mean(1)*0+uc[:,1]>.86)))&((np.abs(uc[:,0]-.5)>.115)|(uc[:,1]>.80)); 
    if tag=='Female_01': hair|=(uc[:,1]>.80)|((np.abs(uc[:,0]-.5)>.17)&(uc[:,1]>.68))
    face=comp&main&~eb&~el(.25)&~el(.75)&~hair; keep=np.where(face)[0]
    # sasaran halus (loop) dgn uv ikut
    Ft=Fw[keep]; uq,inv=np.unique(Ft,return_inverse=True); Vt=u[uq]; Ft=inv.reshape(-1,3)
    Nt=vn(Vt,Ft); es={}
    for t in Ft.tolist():
        for a,b_ in((0,1),(1,2),(2,0)): k_=tuple(sorted((t[a],t[b_]))); es[k_]=es.get(k_,0)+1
    bo=np.array([[es[tuple(sorted((t[1],t[2])))]==1,es[tuple(sorted((t[2],t[0])))]==1,es[tuple(sorted((t[0],t[1])))]==1] for t in Ft.tolist()]); bvs=np.zeros(len(Vt),bool); bvs[[x for k_,c_ in es.items() if c_==1 for x in k_]]=1
    # ---- RBF
    fi,wl=weld(X0,Fp); Xw=X0[fi]; Fl=wl[Fp]; Lp=lap(Fl,len(Xw)); n=len(Xw)
    q=ok.copy(); il=[78,95,88,178,87,14,317,402,318,324,308,191,80,81,82,13,312,311,310,415]; q[il]=0; pr_=[(13,14),(82,87),(312,317),(81,178),(311,402),(80,88),(310,318),(78,78),(308,308)]; pr_=[k_ for k_ in pr_ if ok[list(k_)].all()]
    src=np.r_[[lm[list(k_)].mean(0) for k_ in pr_],lm[q]]; dst=np.r_[[lr[list(k_)].mean(0) for k_ in pr_],lr[q]]; keepi=[0]
    for i in range(1,len(src)):
        if np.linalg.norm(src[keepi]-src[i],axis=1).min()>.0022: keepi.append(i)
    src,dst=src[keepi],dst[keepi]
    # jangkar nol jauh di belakang & leher bawah
    y=Xw[:,1]-ey[1]; z=Xw[:,2]-ey[2]
    back=(z<-.13)|((y>.075)&(z<.0))|(y<-.165); ai=np.where(back)[0][::9]; src2=np.r_[src,Xw[ai]]; dst2=np.r_[dst,Xw[ai]]
    X=rbf(src2,dst2,Xw,lam=2e-3)
    # bobot: 1 di wajah & leher depan, 0 di kulit kepala & telinga
    ear=earw(Xw,ey,g); wf=ss(-.125,-.075,z+.0)*(1-ear)*ss(-.185,-.135,y)
    wf=np.where(y<-.09,wf*1.,wf); X=Xw+(X-Xw)*np.maximum(wf,ss(-.15,-.06,z)*(1-ss(.09,.15,y))*ss(-.19,-.13,y))[:,None]
    # ---- ICP + laplacian
    Rg=sp.eye(n)-Lp; RtR=(Rg.T@Rg).tocsc(); T1=Vt[Ft]; 
    inner=innerw(Xw,Fl,ey,f); inner=np.maximum(inner,liprim(Fl,n,Xw,ey))
    for lam in(6,4,2.5,1.5,1.,.7,.5,.5):
        Nx=vn(X,Fl); dist,i,c=cp(X,Vt,Ft); bc_=bary(c,*[T1[i][:,k] for k in range(3)]); nt=nz((Nt[Ft[i]]*bc_[...,None]).sum(1)); edge=((bo[i])&(bc_<.02)).any(1)|((bc_>.98)&bvs[Ft[i]]).any(1); cw=wf*(1-inner)*(dist<.012)*(~edge)*np.clip((Nx*nt).sum(1)*2-.6,0,1)
        W=sp.diags(cw); A0=X; rhs=W@c+lam*(RtR@A0)+1e-3*A0+((1-wf)**4)[:,None]*30*A0*0; H=(W+lam*RtR+1e-3*sp.eye(n)).tocsc(); fix=(wf<1e-3)&(ear<.02)&((z<-.115)|(y>.08)|(y<-.15)); H=H+sp.diags(fix*1e3); rhs=rhs+(fix*1e3)[:,None]*A0; Xn=sl.splu(H.tocsc()).solve(rhs); X=Xn
    # haluskan geseran di samping & bawah rahang supaya tak ada garis lipatan
    dq=X-Xw; ws_=(ss(-.030,-.062,z)*(1-ss(.0,.04,y))+ss(-.088,-.110,y)).clip(0,1)*(1-ear*.5)
    for _ in range(14): dq=dq+(Lp@dq-dq)*(ws_*.8)[:,None]
    X=Xw+dq
    if vb: print('  jarak akhir rata2 %.2f mm, p95 %.2f'%(1e3*np.average(dist,weights=cw+1e-9),1e3*np.percentile(dist[cw>.5],95)))
    # mata: ikut bola mata foto
    return dict(d=d,g=g,tag=tag,X0=X0,Xw=Xw,X=X,wl=wl,Fp=Fp,wf=wf,er=er,em=em,ey=ey,Vr=Vr,Tr=Tr,UVr=UVr,im=im,face=face,comp=comp,eb=eb,ear=ear,inner=inner,lr=lr,lm=lm,ok=ok,p=p)
def earw(X,ey,g):
    y=X[:,1]-ey[1]; z=X[:,2]-ey[2]; x=np.abs(X[:,0]); zc=.084 if g=='m' else .075; q=((z+zc+.18*(y+.019)*-1)/.023)**2+((y+.019)/.037)**2; return (1-ss(.85,1.25,q))*(ss(.067,.073,x) if g=='m' else ss(.0645,.0705,x))
def innerw(X,F,ey,f):
    r=np.zeros(len(X)); a=np.stack([np.abs(X[:,0]),X[:,1],X[:,2]],1); e=np.array([abs(ey[0]),ey[1],ey[2]]); dd=np.linalg.norm(a-e,axis=1); r=np.maximum(r,(dd<.0155)*1.); return r
def liprim(F,n,X,ey):
    E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; S=set(map(tuple,E.tolist())); b=np.array([a for a,c in S if (c,a) not in S and abs(X[a,0])<.03 and X[a,1]>ey[1]-.10 and X[a,2]>ey[2]-.03]); r=np.zeros(n); r[b]=1; A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr()
    for _ in range(3): r=np.maximum(r,(A@r>0)*1.)
    return r
def shade(V,F,col,cy,half=.17,rot=0,W=900,light=(-.35,.5,.8),uv=None,im=None,flat=False):
    P=front(V,F,W=W,cy=cy,half=half,rot=rot); id,b,z=rast(P,W,W); N=vn(V,F); c,s=np.cos(rot),np.sin(rot); N=N@np.array([[c,0,-s],[0,1,0],[s,0,c]]); n=nz((N[F][id]*b[...,None]).sum(2)); sh=np.clip(n@nz(np.array(light)),0,1)*.75+.35
    o=np.dstack([sh]*3)*200 if im is None else tex(im,(uv[id]*b[...,None]).sum(2)).astype(float)*(1 if flat else sh[...,None]); o[id<0]=235; return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    rows=[]
    for g,t in(('m','Male_10'),('f','Female_11')):
        r=fitrb(g,t); cy=r['ey'][1]; o=[]
        for rot in(0,.7,1.45): o+=[shade(r['Xw'],r['wl'][r['Fp']],None,cy,rot=rot),shade(r['X'],r['wl'][r['Fp']],None,cy,rot=rot),shade(r['Vr'],r['Tr'][r['comp']|r['eb']],None,cy,rot=rot)]
        rows.append(np.hstack([cv2.resize(x,(420,420)) for x in o[:9]]))
    Image.fromarray(np.vstack(rows)).save(f'{WORK}/v.jpg')
