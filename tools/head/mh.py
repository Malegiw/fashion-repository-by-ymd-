import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from ut import *
from rd import load
def body(g):
    d=load('body_'+g); G=d['m']['groups']; return d,G
def grp(d,k): 
    for a,s,c in d['m']['groups']:
        if a==k: return d['idx'][s//3:(s+c)//3]
if __name__=='__main__':
    for g in 'mf':
        d,G=body(g); f=d['m']['face']; print(g,G,d['m']['n'],f.keys(),f['eyes'],{k:np.round(v,3).tolist() for k,v in f['J'].items()}); V=d['pos'].astype(float); N=d['nor'].astype(float); ey=np.array(f['eyes'][0]); cy=ey[1]+.0
        T=np.concatenate([grp(d,0),grp(d,2)]); gi=np.concatenate([np.zeros(len(grp(d,0))),np.ones(len(grp(d,2)))]); P=front(V,T,W=900,cy=cy,half=.17); id,b,z=rast(P,900,900); n=nz((N[T][id]*b[...,None]).sum(2)); X=(V[T][id]*b[...,None]).sum(2); sh=np.clip(n@nz(np.array([-.35,.5,.8])),0,1)*.8+.3; c=np.dstack([sh*205,sh*160,sh*130]); e=gi[id]>0
        ec=np.stack([np.where(X[...,0]>0,1,-1)*abs(ey[0]),0*X[...,0]+ey[1]],-1); r=np.linalg.norm(X[...,:2]-ec,axis=-1); c[e]=np.stack([sh*230]*3,-1)[e]; c[e&(r<.0058)]=[60,40,30]; c[e&(r<.0025)]=[10,10,10]
        J=f['J']; my=(J['oris06head'][1]+(J.get('oris01tail') or J['oris01head'])[1])/2
        lip=(np.abs(X[...,0])/.024)**2+((X[...,1]-my+.006)/.009)**2<1; c[lip&~e]*=[.95,.62,.62]
        for s in(1,-1):
            a,m_,t=[np.array(J[k]) for k in('oculi01.Ltail','oculi01.Lhead','oculi02.Lhead')]
            for u in np.linspace(0,1,60): p=(1-u)**2*a+2*u*(1-u)*m_+u*u*t; w=(np.hypot((X[...,0]-s*p[0]),(X[...,1]-p[1]+.004*(1-u)))<.0032)&(X[...,2]>0); c[w]=[70,50,40]
        c[id<0]=235; Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(f'mh_{g}.png'); np.savez(f'mh_{g}.npz',cy=cy)
