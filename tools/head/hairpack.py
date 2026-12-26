"""Rambut asli dari foto: cangkang bervolume + kartu helai tepi + bulu mata, disejajarkan ke kepala model"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from pack import *
import igl
def quant(a,k): return base64.b64encode(np.round(a*k).clip(-32767,32767).astype('<i2').T.tobytes()).decode()
def corner(V,UV,extra): # sudut (F,3) -> titik unik
    key=np.round(np.c_[V.reshape(-1,3)*1e5,UV.reshape(-1,2)*1e5]).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); return fi,inv.reshape(-1,3)
def hair(g,tag,name,view=True):
    r=fitrb(g,tag,vb=0); ey=r['ey']; Vr,Tr,U,im=r['Vr'],r['Tr'],r['UVr'],r['im']; uc=U.mean(1); X=r['X']; Fx=r['wl'][r['Fp']]
    tone=lin(np.array(json.load(open(OUT+name+'.json'))['tone']) if 0 else np.zeros(3)) 
    L=lin(im/255.).astype(np.float32); lum=L@np.array([.3,.59,.11],np.float32); sk=np.median(lum[int(.18*2048):int(.42*2048),int(.42*2048):int(.58*2048)]); lb=cv2.GaussianBlur(lum,(0,0),2.2); al=1-ss(.24,.56,lb/sk); 
    lb2=cv2.GaussianBlur(lum,(0,0),1.0); al=np.maximum(al,(1-ss(.24,.50,lb2/sk)))
    eyeU=np.linalg.norm(uc-[.263,.068],axis=1)<.062; mouth=((uc[:,0]<.15)&(uc[:,1]<.42))|((uc[:,0]<.20)&(uc[:,1]<.19)); el=lambda u:((uc[:,0]-u)/.056)**2+((uc[:,1]-.648)/.082)**2<1; ears=el(.25)|el(.75)
    main=(uc[:,1]>.42)|((uc[:,1]>.20)&(np.abs(uc[:,0]-.5)<.22)&(uc[:,1]>.34-.0)) ; isl=~eyeU&~mouth&((uc[:,1]<.33)&(uc[:,0]>.19)); 
    # pulau dada/leher bawah dibuang: yang benar-benar rambut = gelap
    pv=np.stack([tex(al.astype(np.float32),(U*b).sum(1)[None])[0] for b in np.array([[[.7],[.15],[.15]],[[.15],[.7],[.15]],[[.15],[.15],[.7]],[[.34],[.33],[.33]]])]); prob=pv.max(0); pm=pv.mean(0)
    c=Vr[Tr].mean(1); y=c[:,1]-ey[1]; z=c[:,2]-ey[2]; reg=(y>.036)|(z<-.040); jewel=(uc[:,0]<.19)&(uc[:,1]<.31)
    core=lambda u:((uc[:,0]-u)/.044)**2+((uc[:,1]-.645)/.064)**2<1; ears=(ears&(pm<.5))|core(.25)|core(.75); H=~eyeU&~mouth&~ears&~jewel&reg&(prob>.12)&((y>-.125)|(pm>.8)); H&=~((uc[:,1]<.42)&(pm<.5))
    # satu cincin tambahan
    vk=np.unique(np.round(Vr,5),axis=0,return_inverse=True)[1].reshape(-1); vs=np.zeros(vk.max()+1,bool); vs[vk[Tr[H]].ravel()]=1; H2=H|(vs[vk[Tr]].any(1)&~eyeU&~mouth&~ears&~jewel&reg&(uc[:,1]>.36)); T=Tr[H2]; Ut=U[H2]
    # haluskan satu tingkat
    vu,fi=np.unique(vk[T],return_inverse=True); fi=fi.reshape(-1,3); P=np.zeros((len(vu),3)); P[fi.ravel()]=Vr[T.ravel()]; V2,F2=igl.loop(np.asfortranarray(P),np.asfortranarray(fi.astype(np.int32)),1)[:2]; uq,ui=np.unique(np.round(Ut.reshape(-1,2),6),axis=0,return_inverse=True); ui=ui.reshape(-1,3); Uv,Uf=igl.upsample(np.asfortranarray(uq),np.asfortranarray(ui.astype(np.int32)),1)[:2]
    # cek urutan segitiga sama
    chk=igl.upsample(np.asfortranarray(P),np.asfortranarray(fi.astype(np.int32)),1)[:2]; assert (np.asarray(chk[1])==np.asarray(F2)).all(); V2,F2,Uv,Uf=map(np.asarray,(V2,F2,Uv,Uf))
    def outside(Q,mn): # dorong keluar kepala model
        N=vn(X,Fx); d,i,cp_=cp(Q,X,Fx); t=X[Fx[i]]; b=np.clip(bary(cp_,t[:,0],t[:,1],t[:,2]),0,1); n=nz((N[Fx[i]]*b[...,None]).sum(1)); s=((Q-cp_)*n).sum(1); near=d<.03; add=np.where(near&(s<mn),mn-s,0); return Q+n*add[:,None],s
    V3,s=outside(V2,.0010); V3,_=outside(V3,.0010); N3=vn(V3,F2)
    UU=Uv[Uf]; sm=np.stack([tex(al.astype(np.float32),(UU*b).sum(1)[None])[0] for b in np.array([[[a_],[b_],[1-a_-b_]] for a_ in(0,.25,.5,.75,1) for b_ in(0,.25,.5,.75,1) if a_+b_<=1])]).max(0); kp=(sm>.10)|(UU[...,1].max(1)<.34); F2,Uf=F2[kp],Uf[kp]
    nn2=len(V3); lb_=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(F2)*2),(np.r_[F2[:,0],F2[:,1]],np.r_[F2[:,1],F2[:,2]])),(nn2,nn2)),False)[1]; bc_=np.bincount(lb_[F2[:,0]],minlength=lb_.max()+1); kp=bc_[lb_[F2[:,0]]]>60; F2,Uf=F2[kp],Uf[kp]
    # bibir cangkang ditempelkan ke kepala, bagian dalam mengikuti halus
    es={}
    for t in F2.tolist():
        for a_,b_ in((0,1),(1,2),(2,0)): k_=(min(t[a_],t[b_]),max(t[a_],t[b_])); es[k_]=es.get(k_,0)+1
    rim=np.zeros(nn2,bool); rim[[x for k_,c_ in es.items() if c_==1 for x in k_]]=1; used=np.zeros(nn2,bool); used[F2.ravel()]=1
    NX=vn(X,Fx); d_,i_,c_=cp(V3,X,Fx); t_=X[Fx[i_]]; b_=np.clip(bary(c_,t_[:,0],t_[:,1],t_[:,2]),0,1); n_=nz((NX[Fx[i_]]*b_[...,None]).sum(1)); tg=c_+n_*.0008-V3; bcx=rim&(d_<.022)
    A_=lap(F2,nn2); M_=(sp.eye(nn2)-A_); Hm=(M_.T@M_+sp.diags(np.where(bcx,1e3,np.where(used,3e-4,1.)))).tocsc(); D_=sl.splu(Hm).solve(np.where(bcx[:,None],tg*1e3,0)); V30=V3.copy(); V3=V3+D_; V3,_=outside(V3,.0008); V3,_=outside(V3,.0008); N3=vn(V3,F2)
    fi_,ix=corner(V3[F2],Uv[Uf],None); pos=V3[F2].reshape(-1,3)[fi_]; uv=Uv[Uf].reshape(-1,2)[fi_]; nor=N3[F2].reshape(-1,3)[fi_]; yy=pos[:,1]-ey[1]; zz=pos[:,2]-ey[2]; rg=np.maximum(ss(.036,.050,yy),ss(-.040,-.055,zz))*ss(-.14,-.115,yy); rg=np.where(uv[:,1]<.34,1,rg); rg=np.where((uv[:,1]<.34)|(zz<-.18),1,rg); rv=F2.reshape(-1)[fi_]; rg=np.where(rim[rv]&bcx[rv],0,rg)
    # tekstur rambut
    im2=im.copy(); A=(al*255).astype(np.uint8); isM=np.zeros((2048,2048),np.uint8)
    for q in U[~eyeU&~mouth&(uc[:,1]<.34)&(pm>.5)]: cv2.fillPoly(isM,[((q*[1,-1]+[0,1])*2048).astype(np.int32)],255)
    isM=cv2.dilate(isM,np.ones((25,25))); A=np.maximum(A,isM)
    # warnai kulit yg tersisa di balik alfa rendah menjadi warna rambut supaya tepi bersih
    hc=np.median(L[(al>.9)&(np.arange(2048)[:,None]<900)],0); m0=(al>.7).astype(np.float32); g4=cv2.resize(m0,(512,512),interpolation=cv2.INTER_AREA); s4=cv2.resize(L*m0[...,None],(512,512),interpolation=cv2.INTER_AREA); f4=(cv2.GaussianBlur(s4,(0,0),6)+hc*.02)/(cv2.GaussianBlur(g4,(0,0),6)+.02)[...,None]; f=cv2.resize(f4.astype(np.float32),(2048,2048)); k=np.clip(al*1.3,0,1)[...,None]; Lh=np.where(isM[...,None]>0,L,L*k+f*(1-k)*.9)
    rgb=(srgb(Lh.clip(0,1))*255).astype(np.uint8); o=cv2.resize(np.dstack([rgb,A]),(1024,1024),interpolation=cv2.INTER_AREA); fc=np.zeros((1024,1024),bool); fc[int(.18*1024):int(.62*1024),int(.31*1024):int(.69*1024)]=1; o[fc]=0; o[int(.62*1024):,:int(.19*1024)]=0
    Image.fromarray(o[...,:3]).save(OUT+name+'_h.webp',quality=86,method=6); Nm=np.array(Image.open(glob.glob(f'{REF}/rb/fbx/{tag}_*head_normal.tga')[0]).convert('RGB')); Nm=cv2.resize(Nm,(1024,1024),interpolation=cv2.INTER_AREA); nn_=np.dstack([Nm[...,0],Nm[...,1],o[...,3]]); nn_[fc]=[128,128,0]; Image.fromarray(nn_).save(OUT+name+'_hn.webp',quality=84,method=6)
    out=dict(g=g,shell=dict(n=len(pos),f=len(ix),pos=quant(pos,16000),nor=quant(nor,32000),uv=quant(uv,30000),rg=quant(rg[:,None],30000),idx=base64.b64encode(ix.astype('<u2').T.tobytes()).decode()),color=[round(float(v),4) for v in hc])
    # kartu helai & bulu mata
    rr=r0=pickle.load(open(f'{tag}.pkl','rb'))[0]; ki=[i for i,m in enumerate(rr['mats']) if 'opacity' in m]
    if ki:
        kk=rr['mat']==ki[0]; To=rr['T'][kk]; Uo=rr['UV'][kk]; Oim=Image.open(glob.glob(f'{REF}/rb/fbx/{tag}_*opacity_color.tga')[0]).convert('RGBA'); co=Vr[To].mean(1); yy=co[:,1]-ey[1]; zz=co[:,2]-ey[2]; lash=(np.abs(yy)<.022)&(zz>-.02)&(np.abs(co[:,0])<.06); 
        def pack_cards(sel,sz,fn,mn):
            q=Uo[sel]; lo,hi=q.min((0,1)),q.max((0,1)); lo=np.maximum(lo-.004,0); hi=np.minimum(hi+.004,1); W,Hh=Oim.size; bx=(int(lo[0]*W),int((1-hi[1])*Hh),int(np.ceil(hi[0]*W)),int(np.ceil((1-lo[1])*Hh))); c_=np.array(Oim.crop(bx)).astype(np.float32); a=c_[...,3:]/255; w0=cv2.GaussianBlur(a[...,0],(0,0),5)[...,None]; f_=cv2.GaussianBlur(c_[...,:3]*a,(0,0),5)/np.maximum(w0,1e-3); md=np.median(c_[...,:3][a[...,0]>.8],0) if (a>.8).any() else np.array([20,15,12]); f_=np.where(w0>2e-3,f_,md); rgb_=c_[...,:3]*a+f_*(1-a); s_=min(1,sz/max(c_.shape[:2])); D=(max(8,int(c_.shape[1]*s_)),max(8,int(c_.shape[0]*s_))); O=cv2.resize(np.dstack([rgb_,c_[...,3]]),D,interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8); O=np.vstack([O[...,:3],np.dstack([O[...,3]]*3)]); Image.fromarray(O).save(OUT+fn,quality=86,method=6)
            real_lo=np.array([bx[0]/W,1-bx[3]/Hh]); real_hi=np.array([bx[2]/W,1-bx[1]/Hh]); q2=(q-real_lo)/(real_hi-real_lo); P_=Vr[To[sel]].copy()
            if mn is not None: ku=np.where(used)[0]; tr_=cKDTree(V30[ku]); dd_,j_=tr_.query(P_.reshape(-1,3),k=6); w_=1/(dd_+1e-3); P_=(P_.reshape(-1,3)+(D_[ku[j_]]*w_[...,None]).sum(1)/w_.sum(1)[:,None]).reshape(-1,3,3); gn=(np.median(srgb_l(md),0) if 0 else 1); cl=lin(np.array(md)/255.).mean(); g_=np.clip(hc.mean()*1.15/max(cl,1e-3),.8,3.); rgb_=srgb((lin(np.clip(rgb_,0,255)/255.)*g_).clip(0,1))*255; O=cv2.resize(np.dstack([rgb_.astype(np.float32),c_[...,3]]),D,interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8); O=np.vstack([O[...,:3],np.dstack([O[...,3]]*3)]); Image.fromarray(O).save(OUT+fn,quality=86,method=6)
            if mn is not None: Pp,_=outside(P_.reshape(-1,3),mn); P_=Pp.reshape(-1,3,3)
            f1,ix_=corner(P_,q2,None); p_=P_.reshape(-1,3)[f1]; u_=q2.reshape(-1,2)[f1]
            # arah permukaan kartu dibuat membulat mengikuti kepala
            ct=np.array([0,ey[1]+(.01 if g=='m' else 0),ey[2]-.09]); n_=nz(p_-ct); return dict(n=len(p_),f=len(ix_),pos=quant(p_,16000),nor=quant(n_,32000),uv=quant(u_,30000),idx=base64.b64encode(ix_.astype('<u2').T.tobytes()).decode())
        if (~lash).any(): out['cards']=pack_cards(~lash,1024,name+'_hc.webp',.0006)
        if lash.any(): out['lash']=pack_cards(lash,512,name+'_l.webp',None)
    json.dump(out,open(OUT+name+'_h.json','w'),separators=(',',':')); print(name,'cangkang',len(pos),len(ix),'dalam',(s<0).mean().round(2),{k:(out[k]['f'] if k in out else 0) for k in('cards','lash')},{x:os.path.getsize(OUT+name+x)//1024 for x in('_h.webp','_hn.webp','_hc.webp','_l.webp','_h.json') if os.path.exists(OUT+name+x)},'warna',(srgb(hc)*255).round())
    if view:
        cy=ey[1]; o_=[]
        for ro in(0,.8,1.57,3.14):
            P=front(V3,F2,cy=cy,half=.17,rot=ro); a_=shade(V3,F2,None,cy,rot=ro,uv=Uv[Uf],im=o[...,:3]); o_.append(cv2.resize(a_,(400,400)))
        return np.hstack(o_)
if __name__=='__main__':
    sel=sys.argv[1:]; v=[hair(*x) for x in MOD if not sel or x[2] in sel]; Image.fromarray(np.vstack(v)).save(f'{WORK}/v.jpg')
