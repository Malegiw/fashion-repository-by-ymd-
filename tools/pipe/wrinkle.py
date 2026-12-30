"""Kerutan kain: simulasi tekuk pada kain halus, dipanggang jadi normal map per model"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import sys,ctypes,numpy as np,cv2,time
from rd import load
import igl
L=ctypes.CDLL(f'{TOOLS}/pipe/wr.so'); fp=ctypes.POINTER(ctypes.c_float); ip=ctypes.POINTER(ctypes.c_int)
f32=lambda a:np.ascontiguousarray(a,np.float32); i32=lambda a:np.ascontiguousarray(a,np.int32); P=lambda a:a.ctypes.data_as(fp if a.dtype==np.float32 else ip)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-9)
def noise(X,fr,seed):
    r=np.random.default_rng(seed); o=0
    for i in range(6):
        k=nz(r.normal(size=3))*fr*(.6+.9*r.random()); o=o+np.sin(X@k+r.uniform(0,6.28))
    return o/2.4
def vn(X,F):
    n=np.zeros_like(X); a=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); 
    for i in range(3): n+=np.stack([np.bincount(F[:,i],a[:,c],len(X)) for c in range(3)],1)
    return nz(n)
def topo(F):
    E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1); op=F[:,[2,0,1]].reshape(-1); u,inv=np.unique(E,axis=0,return_inverse=True); inv=inv.reshape(-1); o=np.argsort(inv,kind='stable'); s=inv[o]; d=np.where(s[1:]==s[:-1])[0]; b=np.stack([op[o[d]],op[o[d+1]]],1); return u,b[b[:,0]!=b[:,1]]
def sub(F,n,*A):
    E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1); u,inv=np.unique(E,axis=0,return_inverse=True); m=inv.reshape(-1,3)+n; a,b,c=F.T; F2=np.concatenate([np.stack([a,m[:,0],m[:,2]],1),np.stack([m[:,0],b,m[:,1]],1),np.stack([m[:,2],m[:,1],c],1),m],0)
    return F2,[np.concatenate([x,(x[u[:,0]]+x[u[:,1]])/2]) for x in A]
def fields(kind,J,m,X,N):
    """daftar (arah tekan t, bobot) → lipatan tegak lurus t"""
    J={k:np.array(v) for k,v in J.items()}; up=np.array([0,1.,0]); side=np.sign(X[:,0]); out=[]; y=X[:,1]; 
    tang=lambda d:nz(d-(d*N).sum(1,keepdims=True)*N)
    V=tang(np.broadcast_to(up,X.shape)); H=nz(np.cross(N,V)); n1=np.clip(.85+.9*noise(X,16,1),0,1.9); n2=np.clip(.75+1.0*noise(X,20,2),0,1.9); n3=np.clip(.6+1.0*noise(X*[1,.25,1],38,3),0,1.8)
    st=dict(tee=1,polo=.95,tank=.9,sweater=1.0,hoodie=1.0,shirt=1.0,shirts=1.0,blouse=1.0,blazer=.42,jacket=.75,cardigan=.85,dress=.8,gamis=.8).get(kind,1)
    if kind in('tee','polo','tank','sweater','hoodie','shirt','shirts','blouse','blazer','jacket','cardigan','dress','gamis'):
        arm=J['armL']; ap=np.array([arm[0]-.012,m['armpit'],arm[2]]); M=X*[1,1,1]; M=np.abs(M*[1,0,0])+M*[0,1,1]; hem=m['hem']; hemy=max(hem,.80)
        fore=J['foreL']; hand=J['handL']; da=nz(fore-arm); al=((M-arm)@da)/np.linalg.norm(fore-arm); axd=np.linalg.norm(np.cross(M-arm,da),axis=1)
        insl=ss(.02,.16,al)*ss(arm[0]-.035,arm[0]+.015,M[:,0]+.18*(M[:,1]-arm[1])*-1*0) if kind!='tank' else np.zeros(len(X)); lower=M[:,1]<m['armpit']-.02
        # titik lengan: jauh dari sumbu badan
        sx=ss(ap[0]-.01,ap[0]+.03,M[:,0]+(M[:,1]-m['armpit'])*.35); body=1-sx*ss(arm[1]+.03,arm[1]-.03,y)
        r=M-ap; r[:,2]=r[:,2]*.7; rr=np.linalg.norm(r,axis=1); rad=tang(r*np.stack([side,np.ones(len(X)),np.ones(len(X))],1)); peri=nz(np.cross(N,rad)); out.append((peri,.12*st*np.exp(-(rr/.095)**2)*np.clip(n1-.35,0,1.9)))
        out.append((peri,.045*st*np.exp(-((rr-.15)/.09)**2)*np.clip(n2-.5,0,1.9)*ss(hemy,hemy+.2,y)))
        if kind not in('dress','gamis'):
            out.append((V,.085*st*body*np.exp(-((y-(hemy+.16))/.10)**2)*n2*(.55+.9*ss(.06,.17,np.abs(X[:,0]))))); out.append((H,.06*st*body*ss(m['armpit']+.05,hemy,y)*n3)); out.append((V,.05*st*body*ss(m['armpit']-.02,hemy+.1,y)*n1*ss(.04,.14,np.abs(X[:,0]))))
        else: out.append((V,.10*body*np.exp(-((y-m['waist'])/.06)**2)*n2)); out.append((H,.05*ss(m['waist'],m['waist']-.3,y)*n3))
        if kind!='tank':
            D=tang(np.broadcast_to(da,X.shape)*np.stack([side,np.ones(len(X)),np.ones(len(X))],1)); C=nz(np.cross(N,D)); out.append((C,.05*st*sx*n2))
            out.append((D,.10*st*sx*n1*np.exp(-((al-.45)/.35)**2)))
            if kind not in('tee','polo','shirts'): db=nz(hand-fore); a2=((M-fore)@db)/np.linalg.norm(hand-fore); D2=tang(np.broadcast_to(db,X.shape)*np.stack([side,np.ones(len(X)),np.ones(len(X))],1)); out.append((D,.16*st*sx*n1*np.exp(-((al-1)/.22)**2))); out.append((D2,.15*st*sx*n2*ss(.15,.75,a2)))
        if kind in('hoodie','sweater','jacket','cardigan'): out.append((V,.10*st*body*np.exp(-((y-(hem+.10))/.05)**2)*n2))
    else:
        cr=np.array([0,m['crotch'],.05]); M=np.abs(X*[1,0,0])+X*[0,1,1]; r=M-cr; r[:,2]*=.6; rr=np.linalg.norm(r,axis=1); rad=tang(r*np.stack([side,np.ones(len(X)),np.ones(len(X))],1)); peri=nz(np.cross(N,rad)); hem=m['hem']; kn=J['shinL'][1]
        dn=dict(slim=1.1,straight=1,jogger=1.15,wide=.75,shorts=1,pencil=.55,skirta=.35,skirtp=.15,skirtm=.3).get(kind,1)
        if kind in('slim','straight','jogger','wide','shorts'):
            out.append((peri,.15*dn*np.exp(-(rr/.13)**2)*n1)); out.append((V,.06*dn*np.exp(-((y-m['crotch']+.10)/.10)**2)*n2)); 
            if hem<.4: out.append((V,.10*dn*np.exp(-((y-kn)/.085)**2)*n2)); out.append((V,(.14 if kind!='wide' else .06)*dn*ss(hem+.24,hem+.05,y)*n1)); out.append((V,.045*dn*n2)); out.append((H,.03*dn*n3))
            else: out.append((H,.05*n3)); out.append((V,.05*n2))
        else: out.append((V,.10*dn*np.exp(-((y-m['crotch']-.02)/.08)**2)*n2)); out.append((H,.04*dn*n3))
    return out
BD={g:load('body_'+g) for g in 'mf'}
AMP,KA,BE=2.0,.0003,.27
def bake(name,n=640,out=f'{SITE}/w/',dbg=False):
    t0=time.time(); d=load(name); kind,g=name.rsplit('_',1); B=BD[g]; m={**d['m'],**{k:B['m'][k] for k in('armpit','crotch','waist')}}; m['hem']=d['m']['hem']
    G=d['m']['groups']; fs=np.concatenate([d['idx'][s//3:(s+c)//3] for k,s,c in G if k<=1]); used=np.unique(fs); mp=np.full(d['m']['n'],-1); mp[used]=np.arange(len(used)); F=mp[fs]; X=d['pos'][used]; Nn=d['nor'][used]; UV=d['uv'][used]
    # las titik kembar
    _,fi,w=np.unique(np.round(X*16000).astype(np.int64),axis=0,return_index=True,return_inverse=True); w=w.reshape(-1); Fw=w[F]; ok=(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2]); F=F[ok];Fw=Fw[ok]
    # hanya lembar utama; saku, kancing, dan tali yang menumpang ikut kerutan kain di bawahnya
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    nf=len(fi); lab=connected_components(coo_matrix((np.ones(len(Fw)*2),(np.r_[Fw[:,0],Fw[:,1]],np.r_[Fw[:,1],Fw[:,2]])),(nf,nf)),False)[1]; ar=np.linalg.norm(np.cross(X[fi][Fw[:,1]]-X[fi][Fw[:,0]],X[fi][Fw[:,2]]-X[fi][Fw[:,0]]),axis=1); ca=np.bincount(lab[Fw[:,0]],ar); big=ca>ca.max()*.12; k_=big[lab[Fw[:,0]]]; F=F[k_]; Fw=Fw[k_]
    uq,iv=np.unique(Fw,return_inverse=True); fi=fi[uq]; Fw=iv.reshape(-1,3); wm=np.full(nf,-1); wm[uq]=np.arange(len(uq)); w=wm[w]
    Xw=X[fi]; g_=w>=0; Nw=np.stack([np.bincount(w[g_],Nn[g_,c],len(fi)) for c in range(3)],1); Nw=nz(Nw)
    cuv=np.stack([UV[F[:,i]] for i in range(3)],1) # per sudut
    X2,N2,F2=Xw,Nw,Fw; Z=None
    for lv in range(3):
        if lv==0: base,N3,F3,off=X2.copy(),N2,F2,None
        else:
            n0=len(X2); F3,(X3,N3)=sub(F2,n0,X2,N2); a,b,c=cuv[:,0],cuv[:,1],cuv[:,2]; ab,bc,ca=(a+b)/2,(b+c)/2,(c+a)/2; cuv=np.concatenate([np.stack([a,ab,ca],1),np.stack([ab,b,bc],1),np.stack([ca,bc,c],1),np.stack([ab,bc,ca],1)])
            N3=nz(N3); base=X3.copy(); E=np.sort(F2[:,[0,1,1,2,2,0]].reshape(-1,2),1); u=np.unique(E,axis=0); dx=X2[u[:,1]]-X2[u[:,0]]; q=((N2[u[:,0]]*dx).sum(1)-(N2[u[:,1]]*dx).sum(1))/8; base[n0:]-=N3[n0:]*q[:,None]
            o=Z-X2; off=np.concatenate([o,o[u[:,0]]*.5+o[u[:,1]]*.5])
            # titik tengah kerutan ikut melengkung halus
            Zt=base+off; Nt=vn(Zt,F3); dz=Z[u[:,1]]-Z[u[:,0]]; Nq=vn(Z,F2); qz=((Nq[u[:,0]]*dz).sum(1)-(Nq[u[:,1]]*dz).sum(1))/8; Zt=np.concatenate([Z,(Z[u[:,0]]+Z[u[:,1]])/2-nz(Nq[u[:,0]]+Nq[u[:,1]])*qz[:,None]]); off=Zt-base
        sd=igl.signed_distance(base.astype(float),B['pos'].astype(float),B['idx'][:B['m']['groups'][0][2]//3].astype(np.int64),sign_type=igl.SIGNED_DISTANCE_TYPE_PSEUDONORMAL)[0]
        lo=-np.clip(sd-.002,.0005,.016); hi=np.full(len(base),.024)
        e,be=topo(F3); mid=(base[e[:,0]]+base[e[:,1]])/2; nm=nz(N3[e[:,0]]+N3[e[:,1]]); dv=base[e[:,1]]-base[e[:,0]]; ln=np.linalg.norm(dv,axis=1); dr=dv/(ln[:,None]+1e-9); ex=0.
        for t,wt in fields(kind,B['m']['joints'],m,mid,nm): ex=ex+wt*(t*dr).sum(1)**2
        ex=np.maximum(ex-.012,0); L_=f32(ln*(1+np.minimum(ex*AMP,.30))); rng=np.random.default_rng(5); Z=base+(off if off is not None else N3*(noise(base,48,9)*.0025+rng.normal(size=len(base))*.0006)[:,None])
        bs={'jacket':1.3,'blazer':1.5}.get(kind,1.); bv=np.linalg.norm(base[be[:,0]]-base[be[:,1]],axis=1); bl=bv*(1.004 if lv==0 else 1.)
        if lv: # bentuk hasil tingkat kasar jadi acuan tekuk
            bl=np.linalg.norm(Z[be[:,0]]-Z[be[:,1]],axis=1); L_=f32(np.linalg.norm(Z[e[:,0]]-Z[e[:,1]],axis=1)*(1+np.minimum(ex*.10,.03)))
        Zf=f32(Z); it,kb,ka,kt,bt,ev=[(600,.3*bs,KA,.02,BE,5),(60,.5*bs,KA*.1,.0,.25,10),(20,.6,.0,.0,.3,5)][lv]
        L.relax2(len(Z),P(Zf),P(f32(base)),P(f32(N3)),P(f32(lo)),P(f32(hi)),len(e),P(i32(e)),P(L_),len(be),P(i32(be)),P(f32(bl)),it,ctypes.c_float(.8),ctypes.c_float(min(.85,kb)),ctypes.c_float(ka),ctypes.c_float(kt),ctypes.c_float(bt),ev); Z=Zf.astype(float); X2,N2,F2=base,N3,F3
    h=((Z-X2)*N2).sum(1); Nz=vn(Z,F2); Nb=vn(X2,F2); s=np.sign((Nb*N2).sum(1))[:,None]; Nz=Nz*s;Nb=Nb*s
    dN=nz(N2+(Nz-Nb))
    # kerangka singgung dari uv
    p=X2[F2]; e1=p[:,1]-p[:,0]; e2=p[:,2]-p[:,0]; a1=cuv[:,1]-cuv[:,0]; a2=cuv[:,2]-cuv[:,0]; a1=a1*[2,1]; a2=a2*[2,1]; det=a1[:,0]*a2[:,1]-a2[:,0]*a1[:,1]; det=np.where(np.abs(det)<1e-12,1e-12,det)[:,None]; T=(e1*a2[:,1:2]-e2*a1[:,1:2])/det; Bt=(e2*a1[:,:1]-e1*a2[:,:1])/det
    val=np.zeros((len(F2),3,2),np.float32)
    for i in range(3): nn=N2[F2[:,i]]; dn=dN[F2[:,i]]; t=nz(T-(T*nn).sum(1,keepdims=True)*nn); b_=nz(Bt-(Bt*nn).sum(1,keepdims=True)*nn); val[:,i,0]=(dn*t).sum(1); val[:,i,1]=(dn*b_).sum(1)
    W,H=2*n,n; O=np.zeros((H,W,2),np.float32); ms=np.zeros((H,W),np.uint8); q=f32(cuv*[W,H]); 
    # lapisan dalam (lipatan kelim) tidak menimpa: gambar yang menghadap luar terakhir
    fnv=np.cross(e1,e2); outw=(fnv*N2[F2].mean(1)).sum(1); od=np.argsort(((X2[F2].mean(1)-np.array([0,0,0]))*N2[F2].mean(1)).sum(1),kind='stable'); q=f32(q[od]); val=f32(val[od])
    L.raster(len(F2),P(q),P(val),W,H,P(O),ms.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)))
    # rentangkan ke luar tepi
    k=np.ones((3,3),np.float32)
    for _ in range(10):
        w_=cv2.filter2D(ms.astype(np.float32),-1,k); 
        for c in range(2):
            a=cv2.filter2D(O[:,:,c]*ms,-1,k); O[:,:,c]=np.where(ms>0,O[:,:,c],np.where(w_>0,a/np.maximum(w_,1),0))
        ms=np.where(w_>0,1,ms).astype(np.uint8)
    img=np.concatenate([O[:,:,0],O[:,:,1]],0); im=np.clip(128+img*127*1.25,0,255).astype(np.uint8); cv2.imwrite(out+name+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,74])
    print(name,len(X2),'h std %.4f max %.4f'%(h.std(),np.abs(h).max()),'slope',O.std().round(3),'%.1fs'%(time.time()-t0),flush=True)
if __name__=='__main__':
    import os; os.makedirs(f'{SITE}/w',exist_ok=True)
    for n in sys.argv[1:]: bake(n)
