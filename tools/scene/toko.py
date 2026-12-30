"""Ruang pajang butik untuk interior parallax: lima sisi kotak dirender terpisah lalu disusun jadi satu atlas"""
from common import *
r=np.random.default_rng(3); s=reset(96,8); G=Geo(); W,H,D=2.9,2.0,1.35
# kotak: x 0..W, y 0..H, z 0..-D
G.quad('lantai',(0,0,0),(W,0,0),(W,0,-D),(0,0,-D)); G.quad('langit',(0,H,-D),(W,H,-D),(W,H,0),(0,H,0)); G.quad('belakang',(0,0,-D),(W,0,-D),(W,H,-D),(0,H,-D)); G.quad('sisi',(0,0,0),(0,0,-D),(0,H,-D),(0,H,0)); G.quad('sisi',(W,0,-D),(W,0,0),(W,H,0),(W,H,-D))
# relung lengkung + rak dangkal di dinding belakang
def arch(cx,w,h,z,m):
    n=20; pts=[(cx-w/2,0)]+[(cx-w/2*math.cos(a),h+w/2*math.sin(a)) for a in np.linspace(0,math.pi,n)]+[(cx+w/2,0)]; k=len(G.P); G.P.append((cx,h*.6,z)); G.U.append((0,0))
    for p in pts: G.P.append((p[0],p[1],z)); G.U.append((0,0))
    for i in range(1,len(pts)): G.F.append((k,k+i+1,k+i)); G.M.append(G.mat(m))
    G.F.append((k,k+1,k+len(pts))); G.M.append(G.mat(m))
arch(.62,.80,1.18,-D+.012,'relung'); arch(2.28,.80,1.18,-D+.012,'relung')
for y in(.52,.98,1.44): G.box('kayu',(1.10,y,-D),(1.80,y+.028,-D+.10),skip='b')
cs=['tas1','tas2','tas3']
for y in(.548,1.008,1.468):
    x=1.14
    while x<1.66: w=.11+.09*r.random(); h=.10+.14*r.random(); G.box(cs[int(r.integers(0,3))],(x,y,-D+.01),(x+w,y+h,-D+.085),skip='b'); x+=w+.035+.05*r.random()
M=dict(lantai=mat('lantai',tex='kayu',rep=1/.96,col='#cdb49c',rough=.5),langit=mat('langit','#e8dfd2'),belakang=mat('belakang','#dccfbf'),sisi=mat('sisi','#d6c8b6'),relung=mat('relung','#9c6a55'),kayu=mat('kayu','#7d583a'),tas1=mat('tas1','#e9e0d2'),tas2=mat('tas2','#33453a'),tas3=mat('tas3','#a8552f'))
G.obj('toko',M); world('#ffe9cf',.05)
for x in(.45,1.45,2.45): area((x,H-.03,-.62),(x,0,-.9),.22,15,'#ffecd6')
area((W/2,H*.5,.6),(W/2,.6,-1),2.2,8,'#dfe8f6')
def face(p,to,up,w,h,px,py):
    d=bpy.data.cameras.new('c'); d.type='ORTHO'; d.ortho_scale=max(w,h*px/py); d.sensor_fit='HORIZONTAL'; o=bpy.data.objects.new('c',d); s.collection.objects.link(o); s.camera=o; a,b,u=(np.array(C(q),float) for q in(p,to,up)); f=b-a; f/=np.linalg.norm(f); x=np.cross(f,u); x/=np.linalg.norm(x); y=np.cross(x,f); o.matrix_world=Matrix([[x[0],y[0],-f[0],a[0]],[x[1],y[1],-f[1],a[1]],[x[2],y[2],-f[2],a[2]],[0,0,0,1]]); s.render.resolution_x=px; s.render.resolution_y=py; shot(f'{WORK}/f.png',40); return Image.open(f'{WORK}/f.png').convert('RGB')
at=Image.new('RGB',(2048,1024)); B=face((W/2,H/2,-.05),(W/2,H/2,-2),(0,1,0),W,H,1024,706).resize((1024,1024),Image.LANCZOS); at.paste(B,(0,0))
S1=face((W/2,H/2,-D/2),(0,H/2,-D/2),(0,1,0),D,H,512,758).resize((512,1024),Image.LANCZOS); at.paste(S1.transpose(Image.FLIP_LEFT_RIGHT) if False else S1,(1024,0))
F=face((W/2,H/2,-D/2),(W/2,0,-D/2),(0,0,-1),W,D,512,238).resize((512,512),Image.LANCZOS); L=face((W/2,H/2,-D/2),(W/2,H,-D/2),(0,0,1),W,D,512,238).resize((512,512),Image.LANCZOS)
at.paste(L.transpose(Image.FLIP_TOP_BOTTOM),(1536,0)); at.paste(F,(1536,512)); at.resize((1536,768),Image.LANCZOS).save(f'{S3}toko.webp',quality=84,method=6); at.save(f'{WORK}/toko.png')
