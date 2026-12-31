"""Trục giờ của bản nhịp nhanh: khớp giờ từng chữ theo sóng giọng, siết khoảng lặng, chèn đoạn mở màn AVES. Giờ trong mã dựng gọi theo giờ chữ gốc: n(1.41)."""
import json,os,wave,numpy as np,dung_xufei as d
G=d.sd.G;f30=d.f30;v=d.xf.doc_wav(d.KHO+'giong7.wav').astype(float)
_e=20*np.log10(np.sqrt((v[:len(v)//441*441].reshape(-1,441)**2).mean(1))/32768+1e-6);_q=_e<-41.8
LANG=[];i=0
while i<len(_q):
    if _q[i]:
        j=i
        while j<len(_q) and _q[j]:j+=1
        if j-i>=20:LANG.append((i/100,j/100))
        i=j
    else:i+=1
if LANG[0][0]<.05:LANG=LANG[1:]
CHU=json.load(open(G+'loi_tung_chu.json'));DOAN=[];a=.14
for x,y in LANG:DOAN.append((a,x));a=y
# gán chữ vào đoạn tiếng: chữ kéo dài qua khoảng lặng thì thuộc đoạn nào nghe được nhiều hơn
nhom=[[] for _ in DOAN]
for w,s,e in CHU:
    diem=[max(0,min(e,b)-max(s,a))-(max(0,a-s) if s<a and s<a-.45 else 0) for a,b in DOAN];k=int(np.argmax(diem)) if max(diem)>.02 else int(np.argmin([min(abs(s-b),abs(e-a)) for a,b in DOAN]));k=max(k,max([i for i,g in enumerate(nhom) if g],default=0));nhom[k].append((w,s,e))
GIO={}
for g,(a,b) in zip(nhom,DOAN):
    if not g:continue
    st=[len(w.split()) if not w.strip().startswith('Ave') and not w.strip().startswith('Alv') else 2 for w,_,_ in g];c=np.cumsum([0]+st)/sum(st);s0=g[0][1];s1=max(g[-1][2],s0+.1)
    for j,(w,s,e) in enumerate(g):
        t=.5*(a+c[j]*(b-a))+.5*(a+(s-s0)/(s1-s0)*(b-a));i=int(t*100);w0=_e[max(0,i-9):i+10]                 # dính vào chỗ tiếng bật lên gần nhất
        if j and len(w0)>4:r=w0[3:]-w0[:-3]-np.abs(np.arange(len(w0)-3)-7)*.35;t=(max(0,i-9)+int(np.argmax(r))+1)/100
        GIO[round(s,2)]=(w.strip(),a if j==0 else t)
for _s,_d in((3.48,.06),(54.72,.08)):GIO[_s]=(GIO[_s][0],GIO[_s][1]+_d)      # đo lại bằng soat_nhip.py
def cu(s):return GIO[min(GIO,key=lambda x:abs(x-s))][1]
# ---------- khung người: (tỉ lệ, dịch x, dịch y) ----------
KH={'G':(1.001,0,0)}                       # khung hình giữ đúng bản gốc, không dời người
MO=0                                           # đoạn mở màn AVES không lời
FR=[(t,'G') for t in (0,1.41,2.04,3.75,5.88,8.40,9.66,12.36,14.49,17.82,19.95,21.78,24.51,26.70,27.78,30.60,32.19,33.93,35.70,37.92,41.04,43.20,44.37,47.52,49.47,53.25,55.38,56.37,58.17,59.85,62.88,64.59)]      # mốc đổi ý, để tính giờ chữ và ảnh
fr=[((0 if t==0 else cu(t)-.05),k) for t,k in FR]
_noi=[c['t'] for c in d.sd.k['canh'] if 'clip' in c]
bo=sorted([(a+(.34 if 35.3<a<35.7 else .08),b-.06 if 35.3<a<35.7 else b-.08) for a,b in LANG if b-a>.2 and a<65 and any(a<=x<=b for x in _noi)]+[tuple(x) for x in json.load(open(G+'siet_em.json'))])      # chỗ nối cảnh sẵn có, và chỗ hai khung giống nhau nên không thấy giật
HETCU=f30(d.HET-.12);CHEN=f30(cu(3.75)-.07)
giu=[];p=0
for a,b in bo:giu.append((p,f30(a)));p=f30(b)
giu.append((p,HETCU))
MANH=[];t=0
for c in d.sd.k['canh']:
    if 'clip' not in c:continue
    for a,b in giu:
        a,b=max(a,f30(c['t'])),min(b,f30(c['den']))
        if b-a<.02:continue
        moc=[a]+sorted(f30(x) for x,_ in fr if a+.1<x<b-.1)+[b]
        for x,y in zip(moc,moc[1:]):MANH.append(dict(cu0=x,cu1=y,clip=c['clip'],loi=c['loi']+x-c['t'],khung=[k for q,k in fr if q<=x+.12][-1]))
K=[];xong=False
for m in MANH:
    if MO and not xong and m['cu0']>=CHEN-.1:K.append(dict(t=t,den=f30(t+MO),clip=K[-1]['clip'],loi=K[0]['loi'],khung='G',cam=1));t=f30(t+MO);xong=True
    L=m['cu1']-m['cu0'];K.append(dict(m,t=t,den=f30(t+L)));t=f30(t+L)
HET=t;CUOI=f30(HET+2.6)
def M(x):
    for m in K:
        if 'cu0' in m and x<m['cu1']-1e-6:return m['t']+max(0,x-m['cu0'])
    return HET
n=lambda s:M(cu(s))
def dau(s):x=n(s);return max(m['t'] for m in K if m['t']<=x+.02)       # đầu mảnh chứa chữ này
def giong():
    o=np.zeros(int(CUOI*44100)+1)
    for m in K:
        if 'cu0' in m:x=v[int(m['cu0']*44100):int(m['cu1']*44100)];i=int(m['t']*44100);o[i:i+len(x)]+=x
    w=wave.open(d.KHO+'giong_zoom.wav','wb');w.setparams((1,2,44100,0,'NONE',''));w.writeframes(o.clip(-32768,32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    for g,(a,b) in zip(nhom,DOAN):print('%.2f-%.2f'%(a,b),' '.join('%s@%.2f>%.2f'%(w.strip(),s,GIO[round(s,2)][1]) for w,s,_ in g))
    print('mảnh',len(K),'HET %.2f'%HET,'cũ %.2f'%d.HET);print(' '.join('%.2f%s'%(m['t'],m['khung']) for m in K))
