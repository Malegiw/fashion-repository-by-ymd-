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
import functools
@functools.lru_cache(None)
def target(name):
    p=D+'targets/'+name+'.target'
    if not os.path.exists(p): raise Exception(p)
    i=[];d=[]
    for l in open(p):
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); i.append(int(a[0])); d.append([float(x) for x in a[1:4]])
    return np.array(i,int),np.array(d).reshape(-1,3)
# campuran target dari proporsi.py: rata-rata orang Indonesia, 170 cm / 63 kg dan 157 cm / 51 kg
INDO={'male':{'otot':.432,'ideal':.234,'bahu':1.419,'lengan':.082,'delt':.003,'hasta':-.379,'perg':-.823,'v':-.006,'dorsi':-.206,'pek':1.207,'perut':.254,'pinggul':.224,'paha':-.137,'lutut':-.69,'betis':.341,'kaki':.059,'tkaki':.14,'tbadan':.411,'tebal':1.066,'lebar':-.146,'buncit':.216,'maju':.006},
 'female':{'otot':.032,'ideal':-.163,'bahu':1.122,'lengan':-.204,'delt':1.227,'hasta':-.299,'perg':-1.102,'dada':-.682,'v':-.132,'dorsi':-.242,'pek':-.487,'perut':-.874,'pinggul':-.237,'paha':-.501,'lutut':-.472,'betis':-.069,'kaki':-.348,'tkaki':.522,'tbadan':.3}}
def campuran(g):
    LR=lambda n:[(f'armslegs/{s}-{n}',1) for s in 'lr']; M=lambda n,*a:[(f'measure/measure-{n}',1)]+[(f'measure/measure-{x}',1) for x in a]
    q={'otot':[(f'macrodetails/universal-{g}-young-minmuscle-averageweight',1),(f'macrodetails/universal-{g}-young-maxmuscle-averageweight',-1)],
     'ideal':[(f'macrodetails/proportions/{g}-young-averagemuscle-averageweight-idealproportions',-1)],
     'bahu':M('shoulder-dist-decr'),'lengan':M('upperarm-circ-decr'),'delt':LR('upperarm-shoulder-muscle-decr'),'hasta':LR('lowerarm-muscle-decr')+LR('lowerarm-fat-decr'),'perg':M('wrist-circ-decr'),
     'dada':M('bust-circ-decr'),'v':[('torso/torso-vshape-decr',1)],'dorsi':[('torso/torso-muscle-dorsi-decr',1)],'pek':[('torso/torso-muscle-pectoral-decr',1)],'perut':M('waist-circ-decr'),'pinggul':M('hips-circ-decr'),
     'paha':M('thigh-circ-decr'),'lutut':M('knee-circ-decr'),'betis':M('calf-circ-decr'),'kaki':M('ankle-circ-decr'),'tkaki':M('upperleg-height-decr','lowerleg-height-decr'),'tbadan':M('napetowaist-dist-decr')}
    # pria: lingkar dada datang dari tebal dan lebar tubuh. Target bust membuat dua tonjolan di dada depan
    if g=='male': del q['dada']; q.update(tebal=[('torso/torso-scale-depth-decr',-1)],lebar=[('torso/torso-scale-horiz-decr',-1)],buncit=[('stomach/stomach-tone-decr',1)],maju=[('stomach/stomach-pregnant-incr',1)])
    return q
def tubuh(V,F,G,sk,gender,mix=None):
    """badan jadi proporsi Indonesia; kepala dan leher atas tetap di tempat supaya wajah dan rambut cocok"""
    ids=np.unique(np.concatenate([np.array(f) for f,q in zip(F,G) if q=='body'])); U=V.copy(); C=campuran(gender)
    for k,w in (mix or INDO[gender]).items():
        for n,a in C[k]: i,d=target(n); U[i]+=d*w*a
    nk=sk['joints'][sk['bones']['neck01']['head']]; y0,y1=V[ids][:,1].min(),U[ids][:,1].min(); a,b=V[nk].mean(0),U[nk].mean(0); s=(a[1]-y0)/(b[1]-y1)
    U=(U-[0,y1,b[2]])*s+[0,y0,a[2]]; t=np.clip((V[:,1]-(a[1]-.72))/.80,0,1); t=t*t*(3-2*t)*(np.abs(V[:,0])<1.6); return U*(1-t)[:,None]+V*t[:,None]
def make(gender,indo=True):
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
    if indo: V=tubuh(V,F,G,sk,gender)
    for k,ix in sk['joints'].items(): J[k]=V[ix].mean(0)
    W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    return dict(V=V,F=F,G=G,UV=UV,FT=FT,J=J,sk=sk,W=W)
if __name__=='__main__':
    for g in('male','female'):
        b=make(g); body=[f for f,q in zip(b['F'],b['G']) if q=='body']
        ids=np.unique(np.concatenate([np.array(f) for f in body])); v=b['V'][ids]
        print(g,len(ids),v.min(0),v.max(0)); print({q:int((b['G']==q).sum()) for q in np.unique(b['G']) if not q.startswith('joint')})
        for k in ('upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','neck01','head','spine05','root','toe1-1.L'): print(k,b['J'][k+'____head'].round(2))
