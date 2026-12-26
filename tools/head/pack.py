import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from bake import *
import json,base64,glob,os
OUT=f'{SITE}/h/'; os.makedirs(OUT,exist_ok=True)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def eyetex(r,n=256):
    im=r['im']; uvc=np.array([.2629,.0681]); t=np.radians([0,20,40,60,80,100]); q=[0,.0168,.0341,.0488,.0572,.0572]
    y,x=np.mgrid[0:n,0:n]; x=(x+.5)/n*2-1; y=1-(y+.5)/n*2; th=np.hypot(x,y)*np.radians(80); rr=np.interp(th,t,q); an=np.arctan2(y,x); u=uvc[0]+np.cos(an)*rr; v=uvc[1]+np.sin(an)*rr
    return cv2.remap(cv2.GaussianBlur(im,(0,0),.5),(u*2048-.5).astype(np.float32),((1-v)*2048-.5).astype(np.float32),cv2.INTER_CUBIC)
TGT=dict(m1=(207,155,121),m2=(209,161,130),m3=(203,149,118),f1=(214,161,130),f2=(219,170,143),f3=(224,178,154))
def make(g,tag,name,view=False):
    r=fitrb(g,tag); ey=r['ey']; k=bake(r); m=k['m']; n=N; f3=lambda a:(lambda z:(z.__setitem__(m,a),z)[1])(np.zeros((n,n)+a.shape[1:],np.float32))
    y=f3(k['pos'][:,1]-ey[1]); z=f3(k['pos'][:,2]-ey[2]); x=f3(np.abs(k['pos'][:,0])); L=lin(k['col'].clip(0,255)/255.).astype(np.float32); lum=L@np.array([.3,.59,.11],np.float32)
    # bibir: garis katup gelap yang melebar diisi warna bibir di dekatnya
    mz=m&(x<.034)&(z>-.03)&(np.abs(y-(r['lr'][13][1]-ey[1]))<.013); lm_=np.median(lum[mz]); dkm=mz&(lum<.42*lm_); dkm=cv2.dilate(dkm.astype(np.uint8),np.ones((9,9)))>0; dkm&=m; gd=(mz&~dkm).astype(np.float32); s_=cv2.GaussianBlur(L*gd[...,None],(0,0),14); w_=cv2.GaussianBlur(gd,(0,0),14); al=cv2.GaussianBlur((dkm&mz).astype(np.float32),(0,0),2)[...,None]; L=L*(1-al)+s_/np.maximum(w_,1e-4)[...,None]*.92*al
    # samakan rona ke target kulit wajar
    # nada kulit: dahi+pipi
    sk=m&(x<.055)&(y<.035)&(y>-.075)&(z>-.045)&(np.hypot(x-.031,y)>.020); hi=sk&(lum>np.percentile(lum[sk],35))&(lum<np.percentile(lum[sk],95)); tone=np.median(L[hi],0); T_=lin(np.array(TGT[name])/255.); 
    msk0=(m&(lum>.35*tone@[.3,.59,.11])&(k['inner']<.5)).astype(np.float32); q4=cv2.resize(L*msk0[...,None],(512,512),interpolation=cv2.INTER_AREA); w0=cv2.resize(msk0,(512,512),interpolation=cv2.INTER_AREA); bl=cv2.GaussianBlur(q4,(0,0),34)/np.maximum(cv2.GaussianBlur(w0,(0,0),34),1e-3)[...,None]; ch=lambda c:c/(c@np.array([.3,.59,.11]))[...,None]; cor=np.nan_to_num(ch(tone[None])[0]/np.maximum(np.nan_to_num(ch(bl)),1e-3),nan=1.).clip(.7,1.4)**.6; L=L*cv2.resize(cor.astype(np.float32),(n,n)); L=(L*(T_/tone)).astype(np.float32); tone=T_; lum=L@np.array([.3,.59,.11],np.float32)
    # topeng rambut
    ls=tone@[.3,.59,.11]; reg=np.maximum(ss(.040,.052,y),ss(-.045,-.058,z))*(y>-.13); hm=reg*(1-ss(.20,.62,lum/ls)); hm=np.where(m,hm,0).astype(np.float32); 
    # telinga + area tanpa sumber -> diisi kulit
    earr=cv2.dilate((k['ear']>.03).astype(np.uint8)*m.astype(np.uint8),np.ones((9,9))); far=np.zeros((n,n),bool); far[m]=k['dd']>.0035; noear=(y<.03)&(y>-.07)&(z<-.045)&(z>-.135)
    bad=m&((earr>0)|(far&noear&(hm<.25)&(y<.0))|((hm>.02)&(y<-.052)&(z>-.118))); bad=cv2.dilate(bad.astype(np.uint8),np.ones((13,13)))>0
    good=(m&~bad&(hm<.05)&(k['inner']<.5)&(y>-.15)); g8=lambda a:cv2.resize(a.astype(np.float32),(256,256),interpolation=cv2.INTER_AREA)
    # isi: warna kulit frekuensi rendah + butir halus
    lo_m=(g8(good)>.95).astype(np.float32); lo=pyr(g8(L)*1.,lo_m); lo=cv2.GaussianBlur(lo,(0,0),4); lo=cv2.resize(lo,(n,n),interpolation=cv2.INTER_CUBIC); rng=np.random.default_rng(3); gr=cv2.GaussianBlur(rng.normal(0,1,(n,n)).astype(np.float32),(0,0),1.1); gr/=gr.std(); fill=lo*(1+gr[...,None]*.035)
    e=np.where(m,k['ear'],0); fill=fill*(1-e[...,None]*.55)+(tone*[1.03,.86,.80])*(1+gr[...,None]*.035)*e[...,None]*.55
    a=cv2.GaussianBlur(bad.astype(np.float32),(0,0),7)[...,None]; a=np.maximum(a,bad[...,None]*1.); a=cv2.GaussianBlur(a[...,0],(0,0),3)[...,None]; L=L*(1-a)+fill*a; hm=hm*(1-a[...,0])
    # leher menuju nada tubuh
    msk=(m&(hm<.1)&(k['inner']<.5)).astype(np.float32); s4=cv2.resize(L*msk[...,None],(512,512),interpolation=cv2.INTER_AREA); w4=cv2.resize(msk,(512,512),interpolation=cv2.INTER_AREA); B=lambda q:cv2.GaussianBlur(q,(0,0),16); low=B(s4)/np.maximum(B(w4),1e-3)[...,None]; low=cv2.resize(low,(n,n)); nk=ss(-.085,-.125,y)*(1-hm); fc=(tone/np.maximum(low,1e-3)).clip(.6,1.8); L=L*(1+(fc-1)*nk[...,None])
    lk=ss(-.120,-.150,y)[...,None]; L=L*(1-lk)+tone*(1+gr[...,None]*.03)*lk
    # redam bayangan rahang yang ikut terpotret
    jw=ss(-.062,-.085,y)*(1-nk)*(1-hm)*(z>-.12); fj=(tone@[.3,.59,.11]/np.maximum(low@np.array([.3,.59,.11],np.float32),1e-3)).clip(1,1.6); L=L*(1+(fj-1)*jw*.55)[...,None]
    # soket mata dalam: gelap kemerahan
    inn=k['inner']>.6; sock=np.where(m,np.hypot(np.hypot(x-abs(ey[0]),y),z)<.0132,0); L[sock>0]=L[sock>0]*0+np.array([.20,.06,.045])*.9
    # peta detail: normal foto -> bingkai atlas
    Nm=np.array(Image.open(glob.glob(f'{REF}/rb/fbx/{tag}_*head_normal.tga')[0]).convert('RGB')).astype(np.float32)/127.5-1
    sx=f3(k['suv'][:,0]).astype(np.float32)*2048-.5; sy=(1-f3(k['suv'][:,1]).astype(np.float32))*2048-.5; nt=cv2.remap(Nm,sx,sy,cv2.INTER_LINEAR)[m]
    fr=k['fr']; Vr,Tr,U=r['Vr'],r['Tr'],r['UVr']; e1,e2=Vr[Tr[:,1]]-Vr[Tr[:,0]],Vr[Tr[:,2]]-Vr[Tr[:,0]]; d1,d2=U[:,1]-U[:,0],U[:,2]-U[:,0]; dt=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; dt=np.where(np.abs(dt)<1e-12,1e-12,dt); Tu=nz((e1*d2[:,1:2]-e2*d1[:,1:2])/dt[:,None]); Tv=nz((e2*d1[:,0:1]-e1*d2[:,0:1])/dt[:,None])
    p=Tu[fr]*nt[:,:1]+Tv[fr]*nt[:,1:2]; Fx=k['Fx']; X=r['X']; uv=k['uv'][r['Fp']]; e1,e2=X[Fx[:,1]]-X[Fx[:,0]],X[Fx[:,2]]-X[Fx[:,0]]; d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]; dt=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; dt=np.where(np.abs(dt)<1e-12,1e-12,dt); Au=nz((e1*d2[:,1:2]-e2*d1[:,1:2])/dt[:,None]); Av=nz((e2*d1[:,0:1]-e1*d2[:,0:1])/dt[:,None])
    id=k['id'][m]; dx=(p*Au[id]).sum(1); dy=(p*Av[id]).sum(1); D=np.zeros((n,n,3),np.float32); D[m,0]=dx; D[m,1]=dy; D[...,:2]*=(1-a)*(1-nk[...,None]*.6)*(sock<1)[...,None]
    Sp=np.array(Image.open(glob.glob(f'{REF}/rb/fbx/{tag}_*head_specular.tga')[0]).convert('L')).astype(np.float32); sp_=cv2.remap(Sp,sx,sy,cv2.INTER_LINEAR); sp_=np.where(m,sp_*(1-a[...,0]),0); q=np.percentile(sp_[sk],50)+1e-3; sp_=np.clip(sp_/q*64,0,255)
    A=srgb(L.clip(0,1))*255; A,_=dil(A.astype(np.float32),m,24); A=pyr(A,cv2.dilate(m.astype(np.uint8),np.ones((3,3)),iterations=20).astype(np.float32)); d8=np.dstack([D[...,0]*127.5+128,D[...,1]*127.5+128,hm*255])
    Image.fromarray(A.clip(0,255).astype(np.uint8)).save(OUT+name+'.webp',quality=88,method=6)
    d8,_=dil(d8.astype(np.float32),m,12); d8=np.where(d8.sum(2,keepdims=True)<1,[128,128,0],d8); Image.fromarray(cv2.resize(d8.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)).save(OUT+name+'_d.webp',quality=84,method=6)
    Image.fromarray(cv2.resize(sp_.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)).convert('RGB').save(OUT+name+'_s.webp',quality=70,method=6)
    Image.fromarray(eyetex(r)).save(OUT+name+'_e.webp',quality=88,method=6)
    dl=((r['X']-r['Xw'])[r['wl']]); q16=np.round(dl*32000).clip(-32767,32767).astype('<i2'); er=r['er']; em=r['em']
    o=dict(g=g,tone=[round(float(v),4) for v in tone],d=base64.b64encode(q16.T.tobytes()).decode(),eye=[round(float(v),5) for v in [(er[0][0][0]-er[1][0][0])/2,(er[0][0][1]+er[1][0][1])/2,(er[0][0][2]+er[1][0][2])/2,(er[0][1]+er[1][1])/2]],hair=[round(float(v),4) for v in np.median(L[(hm>.8)],0)]); json.dump(o,open(OUT+name+'.json','w'),separators=(',',':'))
    print(name,'nada',(srgb(tone)*255).round(),'rambut',(srgb(np.array(o['hair']))*255).round(),'mata',o['eye'],{x:os.path.getsize(OUT+name+x)//1024 for x in('.webp','_d.webp','_s.webp','_e.webp','.json')})
    if view:
        cy=ey[1]; u=k['uv'][r['Fp']]; im=A.clip(0,255).astype(np.uint8); v=[cv2.resize(shade(r['X'],Fx,None,cy,rot=ro,uv=u,im=im,half=.15),(520,520)) for ro in(0,.7,1.45)]; return np.hstack([cv2.resize(im,(520,520),interpolation=cv2.INTER_AREA),*v,cv2.resize(d8.clip(0,255).astype(np.uint8),(520,520),interpolation=cv2.INTER_AREA)])
MOD=[('m','Male_10','m1'),('m','Male_09','m2'),('m','Male_07','m3'),('f','Medical_Female_01','f1'),('f','Business_Female_04','f2'),('f','Female_Adult_07','f3')]
if __name__=='__main__':
    sel=sys.argv[1:]; v=[make(*x,view=True) for x in MOD if not sel or x[2] in sel]; Image.fromarray(np.vstack(v)).save(f'{WORK}/v.jpg',quality=88)
