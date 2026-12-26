"""Tangan santai: jari sedikit menekuk dan merapat, dihitung di rangka penuh lalu dipindah ke pose tampil"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK

import bpy
from pose import *
import pickle
def aa(ax,d):
    ax=ax/np.linalg.norm(ax); d=np.radians(d); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(d)*K+(1-np.cos(d))*K@K
def relax(g):
    b=Body('male' if g=='m' else 'female'); mk=make(b.g); V=b.V.copy(); J=b.J0; W=mk['W']; out=V.copy(); D=np.zeros_like(V); Ws=np.zeros(len(V))
    for S,sg in(('L',1),('R',-1)):
        h=lambda f,i:J[f'finger{f}-{i}.{S}____head']; t=lambda f,i:J.get(f'finger{f}-{i}.{S}____tail')
        wr=J[f'wrist.{S}____head']; kn=h(3,1); d0=kn-wr; ac=h(5,1)-h(2,1); n=np.cross(d0,ac); n/=np.linalg.norm(n)
        # arah telapak: ibu jari berada di sisi telapak
        th=h(1,3)-wr; pal=n if (th@n)>0 else -n; acn=ac/np.linalg.norm(ac)
        cur={1:(6,14,16),2:(12,20,12),3:(17,25,15),4:(21,28,17),5:(23,30,18)}; add={2:3.0,3:0,4:-3.0,5:-7.0,1:0}
        for f in range(1,6):
            G=np.eye(3); P=h(f,1).copy(); R=np.eye(3); prev=h(f,1)
            for i in range(1,4):
                if f'finger{f}-{i}.{S}____head' not in J: continue
                hd=h(f,i); P=P+R@(hd-prev); prev=hd; dr=(h(f,i+1) if f'finger{f}-{i+1}.{S}____head' in J else t(f,i))-hd; dr/=np.linalg.norm(dr)
                if f==1: axc=np.cross(dr,acn*.75+pal*.65)
                else: axc=np.cross(dr,pal)
                q=aa(axc,cur[f][i-1])
                if i==1 and add[f]: 
                    tgt=acn if add[f]>0 else -acn; q=aa(np.cross(dr,tgt),abs(add[f]))@q
                R=R@q
                for vi,w in W.get(f'finger{f}-{i}.{S}',[]): vi=int(vi); D[vi]+=w*((R@(V[vi]-hd)+P)-V[vi])
    return b,V+D
if __name__=='__main__':
    for g in 'mf':
        b,V=relax(g); p=pickle.load(open(f'uvmh_{g}.pkl','rb')); X=b.skin(V,b.W,b.dispR())[p['vid']]; X0=b.skin(b.V,b.W,b.dispR())[p['vid']]; np.save(f'hand_{g}.npy',X-X0); print(g,np.linalg.norm(X-X0,axis=1).max(),(np.linalg.norm(X-X0,axis=1)>1e-5).sum())
