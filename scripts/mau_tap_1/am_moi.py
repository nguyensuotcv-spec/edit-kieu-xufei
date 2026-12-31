"""Nhạc nền và tiếng động tự tổng hợp hoàn toàn bằng công thức (không dùng mẫu thu, không dùng bài của ai).
  python3 am_moi.py   ghi am_thanh/*.wav (stereo 44,1 kHz)"""
import os,wave,numpy as np
G=os.path.dirname(os.path.abspath(__file__))+'/am_thanh/';os.makedirs(G,exist_ok=True)
SR=44100;D=68.8667;HET=66.2667;r=np.random.default_rng(11);TT=lambda d:np.arange(int(d*SR))/SR;hz=lambda n:440*2**((n-69)/12)
def ghi(n,x,dinh):
    x=x*dinh/np.abs(x).max();w=wave.open(G+n+'.wav','wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close();return x
def loc(x,k):
    n=len(x);X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(n,1/SR);g=k(f);return np.fft.irfft(X*(g[:,None] if x.ndim>1 else g),n,axis=0)
lp=lambda c,q=4:lambda f:1/np.sqrt(1+(f/c)**q)
hp=lambda c,q=4:lambda f:1/np.sqrt(1+(c/np.maximum(f,1e-3))**q)
def vang(x,d=1.6,toi=5000,g=.3):        # tiếng vang phòng, hai tai khác nhau
    n=int(d*SR);t=TT(d)[:n];ir=r.standard_normal((n,2))*np.exp(-6.9*t/d)[:,None];ir[:int(.012*SR)]=0;ir=loc(ir,lambda f:lp(toi)(f)*hp(250)(f));ir/=np.sqrt((ir**2).sum(0))
    m=len(x)+n;k=2**int(np.ceil(np.log2(m)));return np.pad(x,((0,n),(0,0)))+g*np.fft.irfft(np.fft.rfft(x,k,axis=0)*np.fft.rfft(ir,k,axis=0),k,axis=0)[:m]
def hai(x,pan=0):a=(pan+1)*np.pi/4;return np.stack([x*np.cos(a),x*np.sin(a)],1)
def dat(o,x,t,g=1):
    i=int(round(t*SR));
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(o)-i)];o[i:i+len(x)]+=x*g
# ---------- nhạc: 120 BPM, nốt chủ Đô trưởng, vòng Fmaj9 G6 Em7 Am9, ô nhịp cuối rơi đúng lúc thẻ kết hiện ----------
def nhac():
    N=int((D+3)*SR);b=.5;t0=HET-33*4*b
    lop={k:np.zeros((N,2)) for k in('nen','dan','gay','tram','trong','cao')}
    CH=[([53,57,60,64,67],41),([55,59,62,64,71],43),([52,55,59,62,67],40),([57,60,64,67,71],45)]
    def dan_dien(n,d,v):t=TT(d);e=np.exp(-2.2*t)*np.minimum(1,t/.006);m=1.6*v*np.exp(-5*t);f=hz(n);return (np.sin(2*np.pi*f*t+m*np.sin(2*np.pi*f*t))+.12*np.exp(-9*t)*np.sin(2*np.pi*f*7*t))*e*v*np.minimum(1,(d-t)/.05)
    def gay(n,v):       # dây gảy Karplus Strong, êm
        f=hz(n);p=int(SR/f);q=loc(r.uniform(-1,1,p*4),lp(3200))[:p];q-=q.mean();L=int(1.1*SR);o=np.empty(L);k=0
        while k<L:o[k:k+p]=q[:L-k];q=.996*(.5*q+.5*np.roll(q,1));k+=p
        t=TT(1.1)[:L];return o*v*np.exp(-2.5*t)*np.minimum(1,t/.003)*np.minimum(1,(1.1-t)/.05)
    def nen(n,d):
        t=TT(d);x=0
        for c in(-6,0,7):
            f=hz(n)*2**(c/1200)
            for k in range(1,6):x=x+np.sin(2*np.pi*f*k*t+c+k)/k**1.8
        return x*np.minimum(1,t/.7)*np.minimum(1,(d-t)/.7)
    t=TT(.35);KICK=np.sin(2*np.pi*(46*t+70*(1-np.exp(-38*t))/38))*np.exp(-11*t)*np.minimum(1,t/.002)*np.minimum(1,(.35-t)/.05)
    t=TT(.09);HAT=loc(r.standard_normal(len(t))*np.exp(-55*t)*np.minimum(1,t/.004),hp(7000))
    t=TT(.22);SNAP=loc(r.standard_normal(len(t))*np.exp(-26*t),lambda f:hp(900)(f)*lp(5200)(f))
    keo=np.ones(N)
    MEL=[(0,7),(1.5,5),(2.5,4),(3,2)],[(0,2),(1.5,4),(3,7)],[(0,4),(1,2),(2.5,0)],[(.5,4),(2,7),(3,5)]
    for o in range(-1,33):
        s=t0+o*4*b;c,ba=CH[o%4] if o>=0 else CH[3]
        # lớp theo đoạn: mở mỏng, vào trống khi nói tới chuỗi video, mỗi chủ đề mới nhẹ đi một ô rồi trở lại
        moi=any(abs(s-q)<=1.0 for q in(17.7,27.83,35.83,52.8));trong=False;day=s>=3.9
        for n in c[:4]:dat(lop['nen'],hai(nen(n,4*b+.7),(n%5-2)*.3),s-.1,.05)
        for n in c:
            dat(lop['dan'],hai(dan_dien(n,2.2,.7),(n%7-3)*.12),s+(n%3)*.008,.11)
            if False:dat(lop['dan'],hai(dan_dien(n,1.2,.45),(n%7-3)*.12),s+2.5*b,.08)
        for k in range(8):
            if k in((0,3,6) if o%2 else (0,4)):dat(lop['gay'],hai(gay(c[(k*2+o)%5]+12,.6+.3*(k%4==0)),.45 if k%2 else -.45),s+k*b/2,.11)
        if day:
            for p,d in((0,2.4),):
                t=TT(d*b*1.6);f=hz(ba);x=(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)+.1*np.sin(6*np.pi*f*t))*np.minimum(1,t/.01)*np.exp(-1.6*t)*np.minimum(1,(t[-1]-t)/.06);dat(lop['tram'],hai(x),s+p*b,.12)
        if trong:
            for p in(0,2):
                dat(lop['trong'],hai(KICK),s+p*b,.55);i=int((s+p*b)*SR);z=TT(.28);keo[i:i+len(z)]=np.minimum(keo[i:i+len(z)],1-.35*np.exp(-9*z))
            for p in(1,3):dat(lop['trong'],hai(SNAP,.1),s+p*b,.13)
            for k in range(8):dat(lop['cao'],hai(HAT,.3 if k%2 else -.2),s+k*b/2+(.012 if k%2 else 0),.05 if k%2 else .028)
        if day and (o//4)%2==1:
            for p,n in MEL[o%4]:dat(lop['dan'],hai(dan_dien(72+[0,2,4,5,7,9,11,12][n],1.6,.5),.15),s+p*b,.10)
    t=TT(1.9);dat(lop['tram'],hai(np.sin(2*np.pi*hz(41)*t)*np.minimum(1,t/.01)*np.exp(-1.2*t)*np.minimum(1,(1.9-t)/.1)),HET,.13)
    for n in(53,57,60,64,67,72,76):dat(lop['dan'],hai(dan_dien(n,4.2,.8),(n%7-3)*.12),HET,.17)     # hợp âm chốt ở thẻ kết
    for n in(53,57,60,64,67):dat(lop['nen'],hai(nen(n,2.6),(n%5-2)*.3),HET-.1,.10)     # nền ngân dưới outro
    x=(lop['nen']+lop['dan']+lop['gay'])*keo[:,None];x=vang(x,1.9,4200,.32)[:N]
    x=loc(x,lambda f:hp(110)(f)*(1-.35*np.exp(-(np.log2(np.maximum(f,1)/2000)/.9)**2)))    # chừa dải 1 đến 4 kHz cho giọng
    x+=loc(lop['tram']*keo[:,None]+lop['trong'],lp(9000))+lop['cao'];x=np.tanh(x/np.abs(x).max()*.8)
    T=np.arange(N)/SR;e=np.interp(T,[0,.25,HET-.6,HET,HET+.3,D-.9,D-.03],[0,1,1,1.25,1.25,.9,0]);return (x*e[:,None])[:int(D*SR)]
# ---------- tiếng động ----------
def dai_quet(d,f0,f1,rong,dang):      # tiếng gió có dải tần trượt, vẽ bằng cách cộng các dải nhiễu
    t=TT(d);u=t/d;o=np.zeros((len(t),2));fs=np.geomspace(200,11000,26);c=np.log2(f0)+(np.log2(f1)-np.log2(f0))*u
    for f in fs:
        w=2**.16;q=r.standard_normal((len(t),2));q=loc(q,lambda g:((g>f/w)&(g<f*w))*1.);q/=q.std()+1e-9;o+=q*np.exp(-((np.log2(f)-c)/rong)**2)[:,None]
    return o*dang(u)[:,None]
def tieng():
    k={}
    x=dai_quet(.55,500,3600,.8,lambda u:np.sin(np.pi*u**.75)**2.2);u=np.linspace(-1,1,len(x));x[:,0]*=1-.45*u;x[:,1]*=1+.45*u;k['gio_luot']=vang(x,.5,6000,.12)
    def bup(f):t=TT(.16);return hai(np.sin(2*np.pi*(f*t+f*.55*(1-np.exp(-45*t))/45*1.0))*np.exp(-26*t)*np.minimum(1,t/.002)+.25*np.sin(2*np.pi*f*2*t)*np.exp(-45*t))
    for i,f in enumerate((520,620,780)):k['bup_%d'%(i+1)]=vang(bup(f),.4,6000,.15)
    o=np.zeros((int(.22*SR),2))           # màn trập: hai tiếng tách và một tiếng cơ khí
    for a,g,f in((0,1,3200),(.012,.5,5200),(.075,.8,2300),(.09,.35,4200)):
        t=TT(.05);dat(o,hai(loc(r.standard_normal(len(t))*np.exp(-120*t),lambda q,f=f:hp(f*.5)(q)*lp(f*1.8)(q))+.25*np.sin(2*np.pi*f*.4*t)*np.exp(-150*t)),a,g)
    k['mang_trap']=vang(o,.25,7000,.1)
    def chuong(ns,d,tr):
        o=np.zeros((int((d+.4)*SR),2))
        for i,n in enumerate(ns):t=TT(d);f=hz(n);dat(o,hai((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-6*t)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-12*t))*np.exp(-4.5*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.1),(-.4,.4,0,.2)[i%4]),i*tr,1-.12*i)
        return o
    k['lap_lanh']=vang(chuong((84,88,91,96),1.0,.055),1.1,9000,.5)
    g=dai_quet(.9,700,5200,1.0,lambda u:np.minimum(1,u/.5)**2*np.exp(-np.maximum(0,u-.5)*7));o=np.zeros((int(1.9*SR),2));dat(o,g/np.abs(g).max(),0,.8);dat(o,chuong((79,84,88),1.0,.05),.45,.22);k['sang_chuong']=vang(o,.9,8000,.25)   # đỉnh ở 0,45 giây
    t=TT(1.5);m=np.sin(2*np.pi*(44*t+60*(1-np.exp(-16*t))/16))*np.exp(-3.6*t)*np.minimum(1,t/.004);o=hai(m);n=loc(r.standard_normal((len(t),2))*np.exp(-22*t)[:,None],lp(1800));o+=n*.25;dat(o,chuong((72,79,84,88),1.0,.04),.02,.10);k['chot']=vang(o,1.4,5000,.25)
    for n,x in k.items():
        x=x[:np.nonzero(np.abs(x).max(1)>np.abs(x).max()*.002)[0][-1]];f=min(len(x),int(.03*SR));x[-f:]*=np.linspace(1,0,f)[:,None];ghi(n,x,.5);print(n,'%.2f giây, đỉnh ở %.3f'%(len(x)/SR,np.argmax(np.convolve(np.abs(x).max(1),np.ones(400)/400,'same'))/SR))
def tieng_nhe():      # theo Xu Fei: mỏng, ngắn, không có phần trầm, nằm ở dải cao
    k={};thanh=lambda x,c:loc(x,hp(c,8))
    x=dai_quet(.34,2200,6500,.7,lambda u:np.sin(np.pi*u**.8)**2.5);u=np.linspace(-1,1,len(x));x[:,0]*=1-.4*u;x[:,1]*=1+.4*u;k['nhe_gio']=thanh(x,1500)
    for i,f in enumerate((1250,1500,1850)):
        t=TT(.07);x=np.sin(2*np.pi*f*t)*np.exp(-75*t)*np.minimum(1,t/.0015)+.3*np.sin(2*np.pi*f*2.7*t)*np.exp(-130*t);k['nhe_tach_%d'%(i+1)]=thanh(vang(hai(x),.2,9000,.1),800)
    def chuong(ns,d,tr):
        o=np.zeros((int((d+.3)*SR),2))
        for i,n in enumerate(ns):t=TT(d);dat(o,hai(np.sin(2*np.pi*hz(n)*t)*np.exp(-9*t)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.1),(-.4,.4,0)[i%3]),i*tr,1-.15*i)
        return vang(o,.7,9000,.35)
    g=dai_quet(.5,2600,7500,.8,lambda u:np.sin(np.pi*u)**2);o=np.zeros((int(1.2*SR),2));dat(o,g/np.abs(g).max(),0,.8);dat(o,chuong((91,96),.6,.06),.25,.22);k['nhe_sang']=thanh(o,1200)
    k['nhe_ket']=thanh(chuong((84,88,91,96),.9,.07),700)
    # hai tiếng của chữ, dựng theo số đo video Sạc dự phòng của Xu Fei (tự tổng hợp, không chép)
    t=TT(.34);f0=2093.;gl=np.minimum(1,t/.045);f=f0*1.5*(4/3)**gl;ph=2*np.pi*np.cumsum(f)/SR;e=lambda a,v:np.where(t>=a,np.exp(-np.maximum(0,t-a)*v)*np.minimum(1,np.maximum(0,t-a)/.0015),0)
    x=.9*np.sin(ph)*e(0,17)+.6*np.sin(2*np.pi*f0*t)*e(0,15)+.45*np.sin(2*np.pi*f0*4*t)*e(.04,20)+.35*np.sin(2*np.pi*f0*2/3*t)*e(.04,38);x*=np.minimum(1,(.34-t)/.05);k['chu_ting']=thanh(vang(hai(x),.35,9000,.06),900)
    def nhap(v,seed):
        q=np.random.default_rng(seed);t=TT(.03);x=np.zeros(len(t))
        for a,g,d in((0,1,420),(.0195,.8,520)):u=t-a;x+=np.where(u>=0,g*np.exp(-np.maximum(u,0)*d)*(q.standard_normal(len(t))*.7+np.sin(2*np.pi*3100*u)+.6*np.sin(2*np.pi*5400*u)),0)
        return thanh(hai(x*v),1000)
    # xoẹt giấy: bật tức thì, 1 đến 8 kHz, khoảng 0,1 giây, sần như sợi giấy, vuốt nhẹ lên cao
    n=int(.13*SR);t=np.arange(n)/SR;q=np.random.default_rng(21);x=np.zeros((n,2));c=np.log2(1900)+1.25*np.minimum(1,t/.09)
    for f in np.geomspace(900,10000,20):
        w=q.standard_normal((4096+n,2));w=loc(w,lambda g:((g>f/1.13)&(g<f*1.13))*1.)[2048:2048+n];x+=w/w.std()*np.exp(-((np.log2(f)-c)/1.05)**2)[:,None]
    soi=loc(np.abs(q.standard_normal(n+4096)),lp(420))[2048:2048+n];soi=np.clip(.35+1.1*(soi-soi.mean())/soi.std()*.45+.4,.12,2)
    e=np.minimum(1,t/.004)*np.where(t<.045,1-.15*t/.045,.85*np.exp(-(t-.045)*42));u=np.linspace(-1,1,n);x=x*(soi*e)[:,None];x[:,0]*=1-.3*u;x[:,1]*=1+.3*u;k['chu_xoet']=thanh(x,850)
    k['chu_tach']=np.pad(nhap(1,5),((0,int(.02*SR)),(0,0)));o=np.zeros((int(.15*SR),2));dat(o,nhap(1,5),0);dat(o,nhap(.85,8),.088);k['chu_tach_doi']=o
    for n,x in k.items():x=x[:np.nonzero(np.abs(x).max(1)>np.abs(x).max()*.004)[0][-1]];f=min(len(x),int(.03*SR));x[-f:]*=np.linspace(1,0,f)[:,None];ghi(n,x,.5)
if __name__=='__main__':
    tieng_nhe();x=ghi('nhac_nen_em',nhac(),.8)
    for s in range(0,68,4):q=x[s*SR:(s+4)*SR].mean(1);P=np.abs(np.fft.rfft(q))**2;f=np.fft.rfftfreq(len(q),1/SR);print(s,'%.1f dB'%(20*np.log10(q.std())),'trầm %.0f giữa %.0f cao %.1f'%tuple(100*P[(f>=a)&(f<b)].sum()/P.sum() for a,b in((0,200),(200,4000),(4000,2e4))))
