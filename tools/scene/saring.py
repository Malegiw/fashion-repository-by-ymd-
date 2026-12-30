"""Menyaring derau peta cahaya: rata-rata di permukaan yang rata, tepi bayangan dipertahankan. python3 saring.py kamar 2 .05"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import SITE,WORK
import cv2,json,numpy as np
from PIL import Image
n,it,sg=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); a=np.load(f'{WORK}/{n}_lm.npy').astype(np.float32); mx=json.load(open(f'{SITE}/s/{n}.json'))['mx']; e=np.clip(a/mx,0,1)**(1/2.2); m=(a.sum(2)>0).astype(np.float32)
sp=cv2.medianBlur(e,3); e=np.where(np.abs(e-sp).max(2,keepdims=True)>sg*1.6,sp,e) # bintik tunggal
for k in range(it): e=cv2.bilateralFilter(e,13,sg/(k+1)**.5,4.5)
r=np.random.default_rng(0); Image.fromarray(np.clip(e*255+(r.random(e.shape)-.5)*.6+.5,0,255).astype(np.uint8)[::-1]).save(f'{SITE}/s/{n}_lm.webp',quality=88,method=6); print(n,os.path.getsize(f'{SITE}/s/{n}_lm.webp')//1024,'KB')
