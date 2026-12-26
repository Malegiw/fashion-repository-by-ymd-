"""Data patokan 468 titik untuk tiap kepala dasar (dipakai saat membuat avatar dari foto)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from hairpack import *
P_=[]
for g,tag,name in MOD:
    r=fitrb(g,tag,vb=0); lr=r['lr']; ok=r['ok']; X=r['X']; Fx=r['wl'][r['Fp']]; V=r['Vr']
    # titik di tepi siluet: xy dari render, z dari permukaan terdekat
    L=np.array(json.load(open(f'{tag}_front.lm.json'))); Vr0,Tr,U,im,rr=rbhead(tag); top=Vr0[np.unique(Tr)][:,1].max(); xy=np.stack([(L[:,0]/900-.5)*.34,(top-.135)+(.5-L[:,1]/900)*.34],1)
    # similarity xy -> ruang kepala, dari titik yang kena permukaan
    k=~np.isnan(lr[:,0]); A=np.c_[xy[k],np.ones(k.sum())]; M=np.linalg.lstsq(A,lr[k][:,:2],rcond=None)[0]; q=np.c_[xy,np.ones(468)]@M; out=lr.copy(); out[~k,:2]=q[~k]; out[:,:2]=np.where(ok[:,None],lr[:,:2],q)
    bad=~ok; 
    if bad.any():
        # cari titik permukaan dgn (x,y) sama, paling depan-samping
        S=X[Fx].mean(1); t=cKDTree(S[:,:2]*[1,1]); 
        for i in np.where(bad)[0]:
            j=t.query(out[i,:2],k=12)[1]; out[i,2]=np.median(S[j][:,2])
    mir=cKDTree(out).query(out*[-1,1,1])[1]
    P_.append((name,out,ok,mir)); json.dump(dict(lm=quant(out,16000),ok=''.join('1' if v else '0' for v in ok)),open(OUT+name+'_k.json','w'),separators=(',',':')); print(name,ok.sum(),'cermin unik',len(set(mir)),np.linalg.norm(out[mir]*[-1,1,1]-out,axis=1).mean()*1e3,'mm')
# peta cermin gabungan: pilih yang konsisten (involusi)
from collections import Counter
C=np.zeros((468,468))
for n,o,k,m in P_: C[np.arange(468),m]+=1; C[m,np.arange(468)]+=1
from scipy.optimize import linear_sum_assignment
D=sum(np.linalg.norm(o[:,None]*[-1,1,1]-o[None],axis=2) for n,o,k,m in P_)/6; D=D+D.T; r_,c_=linear_sum_assignment(D); print('involusi',(c_[c_]==np.arange(468)).mean(), D[r_,c_].mean()/2*1e3); c_=np.where(c_[c_]==np.arange(468),c_,np.arange(468)*0-1); json.dump([int(v) for v in c_],open(OUT+'mir.json','w'),separators=(',',':'))
