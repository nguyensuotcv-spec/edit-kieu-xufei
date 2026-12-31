"""Nhạc nền tự soạn: 120 nhịp mỗi phút, đàn gảy điện tử lệch hai tai, trống tròn nhẹ, trầm nảy, dàn dựng theo mốc của clip.
Trống vào sau hook, rút trước mỗi chủ đề rồi trả lại đúng cú loé, hụt trước "0 đến 1" và "đằng sau", im trước "công khai"."""
import numpy as np,wave,am_moi as am
from am_moi import SR,TT,hz,loc,lp,hp,hai,dat,vang
HET=66.2667;D=68.8667;N=int((D+3)*SR);B=.5;T0=HET-66;r=np.random.default_rng(5)
CH=[([53,60,64,67,69],41),([55,59,62,67,71],43),([57,60,64,67,72],45),([52,55,59,64,67],40)]
def gay(n,v,d=.42):      # đàn gảy: FM ngắn, sáng lúc bật rồi dịu
    t=TT(d);f=hz(n);m=2.2*np.exp(-22*t);return v*(np.sin(2*np.pi*f*t+m*np.sin(2*np.pi*2*f*t))+.3*np.sin(2*np.pi*2*f*t)*np.exp(-18*t))*np.exp(-9*t)*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.03)
def dem(n,d,v):          # đệm hợp âm ấm
    t=TT(d);x=0
    for c in(-7,0,7):
        f=hz(n)*2**(c/1200)
        for k in range(1,5):x=x+np.sin(2*np.pi*f*k*t+c+k)/k**1.6
    return v*x*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.08)*np.exp(-.8*t)
t=TT(.28);KICK=np.sin(2*np.pi*(50*t+95*(1-np.exp(-42*t))/42))*np.exp(-13*t)*np.minimum(1,t/.0015)*np.minimum(1,(.28-t)/.04)
KICK=KICK+.35*np.sin(2*np.pi*(160*t+60*(1-np.exp(-60*t))/60))*np.exp(-38*t)*np.minimum(1,t/.0015)      # thân trống để loa nhỏ còn nghe
t=TT(.2);VO=loc(r.standard_normal((len(t),2))*(np.exp(-28*t)+.6*(t>.012)*np.exp(-60*np.maximum(0,t-.012)))[:,None],lambda f:hp(900)(f)*lp(6500)(f));VO/=np.abs(VO).max()
t=TT(.06);LAC=loc(r.standard_normal(len(t))*np.exp(-70*t)*np.minimum(1,t/.004),hp(6500));LAC/=np.abs(LAC).max()
NGHI=[(16.267,17.767),(26.267,27.767),(34.267,35.767),(51.267,52.767)]       # rút trống
def nhac():
    L={k:np.zeros((N,2)) for k in('gay','dem','tram','trong','cao','lead')};keo=np.ones(N)
    ng=lambda s:any(a-.01<=s<b-.01 for a,b in NGHI)
    for o in range(1,33):
        s=T0+o*4*B;c,ba=CH[o%4];no=s>=17.7       # từ chủ đề 1 trở đi thêm lớp
        for k in range(16):                          # đàn gảy chạy móc kép lệch phách
            if k in((0,3,6,8,11,14) if o%2 else (0,3,6,10,12,14)):
                n=c[(k*2+o)%5]+12;q=s+k*B/4;dat(L['gay'],hai(gay(n,.75+.25*(k%8==0)),-.55 if k%4 else .55),q,.20);dat(L['gay'],hai(gay(n,.4),.6 if k%4 else -.6),q+B*.75,.09)
        for k in((1,3,5,7) if no else (1,5)):         # hợp âm nảy ở phách phụ
            if not ng(s+k*B/2):
                for n in c[:4]:dat(L['dem'],hai(dem(n,.24,.5),(n%5-2)*.25),s+k*B/2,.045)
        for n in c[:4]:dat(L['dem'],hai(dem(n,2.05,.5),(n%5-2)*.35),s,.022)
        for p in((0,.75,1.5,2.5,3.25) if no else (0,1.5,2.5)):
            if not ng(s+p*B):t=TT(.34);f=hz(ba);dat(L['tram'],hai((np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))*np.exp(-5*t)*np.minimum(1,t/.004)*np.minimum(1,(.34-t)/.04)),s+p*B,.20)
        for p in range(4):
            q=s+p*B
            if ng(q):continue
            dat(L['trong'],hai(KICK),q,.34);i=int(q*SR);z=TT(.3);e=1-.45*np.exp(-10*z);keo[i:i+len(z)]=np.minimum(keo[i:i+len(z)],e[:len(keo)-i])
            if p%2:dat(L['trong'],VO,q,.085)
        for k in range(16):
            if not ng(s+k*B/4) and (no or k%2==0):dat(L['cao'],hai(LAC,.35 if k%2 else -.25),s+k*B/4+(.01 if k%2 else 0),.030 if k%4==2 else .014)
        if (o//4)%2==1:
            for p,n in(((0,79),(1.5,76),(2.5,74)),((0,74),(1.5,79)),((0,76),(1,79),(2.5,84)),((.5,83),(2,79)))[o%4]:dat(L['lead'],hai(gay(n,.8,.9),.1),s+p*B,.10)
    for a,b in NGHI:                                  # dồn vỗ nhẹ dẫn vào cú loé
        for q in(1,.75,.5,.25):dat(L['trong'],VO,b-q*B,.05*(1.4-q))
    for n in(53,57,60,64,67,72,76):dat(L['lead'],hai(gay(n,.8,2.4)*1.0+np.pad(dem(n,2.3,.12),(0,int(2.4*SR)-int(2.3*SR)))[:int(2.4*SR)],(n%7-3)*.12),HET,.15)
    dat(L['trong'],hai(KICK),HET,.34)
    x=vang((L['gay']+L['dem']+L['lead'])*keo[:,None],1.2,5200,.2)[:N];x=loc(x,lambda f:hp(130)(f)*(1-.25*np.exp(-(np.log2(np.maximum(f,1)/2200)/.8)**2)))
    x+=L['tram']*keo[:,None]+L['trong']+L['cao'];x=np.tanh(x/np.abs(x).max()*1.3)
    Tt=np.arange(N)/SR;m=np.zeros(N)
    for a,b in NGHI:m=np.maximum(m,np.interp(Tt,[a,a+.2,b-.06,b],[0,.75,.45,0]))
    x=x*(1-m)[:,None]+loc(x,lp(900))*m[:,None]
    e=np.interp(Tt,[0,2.25,2.267,8.18,8.24,8.34,8.36,54.45,54.52,54.74,54.767,64.25,64.6,65.25,65.267,HET,D-1.2,D-.03],[0,0,1,1,.05,.05,1,1,.05,.05,1,1,0,0,1,1,.85,0]);return (x*e[:,None])[:int(D*SR)]
if __name__=='__main__':
    x=nhac();x*=.8/np.abs(x).max();w=wave.open(am.G+'nhac_xufei.wav','wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
    for a,b in((3,8),(9,16),(16.4,17.6),(18,26),(28,34),(66.4,68)):
        q=x[int(a*SR):int(b*SR)].mean(1);P=np.abs(np.fft.rfft(q))**2;f=np.fft.rfftfreq(len(q),1/SR);print(a,b,'%.1f dB'%(20*np.log10(q.std())),'trầm %.0f giữa %.0f cao %.1f'%tuple(100*P[(f>=u)&(f<v)].sum()/P.sum() for u,v in((0,200),(200,4000),(4000,2e4))))
