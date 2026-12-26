"""Badan: tambah titik sayatan + uv atlas kepala. Urutan segitiga tetap (bit penutup garmen aman)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import sys,os
from bake import *
import gzip,base64,json,shutil
def enc(a,dt):
    a=np.round(a).astype(np.int64).reshape(len(a),-1); d=np.diff(a,axis=0,prepend=0*a[:1]); x=d.astype(dt); b=x.T.copy().reshape(-1).view(np.uint8).reshape(-1,np.dtype(dt).itemsize).T.copy(); return b.tobytes()
R=f'{SITE}/m/'; BK=f'{WORK}/orig/'; os.makedirs(BK,exist_ok=True)
for g in 'mf':
    nm='body_'+g
    if not os.path.exists(BK+nm+'.json'): shutil.copy(R+nm+'.json',BK)
    d=load(nm,BK); hd=np.load(f'hand_{g}.npy'); d['pos']=d['pos'].copy(); d['pos'][:len(hd)]+=hd; F0=d['idx'][:d['m']['groups'][0][2]//3]; NN=vn(d['pos'].astype(float),F0); mv=np.linalg.norm(hd,axis=1)>1e-5; d['nor']=d['nor'].copy(); d['nor'][:len(hd)][mv]=NN[:len(hd)][mv]; p=pickle.load(open(f'patch_{g}.pkl','rb')); n0=len(d['pos']); nv=p['nv'].astype(int); ap=lambda a:np.r_[a,a[nv]]
    pos,nor,uv2,sn,si,sw=[ap(d[k]) for k in('pos','nor','uv2','sn','si','sw')]; uv=np.zeros((len(pos),2)); ua=uvatlas(g); uv[p['u']]=ua; F=d['idx'].copy()
    # ganti sudut segitiga kepala dgn versi bersayatan
    key={}; T=p['T']; orig=np.where(T>=n0,nv[np.clip(T-n0,0,None)],T)
    for i,t in enumerate(orig.tolist()): key[tuple(t)]=i
    c=0
    for j in range(d['m']['groups'][0][2]//3):
        i=key.get(tuple(F[j].tolist()))
        if i is not None: F[j]=T[i]; c+=1
    m=d['m']; m.update(n=len(pos)); m['hu']=base64.b64encode(np.diff(p['u'].astype(np.int64),prepend=0).astype('<i2').tobytes()).decode(); m['dup']=nv.tolist(); assert abs(np.diff(p['u'],prepend=0)).max()<32000
    parts=[enc(pos*16000,np.int16),enc(nor*127,np.int8),enc(np.round(uv*65535),np.uint16),enc(uv2*16000,np.uint16),enc(sn*16000,np.int16),enc(si,np.uint8),enc(np.round(sw*255),np.uint8),enc(F.reshape(-1,1),np.int32)]; h=json.dumps(m,separators=(',',':')).encode(); raw=len(h).to_bytes(4,'little')+h+b''.join(parts); json.dump({'z':base64.b64encode(gzip.compress(raw,9)).decode()},open(R+nm+'.json','w'))
    e=load(nm); print(g,'segitiga kepala',c,len(T),'cek',np.abs(e['pos']-pos).max()<1e-4,np.abs(e['uv'][p['u']]-ua).max(),np.abs(e['sw'][:n0]-d['sw']).max(),(np.where(e['idx']>=n0,nv[np.clip(e['idx']-n0,0,None)],e['idx'])==d['idx']).all(),os.path.getsize(R+nm+'.json')//1024,'KB')
