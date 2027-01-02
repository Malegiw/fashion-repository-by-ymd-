import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
import json,gzip,base64,struct,numpy as np
def load(name,root=f'{SITE}/m/'):
    if name.startswith('body_'): root=f'{TOOLS}/pola/'   # badan jahit, hanya untuk pembuat pola
    b=gzip.decompress(base64.b64decode(json.load(open(root+name+'.json'))['z'])); hl=struct.unpack('<I',b[:4])[0]; m=json.loads(b[4:4+hl]); o=4+hl
    def rd(n,c,dt):
        nonlocal o; s=np.dtype(dt).itemsize; t=n*c; x=np.frombuffer(b,np.uint8,t*s,o).reshape(s,t); o+=t*s; r=x.T.copy().reshape(-1).view(dt).reshape(c,n); return np.cumsum(r.astype(np.int64),1).astype(dt).T
    n=m['n']; d=dict(m=m,pos=rd(n,3,'<i2')/16000.,nor=rd(n,3,'i1')/127.,uv=rd(n,2,'<u2')/65535.,uv2=rd(n,2,'<u2')/16000.,sn=rd(n,3,'<i2')/16000.,si=rd(n,4,'u1'),sw=rd(n,4,'u1')/255.,idx=rd(m['f']*3,1,'<i4').reshape(-1,3)); return d
