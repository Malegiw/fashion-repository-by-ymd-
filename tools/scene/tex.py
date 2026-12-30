"""Tekstur berulang untuk suasana: warna + normal map (tinggi di kanal alfa/biru), semuanya dihitung, tanpa foto"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import numpy as np
from PIL import Image
OUT=f'{SITE}/s/'; os.makedirs(OUT,exist_ok=True); R=np.random.default_rng(4)
def noise(n,f0,p=1.,seed=0,ax=1.,ay=1.): # derau berulang, spektrum 1/f^p mulai frekuensi f0
    r=np.random.default_rng(seed); fx=np.fft.fftfreq(n)*n*ax; fy=(np.fft.fftfreq(n)*n*ay)[:,None]; f=np.hypot(fx,fy); a=np.where(f>0,1/np.maximum(f,f0)**p,0)*np.exp(-(f/(n*.45))**4); s=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*a).real; s-=s.mean(); return s/s.std()
def srgb(a): a=np.clip(a,0,1); return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def lin(h): c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def nrm(h,k): dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(dx*dx+dy*dy+1); return np.stack([-dx/l,dy/l,1/l],-1)
def save(name,col,h=None,k=1.,q=86):
    Image.fromarray((srgb(col)*255+.5).astype(np.uint8)).save(f'{OUT}{name}.webp',quality=q,method=6)
    if h is not None: # R,G arah permukaan, B tinggi (dipakai parallax)
        N=nrm(h,k); hh=(h-h.min())/(np.ptp(h)+1e-9); Image.fromarray(np.dstack([(N[...,:2]*.5+.5),hh]).__mul__(255).astype(np.uint8)).save(f'{OUT}{name}_n.webp',quality=80,method=6)
def wood(): # lantai kayu ek pola tulang ikan; satu ubin = 0.96 m
    n=1024; L=.48; W=.12; px=n/.96; yy,xx=np.mgrid[0:n,0:n]; u=(xx+.5)/px; v=(yy+.5)/px; a=(u+v)/2**.5*2**.5/1; s=2**.5; 
    # sistem miring 45 derajat dibuat lewat ubin: papan bergantian mendatar/tegak lalu diputar oleh UV
    k=np.floor(u/W).astype(int); j=np.floor(v/W).astype(int); m=(k-j)%8; hor=m<4; along=np.where(hor,u-(np.floor((k-m)/1)*W),v-(np.floor((j-(m^0)*0+ (m-7))/1)*W)); 
    ii=np.where(hor,k-m,k); jj=np.where(hor,j,j+m-7); al=np.where(hor,u-ii*W,v-jj*W); ac=np.where(hor,v-j*W,u-k*W); pid=(np.where(hor,1,2)*7919+(ii%8)*131+(jj%8)*17)%997
    rr=np.random.default_rng(3).random((997,4)); t=rr[pid]
    g1=noise(n,3,1.2,11,9.,1.); g2=noise(n,3,1.2,11,1.,9.); f1=noise(n,40,.6,12,24.,1.); f2=noise(n,40,.6,12,1.,24.); sh=(pid*37)%n
    pick=lambda A,B:np.where(hor,A[(yy+sh)%n,xx],B[yy,(xx+sh)%n]); g=pick(g1,g2); f=pick(f1,f2); ring=np.sin(ac*150+g*1.1+t[...,3]*9)*.5+.5
    e=np.minimum(np.minimum(ac,W-ac),np.minimum(al,L-al)); gap=np.clip(e/.0016,0,1); bev=np.clip(e/.005,0,1)
    b=lin('#b98f63')[None,None]*(.80+.34*t[...,:1])*(1+np.array([.05,0,-.07])*(t[...,1:2]-.5)*2); c=b*(1-.20*(ring**2)[...,None])*(1+.055*g[...,None])*(1+.09*np.clip(f,-2,2)[...,None]); c=c*(.18+.82*gap[...,None])
    save('kayu',c,(.55*bev+.10*np.clip(f,-2,2)*.5+.06*ring)*gap+.0,2.2)
def plaster(): n=512; h=noise(n,4,1.25,21)+.5*noise(n,22,1.,22); save('plester',np.clip(lin('#efe7dc')[None,None]*(1+.018*noise(n,3,1.4,23)[...,None]),0,1),h,.42)
def linen(): # kain tirai
    n=512; yy,xx=np.mgrid[0:n,0:n]; a=np.sin(xx*2*np.pi/8)*(.6+.25*noise(n,30,.7,31,1,.06)); b=np.sin(yy*2*np.pi/8)*(.6+.25*noise(n,30,.7,32,.06,1)); ck=np.where(((xx//8+yy//8)%2)==0,a,b); s=.5*noise(n,20,.6,33,1,.03)+.5*noise(n,20,.6,34,.03,1); save('linen',lin('#cdbfab')[None,None]*(1+.07*ck+.055*s)[...,None],ck+.4*s,.8)
def rug(): # karpet simpul: tinggi nyata untuk parallax
    n=512; yy,xx=np.mgrid[0:n,0:n]; r=np.random.default_rng(5); k=32; P=(np.stack(np.meshgrid(np.arange(k),np.arange(k),indexing='xy'),-1)+.5+(r.random((k,k,2))-.5)*.55)*n/k; h=np.zeros((n,n)); gx,gy=xx*k//n,yy*k//n; best=np.full((n,n),9.); idc=np.zeros((n,n))
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            a,b=(gy+dy)%k,(gx+dx)%k; q=P[a,b]; ddx=xx-q[...,0]; ddy=yy-q[...,1]; ddx-=n*np.round(ddx/n); ddy-=n*np.round(ddy/n); d=np.hypot(ddx,ddy)/(n/k); m=d<best; best=np.where(m,d,best); idc=np.where(m,r.permutation(k*k)[(a*k+b)] if False else (a*7+b*13)%17,idc)
    h=np.sqrt(np.clip(1-(best/.62)**2,0,1)); f=noise(n,60,.4,51); c=lin('#d8cbb8')[None,None]*(.62+.40*h+.05*f+.03*(idc/17-.5))[...,None]; save('karpet',c,h+.05*f,3.2)
def stone(): # trotoar batu; satu ubin 1.6 m
    n=1024; yy,xx=np.mgrid[0:n,0:n]; rows=8; H=n//rows; j=yy//H; off=np.random.default_rng(8).integers(0,n,rows)[j]; r=np.random.default_rng(9); c=np.zeros((n,n)); e=np.zeros((n,n)); pid=np.zeros((n,n),int)
    for q in range(rows):
        cuts=np.cumsum(r.uniform(.8,1.35,6)); cuts=(cuts/cuts[-1]*n).astype(int); cuts=np.r_[0,cuts]; x=(xx[0]+off[q*H,0])%n; i=np.searchsorted(cuts,x,'right')-1; i=np.clip(i,0,5); ex=np.minimum(x-cuts[i],cuts[i+1]-x); ys=np.arange(H); ey=np.minimum(ys,H-1-ys)[:,None]; e[q*H:(q+1)*H]=np.minimum(ex[None],ey); pid[q*H:(q+1)*H]=q*7+i
    t=np.random.default_rng(10).random((64,3)); g=noise(n,5,1.2,61); f=noise(n,50,.6,62); w=e+1.6*noise(n,18,1.1,63); gap=1/(1+np.exp(-(w-4.5)*1.1)); dome=1-np.exp(-np.clip(e,0,None)/14)
    col=lin('#a39a8d')[None,None]*(.72+.42*t[pid][...,:1])*(1+np.array([.04,0,-.05])*(t[pid][...,1:2]-.5)*2)*(1+.07*g[...,None]+.08*f[...,None]); col=col*gap[...,None]+lin('#4a443c')*(1-gap[...,None])*(1+.2*f[...,None]); save('batu',np.clip(col,0,1),gap*(.62+.32*dome+.05*g+.035*f),5.)
def concrete(): # lantai catwalk
    n=512; g=noise(n,2,1.5,71); f=noise(n,60,.4,72); save('lantai',lin('#6c6d72')[None,None]*(1+.10*g+.04*f)[...,None],g*.25+.18*f,.25)
def leaves(): # atlas alpha cutout: 4 daun (2x2), kiri ficus, kanan daun jalan
    n=512; s=4; N=n*s; im=np.zeros((N,N,4)); H=N//2
    def leaf(ox,oy,len_,wid,tip,cols,seed,nv,curl):
        yy,xx=np.mgrid[0:H,0:H]; y=(yy/H-.04)/.92; x=(xx/H-.5)/.5; mid=curl*np.sin(np.clip(y,0,1)*3.1)*.12; u=x-mid; t=np.clip(y,0,1); w=wid*(np.sin(np.pi*t**tip)**.85)*(1-.12*t); ins=(np.abs(u)<w)&(y>0.02)&(y<1); stem=(np.abs(u)<.022)&(y>.0)&(y<1); m=ins|((y<=.05)&(np.abs(u)<.03)&(y>-.02))
        d=np.clip(np.abs(u)/np.maximum(w,1e-3),0,1); v=np.abs(np.sin((t*nv-np.abs(u)*2.2)*np.pi)); vein=np.exp(-(v/.10)**2)*.55*(1-d*.4); rib=np.exp(-(u/.020)**2); g=np.random.default_rng(seed).standard_normal((H//16,H//16)); g=np.kron(g,np.ones((16,16))); from scipy.ndimage import gaussian_filter as G; g=G(g,14)*3
        a,b=lin(cols[0]),lin(cols[1]); c=a+(b-a)*np.clip(.35*vein+.8*rib+.18*g+.25*(1-t),0,1)[...,None]; c=c*(.86+.14*np.where(u>0,1,.6))[...,None]*(1-.18*d**4)[...,None]; im[oy:oy+H,ox:ox+H]=np.where(m[...,None],np.dstack([c,np.ones_like(t)]),0)
    leaf(0,0,1,.62,.80,('#2f4d2a','#7d9a5a'),1,9,.6); leaf(H,0,1,.50,.72,('#3b5c2c','#93a95f'),2,8,-.8); leaf(0,H,1,.66,.95,('#8a5a1f','#d8a24a'),3,7,.9); leaf(H,H,1,.58,.85,('#a8621f','#e0b35e'),4,7,-.5)
    a=im[...,3]; from scipy.ndimage import distance_transform_edt as D; ix=D(a<.5,return_distances=False,return_indices=True); c=im[ix[0],ix[1],:3]; c=c.reshape(n,s,n,s,3).mean((1,3)); a=a.reshape(n,s,n,s).mean((1,3)); Image.fromarray((np.dstack([srgb(c),a])*255+.5).astype(np.uint8)).save(f'{OUT}daun.webp',quality=88,method=6,exact=True)
def sprites(): # lembar sprite: 8 bingkai kilat kamera (baris 1), 8 bingkai daun berputar (baris 2)
    n=128; S=np.zeros((2*n,8*n,4)); yy,xx=np.mgrid[0:n,0:n]; x=(xx+.5)/n*2-1; y=(yy+.5)/n*2-1; r=np.hypot(x,y); th=np.arctan2(y,x)
    for i in range(8):
        p=[.55,1.,.92,.66,.42,.24,.12,.05][i]; core=np.exp(-(r/(.10+.10*p))**2); halo=np.exp(-(r/(.30+.22*p))**2)*.42; ray=(np.exp(-(np.abs(y)/.018)**1.2)*np.exp(-(np.abs(x)/(.75*p+.05))**2)+.55*np.exp(-(np.abs(x)/.014)**1.2)*np.exp(-(np.abs(y)/(.5*p+.05))**2)); a=np.clip((core+halo+ray*.8)*p,0,1)*np.clip((1-r)/.12,0,1); S[:n,i*n:(i+1)*n]=np.dstack([np.ones((n,n,3))*[1,.985,.95],a])
        w=np.cos(i/8*2*np.pi); an=i/8*.9; X=(x*np.cos(an)+y*np.sin(an)); Y=(-x*np.sin(an)+y*np.cos(an)); ww=.46*max(abs(w),.07); t=np.clip((Y+.8)/1.6,0,1); wd=ww*np.sin(np.pi*t**.85)**.8; bend=.14*np.sin(t*3.1)*np.sin(i/8*2*np.pi); m=np.clip((wd-np.abs(X-bend))*n/2.2,0,1)*(np.abs(Y)<.8); c0,c1=lin('#b46a22'),lin('#e2b45c'); sh=(.72+.28*abs(w))*(1 if w>=0 else .78); c=(c0+(c1-c0)*np.exp(-((X-bend)/.04)**2)[...,None]*.7+.10*(c1-c0)*np.sin(t*24)[...,None])*sh; S[n:,i*n:(i+1)*n]=np.dstack([srgb(np.clip(c,0,1)),m])
    Image.fromarray((np.clip(S,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}sprite.webp',quality=88,method=6,exact=True)
if __name__=='__main__':
    for f in sys.argv[1:] or ['wood','plaster','linen','rug','stone','concrete','leaves','sprites']: globals()[f]()
