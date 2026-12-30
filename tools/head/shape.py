"""Medan bentuk tubuh (kisi 3 cm) dari target MakeHuman, di pose tampil; berlaku sama utk badan, pakaian, rambut"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK

import bpy
from pose import *; from body import target,load_base,D as MD
from geo import tri
import base64,gzip,json
from scipy.ndimage import gaussian_filter,distance_transform_edt
H=.03; LO=np.array([0,-.06,-.42]); N=np.array([24,68,28])
sk=None
def disp(b,dV): # dV satuan MH -> posisi pose tampil
    o=Body.__new__(Body); o.__dict__.update(b.__dict__); V=b.V+dV/10; ids=b.body_ids; y0=V[ids][:,1].min(); V=V.copy(); V[:,1]-=y0; o.V=V; J={k:V[ix].mean(0) for k,ix in b.sk['joints'].items()}; o.J0=J; o.H={r:J[HEADJ[r]+'____head'] for r in RED}; X=o.skin(V,b.W,o.dispR()); return X,o
def vol(V,F): a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; return abs(np.einsum('ij,ij->i',a,np.cross(b,c)).sum())/6
for g in('male','female'):
    b=Body(g); X0,_=disp(b,np.zeros_like(b.V)); gk=g[0]; mus={'averagemuscle':.55,'maxmuscle':.45} if gk=='m' else {'averagemuscle':.85,'maxmuscle':.15}; wt={'averageweight':.92,'minweight':.08} if gk=='m' else {'averageweight':.62,'minweight':.38}; hh=.25 if gk=='m' else .3
    def macro(mu,we):
        d=np.zeros_like(b.V)
        for m,a in mu.items():
            for w,c in we.items():
                for n,k in((f'macrodetails/universal-{g}-young-{m}-{w}',1),(f'macrodetails/proportions/{g}-young-{m}-{w}-idealproportions',.75),(f'macrodetails/height/{g}-young-{m}-{w}-maxheight',hh)):
                    i,x=target(n)
                    if len(i): d[i]+=x*a*c*k
        return d
    base=macro(mus,wt)
    def T(*L):
        d=np.zeros_like(b.V)
        for n,k in L:
            i,x=target(n); d[i]+=x*k
        return d
    mb={'averagemuscle':.9,'maxmuscle':.1} if gk=='m' else {'averagemuscle':1.}
    F_={'berat':macro(mb,{'maxweight':1.})-base,'kurus':macro({'averagemuscle':.75,'minmuscle':.25} if gk=='m' else {'averagemuscle':.7,'minmuscle':.3},{'minweight':1.})-base,'otot':macro({'maxmuscle':1.},wt)-base,
        'bahu':T(('measure/measure-shoulder-dist-incr',1.)),'dada':T(('torso/torso-scale-depth-incr',1.6),('torso/torso-scale-horiz-incr',.8),('torso/torso-muscle-pectoral-decr',.3)) if gk=='m' else T(('measure/measure-bust-circ-incr',1.)),'perut':T(('measure/measure-waist-circ-incr',1.),('stomach/stomach-tone-decr',.8)),'pinggul':T(('measure/measure-hips-circ-incr',1.),('measure/measure-thigh-circ-incr',.5)),'kaki':T(('measure/measure-upperleg-height-incr',.6),('measure/measure-lowerleg-height-incr',.6))}
    # pria: berat badan tidak menambah tonjolan di dada
    if gk=='m': F_['berat']=F_['berat']+T(('torso/torso-muscle-pectoral-decr',.6))
    tag=np.array(b.G); use=[f for f,q in zip(b.F,b.G) if q in('body','helper-tights','helper-skirt')]; ids=np.unique(np.concatenate([np.array(f) for f in use])); bf=tri([f for f,q in zip(b.F,b.G) if q=='body'])
    # simpul kisi
    P0=X0[ids]; out=dict(h=H,lo=LO.tolist(),n=N.tolist(),top=float(X0[b.body_ids][:,1].max()),f={}); print(g,'tinggi',X0[b.body_ids][:,1].max(),'volume liter',vol(b.V,bf)*1e3)
    out['kg']=[]
    for w in(-1.6,-1,-.5,0,.5,1,1.5,2,3,4): e=max(w-1,0); d=F_['berat']*max(w,0)+F_['kurus']*max(-w,0)+F_['perut']*.35*e+F_['dada']*.15*e+F_['pinggul']*.12*e; X,_=disp(b,d); t=X[b.body_ids][:,1].max(); out['kg'].append([w,round(vol(b.V+d/10,bf)*1e3*1.0*(out['top']/t)**3,1)])
    print(out['kg']); raw=b''
    for k,d in F_.items():
        X,o=disp(b,d); D=X[ids]-X0[ids]
        # hilangkan perubahan tinggi total (kecuali 'kaki')
        s=1.
        if k!='kaki': s=out['top']/X[b.body_ids][:,1].max(); D=X[ids]*s-X0[ids]
        q=np.where(P0[:,:1]<0,P0*[-1,1,1],P0); D=np.where(P0[:,:1]<0,D*[-1,1,1],D)
        A=np.zeros((*N,4)); r=(q-LO)/H; i0=np.floor(r).astype(int)
        for a in range(-1,3):
            for b_ in range(-1,3):
                for c in range(-1,3):
                    ii=i0+[a,b_,c]; w=np.exp(-((ii-r)**2).sum(1)/(.62**2)); xi=np.where(ii[:,0]<0,-ii[:,0],ii[:,0]); sg=np.where(ii[:,0]<0,-1,1); ok=(ii[:,1:]>=0).all(1)&(ii[:,1:]<N[1:]).all(1)&(xi<N[0]); t=(xi[ok],ii[ok,1],ii[ok,2]); np.add.at(A,t,np.c_[D[ok]*w[ok,None]*np.c_[sg[ok],np.ones((ok.sum(),2))],w[ok]])
        m=A[...,3]>1e-3; G=np.zeros((*N,3)); G[m]=A[m][:,:3]/A[m][:,3:]; idx=distance_transform_edt(~m,return_distances=False,return_indices=True); G=np.where(m[...,None],G,G[tuple(idx)])
        for it in range(60): # haluskan isian
            S=np.stack([gaussian_filter(np.concatenate([G[1:2][...,c:c+1]*(-1 if c==0 else 1),G[...,c:c+1]]),(1,1,1,0),mode='nearest')[1:,...,0] for c in range(3)],-1); G=np.where(m[...,None],G,S)
        G=np.stack([gaussian_filter(np.concatenate([G[2:0:-1][...,c]*(-1 if c==0 else 1),G[...,c]]),.45,mode='nearest')[2:] for c in range(3)],-1); G[0,...,0]=0
        mx=np.abs(G).max(); q8=np.round(G/mx*127).astype(np.int8); out['f'][k]=round(float(mx/127),7); raw+=q8.transpose(3,0,1,2).tobytes()
        # galat di titik badan
        from scipy.ndimage import map_coordinates as mc
        E=np.stack([mc(G[...,c],((q-LO)/H).T,order=1,mode='nearest') for c in range(3)],1); er=np.linalg.norm(E-D,axis=1)*1e3; print(' ',k,'maks %.0f mm'%(mx*1e3),'galat rata2 %.1f p95 %.1f'%(er.mean(),np.percentile(er,95)))
    out['z']=base64.b64encode(gzip.compress(raw,9)).decode(); json.dump(out,open(f'{SITE}/h/body_{gk}.json','w'),separators=(',',':')); print('KB',len(out['z'])//1024)
