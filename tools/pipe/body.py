import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import numpy as np, json, glob, os
D=f'{REF}/mh/makehuman/data/'
def load_base():
    V=[];F=[];G=[];g=None;UV=[];FT=[]
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): UV.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '):
            p=[q.split('/') for q in l.split()[1:]]
            F.append([int(q[0])-1 for q in p]); FT.append([int(q[1])-1 for q in p]); G.append(g)
    return np.array(V),F,np.array(G),np.array(UV),FT
def target(name):
    p=D+'targets/'+name+'.target'
    if not os.path.exists(p): raise Exception(p)
    i=[];d=[]
    for l in open(p):
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); i.append(int(a[0])); d.append([float(x) for x in a[1:4]])
    return np.array(i,int),np.array(d).reshape(-1,3)
def make(gender):
    V,F,G,UV,FT=load_base(); V=V.copy()
    def ap(n,w):
        i,d=target(n)
        if len(i): V[i]+=d*w
    for r in ('asian','caucasian','african'): ap(f'macrodetails/{r}-{gender}-young',{'asian':.55,'caucasian':.4,'african':.05}[r])
    if gender=='male': mus={'averagemuscle':.55,'maxmuscle':.45}; wt={'averageweight':.92,'minweight':.08}
    else: mus={'averagemuscle':.85,'maxmuscle':.15}; wt={'averageweight':.62,'minweight':.38}
    for m,a in mus.items():
        for w,b in wt.items():
            ap(f'macrodetails/universal-{gender}-young-{m}-{w}',a*b)
            ap(f'macrodetails/proportions/{gender}-young-{m}-{w}-idealproportions',a*b*.75)
            ap(f'macrodetails/height/{gender}-young-{m}-{w}-maxheight',a*b*(.25 if gender=='male' else .3))
    ap('expression/units/caucasian/mouth-corner-puller',.22 if gender=='female' else .14)
    for q in('left','right'): ap(f'expression/units/caucasian/eye-{q}-slit',.10)
    # joints
    sk=json.load(open(D+'rigs/default.mhskel')); J={}
    for k,ix in sk['joints'].items(): J[k]=V[ix].mean(0)
    W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    return dict(V=V,F=F,G=G,UV=UV,FT=FT,J=J,sk=sk,W=W)
if __name__=='__main__':
    for g in('male','female'):
        b=make(g); body=[f for f,q in zip(b['F'],b['G']) if q=='body']
        ids=np.unique(np.concatenate([np.array(f) for f in body])); v=b['V'][ids]
        print(g,len(ids),v.min(0),v.max(0)); print({q:int((b['G']==q).sum()) for q in np.unique(b['G']) if not q.startswith('joint')})
        for k in ('upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','neck01','head','spine05','root','toe1-1.L'): print(k,b['J'][k+'____head'].round(2))
