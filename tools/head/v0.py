import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from ut import *
o=[]
for t in sys.argv[1:]:
    V,T,UV,im,r=rbhead(t); top=V[np.unique(T)][:,1].max(); cy=top-.135; P=front(V,T,cy=cy); id,b,z=rast(P,900,900); uv=(UV[id]*b[...,None]).sum(2); c=tex(im,uv); c[id<0]=235; Image.fromarray(c).save(f'{WORK}/{t}_front.png'); 
    N=vn(V,T); n=nz((N[T][id]*b[...,None]).sum(2)); sh=np.clip(n@nz(np.array([-.5,.5,.8])),0,1)*.75+.35; g=(np.clip(np.dstack([sh]*3)*200,0,255)).astype(np.uint8); g[id<0]=235; o+=[c,g]
Image.fromarray(np.hstack(o)).resize((len(o)*600,600)).save(f'{WORK}/v0.jpg')
