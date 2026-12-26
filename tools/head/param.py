"""Peta tekstur kepala tanpa lipatan: kulit wajah utuh di tengah, sayatan hanya di garis tengah belakang"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from paths import TOOLS,SITE,REF,WORK
from fit import *
import pickle,heapq
def patch(g):
    p=pickle.load(open(f'uvmh_{g}.pkl','rb')); d,G=body(g); V=d['pos'].astype(float); F=d['idx'][:len(p['FT'])]; U=p['UV'][p['FT']]; f=d['m']['face']; ey=np.array(f['eyes'][0]); cut=ey[1]-(.225 if g=='m' else .215)
    c=V[F].mean(1); uc=U.mean(1); mouth=(uc[:,0]>.75)&(uc[:,1]<.15); k=(c[:,1]>cut)&(np.abs(c[:,0])<.115)&~mouth; T=F[k]
    # hanya komponen terbesar & bertopologi cakram
    while True:
        n=len(V); A=sp.coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(n,n)); l=sp.csgraph.connected_components(A,False)[1]; b=np.bincount(l[T[:,0]]).argmax(); T=T[l[T[:,0]]==b]
        e={}
        for t in T:
            for a,b_ in((0,1),(1,2),(2,0)): e.setdefault(tuple(sorted((t[a],t[b_]))),[]).append(1)
        deg=np.bincount(np.array([x for ed,l_ in e.items() if len(l_)==1 for x in ed]),minlength=n); be={ed for ed,l_ in e.items() if len(l_)==1}
        bad=np.array([sum(tuple(sorted((t[a],t[b_]))) in be for a,b_ in((0,1),(1,2),(2,0)))>=2 or (deg[t]>2).any() or ((deg[t]>0).all() and V[t][:,1].mean()<ey[1]-.12) for t in T])
        if not bad.any(): break
        T=T[~bad]
    # sayatan: puncak belakang kepala -> leher belakang, menyusuri x~0
    adj={}
    for (a,b_),l_ in e.items(): w=np.linalg.norm(V[a]-V[b_])*(1+400*(abs(V[a,0])+abs(V[b_,0])))+(9 if min(V[a,2],V[b_,2])>ey[2]-.09 else 0); adj.setdefault(a,[]).append((b_,w)); adj.setdefault(b_,[]).append((a,w))
    u=np.unique(T); st=u[np.argmin(np.linalg.norm(V[u]-[0,f['top']-.012,ey[2]-.135],axis=1))]; bdv=set(x for ed,l_ in e.items() if len(l_)==1 for x in ed); cand=[x for x in bdv if abs(V[x,0])<.004 and V[x,2]<ey[2]-.10]; en=min(cand,key=lambda x:V[x,1]); 
    D={st:0};pr={};q=[(0,st)]
    while q:
        dd,x=heapq.heappop(q)
        if x==en: break
        if dd>D[x]: continue
        for y,w in adj[x]:
            if dd+w<D.get(y,1e9): D[y]=dd+w; pr[y]=x; heapq.heappush(q,(dd+w,y))
    path=[en]
    while path[-1]!=st: path.append(pr[path[-1]])
    path=path[::-1]; print(g,'sayatan',len(path),V[path[0]].round(3),V[path[-1]].round(3),np.abs(V[path][:,0]).max().round(4))
    # duplikat titik sayatan utk sisi x<0
    ps=set(path[1:]); dup={}; newv=[]; T=T.copy()
    for i,t in enumerate(T):
        if V[t].mean(0)[0]<0:
            for j in range(3):
                if t[j] in ps:
                    if t[j] not in dup: dup[t[j]]=len(V)+len(newv); newv.append(t[j])
                    T[i,j]=dup[t[j]]
    V2=np.r_[V,V[newv]]; fi=np.where(k)[0]
    return d,V2,T,np.array(newv),ey,f
if __name__=='__main__':
    import igl
    for g in 'mf':
        d,V,T,nv,ey,f=patch(g); u,inv=np.unique(T,return_inverse=True); X=V[u]; F=inv.reshape(-1,3); print('euler',len(u)-len(np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0))+len(F))
        pickle.dump(dict(u=u,F=F,X=X,T=T,nv=nv),open(f'patch_{g}.pkl','wb'))
