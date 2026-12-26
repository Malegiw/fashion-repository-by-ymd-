import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import bpy,numpy as np,sys,pickle,glob
def load(tag):
    bpy.ops.wm.read_factory_settings(use_empty=True); f=[x for x in glob.glob(f'{REF}/rb/fbx/{tag}_*.fbx')][0]; bpy.ops.import_scene.fbx(filepath=f); out=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        dg=bpy.context.evaluated_depsgraph_get(); m=o.data; M=np.array(o.matrix_world); V=np.array([v.co[:] for v in m.vertices]); V=V@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); T=np.array([t.vertices[:] for t in m.loop_triangles]); L=np.array([t.loops[:] for t in m.loop_triangles]); mt=np.array([t.material_index for t in m.loop_triangles]); uv=np.array([d.uv[:] for d in m.uv_layers[0].data])
        out.append(dict(name=o.name,V=V,T=T,UV=uv[L],mat=mt,mats=[x.name if x else '' for x in m.materials]))
    return out
if __name__=='__main__':
    for t in sys.argv[1:]:
        r=load(t); pickle.dump(r,open(f'{WORK}/{t}.pkl','wb'))
        for m in r: print(t,m['name'],m['V'].shape,m['T'].shape,m['mats'],np.bincount(m['mat']),m['V'].min(0).round(2),m['V'].max(0).round(2))
