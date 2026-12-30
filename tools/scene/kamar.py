"""Kamar pas: lantai kayu, tirai linen, dinding bilah kayu, karpet, pouf, tanaman. Cahaya jendela kiri + lampu hangat dipanggang"""
from common import *
r=np.random.default_rng(2); s=reset(48); G=Geo(); X=4.4; Z0=-2.5; Z1=6.6; Y=3.3
G.quad('kayu',(-X,0,Z1),(X,0,Z1),(X,0,Z0),(-X,0,Z0),div=(4,3))
k=len(G.U)-20
for i in range(k,len(G.U)): u,v=G.U[i]; G.U[i]=((u-v)*.7071,(u+v)*.7071) # papan 45 derajat
G.quad('dinding',(-X,0,Z0),(X,0,Z0),(X,Y,Z0),(-X,Y,Z0),div=(4,2)); G.quad('langit',(-X,Y,Z0),(X,Y,Z0),(X,Y,Z1),(-X,Y,Z1)); G.quad('depan',(X,0,Z1),(-X,0,Z1),(-X,Y,Z1),(X,Y,Z1)); G.quad('sisi',(X,0,Z0),(X,0,Z1),(X,Y,Z1),(X,Y,Z0))
# dinding kiri dengan jendela tinggi
w0,w1,h0,h1=-1.7,.9,.55,2.75
for a in(((-X,0,Z1),(-X,0,Z0),(-X,h0,Z0),(-X,h0,Z1)),((-X,h1,Z1),(-X,h1,Z0),(-X,Y,Z0),(-X,Y,Z1)),((-X,h0,w0),(-X,h0,Z0),(-X,h1,Z0),(-X,h1,w0)),((-X,h0,Z1),(-X,h0,w1),(-X,h1,w1),(-X,h1,Z1))): G.quad('sisi',*a)
for z in(w0,(w0+w1)/2-.02,w1-.04): G.box('putih',(-X-.06,h0,z),(-X+.03,h1,z+.04))
for y in(h0,(h0+h1)/2,h1-.04): G.box('putih',(-X-.06,y,w0),(-X+.03,y+.04,w1))
# bilah kayu tegak di sisi kanan dinding belakang
for i in range(38): x=.55+i*.085; G.box('bilah',(x,0,Z0),(x+.045,Y,Z0+.045),skip='bd')
G.box('putih',(-X,0,Z0),(.52,.12,Z0+.022),skip='bd')
# bilik: rel kuningan + tirai linen
def curtain(x0,x1,z,phase,n):
    def f(u,v): a=u*n*2*math.pi+phase; amp=.050*(.55+.45*v**.5)*(1+.25*math.sin(u*9+phase)); return(x0+(x1-x0)*u+.016*math.sin(a*2),.03+2.47*(1-v),z+amp*math.sin(a)+.018*math.sin(a*.5+v*3)*v)
    G.sheet('linen',lambda u,v:f(u,1-v),n*14,10,((x1-x0)*1.7,2.47))
curtain(-3.15,-1.35,-1.78,.4,13); curtain(-3.95,-3.35,-1.80,1.3,7)
def rod(p,q,rad,m,n=14):
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; a=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a); G.sheet(m,lambda u,v:p+d*L*v+rad*(a*math.cos(-u*2*math.pi)+b*math.sin(-u*2*math.pi)),n,1,(.1,L))
rod((-4.38,2.56,-1.79),(-.98,2.56,-1.79),.014,'kuningan'); rod((-1.0,2.56,-1.79),(-1.0,2.56,Z0),.012,'kuningan')
for x in np.linspace(-3.12,-1.38,14): G.lathe('kuningan',[(.020,-.006),(.024,0),(.020,.006)],(x,2.56,-1.79),12)
# pouf beludru dan tumpukan rajut
G.lathe('beludru',[(0,.0),(.27,0),(.30,.03),(.315,.12),(.315,.30),(.295,.385),(.24,.42),(.12,.435),(0,.438)],(-1.62,0,-1.02),48)
for i,(c,h) in enumerate((('rajut1',.055),('rajut2',.05),('rajut1',.045))):
    y=.434+[0,.056,.107][i]; a=.12*(i-1); k0=len(G.P); w,d=.17-.008*i,.13-.006*i; rr=h/2
    def f(u,v,w=w,d=d,h=h,y=y,rr=rr):
        th=(v-.5)*math.pi; cx=math.cos(u*2*math.pi); cz=math.sin(u*2*math.pi); e=.38; sx=abs(cx)**e*(1 if cx>=0 else -1); sz=abs(cz)**e*(1 if cz>=0 else -1); q=math.cos(th)**.45; return(-1.62+sx*(w-rr+rr*q) if q>.02 else -1.62+sx*(w-rr)*(1),y+rr+rr*math.sin(th),-1.02-sz*(d-rr+rr*q))
    G.sheet(c,f,40,10,(1.2,.2)); G.quad(c,*[(-1.62+a_*(w-rr)*.93,y+h,-1.02+b_*(d-rr)*.93) for a_,b_ in((-1,1),(1,1),(1,-1),(-1,-1))]); G.spin(k0,a,(-1.62,-1.02))
# karpet bundar
n=72; k=len(G.P); mi=G.mat('karpet')
prof=[(0,.022),(.35,.022),(.70,.022),(1.00,.022),(1.03,.016),(1.04,.0)]
for j,(rad,y) in enumerate(prof):
    for i in range(n+1): a=i/n*2*math.pi; G.P.append((.0+rad*1.12*math.cos(a),y,-.05-rad*.88*math.sin(a))); G.U.append((rad*1.12*math.cos(a)+3,rad*.88*math.sin(a)+3))
for j in range(len(prof)-1):
    for i in range(n): q=k+j*(n+1)+i; G.F.append((q,q+n+1,q+n+2,q+1)); G.M.append(mi)
# tanaman: pot + batang + daun alpha cutout
px,pz=-.66,-1.98; G.lathe('pot',[(0,0),(.15,0),(.165,.02),(.20,.33),(.205,.36),(.185,.36),(.175,.31),(0,.31)],(px,0,pz),40)
for b in range(5):
    a=b*1.35+.3; L=.95+.32*r.random(); base=np.array([px+.04*math.cos(a),.31,pz+.04*math.sin(a)]); tilt=.16+.14*r.random(); top=lambda t,a=a,L=L,tilt=tilt,base=base:base+np.array([math.cos(a)*tilt*L*t**1.5,L*t,math.sin(a)*tilt*L*t**1.5])
    P=[top(t) for t in np.linspace(0,1,6)]
    for i in range(5): rod(P[i],P[i+1],.011-.0014*i,'batang',7)
    for j in range(20):
        t=.18+.82*j/19; p=top(t); th=j*2.4+a; el=.25+.75*t; d=(math.cos(th),el*.9-.1,math.sin(th)); l=.33*(1-.30*t)*(.85+.3*r.random()); G.leaf('daun',p,d,(r.uniform(-.6,.6),.55,.9),l,l*.78,int(r.integers(0,2)),.55)
# lampu dinding kecil + rak di dinding depan (hanya terlihat di cermin)
G.lathe('lampu',[(.0,-.11),(.055,-.105),(.068,-.06),(.068,.06),(.055,.105),(0,.11)],(-.10,1.96,Z0+.13),28); G.lathe('kuningan',[(0,0),(.05,0),(.05,.012),(0,.012)],(-.10,1.835,Z0+.13),20)
for y in(.45,.95,1.45,1.95): G.box('bilah',(-2.4,y,Z1-.34),(-.4,y+.035,Z1),skip='f')
cs=['rajut1','rajut2','beludru','linen']
for y in(.485,.985,1.485):
    x=-2.3
    while x<-.7: w=.16+.18*r.random(); h=.14+.2*r.random(); G.box(cs[int(r.integers(0,4))],(x,y,Z1-.30),(x+w,y+h,Z1-.03),skip='fd'); x+=w+.05+.08*r.random()
G.box('bilah',(.7,0,Z1-.05),(1.65,2.2,Z1),skip='f')
M=dict(kayu=mat('kayu',tex='kayu',rep=1/.96,rough=.45,col='#e6e0da'),dinding=mat('dinding','#e6dccd'),langit=mat('langit','#efeae2'),depan=mat('depan','#d9cdbd'),sisi=mat('sisi','#e6dccd'),putih=mat('putih','#efeae2',.5),bilah=mat('bilah','#a27a56',.55),linen=mat('linen','#cbbca6',.95),kuningan=mat('kuningan','#c29a52',.3,metal=0),beludru=mat('beludru','#8c4a38',.95),rajut1=mat('rajut1','#d9cbb6',.95),rajut2=mat('rajut2','#6e7a66',.95),karpet=mat('karpet','#cfc2ae',1.),pot=mat('pot','#ded6ca',.7),batang=mat('batang','#5a4632',.9),daun=mat('daun',tex='daun',alpha=True,rough=.6),lampu=mat('lampu','#ffe3c0',emit=6))
o=G.obj('kamar',M,smooth=('linen','kuningan','beludru','rajut1','rajut2','karpet','pot','batang','lampu','daun'))
world('#cfe0ff',.0); area((-X-.5,1.75,-.4),(0,.9,-.4),2.5,300,'#f4f6ff',2.1); area((-1.3,Y-.05,-1.9),(-1.3,0,-2.2),2.6,13,'#ffe6cb',.12); area((2.0,Y-.05,-2.1),(2.0,0,-2.42),2.6,30,'#ffe0bd',.12); area((0,Y-.03,1.6),(0,0,.9),2.6,175,'#fbf8f4',2.6)
sun=bpy.data.lights.new('m','SUN'); sun.energy=2.4; sun.angle=.02; sun.color=lin('#fff0da'); so=bpy.data.objects.new('m',sun); s.collection.objects.link(so); from mathutils import Vector; so.rotation_euler=Vector(C((.80,-.52,-.30))).to_track_quat('-Z','Y').to_euler()
if 'lihat' in sys.argv: camera((0,1.25,9.4),(0,1.0,0),17,1280,720); bpy.data.meshes; [setattr(o_,'hide_render',False) for o_ in bpy.data.objects]; G2=None; s.camera.data.clip_start=6.5; shot('/tmp/kamar.png' if False else f'{WORK}/kamar.png',48)
else: a=bake(o,2048,int(sys.argv[1]) if len(sys.argv)>1 else 96); np.save(f'{WORK}/kamar_lm.npy',a); export(o,'kamar',a)
