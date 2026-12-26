"""Ambil hanya avatar yang dipakai dari klon Microsoft Rocketbox (FR_REF/rb/r) ke FR_REF/rb/fbx"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import REF
import subprocess
R=f'{REF}/rb/r'; O=f'{REF}/rb/fbx/'; os.makedirs(O,exist_ok=True)
L=subprocess.run(['git','ls-tree','-r','--name-only','HEAD','Assets/Avatars/Adults/'],cwd=R,capture_output=True,text=True).stdout.split('\n')
for G,ids in(('Male',['02','07','08','09','10','12','15']),('Female',['01','02','03','05','08','10','11'])):
    for i in ids:
        for f in L:
            if f'/{G}_Adult_{i}/' in f and (f.endswith(f'{G}_Adult_{i}.fbx') or ('/Textures/' in f and any(k in f for k in('head_','body_color','opacity')))):
                p=O+f'{G}_{i}_'+f.split('/')[-1]
                if not os.path.exists(p): open(p,'wb').write(subprocess.run(['git','show','HEAD:'+f],cwd=R,capture_output=True).stdout)
L=subprocess.run(['git','ls-tree','-r','--name-only','HEAD','Assets/Avatars/'],cwd=R,capture_output=True,text=True).stdout.split('\n')
for G in('Medical_Female_01','Business_Female_04','Female_Adult_07'):
    for f in L:
        if f'/{G}/' in f and (f.endswith(f'{G}.fbx') or ('/Textures/' in f and any(k in f for k in('head_','body_color','opacity')))):
            p=O+f'{G}_'+f.split('/')[-1]
            if not os.path.exists(p): open(p,'wb').write(subprocess.run(['git','show','HEAD:'+f],cwd=R,capture_output=True).stdout)
            print(p,os.path.getsize(p))
