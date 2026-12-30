"""Gerakan orang asli untuk app: rekaman gerak Microsoft Rocketbox (MIT) dipindah ke rangka app -> m/gerak.json

Sumber: Assets/Animations di https://github.com/microsoft/Microsoft-Rocketbox, taruh .fbx di $FR_WORK/mo.
Pose acuan rangka diambil dari avatar Rocketbox di $FR_REF/rb/fbx."""
import os,sys,json,base64,glob; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from paths import SITE,REF,WORK
import bpy,numpy as np
from scipy.spatial.transform import Rotation as Ro
MAP=dict(hips='Pelvis',spine='Spine1',chest='Spine2',neck='Neck',head='Head',**{a+s:f'{s} {b}' for s in'LR' for a,b in(('clav','Clavicle'),('arm','UpperArm'),('fore','Forearm'),('hand','Hand'),('leg','Thigh'),('shin','Calf'),('foot','Foot'))})
PAR=dict(hips=None,spine='hips',chest='spine',neck='chest',head='neck',**{a+s:p+(s if p not in('chest','hips') else '') for s in'LR' for a,p in(('clav','chest'),('arm','clav'),('fore','arm'),('hand','fore'),('leg','hips'),('shin','leg'),('foot','shin'))})
NEXT=dict(**{a+s:b+s for s in'LR' for a,b in(('arm','fore'),('fore','hand'),('leg','shin'),('shin','foot'))})
Z=np.array([[1.,0,0],[0,0,1],[0,-1,0]]) # Blender (z atas) -> app (y atas, z depan)
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f,automatic_bone_orientation=False); return [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
nr=lambda M:M/np.linalg.norm(M,axis=0)
def bind(g):
    f=sorted(glob.glob(f'{REF}/rb/fbx/{"Male" if g=="m" else "Female"}*.fbx'))[0]; o=load(f); W=np.array(o.matrix_world); B={}; P={}
    for k,n in MAP.items():
        b=[x for x in o.data.bones if x.name.endswith('Bip01 '+n)][0]; M=W@np.array(b.matrix_local); B[k]=Z@nr(M[:3,:3]); P[k]=Z@M[:3,3]
    return B,P
def clip(f,g,J,fps,loop):
    B,P0=bind(g); o=load(f); act=[a for a in bpy.data.actions if a.name.startswith('Bip01|')] or list(bpy.data.actions); a,b=map(int,act[0].frame_range); sc=bpy.context.scene; ks=np.arange(a,b+(0 if loop else 1),30/fps); C={}
    for k in MAP: # luruskan arah tulang app ke arah tulang acuan
        C[k]=np.eye(3)
        if k in NEXT:
            u=np.array(J[NEXT[k]])-J[k]; v=P0[NEXT[k]]-P0[k]; u/=np.linalg.norm(u); v/=np.linalg.norm(v); w=np.cross(u,v); s=np.linalg.norm(w); C[k]=Ro.from_rotvec(w/max(s,1e-9)*np.arctan2(s,u@v)).as_matrix()
    for s in'LR': C['hand'+s]=C['fore'+s]
    R={k:[] for k in MAP}; X=[]
    for t in ks:
        sc.frame_set(int(t),subframe=float(t%1)); W=np.array(o.matrix_world); G={}
        for k,n in MAP.items():
            pb=[x for x in o.pose.bones if x.name.endswith('Bip01 '+n)][0]; M=W@np.array(pb.matrix); G[k]=Z@nr(M[:3,:3])@B[k].T@C[k]
            if k=='hips': X.append(Z@M[:3,3])
        for k in MAP: R[k].append(G[k] if PAR[k] is None else G[PAR[k]].T@G[k])
    X=np.array(X); q={k:Ro.from_matrix(np.array(v)) for k,v in R.items()}
    # arah hadap dan geser dibuat berpusat; jalan di tempat
    yaw=np.unwrap(np.arctan2(q['hips'].as_matrix()[:,0,2],q['hips'].as_matrix()[:,2,2])).mean(); q['hips']=Ro.from_euler('y',-yaw)*q['hips']; X=X@Ro.from_euler('y',-yaw).as_matrix().T; x=X[:,0]-np.polyval(np.polyfit(np.arange(len(X)),X[:,0],1),np.arange(len(X)))
    E={k:np.unwrap(v.as_euler('XYZ'),axis=0) for k,v in q.items()} # sama dengan urutan Euler three.js
    # condong rata-rata badan dibatasi supaya baju tidak menggantung dari dada
    for k,v in(('spine',1.5),('chest',1.)): E[k][:,0]+=np.radians(v)-E[k][:,0].mean()
    E['hips'][:,0]+=np.radians(-1.)-E['hips'][:,0].mean() if loop else 0
    E['neck'][:,0]+=np.radians(1.)-E['neck'][:,0].mean(); E['head'][:,0]+=np.radians(0.)-E['head'][:,0].mean()
    if not loop: # sambungkan ujung ke awal
        n=len(ks); m=min(int(fps*1.2),n//4); w=(np.arange(m)/m)[:,None]; w=w*w*(3-2*w)
        for k in E: E[k][:m]=E[k][n-m:]*(1-w)+E[k][:m]*w; E[k]=E[k][:n-m]
        x[:m]=x[n-m:]*(1-w[:,0])+x[:m]*w[:,0]; x=x[:n-m]
    A=np.stack([E[k] for k in MAP],1); return A,x
if __name__=='__main__':
    out={'b':list(MAP),'c':{}}
    for g in'mf':
        import rd; J={k:np.array(v,float) for k,v in rd.load(f'body_{g}')['m']['joints'].items()}
        for nm,f,fps,loop in(('jalan',dict(m='m_walk_neutral',f='f_walk_neutral')[g],15,True),('alami',f'{g}_idle_neutral_01',10,False),('lihat',f'{g}_idle_look_around_01',10,False)):
            A,x=clip(f'{WORK}/mo/{f}.fbx',g,J,fps,loop); q=np.clip(np.round(A*8000),-32767,32767).astype('<i2'); out['c'][nm+'_'+g]=dict(n=len(A),fps=fps,r=base64.b64encode(q.tobytes()).decode(),x=[round(float(v),4) for v in x]); print(nm,g,A.shape,'lengan rad',np.round(A[:,list(MAP).index('armL')].mean(0),2),'kaki',np.round(np.ptp(A[:,list(MAP).index('legL')],axis=0),2))
    json.dump(out,open(f'{SITE}/m/gerak.json','w'),separators=(',',':')); print(os.path.getsize(f'{SITE}/m/gerak.json')//1024,'KB')
