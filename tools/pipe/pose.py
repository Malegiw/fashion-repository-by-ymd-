import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import numpy as np
from body import make
# reduced runtime skeleton
RED=['hips','spine','chest','neck','head','armL','foreL','handL','armR','foreR','handR','legL','shinL','footL','legR','shinR','footR','clavL','clavR']
PAR={'hips':None,'spine':'hips','chest':'spine','neck':'chest','head':'neck','clavL':'chest','clavR':'chest','armL':'clavL','foreL':'armL','handL':'foreL','armR':'clavR','foreR':'armR','handR':'foreR','legL':'hips','shinL':'legL','footL':'shinL','legR':'hips','shinR':'legR','footR':'shinR'}
HEADJ={'hips':'spine05','spine':'spine04','chest':'spine02','neck':'neck01','head':'head','clavL':'clavicle.L','armL':'upperarm01.L','foreL':'lowerarm01.L','handL':'wrist.L','clavR':'clavicle.R','armR':'upperarm01.R','foreR':'lowerarm01.R','handR':'wrist.R','legL':'upperleg01.L','shinL':'lowerleg01.L','footL':'foot.L','legR':'upperleg01.R','shinR':'lowerleg01.R','footR':'foot.R'}
def redmap(sk):
    inv={v:k for k,v in HEADJ.items()}; inv['root']='hips'
    m={}
    for b in sk['bones']:
        c=b
        while c not in inv: c=sk['bones'][c]['parent']
        m[b]=inv[c]
    return m
def rot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def rx(d): d=np.radians(d);c,s=np.cos(d),np.sin(d); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(d): d=np.radians(d);c,s=np.cos(d),np.sin(d); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
class Body:
    def __init__(s,g):
        b=make(g); s.g=g; V=b['V']/10.0; s.J0={k:v/10 for k,v in b['J'].items()}
        s.F=b['F'];s.G=b['G'];s.sk=b['sk']; s.V=V
        ids=np.unique(np.concatenate([np.array(f) for f,q in zip(s.F,s.G) if q=='body']))
        s.y0=V[ids][:,1].min(); V[:,1]-=s.y0
        for k in s.J0: s.J0[k]=s.J0[k]-np.array([0,s.y0,0])
        # weights to reduced
        m=redmap(s.sk); W=np.zeros((len(V),len(RED)))
        for bn,lst in b['W'].items():
            j=RED.index(m[bn]); a=np.array(lst); W[a[:,0].astype(int),j]+=a[:,1]
        W/=np.maximum(W.sum(1,keepdims=True),1e-9); s.W=W
        s.H={r:s.J0[HEADJ[r]+'____head'] for r in RED}
        s.body_ids=ids
    def pose(s,R):  # R: world rotation deltas per reduced bone (applied on top of parent)
        G={};P={}
        def ch(b):
            if b in G: return
            p=PAR[b]
            if p is None: G[b]=R.get(b,np.eye(3)); P[b]=s.H[b].copy()+R.get('_t',0); return
            ch(p); G[b]=G[p]@R.get(b,np.eye(3)) if b in R else G[p]; P[b]=P[p]+G[p]@(s.H[b]-s.H[p])
        for b in RED: ch(b)
        return G,P
    def skin(s,V,W,R):
        G,P=s.pose(R); out=np.zeros_like(V)
        for j,b in enumerate(RED):
            w=W[:,j:j+1]
            if w.max()==0: continue
            out+=w*((V-s.H[b])@G[b].T+P[b])
        return out
    def flatR(s):
        R={}
        for S,sg in(('L',1),('R',-1)):
            u=s.H['fore'+S]-s.H['arm'+S]; f=s.H['hand'+S]-s.H['fore'+S]
            t=np.array([sg*np.cos(np.radians(56)),-np.sin(np.radians(56)),0.0])
            A=rot(u,t); R['arm'+S]=A
            R['fore'+S]=rot(A@f,t) ; R['fore'+S]=A.T@R['fore'+S]@A
            l=s.H['shin'+S]-s.H['leg'+S]; k=s.H['foot'+S]-s.H['shin'+S]
            tl=np.array([sg*np.sin(np.radians(7)),-np.cos(np.radians(7)),0.0])
            B=rot(l,tl); R['leg'+S]=B; C=rot(B@k,tl); R['shin'+S]=B.T@C@B
        return R
    def dispR(s):
        R={}; male=s.g=='male'
        for S,sg in(('L',1),('R',-1)):
            u=s.H['fore'+S]-s.H['arm'+S]; f=s.H['hand'+S]-s.H['fore'+S]
            a=np.radians(15 if male else 13)
            t=np.array([sg*np.sin(a),-np.cos(a),-.05]); A=rot(u,t)
            t2=np.array([sg*np.sin(a*.35),-np.cos(a*.35),.30])
            C=rot(A@f,t2); 
            c0=ry(0); R['clav'+S]=np.eye(3); R['arm'+S]=A; R['fore'+S]=A.T@C@A
            l=s.H['shin'+S]-s.H['leg'+S]; k=s.H['foot'+S]-s.H['shin'+S]
            w=np.radians(getattr(s,'buka',1.7 if male else 1.0))
            tl=np.array([sg*np.sin(w),-np.cos(w),.012]); B=rot(l,tl); R['leg'+S]=B
            D=rot(B@k,np.array([sg*np.sin(w),-np.cos(w),-.02])); R['shin'+S]=B.T@D@B
            Q=ry(sg*(9 if male else 7)); X=D@B; R['foot'+S]=X.T@Q  # foot world = Q (flat on floor)
        return R
