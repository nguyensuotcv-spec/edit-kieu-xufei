"""Mỗi khoảng lặng: tìm cặp khung giống nhau nhất để siết mà không thấy giật hình."""
import subprocess,json,sys,numpy as np,truc_nhanh as T
from concurrent.futures import ThreadPoolExecutor as E
d=T.d;f=T.f30
def lay(clip,a,n):
    b=subprocess.run([d.KHO+'doan',clip,'%.3f'%a,'%.3f'%n,'90','160'],capture_output=True).stdout;z=90*160*4;k=len(b)//z
    return np.frombuffer(b[:k*z],'uint8').reshape(k,160,90,4)[...,:3].astype(float)
def mot(q):
    a,b=q;c=next((c for c in d.sd.k['canh'] if 'clip' in c and c['t']<=a and b<=c['den']),None)
    if not c:return (a,b,None)
    X=lay(c['clip'],c['loi']+a-c['t'],b-a);k=len(X);r=[]
    for i in range(0,k):
        for j in range(i+5,k):r.append((np.abs(X[i][40:]-X[j][40:]).mean(),j-i,i,j))
    nen=np.median([np.abs(X[i][40:]-X[i+1][40:]).mean() for i in range(k-1)]) if k>1 else 0
    return a,b,c['clip'][-8:],round(nen,2),k,[max((x for x in r if x[0]<g),key=lambda x:x[1],default=None) for g in(1.5,2.2,3)]
if __name__=='__main__':
    def tot(q):
        a,b=q;c=next((c for c in d.sd.k['canh'] if 'clip' in c and c['t']<=a and b<=c['den']),None)
        if not c:return None
        X=lay(c['clip'],c['loi']+a-c['t'],b-a);k=len(X);r=[(j-i,-np.abs(X[i][40:]-X[j][40:]).mean(),i,j) for i in range(2,k) for j in range(i+3,k-1)];r=[x for x in r if x[1]>-2.3]
        return None if not r else (lambda x:[a+x[2]/30,a+x[3]/30])(max(r))
    L=[(a,b) for a,b in T.LANG if b-a>.2 and a<65];o=[x for x in E(4).map(tot,L) if x];json.dump(o,open('siet_em.json','w'));print(len(o),'chỗ siết êm, bớt %.2f giây'%sum(b-a for a,b in o))
