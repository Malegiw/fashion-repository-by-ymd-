import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK

import bpy
from pose import *
from geo import tri
import pickle
from scipy.spatial import cKDTree
from rd import load
for g in('male','female'):
    b=Body(g); mk=make(g); d=load('body_'+g[0]); D=b.skin(b.V,b.W,b.dispR()); X=d['pos'].astype(float); n0=d['idx'][:d['m']['groups'][0][2]//3].max()+1
    ids=b.body_ids; r,i=cKDTree(D[ids]).query(X[:n0]); print(g,n0,r.max(),len(np.unique(i))); vid=ids[i]
    # sudut wajah: uv per (v, vt)
    BF=[f for f,q in zip(b.F,b.G) if q=='body']; BT=[f for f,q in zip(mk['FT'],b.G) if q=='body']; TV=tri(BF); TT=tri(BT); key={tuple(t):u for t,u in zip(TV.tolist(),TT.tolist())}
    F=d['idx'][:d['m']['groups'][0][2]//3]; T=np.array([key[tuple(vid[t])] for t in F]); pickle.dump(dict(vid=vid,FT=T,UV=mk['UV'],n0=n0),open(f'uvmh_{g[0]}.pkl','wb')); print(T.shape,mk['UV'].min(0),mk['UV'].max(0))
