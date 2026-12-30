"""Memindahkan badan yang sudah ada (m/body_*.json) ke proporsi baru tanpa mengubah urutan titik, segitiga, dan peta kulit.
Dipakai kalau INDO di body.py berubah: git show <commit lama>:m/body_m.json > .work/body_m_lama.json, lalu python3 badan.py"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import json,gzip,base64,numpy as np
import pose; from pose import Body; import body as MB
from geo import tri,transfer,cKDTree
def dec(b,n,c,dt):
    s=np.dtype(dt).itemsize; k=n*c; a=np.frombuffer(b[:k*s],np.uint8).reshape(s,k).T.copy().reshape(-1).view(dt).reshape(c,n); return np.cumsum(a.astype(np.int64),1).T.astype(dt),b[k*s:]
def enc(a,dt): q=np.round(a).astype(np.int64); d=np.diff(q,axis=0,prepend=np.zeros((1,)+q.shape[1:],np.int64)).T.astype(dt); return d.reshape(-1).view(np.uint8).reshape(-1,d.dtype.itemsize).T.tobytes()
def baca(p):
    r=gzip.decompress(base64.b64decode(json.load(open(p))['z'])); L=int.from_bytes(r[:4],'little'); h=json.loads(r[4:4+L]); X,b=dec(r[4+L:],h['n'],3,np.int16); N,b=dec(b,h['n'],3,np.int8); return h,X/16000,N/127,b
def vnorm(X,F):
    _,i=np.unique(np.round(X*16000).astype(int),axis=0,return_inverse=True); i=i.ravel(); n=np.zeros((i.max()+1,3)); f=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); [np.add.at(n,i[F[:,k]],f) for k in range(3)]; n=n[i]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def main(g):
    G=g[0]; h,X,N,sisa=baca(f'{WORK}/body_{G}_lama.json'); n=h['n']
    F=np.cumsum(np.frombuffer(sisa[-h['f']*12:],np.uint8).reshape(4,-1).T.copy().reshape(-1).view(np.int32).astype(np.int64)).reshape(-1,3)
    mk=pose.make; pose.make=lambda q:mk(q,indo=False); A=Body(g); pose.make=mk; A.buka=2.6 if G=='m' else 1.2; B=Body(g); Ra,Rb=A.dispR(),B.dispR(); Xa,Xb=A.skin(A.V,A.W,Ra),B.skin(B.V,B.W,Rb); _,Pa=A.pose(Ra); _,Pb=B.pose(Rb)
    T=tri([f for f,q in zip(A.F,A.G) if q in('body','helper-l-eye','helper-r-eye')]); (D,),d=transfer(Xa,T,[Xb-Xa],X)
    # tangan dan badan dipindah sendiri-sendiri: jari yang dekat paha tidak saling menarik
    import rd; q=rd.load('body_'+G); hi=[q['m']['bones'].index('hand'+x) for x in'LR']; tg=np.where(np.isin(q['si'],hi),q['sw'],0).sum(1)>.5; ta=A.W[:,[pose.RED.index('hand'+x) for x in'LR']].sum(1)>.5
    for w,Th in((tg,T[ta[T].any(1)]),(~tg,T[~ta[T].all(1)])): (Dh,),dh=transfer(Xa,Th,[Xb-Xa],X[w]); D[w]=Dh; d[w]=dh
    print(g,'jarak ke badan lama maks',d.max().round(4)); Y=X+D
    a,b=vnorm(X,F),vnorm(Y,F); M=N+(b-a); ch=np.linalg.norm(D,axis=1)>2e-4; M=np.where(ch[:,None],M/np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-9),N)
    for j in h['joints']: h['joints'][j]=(np.array(h['joints'][j])+Pb[j]-Pa[j]).round(5).tolist()
    from kit import Kit; k=Kit(g); h.update(waist=float(k.waist),crotch=float(k.crotch),armpit=float(k.armpit),neck=float(k.neckY),top=float(Y[:,1].max()))
    print('  geser terbesar',np.linalg.norm(D,axis=1).max().round(3),'geser di kepala',np.linalg.norm(D[X[:,1]>A.pose(Ra)[1]['neck'][1]+.02],axis=1).max().round(5),'tinggi',h['top'])
    H=json.dumps(h,separators=(',',':')).encode(); raw=len(H).to_bytes(4,'little')+H+enc(Y*16000,np.int16)+enc(M*127,np.int8)+sisa; json.dump({'z':base64.b64encode(gzip.compress(raw,9)).decode()},open(f'{SITE}/m/body_{G}.json','w'))
if __name__=='__main__':
    for g in('male','female'): main(g)
