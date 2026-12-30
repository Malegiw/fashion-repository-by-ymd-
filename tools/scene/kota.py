"""Butik di pinggir jalan. Dirender sekali dari kamera acuan (path tracing), lalu di app gambarnya diproyeksikan kembali
ke bentuk bangunan. Jendela pajang dan daun pohon tidak ikut di gambar: keduanya hidup di app"""
from common import *
r=np.random.default_rng(6); s=reset(96,8); G=Geo(); Z=-3.4; CAM=dict(p=[0,1.36,9.4],t=[0,1.02,0],fov=25,w=2560,h=1440)
def panel(m,x0,x1,y0,y1,z,d=.03,b=.05): # panel kayu berbingkai
    G.box(m,(x0,y0,z),(x1,y1,z+d),skip='b'); 
    for a,c in(((x0+b,y0+b),(x1-b,y0+b+.018)),((x0+b,y1-b-.018),(x1-b,y1-b)),((x0+b,y0+b),(x0+b+.018,y1-b)),((x1-b-.018,y0+b),(x1-b,y1-b))): G.box(m,(a[0],a[1],z+d),(c[0],c[1],z+d+.014),skip='b')
G.quad('batu',(-14,0,9),(14,0,9),(14,0,Z-1),(-14,0,Z-1),div=(6,4))
# dinding atas dan samping: batu krem
G.quad('krem',(-4.7,3.62,Z),(4.7,3.62,Z),(4.7,7.5,Z),(-4.7,7.5,Z))
for sd in(-1,1):
    for j in range(9):
        y0=.02+j*.62
        for i in range(8): x0=4.72+i*1.05+(.5 if j%2 else 0); a,b=sorted((sd*x0,sd*(x0+1.035))); G.box('krem',(a,y0,Z-.1),(b,y0+.602,Z+.05),skip='bd')
    a,b=sorted((sd*4.7,sd*12)); G.box('krem',(a,0,Z-.2),(b,5.6,Z+.02),skip='bd')
# etalase kayu hijau tua
P='cat'; W0,W1,H0,H1=1.02,3.92,.62,2.62
G.box(P,(-4.7,0,Z-.05),(4.7,.10,Z+.16),skip='bd')
for sd in(-1,1):
    for x in(.80,4.31): # pilaster
        a,b=sorted((sd*(x-.19+.0),sd*(x+.19))); G.box(P,(a,.10,Z-.02),(b,2.84,Z+.12),skip='bd'); G.box(P,(a-.02,.10,Z),(b+.02,.30,Z+.15),skip='bd'); G.box(P,(a-.02,2.70,Z),(b+.02,2.84,Z+.16),skip='bd'); G.box(P,(a+.08,.42,Z+.12),(b-.08,2.58,Z+.132),skip='bd')
    a,b=sorted((sd*W0,sd*W1)); m=(a+b)/2; panel(P,a,m-.01,.10,H0-.05,Z,.05,.09); panel(P,m+.01,b,.10,H0-.05,Z,.05,.09); G.box(P,(a-.02,H0-.06,Z-.02),(b+.02,H0,Z+.14),skip='b'); G.box(P,(a,H1,Z-.02),(b,2.84,Z+.06),skip='b')
    G.quad('kaca_l' if sd<0 else 'kaca_r',(a,H0,Z-.03),(b,H0,Z-.03),(b,H1,Z-.03),(a,H1,Z-.03),uv=((0,0),(1,0),(1,1),(0,1)))
    for x in(a,b-.045): G.box(P,(x,H0,Z-.05),(x+.045,H1,Z+.05),skip='b')
    G.box(P,(m-.016,H0,Z-.05),(m+.016,H1,Z+.035),skip='b'); G.box(P,(a,H1-.045,Z-.05),(b,H1,Z+.05),skip='b')
for sd in(-1,1):
    for x0,x1 in((.60,W0+.02),(W1-.02,4.70)): a,b=sorted((sd*x0,sd*x1)); G.box(P,(a,.08,Z-.08),(b,2.86,Z+.006),skip='bd')
G.box(P,(-.63,2.69,Z-.08),(.63,2.86,Z+.03),skip='b')
for sd in(-1,1): a,b=sorted((sd*W0,sd*W1)); G.box(P,(a,.08,Z-.08),(b,H0-.04,Z+.004),skip='bd')
# papan nama, sudut hias
G.box(P,(-4.7,2.84,Z-.02),(4.7,3.40,Z+.10),skip='bd'); G.box(P,(-4.74,3.40,Z),(4.74,3.47,Z+.20),skip='b'); G.box(P,(-4.78,3.47,Z),(4.78,3.55,Z+.30),skip='b'); G.box(P,(-4.82,3.55,Z),(4.82,3.62,Z+.36),skip='b'); G.box(P,(-4.4,2.90,Z+.10),(4.4,2.915,Z+.115),skip='b'); G.box(P,(-4.4,3.325,Z+.10),(4.4,3.34,Z+.115),skip='b')
# pintu menjorok ke dalam
D=Z-.55; G.quad('batu',(-.61,.012,Z+.1),(.61,.012,Z+.1),(.61,.012,D),(-.61,.012,D)); G.quad(P,(-.61,0,Z),(-.61,0,D),(-.61,2.84,D),(-.61,2.84,Z)); G.quad(P,(.61,0,D),(.61,0,Z),(.61,2.84,Z),(.61,2.84,D)); G.quad(P,(-.61,2.70,Z),(.61,2.70,Z),(.61,2.70,D),(-.61,2.70,D))
G.box('kayu',(-.60,.02,D-.05),(.60,2.70,D),skip='b')
for x0,x1 in((-.46,.46),): panel('kayu',x0,x1,.10,.80,D,.03,.07); G.box('kayu',(x0,.86,D),(x1,.93,D+.035),skip='b'); G.quad('kacad',(x0+.06,.98,D+.012),(x1-.06,.98,D+.012),(x1-.06,2.30,D+.012),(x0+.06,2.30,D+.012)); [G.box('kayu',(a,.93,D),(a+.06,2.36,D+.035),skip='b') for a in(x0,x1-.06)]; G.box('kayu',(x0,2.30,D),(x1,2.36,D+.035),skip='b')
G.lathe('kuningan',[(0,0),(.018,.0),(.018,.42),(0,.42)],(.36,.98,D+.075),14); G.box('kuningan',(.352,1.02,D),(.368,1.036,D+.075)); G.box('kuningan',(.352,1.34,D),(.368,1.356,D+.075))
# lampu leher angsa di atas papan nama
def tube(pts,rad,m,n=10):
    pts=np.array(pts,float)
    for p,q in zip(pts[:-1],pts[1:]): d=q-p; d/=np.linalg.norm(d); a=np.cross(d,[1,0,0] if abs(d[0])<.9 else [0,1,0]); a/=np.linalg.norm(a); b=np.cross(d,a); G.sheet(m,lambda u,v:p+(q-p)*v+rad*(a*math.cos(-u*2*math.pi)+b*math.sin(-u*2*math.pi)),n,1,(.1,.1))
for x in(-2.5,0,2.5): tube([(x,3.75,Z+.02),(x,3.92,Z+.16),(x,3.98,Z+.34),(x,3.90,Z+.50),(x,3.80,Z+.54)],.012,'besi'); G.lathe('besi',[(.02,.10),(.05,.07),(.115,0),(.108,0),(.04,.06)],(x,3.70,Z+.54),24)
# pot dan semak bulat
for x in(-1.0,1.0):
    G.box('pot',(x-.17,0,Z+.25),(x+.17,.40,Z+.59),skip='d'); G.box('pot',(x-.19,.36,Z+.23),(x+.19,.41,Z+.61))
    G.lathe('semak',[(0,-.26),(.12,-.235),(.21,-.16),(.262,-.04),(.262,.05),(.21,.17),(.12,.24),(0,.265)],(x,.66,Z+.42),28)
# bangku kayu di bawah jendela kiri
for i in range(4): G.box('kayu',(-3.3,.43,Z+.34+i*.095),(-1.65,.46,Z+.42+i*.095))
for x in(-3.1,-1.9): G.box('besi',(x,0,Z+.36),(x+.03,.43,Z+.39)); G.box('besi',(x,0,Z+.66),(x+.03,.43,Z+.69)); G.box('besi',(x,.40,Z+.36),(x+.03,.43,Z+.69))
# pohon jalan
tx_,tz=-2.35,-1.55; tube([(tx_,0,tz),(tx_+.02,.8,tz),(tx_-.03,1.7,tz-.02),(tx_+.06,2.6,tz+.04),(tx_+.02,3.6,tz)],.085,'kulitk',18); G.box('besi',(tx_-.45,0,tz-.45),(tx_+.45,.012,tz+.45),skip='d')
nplat=len(G.P)
M=dict(batu=mat('batu',tex='batu',rep=1/1.6,rough=.75,bump=.03,col='#e8dfd4'),krem=mat('krem','#c9b89c',.9),cat=mat('cat','#2a463a',.36,spec=.5),kaca_l=mat('kaca_l','#1a1510',.1),kaca_r=mat('kaca_r','#1a1510',.1),kacad=mat('kacad','#e0a765',.1,emit=.55),kayu=mat('kayu',tex='kayu',rep=1/.96,rough=.45,col='#b89a80'),kuningan=mat('kuningan','#c99a45',.25,metal=1),besi=mat('besi','#1c1c1e',.45,metal=.6),pot=mat('pot','#3b3a38',.7),semak=mat('semak','#1f3417',.9),kulitk=mat('kulitk','#6a5a48',.95),daun=mat('daun',tex='daun',alpha=True,rough=.6),daunk=mat('daunk','#3c5a25',.6))
def rough(m,scale,dist,dark): # noda dan relief halus supaya cat dan batu tidak rata
    N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=9; L.new(tc.outputs['Position'],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=dist; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.4; n2.inputs['Detail'].default_value=7; L.new(tc.outputs['Position'],n2.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-dark; mr.inputs[4].default_value=1+dark; L.new(n2.outputs[0],mr.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; c=b.inputs['Base Color'].default_value[:]; mx.inputs[6].default_value=c; L.new(mr.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color'])
rough(M['krem'],38,.012,.16); rough(M['cat'],60,.0012,.10); rough(M['kulitk'],22,.03,.25); rough(M['pot'],50,.004,.12)
# daun pohon (geometri asli di app): ranting menjuntai di kiri atas
T=Geo()
for b in range(22):
    a=r.uniform(0,6.28); root=np.array([tx_+.05,2.5+.95*r.random(),tz]); L=.65+.75*r.random(); d=np.array([math.cos(a)*1.0+.42,.16+.28*r.random(),math.sin(a)*.62]); d/=np.linalg.norm(d); pts=[root+d*L*t+np.array([0,-.62*L*t*t,0]) for t in np.linspace(0,1,7)]
    for i in range(6):
        for k in range(5): p=pts[i]+(pts[i+1]-pts[i])*r.random(); th=r.uniform(0,6.28); dd=np.array([math.cos(th),-.55+.6*r.random(),math.sin(th)]); l=.105*(.8+.5*r.random()); T.leaf('daun',p,dd,(r.uniform(-.7,.7),.5,.9),l,l*.66,int(r.integers(0,2)) if r.random()<.80 else int(r.integers(2,4)),.35)
if __name__=='__main__':
    # bentuk untuk proyeksi: semua bahan jadi satu, kaca dan daun terpisah
    E=Geo(); E.P=list(G.P); E.U=list(G.U); E.F=list(G.F); E.M=[E.mat(G.mats[i] if G.mats[i].startswith('kaca_') else 'plat') for i in G.M]; k=len(E.P); E.P+=T.P; E.U+=T.U; E.F+=[tuple(i+k for i in f) for f in T.F]; E.M+=[E.mat('daun')]*len(T.F)
    if 'gambar' not in sys.argv:
        for n in E.mats: M.setdefault(n,mat(n))
        o=E.obj('kota',M,smooth=('daun',)); w=[W1-W0,H1-H0,1.35]; export(o,'kota',None,dict(cam=CAM,win=dict(kaca_l=dict(box=w,who=[.82,2.05,0,2]),kaca_r=dict(box=w,who=[.80,2.08,3,1]))))
    else:
        o=G.obj('butik',M,smooth=('kuningan','semak','kulitk','besi')); S_=Geo()
        for x in(-1.0,1.0):
            for i in range(1500): v=r.standard_normal(3); v/=np.linalg.norm(v); p=np.array([x,.66,Z+.42])+v*.255*(.93+.12*r.random()); t=np.cross(v,r.standard_normal(3)); t/=np.linalg.norm(t); S_.leaf('daunk',p,t+v*.45,v,.045,.030,0,.1)
        S_.obj('semak',M); lt=T.obj('daun',M,smooth=('daun',)); lt.visible_camera=False
        # tulisan YMD dari huruf Archivo
        from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont as inst; f=TTFont(f'{SITE}/lib/archivo.woff2'); f=inst(f,{'wght':620,'wdth':118}); f.flavor=None; f.save(f'{WORK}/a.ttf'); c=bpy.data.curves.new('n','FONT'); c.body='YMD'; c.font=bpy.data.fonts.load(f'{WORK}/a.ttf'); c.size=.40; c.extrude=.012; c.bevel_depth=.003; c.align_x='CENTER'; c.space_character=1.35; c.materials.append(M['kuningan']); q=bpy.data.objects.new('n',c); s.collection.objects.link(q); q.location=C((0,2.985,Z+.125)); q.rotation_euler=(math.pi/2,0,0)
        world('#b4c8e4',1.15); sun=bpy.data.lights.new('m','SUN'); sun.energy=4.8; sun.angle=.03; sun.color=lin('#ffdcae'); so=bpy.data.objects.new('m',sun); s.collection.objects.link(so); from mathutils import Vector; so.rotation_euler=Vector(C((.62,-.50,-.62))).to_track_quat('-Z','Y').to_euler()
        for x in(-2.5,0,2.5): area((x,3.69,Z+.54),(x,2.9,Z+.12),.16,7,'#ffcf94')
        for a in(-1,1): area((a*(W0+W1)/2,1.7,Z+.02),(a*(W0+W1)/2,.2,Z+2.2),2.4,14,'#ffd9a6',1.4)
        k='kecil' in sys.argv; camera(CAM['p'],CAM['t'],CAM['fov'],960 if k else CAM['w'],540 if k else CAM['h']); shot(f'{WORK}/kota.png',24 if k else 88); im=Image.open(f'{WORK}/kota.png').convert('RGB'); (k or im.save(f'{S3}kota.webp',quality=82,method=6))
