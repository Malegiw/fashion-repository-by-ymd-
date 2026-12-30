"""Alat bersama untuk suasana: bangun geometri dalam sumbu app (x kanan, y atas, z ke kamera), panggang cahaya dengan Cycles, ekspor ringkas"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import bpy,bmesh,math,json,gzip,base64,time,numpy as np
from mathutils import Matrix
from PIL import Image
S3=f'{SITE}/s/'; C=lambda p:(p[0],-p[2],p[1])
def lin(h): c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255; return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
def reset(samples=64,bounces=6):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.max_bounces=bounces; s.cycles.diffuse_bounces=bounces; s.cycles.caustics_reflective=s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=6; s.view_settings.view_transform='Raw' if False else 'Standard'; return s
class Geo: # kumpulan permukaan per bahan; uv dalam meter
    def __init__(s): s.P=[];s.F=[];s.M=[];s.U=[];s.mats=[]
    def mat(s,n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def quad(s,m,a,b,c,d,uv=None,div=(1,1)):
        a,b,c,d=map(np.array,(a,b,c,d)); nu,nv=div; k=len(s.P); lu,lv=np.linalg.norm(b-a),np.linalg.norm(d-a); uv=uv or((0,0),(lu,0),(lu,lv),(0,lv)); mi=s.mat(m)
        for j in range(nv+1):
            for i in range(nu+1): u,v=i/nu,j/nv; s.P.append(tuple((a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v)); s.U.append(tuple(np.array(uv[0])*(1-u)*(1-v)+np.array(uv[1])*u*(1-v)+np.array(uv[2])*u*v+np.array(uv[3])*(1-u)*v))
        for j in range(nv):
            for i in range(nu): q=k+j*(nu+1)+i; s.F.append((q,q+1,q+nu+2,q+nu+1)); s.M.append(mi)
    def box(s,m,lo,hi,skip='',rot=0,piv=None):
        (x0,y0,z0),(x1,y1,z1)=lo,hi; k0=len(s.P)
        for f,q in dict(f=((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),b=((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)),l=((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)),r=((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)),t=((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)),d=((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1))).items():
            if f not in skip: s.quad(m,*q)
        if rot: s.spin(k0,rot,piv or((x0+x1)/2,(z0+z1)/2))
    def spin(s,k0,a,p):
        c,q=math.cos(a),math.sin(a)
        for i in range(k0,len(s.P)): x,y,z=s.P[i]; x-=p[0]; z-=p[1]; s.P[i]=(p[0]+c*x+q*z,y,p[1]-q*x+c*z)
    def lathe(s,m,prof,o,n=36,sx=1,sz=1): # profil (r,y)
        k=len(s.P); mi=s.mat(m); L=0
        for j,(r,y) in enumerate(prof):
            if j: L+=math.dist(prof[j],prof[j-1])
            for i in range(n+1): a=i/n*2*math.pi; s.P.append((o[0]+r*sx*math.cos(a),o[1]+y,o[2]-r*sz*math.sin(a))); s.U.append((i/n*2*math.pi*max(r,.15),L))
        for j in range(len(prof)-1):
            for i in range(n): q=k+j*(n+1)+i; s.F.append((q,q+1,q+n+2,q+n+1)); s.M.append(mi)
    def sheet(s,m,f,nu,nv,uv): # permukaan bebas f(u,v)
        k=len(s.P); mi=s.mat(m)
        for j in range(nv+1):
            for i in range(nu+1): s.P.append(tuple(f(i/nu,j/nv))); s.U.append((i/nu*uv[0],j/nv*uv[1]))
        for j in range(nv):
            for i in range(nu): q=k+j*(nu+1)+i; s.F.append((q,q+1,q+nu+2,q+nu+1)); s.M.append(mi)
    def leaf(s,m,root,dir_,up,l,w,q,droop=.35): # kartu daun 3 ruas; q = kotak atlas 0..3
        d=np.array(dir_,float); d/=np.linalg.norm(d); u=np.array(up,float); r=np.cross(d,u); r/=np.linalg.norm(r)+1e-9; u=np.cross(r,d); k=len(s.P); mi=s.mat(m); x0,y0=(q%2)*.5,(q//2)*.5; p=np.array(root,float); n=3
        for j in range(n+1):
            t=j/n; c=p+d*l*t+np.array([0,-1,0])*droop*l*t*t
            for e,sg in enumerate((-1,0,1)): s.P.append(tuple(c+r*sg*w/2+u*(-abs(sg)*w*.10))); s.U.append((x0+.5*(.5+sg*.5),1-(y0+.5*(.02+.96*t))))
        for j in range(n):
            for e in range(2): q_=k+j*3+e; s.F.append((q_,q_+1,q_+4,q_+3)); s.M.append(mi)
    def obj(s,name,mats,smooth=()):
        me=bpy.data.meshes.new(name); me.from_pydata([C(p) for p in s.P],[],s.F); 
        for n in s.mats: me.materials.append(mats[n])
        me.polygons.foreach_set('material_index',s.M); uv=me.uv_layers.new(name='uv'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); uv.data.foreach_set('uv',np.array(s.U,np.float32)[vi].ravel()); sm=[s.mats.index(n) in {s.mats.index(k) for k in smooth if k in s.mats} for n in s.mats]; me.polygons.foreach_set('use_smooth',[sm[i] for i in s.M]); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def mat(name,col='#808080',rough=.8,emit=0,tex=None,rep=1.,metal=0,bump=None,alpha=False,spec=.4):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(col),1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=emit
    if tex:
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{S3}{tex}.webp',check_existing=True); u=N.new('ShaderNodeUVMap'); u.uv_map='uv'; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(rep,rep,1); L.new(u.outputs[0],mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0]); L.new(t.outputs[0],b.inputs['Base Color'])
        if col!='#808080': x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(t.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*lin(col),1); L.new(x.outputs[2],b.inputs['Base Color'])
        if alpha: L.new(t.outputs[1],b.inputs['Alpha'])
        if bump:
            t2=N.new('ShaderNodeTexImage'); t2.image=bpy.data.images.load(f'{S3}{tex}_n.webp',check_existing=True); t2.image.colorspace_settings.name='Non-Color'; L.new(mp.outputs[0],t2.inputs[0]); sp=N.new('ShaderNodeSeparateColor'); L.new(t2.outputs[0],sp.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=bump; L.new(sp.outputs[2],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def area(p,to,size,e,col='#ffffff',size2=None,spread=math.pi):
    d=bpy.data.lights.new('a','AREA'); d.energy=e; d.color=lin(col); d.size=size; d.spread=spread
    if size2: d.shape='RECTANGLE'; d.size_y=size2
    o=bpy.data.objects.new('a',d); bpy.context.scene.collection.objects.link(o); a,b=np.array(C(p),float),np.array(C(to),float); from mathutils import Vector; o.location=a; o.rotation_euler=Vector(b-a).to_track_quat('-Z','Y').to_euler(); return o
def world(col,k): w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*lin(col),1); b.inputs[1].default_value=k
def bake(o,size,samples,margin=6): # peta cahaya: cahaya saja, tanpa warna bahan
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; me=o.data; me.uv_layers.new(name='lm'); me.uv_layers.active=me.uv_layers['lm']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0,area_weight=.3); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin_method='FRACTION',margin=3./size,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
    im=bpy.data.images.new('lm',size,size,float_buffer=True,is_data=True)
    for m in me.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; n.select=True
    s=bpy.context.scene; s.cycles.samples=samples; s.render.bake.margin=margin; s.render.bake.use_selected_to_active=False; t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True); print('panggang',size,samples,round(time.time()-t),'dtk'); a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(size,size,4)[...,:3]; np.save(f'{WORK}/{o.name}_lm.npy',a); return a
def export(o,name,a,extra={},q=86,mx=None): # a: cahaya linear; None = tanpa peta cahaya
    if a is None: o.data.uv_layers.new(name='lm'); a=np.ones((4,4,3),np.float32); mx=1.
    mx=mx or float(np.percentile(a,99.8)); e=np.clip(a/mx,0,1)**(1/2.2); r=np.random.default_rng(0); Image.fromarray((np.clip(e*255+(r.random(e.shape)-.5)*.9+.5,0,255)).astype(np.uint8)[::-1]).save(f'{S3}{name}_lm.webp',quality=q,method=6)
    me=o.data; me.calc_loop_triangles(); T=len(me.loop_triangles); li=np.empty(T*3,int); me.loop_triangles.foreach_get('loops',li); mi=np.empty(T,int); me.loop_triangles.foreach_get('material_index',mi); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); nl=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nl); nl=nl.reshape(-1,3); uv={}
    for k in('uv','lm'): x=np.empty(len(me.loops)*2,np.float32); me.uv_layers[k].data.foreach_get('uv',x); uv[k]=x.reshape(-1,2)
    od=np.argsort(mi,kind='stable'); li=li.reshape(-1,3)[od].ravel(); mi=mi[od]; P=co[vi[li]][:,[0,2,1]]*[1,1,-1]; N=nl[li][:,[0,2,1]]*[1,1,-1]; U=uv['uv'][li]; L=uv['lm'][li]
    K=np.round(np.c_[P*2000,N*127,U*1000,L*65535]).astype(np.int64); u,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); rk=np.argsort(np.argsort(ix)); inv=rk[inv.ravel()]; u=K[np.sort(ix)]; n=len(u); g=[]; s0=0
    for i,m in enumerate(me.materials):
        c=int((mi==i).sum())*3
        if c: g.append([m.name,s0,c]); s0+=c
    raw=u[:,:3].T.astype('<i2').tobytes()+u[:,3:6].T.astype('i1').tobytes()+u[:,6:8].T.astype('<i4').tobytes()+u[:,8:10].T.astype('<u2').tobytes()+inv.astype('<u4').tobytes()
    j=dict(n=n,f=len(inv),g=g,mx=round(mx,4),**extra,z=base64.b64encode(gzip.compress(raw,9)).decode()); json.dump(j,open(f'{S3}{name}.json','w'),separators=(',',':')); (extra.get('cam') and os.remove(f'{S3}{name}_lm.webp')); print(name,n,'titik',len(inv)//3,'segitiga',os.path.getsize(f'{S3}{name}.json')//1024,'KB','KB, puncak cahaya',round(mx,3))
def camera(p,to,fov,w,h): # fov tegak
    d=bpy.data.cameras.new('c'); d.sensor_fit='VERTICAL'; d.angle=math.radians(fov); o=bpy.data.objects.new('c',d); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; from mathutils import Vector; a,b=Vector(C(p)),Vector(C(to)); o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; return o
def shot(path,samples): s=bpy.context.scene; s.cycles.samples=samples; s.render.filepath=path; s.render.image_settings.file_format='PNG'; t=time.time(); bpy.ops.render.render(write_still=True); print('render',path,round(time.time()-t),'dtk')
