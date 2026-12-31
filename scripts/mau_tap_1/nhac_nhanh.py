"""Nhạc bản nhịp nhanh: cùng bộ tiếng với nhac_moi, nhưng dàn theo từng đoạn nên mỗi mốc lớn (AVES, bốn thẻ chủ đề, công khai) luôn rơi đúng phách một."""
import numpy as np,wave
from nhac_moi import *
def ghi(aves,the,hut,im,HET,CUOI,ra):
    N=int((CUOI+3)*SR);D=CUOI;L={k:np.zeros((N,2)) for k in('gay','dem','tram','trong','cao','lead')};keo=np.ones(N);MOC=[aves]+the+[im[1],HET]
    NG=[(0,aves)]+[(t-1.0,t) for t in the]
    ng=lambda s:any(a-.01<=s<b-.01 for a,b in NG)
    dat0=dat;han=[1e9]
    def dt(o,x,t,g=1.):
        if 0<=t<han[0]-.02:dat0(o,x,t,g)
    o=0
    doan=[(aves%2.0-2.0,aves)]+list(zip(MOC,MOC[1:]))
    for A,Bb in doan:
        han[0]=Bb;s=A
        while s<Bb-.05:
            c,ba=CH[o%4];no=s>=aves-.01
            for k in range(16):                          # đàn gảy chạy móc kép lệch phách
                if k in((0,3,6,8,11,14) if o%2 else (0,3,6,10,12,14)):
                    n=c[(k*2+o)%5]+12;q=s+k*B/4;dt(L['gay'],hai(gay(n,.75+.25*(k%8==0)),-.55 if k%4 else .55),q,.20);dt(L['gay'],hai(gay(n,.4),.6 if k%4 else -.6),q+B*.75,.09)
            for k in((1,3,5,7) if no else (1,5)):         # hợp âm nảy ở phách phụ
                if not ng(s+k*B/2):
                    for n in c[:4]:dt(L['dem'],hai(dem(n,.24,.5),(n%5-2)*.25),s+k*B/2,.045)
            for n in c[:4]:dt(L['dem'],hai(dem(n,2.05,.5),(n%5-2)*.35),s,.022)
            for p in((0,.75,1.5,2.5,3.25) if no else (0,1.5,2.5)):
                if not ng(s+p*B):t=TT(.34);f=hz(ba);dt(L['tram'],hai((np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))*np.exp(-5*t)*np.minimum(1,t/.004)*np.minimum(1,(.34-t)/.04)),s+p*B,.20)
            for p in range(4):
                q=s+p*B
                if ng(q) or q<0 or q>=han[0]-.02:continue
                dt(L['trong'],hai(KICK),q,.34);i=int(q*SR);z=TT(.3);e=1-.45*np.exp(-10*z);keo[i:i+len(z)]=np.minimum(keo[i:i+len(z)],e[:len(keo)-i])
                if p%2:dt(L['trong'],VO,q,.085)
            for k in range(16):
                if not ng(s+k*B/4) and (no or k%2==0):dt(L['cao'],hai(LAC,.35 if k%2 else -.25),s+k*B/4+(.01 if k%2 else 0),.030 if k%4==2 else .014)
            if (o//4)%2==1:
                for p,n in(((0,79),(1.5,76),(2.5,74)),((0,74),(1.5,79)),((0,76),(1,79),(2.5,84)),((.5,83),(2,79)))[o%4]:dt(L['lead'],hai(gay(n,.8,.9),.1),s+p*B,.10)
            s+=4*B;o+=1
    han[0]=1e9
    for a,b in NG:
        for q in(1,.75,.5,.25,.125):
            if b-q*B*1.0>0:dat0(L['trong'],VO,b-q*B,.055*(1.5-q))
    for n in(53,57,60,64,67,72,76):dat0(L['lead'],hai(gay(n,.8,2.4)),HET,.15)
    for t_ in MOC[:-1]:dat0(L['trong'],hai(KICK),t_,.16)
    dat0(L['trong'],hai(KICK),HET,.34)
    x=vang((L['gay']+L['dem']+L['lead'])*keo[:,None],1.2,5200,.2)[:N];x=loc(x,lambda f:hp(130)(f)*(1-.25*np.exp(-(np.log2(np.maximum(f,1)/2200)/.8)**2)))
    x+=L['tram']*keo[:,None]+L['trong']+L['cao'];x=np.tanh(x/np.abs(x).max()*1.3);T=np.arange(N)/SR;m=np.zeros(N)
    for a,b in NG:m=np.maximum(m,np.interp(T,[a,a+.05,b-.06,b],[0,.7,.35,0]))
    x=x*(1-m)[:,None]+loc(x,lp(900))*m[:,None];e=np.interp(T,[0,.25,D-1.2,D-.03],[.5,1,.85,0])
    for a,b in hut:e*=np.interp(T,[a-.05,a,b,b+.02],[1,.05,.05,1])
    e*=np.interp(T,[im[0]-.25,im[0],im[1]-.01,im[1]],[1,0,0,1]);x=(x*e[:,None])[:int(D*SR)]
    x*=.8/np.abs(x).max();w=wave.open(ra,'wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close();print('nhạc xong %.1f giây'%D)
