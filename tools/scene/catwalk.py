"""Aula catwalk: lantai hitam, garis lampu, bangku penonton bertingkat, rangka lampu berulang tiap 4,8 m, portal terang di ujung"""
from common import *
s=reset(48); G=Geo(); L=4.8; W=7.2; Y=5.6; Z0=-9.6; Z1=12.0
def sub(m,x0,x1,y): G.quad(m,(x0,y,Z1),(x1,y,Z1),(x1,y,Z0),(x0,y,Z0),div=(1,6))
sub('panggung',-1.32,1.32,0); sub('lantai',-W,-1.38,-.02); sub('lantai',1.38,W,-.02)
for x in(-1.35,1.35): G.box('garis',(x-.028,-.02,Z0),(x+.028,.006,Z1),skip='bd')
G.quad('dinding',(-W,-.02,Z0),(W,-.02,Z0),(W,Y,Z0),(-W,Y,Z0),div=(4,2)); G.quad('dinding',(W,-.02,Z1),(-W,-.02,Z1),(-W,Y,Z1),(W,Y,Z1)); G.quad('dinding',(-W,-.02,Z1),(-W,-.02,Z0),(-W,Y,Z0),(-W,Y,Z1),div=(6,2)); G.quad('dinding',(W,-.02,Z0),(W,-.02,Z1),(W,Y,Z1),(W,Y,Z0),div=(6,2)); G.quad('dinding',(-W,Y,Z0),(W,Y,Z0),(W,Y,Z1),(-W,Y,Z1))
# portal di ujung: bidang terang dengan bingkai tebal
G.quad('portal',(-1.15,0,Z0+.10),(1.15,0,Z0+.10),(1.15,3.5,Z0+.10),(-1.15,3.5,Z0+.10))
for a,b in(((-1.5,0),(-1.15,3.85)),((1.15,0),(1.5,3.85)),((-1.15,3.5),(1.15,3.85))): G.box('dinding',(a[0],a[1],Z0),(b[0],b[1],Z0+.5),skip='bd')
for x in(-2.35,2.35): G.box('garis',(x-.03,.1,Z0+.02),(x+.03,3.75,Z0+.06),skip='b')
# modul berulang
NM=round((Z1-Z0)/L)
def modul(z,g):
    for sd in(-1,1):
        for r in range(3): x0=1.86+r*.78; a,b=sorted((sd*x0,sd*(x0+.56))); g.box('bangku',(a,-.02+0,z-L/2+.12),(b,.40+r*.26,z+L/2-.12),skip='d')
    for dz in(-L/4,L/4): # panel lampu + rangka
        g.box('lampu',(-1.7,4.52,z+dz-.13),(1.7,4.56,z+dz+.13)); g.box('rangka',(-1.78,4.56,z+dz-.18),(1.78,4.68,z+dz+.18))
    for x in(-2.5,2.5):
        g.box('rangka',(x-.05,4.70,z-L/2),(x+.05,4.80,z+L/2),skip='bf'); 
        for k in range(4): zz=z-L/2+(k+.5)*L/4; g.box('rangka',(x-.09,4.42,zz-.09),(x+.09,4.68,zz+.09)); g.box('lampu',(x-.06,4.405,zz-.06),(x+.06,4.415,zz+.06))
modul(0,G); H=Geo(); [modul(z,H) for z in np.arange(Z0+L/2,Z1,L) if abs(z)>.1]
M=dict(lantai=mat('lantai','#3a3b41',.5),panggung=mat('panggung','#6b6c73',.4),garis=mat('garis','#eaf0ff',emit=7),dinding=mat('dinding','#2c2c33',.9),portal=mat('portal','#e9edf8',emit=3.2),bangku=mat('bangku','#d9d9de',.7),lampu=mat('lampu','#f4f6ff',emit=16),rangka=mat('rangka','#3a3a42',.6))
o=G.obj('catwalk',M); h=H.obj('salin',M); world('#20222c',.10)
if 'lihat' in sys.argv: camera((0,1.36,9.4),(0,.95,0),17,960,540); shot(f'{WORK}/catwalk.png',32)
else: a=bake(o,1024,int(sys.argv[1]) if len(sys.argv)>1 else 160); export(o,'catwalk',a,dict(len=L),q=90,mx=3.)
