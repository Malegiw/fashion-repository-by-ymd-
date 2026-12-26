import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import bpy
from clothes import *
from extras import head_info,facemeta
import sys,pickle
for gg in('male','female'):
    k=Kit(gg); b=k.b; o={}
    for n in('helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2','helper-l-eye'):
        fs=[list(f) for f,q in zip(b.F,b.G) if q==n]; u=np.unique(np.concatenate([np.array(f) for f in fs])); m={a:i for i,a in enumerate(u)}; o[n]=(k.Bd[u],[[m[a] for a in f] for f in fs])
        print(gg,n,len(u),len(fs))
    e,T,zz=head_info(k); o['face']=facemeta(k); o['zz']=zz; o['T']=T; pickle.dump(o,open(f'{WORK}/face_{gg[0]}.pkl','wb'))
    V,F=o['helper-l-eyelashes-1']; print(e[0]); print(np.round(V-e[0],4)[:40].tolist()); print(F[:6]); V,F=o['helper-l-eyelashes-2']; print(np.round(V-e[0],4)[:14].tolist())
