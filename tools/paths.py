"""Letak berkas untuk semua skrip pembuat model.
FR_REF  : folder sumber (makehuman/, rb/fbx/), bawaan <repo>/.ref
FR_WORK : folder hasil antara, bawaan <repo>/.work"""
import os,sys
TOOLS=os.path.dirname(os.path.abspath(__file__)); SITE=os.path.dirname(TOOLS)
REF=os.path.abspath(os.environ.get('FR_REF',SITE+'/.ref')); WORK=os.path.abspath(os.environ.get('FR_WORK',SITE+'/.work'))
os.makedirs(WORK,exist_ok=True)
for p in(TOOLS+'/pipe',TOOLS+'/head'):
    if p not in sys.path: sys.path.append(p)
