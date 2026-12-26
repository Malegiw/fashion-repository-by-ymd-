import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import numpy as np,ctypes,cv2,pickle,sys
from PIL import Image
_L=ctypes.CDLL(f'{TOOLS}/head/rs.so')
def rast(P,W,H):
    P=np.ascontiguousarray(P,np.float32); id=np.full(W*H,-1,np.int32); bc=np.zeros((W*H,2),np.float32); zb=np.zeros(W*H,np.float32); q=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t)); _L.rs(len(P),q(P,ctypes.c_float),W,H,q(id,ctypes.c_int),q(bc,ctypes.c_float),q(zb,ctypes.c_float)); return id.reshape(H,W),np.dstack([1-bc.sum(1).reshape(H,W),bc[:,0].reshape(H,W),bc[:,1].reshape(H,W)]),zb.reshape(H,W)
def tex(im,uv): # uv 0..1, v ke atas
    h,w=im.shape[:2]; return cv2.remap(im,(uv[...,0]*w-.5).astype(np.float32),((1-uv[...,1])*h-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
nz=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def vn(V,F):
    n=np.zeros_like(V); a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(n,F[:,i],a) for i in range(3)]; return nz(n)
def rbhead(tag):
    r=pickle.load(open(f'{WORK}/{tag}.pkl','rb'))[0]; h=[i for i,m in enumerate(r['mats']) if m.endswith('_head')][0]; k=r['mat']==h; V=r['V'][:,[0,2,1]]*[1,1,-1]; T=r['T'][k]; 
    import glob; f=[x for x in glob.glob(f'{REF}/rb/fbx/{tag}_*head_color.tga')][0]; im=np.array(Image.open(f).convert('RGB')); return V,T,r['UV'][k],im,r
def front(V,T,W=900,cy=None,half=.17,rot=0):
    c,s=np.cos(rot),np.sin(rot); X=V@np.array([[c,0,-s],[0,1,0],[s,0,c]]); ph=X[T]; P=np.empty_like(ph); P[...,0]=(ph[...,0]/half*.5+.5)*W; P[...,1]=(.5-(ph[...,1]-cy)/half*.5)*W; P[...,2]=ph[...,2]; return P
