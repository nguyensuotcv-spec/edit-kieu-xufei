"""Bản gọn: mỗi ý một chữ, chữ trượt vào đơn giản kèm tiếng, ảnh ít tấm và giữ lâu; hai bên mặt luôn trống.
  tach <i> | nhac | anh <png> <giây...> | mov <i>/<n> | kiem | xem <mp4> | tron <mp4> <mp4> | thu <json> "<dự án>" | ghi "<dự án>" """
import sys,os,wave,numpy as np
import dung_xufei as d,truc_gon as T
from PIL import Image,ImageDraw,ImageFilter,ImageChops
xf,cc,sd,R,FT=d.xf,d.cc,d.sd,d.R,d.FT;W,H=1080,1920;LIME,TR,NV=d.LIME,d.TR,d.NV;f30,hc=d.f30,d.hc;n,HET,CUOI=T.n,T.HET,T.CUOI;Tang,ANH,net=d.Tang,d.ANH,d.net
d.k['canh']=T.K+[dict(t=HET,den=CUOI)]
C,M=[],[]
def rong(t,px):return R(t,px)+px*.14
def vua(t,px,mx):r=rong(t,px);return px if r<=mx else int(px*mx/r)
# ---------- chữ: dẫn trắng hiện từng từ, khoá xanh nghiêng in hoa ----------
def dan(den,y,*q,x=540,px=46,mx=824,trai=None,nhuong=None):          # q: (từ, giờ gốc); nhuong=(giờ khoá vào, số px): đứng ở chỗ chữ khoá rồi nhích lên nhường chỗ
    t=' '.join(z for z,_ in q);px=d.sd.vua(t,px,mx);x0=trai if trai is not None else x-R(t,px)/2;i=0
    for z,s in q:
        a=max(n(s)-.03,0);ky=[(0,y+34),(.2,y)]
        if nhuong:zz=max(.05,nhuong[0]-f30(a));ky=[(max(.0,zz-.17),y+nhuong[1]),(zz,y)]
        C.append(xf.Lop('chu',f30(a),f30(den),8,None,x0+R(t[:i],px)+R(z,px)/2,y,{'a':[(0,0),(.13,1)],'y':ky},chu=z,co=px,font=FT,mau=TR,ten='chu',sang=True));i+=len(z)+1
def khoa(a,den,t,y,kieu='no',x=540,px=112,mx=824,mau=LIME,tang=8,cao=60):
    px=vua(t,px,mx);w=rong(t,px);a=f30(a)
    kf={'troi':{'a':[(0,0),(.1,1)],'y':[(0,y+cao),(.2,y)]},'no':{'a':[(0,0),(.1,1)],'s':[(0,.55),(.2,1)]},'to':{'a':[(0,0),(.1,1)],'s':[(0,1.7),(.17,1)]},'phai':{'x':[(0,W+w/2),(.2,x)]},'trai':{'x':[(0,-w/2),(.2,x)]}}[kieu]
    C.append(xf.Lop('chu',a,f30(den),tang,None,x,y,kf,chu=t,co=px,font=FT,mau=mau,nghieng=True,ten='khoa',sang=mau==TR))
def to_chu(t,px,mau=LIME):       # tờ chữ nghiêng cho clip dựng sẵn
    f=xf.font(FT,px);w=int(R(t,px))+px;h=int(px*1.7);c=Image.new('L',(w,h));ImageDraw.Draw(c).text((w/2,h/2),t,font=f,fill=255,anchor='mm');g=np.tan(np.radians(10));c=c.transform(c.size,Image.AFFINE,(1,g,-g*h/2,0,1,0),Image.BICUBIC);o=Image.new('RGBA',(w,h),mau+(0,));o.putalpha(c);return o
def dat(o,im,x,y,a=1.):
    if a<1:im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    x,y=int(round(x)),int(round(y));sx,sy=max(0,-x),max(0,-y)
    if sx<im.width and sy<im.height and x<W and y<H:o.alpha_composite(im,(max(0,x),max(0,y)),(sx,sy))
def nhoe_doc(im,k):              # nhoè theo chiều dọc
    if k<2:return im
    q=np.asarray(im).astype('float32');q[...,:3]*=q[...,3:]/255;s=np.zeros((q.shape[0]+2*k,)+q.shape[1:],'float32')
    for j in np.linspace(0,2*k,9).astype(int):s[j:j+q.shape[0]]+=q/9
    s[...,:3]*=255/np.maximum(s[...,3:],1);return Image.fromarray(np.clip(s,0,255).astype('uint8'))
import dien_chu as V
class Mv(xf.Mov):
    def __init__(s,a,b,tang,ten):xf.Lop.__init__(s,'mov',f30(a),f30(b),tang,ten=ten);s.phan=[];s._yen=None
B=V.Bo(lambda t,px,m=LIME:to_chu(t,px,m),lambda t,px:to_trang(t,px),R,LIME,NV)
class Dien(Mv):                  # clip chữ khoá: vào đúng lúc đọc, diễn, ra nhanh 4 khung
    def __init__(s,a,b,f,ten,tang=8,ra=True):Mv.__init__(s,a,b,tang,'dien_'+ten);s.f,s.ra=f,ra
    def ve(s,u):
        o=Image.new('RGBA',(W,H));D=s.t1-s.t0;s.f(o,u+1/30,D)
        A=o.getchannel('A');b=A.getbbox()
        if not b:return o
        b=(max(0,b[0]-24),max(0,b[1]-24),min(W,b[2]+24),min(H,b[3]+24));q=o.crop(b);g=q.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.42));z=Image.new('RGBA',q.size,(8,12,28,0));z.putalpha(g);z.alpha_composite(q)
        if s.ra and D-u<.12:z.putalpha(z.getchannel('A').point(lambda v:int(v*max(0,(D-u)/.12))))
        r=Image.new('RGBA',(W,H));r.paste(z,b[:2]);return r
def dien(a,b,f,ten,**k):x=Dien(a,b,f,ten,**k);M.append(x);return x
P=lambda t,px,mx:vua(t,px,mx)
# ---------- logo AVES: tách nét viền và ruột ----------
def logo(w):im=cc.logo;return im.resize((w,int(w*im.height/im.width)),Image.LANCZOS)
class MoMan(Mv):
    """AVES vẽ nét, đổ đầy đúng lúc đọc tên; rồi chuỗi cảnh AVES nhảy nhịp, logo giữa màn hình."""
    def __init__(s,a,cham,het,b):
        Mv.__init__(s,a,b,6,'moman_logo2');s.cham=cham-s.t0;s.cat=f30(het)-s.t0;s.lo=logo(720);al=s.lo.getchannel('A');s.net=ImageChops.subtract(al.filter(ImageFilter.MaxFilter(5)),al.filter(ImageFilter.MinFilter(3)))
        s.anh=[net(ANH(f),1500) for f in ('web_fact-factory-front.jpg','web_fact-frame-welding.jpg','web_dealer-store.jpg')];s.tam=[(.32,.5),(.42,.45),(.45,.5)]
        c=(al.resize((180,al.height//4)));x=np.asarray(c).max(0)>40;s.o=[];i=0
        while i<len(x):
            if x[i]:
                j=i
                while j<len(x) and x[j]:j+=1
                s.o.append((i*4-4,j*4+4));i=j
            else:i+=1
    def ve(s,u):
        u+=1e-4;o=Image.new('RGBA',(W,H));lw,lh=s.lo.size
        if u<s.cat:
            x0,y0=(W-lw)//2,int(432-lh/2)
            for j,(a,b) in enumerate(s.o):
                v=u-s.cham+.27-j*.05
                if v>0:
                    e=min(1,v/.12);m=Image.new('RGBA',(b-a,lh),(255,255,255,0));m.putalpha(s.net.crop((a,0,b,lh)).point(lambda z:int(z*e*.9)));dat(o,m,x0+a,y0+26*(1-hc(v/.2)))
                v=u-s.cham-j*.035
                if v>=0:
                    p=s.lo.crop((a,0,b,lh));z=1+.28*(1-hc((v+1/30)/.17));q=p.resize((max(1,int(p.width*z)),int(lh*z)),Image.BICUBIC);dat(o,q,x0+a-(q.width-p.width)/2,y0-(q.height-lh)/2,min(1,(v+1/30)/.07))
            v=u-s.cham
            if v>=0:
                g=.6*np.exp(-v*5);yy,xx=np.mgrid[0:760:4,0:W:4];al=(np.clip(1-np.hypot((xx-540)/620,(yy-432)/330),0,1)**2*255*g).astype('uint8');q=Image.new('RGBA',al.shape[::-1],LIME+(0,));q.putalpha(Image.fromarray(al));q=q.resize((W,760),Image.BICUBIC);q.alpha_composite(o.crop((0,0,W,760)));o=q.crop((0,0,W,H))
            return o
        v=u-s.cat;D=s.t1-s.t0-s.cat;m=len(s.anh);j=min(m-1,int(v/(D/m)));w=v-j*D/m
        im=d.cat(s.anh[j],W,H,1.04+.05*w+.08*(1-hc((w+.02)/.35)),*s.tam[j]);a=np.asarray(im,'float32')*.80+np.array(NV,'float32')*.06
        a*=(1-.35*np.exp(-((np.arange(H)-960)/230.)**2))[:,None,None]
        f=np.exp(-w*22)*(.7 if j==0 else .18);a+=(255-a)*f;o=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')
        z=1.0+.10*np.exp(-w*13)+.05*v/D;q=s.lo.resize((int(lw*z),int(lh*z)),Image.BICUBIC);b=Image.new('RGBA',q.size,(0,0,0,0));b.putalpha(q.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda x:int(x*.5)));dat(o,b,540-q.width/2,966-q.height/2);dat(o,q,540-q.width/2,960-q.height/2);return o
# ---------- thẻ chủ đề ----------
_yy,_xx=np.mgrid[0:H,0:W].astype('float32')
class The(Mv):
    def __init__(s,a,b,so,dan,khoa,ten):
        Mv.__init__(s,a,b,4,ten);s.so,s.dan,s.kh=so,[(sheet,x,t-s.t0) for sheet,x,t in dan],[(k,t-s.t0) for k,t in khoa]
        q=np.exp(-(((_xx-760)/760)**2+((_yy-800)/900)**2));bg=np.array((5,9,20),'float32')+q[...,None]*np.array((16,26,50),'float32');bg+=np.random.default_rng(2).normal(0,1.1,(H,W,1));s.bg=Image.fromarray(np.clip(bg,0,255).astype('uint8')).convert('RGBA')
        lo=logo(1500).crop((0,0,442,355)).resize((1020,819),Image.LANCZOS);al=lo.getchannel('A');v=ImageChops.subtract(al.filter(ImageFilter.MaxFilter(3)),al.filter(ImageFilter.MinFilter(3)));m=Image.new('RGBA',lo.size,(120,150,210,0));m.putalpha(ImageChops.lighter(v.point(lambda x:int(x*.20)),al.point(lambda x:int(x*.045))));dat(s.bg,m,330,1240)
        s.sm=to_chu(so,900,(150,175,230)).filter(ImageFilter.GaussianBlur(3));s.y=[940+i*158 for i in range(len(khoa))];s.r=np.random.default_rng(int(so)+3);s.vach=[(s.r.uniform(120,960),s.r.uniform(0,1),s.r.uniform(320,620),s.r.uniform(.5,1)) for _ in range(9)]
    def ve(s,u):
        o=s.bg.copy();u+=1/30;e=hc(u/.5);dat(o,s.sm,700-s.sm.width/2+120*(1-e)-14*u,380-s.sm.height/2,.13*e)
        k0=s.kh[0][1]
        v=(u-k0+.22)/.5
        if 0<v<1:                                         # vệt sáng vút lên trước khi chữ khoá tới
            p=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(p)
            for x,q,l,g in s.vach:
                y=H+200-(v*1.5-q*.35)*(H+900);[dr.line((x,y+l*i/12,x,y+l*(i+1)/12),fill=(190,215,255,int(150*g*np.sin(np.pi*(i+.5)/12)*np.sin(np.pi*v))),width=4) for i in range(12)]
            o.alpha_composite(p)
        for im,x,t in s.dan:
            q=u-t
            if q>0:dat(o,im,x,812-im.height/2+60*(1-hc(q/.2)),min(1,q/.13))
        for (im,t),y in zip(s.kh,s.y):
            q=u-t
            if q>0:
                e=hc(q/.27);z=nhoe_doc(im,int(70*(1-e)));dat(o,z,120-im.height/1.7*.5,y-z.height/2+330*(1-e),min(1,q/.08))
        q=u-s.kh[-1][1]
        if q>0:
            w=int(720*hc(q/.45));g=Image.new('RGBA',(max(1,w),6),LIME+(255,));a=np.linspace(255,0,max(1,w)).astype('uint8')[None].repeat(6,0);g.putalpha(Image.fromarray(a));dat(o,g,124,s.y[-1]+100)
        return o
def the(a,b,so,dn,kh,ten):
    q=[];x=124.;px=54
    for z,s in dn:q.append((to_trang(z,px),x-px*.5,n(s)));x+=R(z+' ',px)
    p=min(vua(t,150,836) for t,_ in kh);M.append(The(a,b,so,q,[(to_chu(t,p),n(s)) for t,s in kh],ten))
def to_trang(t,px):f=xf.font(FT,px);w=int(R(t,px))+px;h=int(px*1.7);o=Image.new('RGBA',(w,h),(255,255,255,0));ImageDraw.Draw(o).text((w/2,h/2),t,font=f,fill=(255,255,255,255),anchor='mm');return o
# ---------- ảnh nửa trên, người nửa dưới ----------
class Nua(Mv):
    HN=H
    def __init__(s,a,b,anh,ten):Mv.__init__(s,a,b,3,ten);s.a=[(vua_khung(f) if f=='vir2.jpg' else net(ANH(f),1500),t-s.t0,c) for f,t,c in anh];q=np.ones(s.HN,'float32');q[1000:]=1-.55*np.clip(np.linspace(0,2.2,920),0,1);q[:260]*=.62+.38*np.linspace(0,1,260);s.bong=q[:,None,None]
    def ve(s,u):
        o=np.zeros((H,W,4),'float32');k=max(i for i,(_,t,_) in enumerate(s.a) if t<=u+1e-3 or i==0)
        def tam(i):im,t,c=s.a[i];return np.asarray(d.cat(im,W,s.HN,1.02+.05*max(0,u-t),*c),'float32')*s.bong
        v=u-s.a[k][1];p=tam(k)
        if v>=.45:o[:s.HN,:,:3]=p;o[:s.HN,:,3]=255
        else:
            nen=tam(k-1) if k else np.zeros_like(p);an=np.full((s.HN,W,1),255. if k else 0,'float32')
            for f in np.linspace(0,1,9)[:-1]:            # trượt vào có nhoè, ảnh đầu từ trên xuống, ảnh sau từ bên phải
                e=1-hc((v+1/30-f/60)/.45);z=nen.copy();y=an.copy()
                if k==0:h=int(s.HN*(1-e));z[:h]=p[s.HN-h:];y[:h]=255
                else:x=int(W*e);z[:,x:]=p[:,:W-x]
                o[:s.HN,:,:3]+=z*(y/255);o[:s.HN,:,3:]+=y
            o/=8;q=np.maximum(o[...,3:]/255,1e-3);o[...,:3]/=q
        return Image.fromarray(np.clip(o,0,255).astype('uint8'))
def vua_khung(f):               # ảnh ngang giữ đủ chữ: đặt trọn bề ngang, nền là chính nó nhoè
    im=ANH(f);b=d.cat(im,W//8,H//8,1.1,.5,.5).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BICUBIC).point(lambda v:int(v*.55));q=im.resize((W,int(W*im.height/im.width)),Image.LANCZOS);b.paste(q,(0,820-q.height//2));return b
class Song(Tang):
    som=.10
    def hinh(s,u):
        if u<max(v for _,_,_,v,_,_ in s.o)+.42:return Tang.hinh(s,u)
        o=s.nen(u) if 0 else np.zeros((H,W,3),'float32');t0=max(v for _,_,_,v,_,_ in s.o)+.42;m=len(s.o);q=(u-t0)/max(.34,(s.t1-s.t0-t0)/m)
        for i,(im,y0,h,vao,ben,c) in enumerate(s.o):
            k=float(np.clip(1.25-abs(q-.5-i)*1.1,0,1));k=k*k*(3-2*k);p=np.asarray(d.cat(im,W,h,1+.05*(u-vao)/(s.t1-s.t0)+.09*k*min(1,(u-t0)/.2),*c),'float32');g=p.mean(2,keepdims=True);w=min(1,(u-t0)/.2);a=1-w*(1-(.62+.46*k));o[y0:y0+h]=(p*(1-.45*w*(1-k))+g*.45*w*(1-k))*a
            if k*w>.3:o[y0:y0+7]=np.array(LIME,'float32');o[y0+h-7:y0+h]=np.array(LIME,'float32')
        return np.clip(o,0,255)*s.toi
def xep(a,b,ten,*q,toi=((200,130,.35),),lop=Song):
    t=lop(a,b,ten);h=H//len(q);t.o=[(net(ANH(f),1300),i*h,h,v,1 if i%2==0 else -1,c) for i,(f,v,c) in enumerate(q)];t.toi=d.dai_toi(*toi);M.append(t);return t
CAN=lambda s:T.dau(s)
# ========== BẢNG ĐIỂM RƠI: chữ chỉ ở trên đầu (y dưới 560) hoặc ngang ngực (y 1260 đến 1460) ==========
def vao(t,a,b,y,px=120,kieu='len',mau=LIME,x=540,mx=824,trai=None,tang=8,cao=80,dung=False):      # một cụm một lần, trượt vào 0,3 giây rồi đứng yên
    ng=mau==LIME and not dung;px=vua(t,px,mx) if ng else d.sd.vua(t,px,mx);w=rong(t,px) if ng else R(t,px);x=trai+w/2 if trai is not None else x;a=f30(max(0,a-.05));kf={'a':[(0,0),(.2,1)]}
    if kieu=='len':kf['y']=[(0,y+cao),(.3,y)]
    else:kf['x']=[(0,x+(-120 if kieu=='trai' else 120)),(.3,x)]
    C.append(xf.Lop('chu',a,f30(b),tang,None,x,y,kf,chu=t,co=px,font=FT,mau=mau,nghieng=ng,ten='khoa' if ng else 'chu',sang=not ng))
def dan1(t,a,b,y,**k):vao(t,a,b,y,px=k.pop('px',54),mau=TR,cao=40,**k)
AH=[]                                          # các đoạn ảnh (đầu, cuối)
def kin(a,b,ten,*q):M.append(Nua(a,b,[(f,f30(t),c) for f,t,c in q],ten));AH.append((a,b))
def hai(a,b,ten,*q):xep(a,b,ten,*q,toi=((200,130,.35),(1330,190,.5)),lop=Tang);AH.append((a,b))
SAU=[]
# mở đầu: tên, nhà sáng lập, AVES
hit=n(3.48);HL=n(4.65)-.1;hc_=n(3.75)-.04           # logo đứng tới lúc nói "một chuỗi", không chèn ảnh
dan1('Chào mọi người',n(.12),n(1.11)-.1,400,px=62);dan1('tôi là',n(1.11),n(2.04)+.1,320);vao('THANH',n(1.41),n(2.04)+.1,430,px=150)
dan1('Nhà sáng lập công ty công nghệ',n(2.19)-.02,HL,278,px=50)
M.append(MoMan(hit-.3,hit,HL+9,HL))
# tên series
dan1('một chuỗi',n(4.65),n(7.05)-.1,320);vao('VIDEO',n(5.04),n(7.05)-.1,430,px=140)
vao('HÀNH TRÌNH',n(7.05),n(8.40)-.1,430,px=130)
e=CAN(9.66);SAU.append((CAN(8.40),e))
for z,q,x0 in (('0',8.40,0),('đến',8.61,1),('1',8.76,2)):
    px=vua('0 đến 1',170,824);i=[0,2,6][x0];vao(z,n(q),e,540,px=px,mau=LIME if z in '01' else TR,x=540-R('0 đến 1',px)/2+R('0 đến 1'[:i],px)+R(z,px)/2,tang=5.5,cao=110)
# lễ ký
LK_=(n(11.91)-.05,n(14.94)-.03);dan1('mỗi video',n(9.87),LK_[1],300);vao('CỘT MỐC',n(11.19),LK_[1],405,px=130);L1=d.LatChop(*LK_,'g_leky');M.append(L1);AH.append(LK_);d.CHOP=(f30(LK_[0]+.8),);vao('04.12.2026',LK_[0]+.9,LK_[1],1290,px=110,mx=620)
# theo dõi: con trỏ bấm đúng lúc đọc "theo dõi"
dan1('cùng chúng tôi',n(15.33),n(17.82)-.05,325,px=50);a=n(16.08)-.45;dien(a,n(17.82)-.05,V.nut_theo_doi(B,540,440),'theodoi')
# bốn chủ đề: số và chữ một cụm phía trên đầu
CD=[]
def chude(so,dn,t0,khoa,b):                    # khoa: (chữ, giờ, y)
    a=n(t0);w=R(so,230)+40;m=len(khoa);pk=min(vua(z,128,820-w) for z,_,_ in khoa);rg=max(max(rong(z,pk) for z,_,_ in khoa),R(dn,50));x0=540-(w+rg)/2;y0=300 if m==1 else 270
    vao(so,a,b,(y0+khoa[-1][2])/2+18,px=230,mau=TR,trai=x0,cao=60);dan1(dn,a,b,y0,px=50,trai=x0+w);CD.append((a,n(khoa[0][1])))
    for z,q,y in khoa:vao(z,n(q),b,y,px=pk,trai=x0+w)
a,b=n(20.16),n(24.15)-.1;chude('1','chủ đề đầu tiên',17.82,[('CON NGƯỜI',18.84,410)],a);hai(a,b,'g_nguoi',('web_gallery-team-meeting.jpg',.0,(.5,.42)),('web_gallery-high-five.jpg',.45,(.5,.4)))
vao('TÌM THẤY NHAU',n(20.31),n(21.78)-.08,1290,px=110,mx=620);dan1('mỗi người đang giải quyết',n(21.78),b,1190,px=46);vao('BÀI TOÁN GÌ?',n(22.71),b,1290,px=120,mx=620)
a,b=n(25.02)-.05,n(28.14)-.05;kin(a,b,'g_lamviec',('web_gallery-future-starts-here.jpg',a,(.5,.55)));vao('TÌM TỚI NHAU',n(25.41),n(26.61)-.05,1270,px=116,mx=620);vao('LÀM VIỆC',n(26.76),b,1190,px=108,mx=620);vao('CÙNG NHAU',n(27.21),b,1300,px=108,mx=620)
a,b=n(30.99)-.02,n(33.93)-.05;chude('2','chủ đề thứ hai',28.14,[('QUYẾT ĐỊNH',29.73,410)],a);hai(a,b,'g_quyet',('web_gallery-design-sketch.jpg',.0,(.52,.5)),('web_fact-clay-scan.jpg',.45,(.5,.4)))
vao('QUYẾT ĐỊNH GÌ?',n(31.11),n(32.19)-.08,1290,px=110,mx=620);dan1('đằng sau',n(32.19),b,1190);vao('CÂU CHUYỆN',n(32.70),b,1290,px=116,mx=620)
e=n(35.97)-.06;dan1('mỗi quyết định',n(34.53),e,325);vao('ĐÁNH ĐỔI',n(35.07),e,435,px=130)
a,c,b=n(38.31)+.05,n(41.22),n(44.37)-.05;chude('3','chủ đề thứ ba',35.97,[('CỘT MỐC',37.47,410)],a);kin(a,b,'g_nghiep',('web_dealer-store.jpg',a,(.45,.5)),('web_fact-frame-welding.jpg',c,(.52,.5)));dan1('đánh dấu nên',n(38.76),c,1160);vao('SỰ NGHIỆP',n(39.51),c,1265,px=134,mx=620);dan1('hình thành',n(41.85),b,1160);vao('SẢN PHẨM',n(42.42),b,1265,px=134,mx=620)
dan1('đơn giản là',n(45.36),n(47.52)-.05,325);vao('CHIA SẺ',n(45.84),n(47.52)-.05,435,px=140)
dan1('mọi người',n(48.12),n(49.47)-.08,325);vao('Nhìn lại',n(48.84),n(51.51)-.05,470,px=160,dung=True)
def vien(t,a,b,x,y,w=200,h=94,px=46):         # viên trắng chữ navy, bo tròn hai đầu
    im=Image.new('RGBA',(w*2,h*2),(255,255,255,0));ImageDraw.Draw(im).rounded_rectangle([0,0,w*2-1,h*2-1],h,fill=(255,255,255,255));im=im.resize((w,h),Image.LANCZOS);a=f30(a-.05);kf=lambda:{'a':[(0,0),(.2,1)]}
    C.append(xf.Lop('anh',a,f30(b),7,im,x,y,kf(),ten='vien_'+t[-1]));C.append(xf.Lop('chu',a,f30(b),8,None,x,y,kf(),chu=t,co=px,font=FT,mau=NV,ten='chu',phang=True))
q=n(49.47);e=CAN(53.25)
for t,g,x in (('Mốc 1',49.47,222),('Mốc 2',50.91,540),('Mốc 3',51.51,858)):vien(t,n(g),e,x,310)
vao('Khác nhau',n(51.87),e,470,px=160,dung=True)
chude('4','và cuối cùng là',53.25,[('CÂU CHUYỆN',54.27,375),('ĐẰNG SAU',54.72,490)],n(55.86)-.1)
vao('KHỞI NGHIỆP',n(55.86),n(57.39)-.1,430,px=130)
a,b=n(59.01)+.35,n(62.88)-.08;dan1('của những',n(57.39),n(58.41)-.08,325);vao('NGƯỜI SÁNG LẬP',n(57.66),n(58.41)-.08,430,px=100);vao('ĐẰNG SAU',n(58.41),a,435,px=130);dan1('những người',n(60.21),n(61.62)-.05,1190);vao('ĐANG THAM GIA',n(60.63),n(61.62)-.05,1290,px=110,mx=620)
hai(a,b,'g_tatca',('web_gallery-meeting-room.jpg',.0,(.5,.5)),('web_gallery-wiring.jpg',.45,(.55,.4)))
class LogoTo(d.LogoMov):pass
M.append(LogoTo(n(61.62)-.05,b,1275,620))
dan1('chưa từng',n(64.59),HET,320);vao('CÔNG KHAI',n(65.25),HET,435,px=150)
def phu_len(o):                  # người tách ra cũng mang đúng lớp phủ xanh, khỏi lệch màu
    q=np.asarray(o).astype('float32');f=np.asarray(PHU.anh).astype('float32');a=f[...,3:]/255;q[...,:3]=q[...,:3]*(1-a)+f[...,:3]*a;return Image.fromarray(np.clip(q+.5,0,255).astype('uint8'))
# ---------- người nằm trên chữ ----------
class Nguoi(d.Nguoi):
    def __init__(s,a,b):d.Nguoi.__init__(s,a,b);s.ten='nguoiZ%d'%round(a*100);pass
    def ve(s,u):
        o=d.Nguoi.ve(s,u)
        return phu_len(o)
NG=[Nguoi(a,b) for a,b in SAU];d.NG=NG
TOI=[xf.Lop('anh',f30(a),f30(b),5.2,Image.fromarray(d._n),kf={'a':[(0,0),(.2,1)]},ten='nentoi') for a,b in SAU]
# ---------- lớp phủ xanh AVES chạy suốt: mỏng đều, đậm hơn chút ở mép trên và dưới ----------
def phu():
    y=np.arange(H,dtype=float);em=lambda u:(lambda u:u*u*(3-2*u))(np.clip(u,0,1));a=np.maximum.reduce([np.full(H,.12),.44*em((620-y)/620),.5*em((y-1380)/540)])*255
    o=np.zeros((H,W,4),'uint8');o[...,:3]=(27,40,92);o[...,3]=np.floor(a[:,None]+np.random.default_rng(3).random((H,W)));return Image.fromarray(o)
PHU=xf.Lop('anh',0,CUOI,5,phu(),540,960,{},ten='phuxanh')
# ---------- outro ----------
Z_=1.2;lech=HET-d.HET;_o=sd.OUT;s_=T.K[-1];cuoi=xf.khung_video(s_['clip'],s_['loi']+s_['den']-s_['t']-1/30).resize((W,H),Image.LANCZOS).convert('RGB').transform((W,H),Image.AFFINE,(1/Z_,0,546-546/Z_,0,1/Z_,612-612/Z_),Image.BICUBIC);OUT=sd.Outro(HET,CUOI,.5,[(cuoi,1)],'outro_gon2')
CO=[]
for l in d.CO:
    if l.ten=='logo':continue
    l.t0+=lech;l.t1=CUOI;CO.append(l)
LK=LogoTo(HET+.75,CUOI,1075,620)
sd.SER.cx+=30;sd.TAP.cx+=30;sd.SER.t1=sd.TAP.t1=HET;sd.SER.t0=sd.TAP.t0=0
Z=1.2
# Cách zoom đo từ video mẫu người dùng gửi: hai cỡ, neo đỉnh đầu; vào 8 khung đúng từ nhấn, giữ hết ý; về êm 9 khung hoặc về ngay ở chỗ nối; chủ đề bật nhỏ rồi phóng 13 khung
_v=lambda t,m=8:[(f30(t-.07),1.001),(f30(f30(t-.07)+m/30),Z)]
_em=lambda t:[(f30(t),Z),(f30(t+.3),1.001)]
_ngay=lambda t,x,y:[(f30(f30(t)-1/30),x),(f30(t),y)]
_an=lambda t:_ngay(t+.6,Z,1.001)                # về lúc ảnh đang che
_cd=lambda t:_ngay(t,Z,1.001)+[(f30(t+13/30),Z)]
def moc_zoom():
    q=[(0,Z),(.3,1.001)]+_v(n(1.41))+_em(hit-.12)+_v(n(3.75)+.05)+_em(CAN(8.40)-.3)+_ngay(CAN(9.66),1.001,Z)+_an(LK_[0])
    q+=_v(n(16.08))+_cd(CAN(17.82))+_an(n(20.16))+[(f30(n(28.14)-.03),1.001),(f30(n(28.14)+.4),Z)]+_an(n(30.99))
    q+=_v(n(35.07))+_cd(CAN(35.97))+_an(n(38.31)+.05)+_v(n(45.84))+_ngay(CAN(47.52),Z,1.001)
    q+=_v(n(49.47))+_cd(CAN(53.25))+_em(n(55.38))+_v(n(55.86))+_an(n(59.01)+.4)+_v(n(64.59))
    assert all(x[0]<y[0] for x,y in zip(q,q[1:])),[(x,y) for x,y in zip(q,q[1:]) if x[0]>=y[0]]
    return q
def video():
    Q=moc_zoom();dem=lambda a,b:2+sum(a+.02<x[0]<b-.02 for x in Q);G=[]
    for m in T.K:
        g=G[-1] if G else None
        if g and not m.get('cam') and not g.get('cam') and g['clip']==m['clip'] and abs(g['loi']+g['den']-g['t']-m['loi'])<.012 and dem(g['t'],m['den'])<=4:g['den']=m['den']
        else:G.append(dict(m))
    z_=lambda t:float(np.interp(t,[a for a,_ in Q],[b for _,b in Q]));L=[]
    for i,m in enumerate(G):
        a,b=m['t'],m['den'];q=[(a,z_(a))]+[x for x in Q if a+.02<x[0]<b-.02]+[(b,z_(b))];q=[x for j,x in enumerate(q) if not(0<j<len(q)-1 and q[j-1][1]==x[1]==q[j+1][1])]
        while len(q)>2 and q[0][1]==q[1][1]:q=q[1:]
        while len(q)>2 and q[-1][1]==q[-2][1]:q=q[:-1]
        cx=lambda z:W/2+(W/2-546)*(z-1);cy=lambda z:H/2+(H/2-612)*(z-1);im=len({x[1] for x in q})==1;kf={} if im else {'s':[(t-a,z) for t,z in q],'x':[(t-a,cx(z)) for t,z in q],'y':[(t-a,cy(z)) for t,z in q]}
        l=xf.Lop('video',a,b,-1,None,cx(q[0][1]),cy(q[0][1]),kf,file=m['clip'],tu=float(m['loi']),ten='loi%02d'%i,tieng=0. if m.get('cam') else d.fh.GIONG,tinh=q[0][1] if im else 1.);l.nhan=True;L.append(l)
    return L
MOV=M+NG+[OUT,LK]
def cac_lop(kb):return video()+M+[OUT,PHU,sd.SER,sd.TAP]+TOI+NG+[LK]+C+CO
xf.cac_lop=cac_lop;d.k['ten']='a Thanh chuẩn TikTok';d.k['phu_tren_den']=CUOI
d.HET,d.CUOI=HET,CUOI;d.GIONGF=d.KHO+'giong_zoom.wav';d.NH=sd.G+'am_thanh/nhac_zoom.wav';d.VN=.115
# ---------- tiếng: mỗi chuyển động một tiếng đúng nghĩa ----------
import tieng_them as TT
def bang_tieng():
    DI,A,CH,NE=TT.DINH,TT.ANH,TT.CHU,TT.NEN;q=n(49.47);
    S=[(n(1.41),'luot_trai',CH),(n(2.64),'bup_nho_2',CH+1),(hit,'logo',DI+2),(n(8.40),'hai_not_tinh',DI)]
    S+=[(LK_[0],'vut_lat',A),(n(11.19),'bup_nho_1',CH),(d.CHOP[0],'man_trap',A-8),(LK_[0]+.9,'bup_nho_1',CH),(n(16.08)-.4,'bup_nho_2',CH),(n(16.08)+.1,'tach',CH-3),(n(16.08)+.16,'ting_doi',CH-1)]
    for i,(a,k) in enumerate(CD):S+=[(a,'bup_nho_%d'%(i%3+1),CH),(k+.05,'chu_de_%d'%(i+1),DI)]
    S+=[(a,'vut_anh_phai' if i%2 else 'vut_anh_trai',A-1) for i,(a,_) in enumerate(AH) if a!=LK_[0]]+[(n(41.22),'vut_anh_phai',A-1)]
    S+=[(n(5.04),'bup_nho_3',CH),(n(7.05),'luot_phai',CH-2),(n(20.31),'bup_nho_1',CH),(n(22.71),'bup_nho_2',CH),(n(25.41),'bup_nho_3',CH),(n(31.11),'bup_nho_2',CH),(n(32.70),'bup_nho_3',CH),(n(42.42),'bup_nho_1',CH),(n(48.84),'bup_nho_3',CH),(n(51.87),'bup_mem',CH),(n(55.86),'luot_trai',CH-1),(n(58.41),'bup_nho_1',CH),(n(60.63),'bup_nho_2',CH),(n(26.76),'bup_nho_1',CH+1),(n(27.21),'bup_nho_2',CH+1),(n(35.07),'xoet_giay',CH-2),(n(39.51),'chuong_am',CH),(n(45.84),'ting_doi',CH-1),(q,'bup_nho_1',CH+2),(n(50.91),'bup_nho_2',CH+2),(n(51.51),'bup_nho_3',CH+2),(n(57.66),'luot_trai',CH)]
    S+=[(n(61.62),'logo',DI+1),(n(65.25)+.05,'chuong_chay_len',DI),(HET+.62,'hai_not_tinh',DI),(HET+.87,'logo',DI+1)];return sorted(S)
TT.SU=bang_tieng()
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='nhac':import nhac_nhanh;nhac_nhanh.ghi(hit,[a for a,_ in CD],[(n(8.40)-.12,n(8.40)-.01)],(n(65.25)-.75,n(65.25)),HET,CUOI,d.NH)
    if a[0]=='tach':d.tach(int(a[1]))
    if a[0]=='giong':T.giong()
    if a[0]=='kiem':
        for l in C:
            if l.ten in('khoa','chu') and l.t0<HET:
                w=rong(l.chu,l.co) if l.nghieng else R(l.chu,l.co)
                if l.cx-w/2<112 or l.cx+w/2>968:print('LE %.2f'%l.t0,l.chu,round(l.cx-w/2),round(l.cx+w/2))
                if l.t1-l.t0<.3:print('NGẮN %.2f'%l.t0,l.chu,round(l.t1-l.t0,2))
        for l in C+CO+[sd.SER,sd.TAP]:
            if l.loai!='chu':continue
            w=(rong if l.nghieng else R)(l.chu,l.co);x0,x1,y1=l.cx-w/2,l.cx+w/2,l.cy+l.co*.5
            if x0<118 or x1>962 or y1>1420 or l.cy<180 or (l.cy>820 and x1>862):print('NGOÀI VÙNG AN TOÀN',l.chu,round(l.t0,2),'x %d-%d y %d'%(x0,x1,l.cy))
        print('\n'.join(xf.giat(cac_lop(d.k))) or 'không giật',len(C),'chữ',len(MOV),'clip, HET %.2f'%HET)
        print(' '.join('%.2f'%l.t0+l.chu.replace(' ','_') for l in C if l.nghieng))
    if a[0]=='anh':
        xf.BUOC=30;L=cac_lop(d.k);ts=[float(x) for x in a[2:]];m=9;o=Image.new('RGB',(m*212,-(-len(ts)//m)*376),'white')
        for j,t in enumerate(ts):q=xf.khung(L,t).convert('RGB').resize((209,372),Image.LANCZOS);ImageDraw.Draw(q).text((165,355),'%.2f'%t,fill='yellow');o.paste(q,(j%m*212,j//m*376))
        o.save(cc.S+a[1])
    if a[0]=='mov':i,m=map(int,a[1].split('/'));[l.ghi() for l in MOV[i::m]]
    if a[0]=='xem':xf.xem(d.k,a[1])
    if a[0]=='tieng':[print('%.2f %-14s %.3f'%x[:3]) for x in d.lich()]
    if a[0]=='tron':sys.argv=['x']+a[1:];import tron_xufei
    if a[0] in('thu','ghi'):
        import capcut_lib as Q;_sv=Q.Draft.save
        def save(D,*x,**y):d.them_tieng(D,Q.U,Q.SEC);return _sv(D,*x,**y)
        Q.Draft.save=save
        if a[0]=='thu':xf.dung(d.k,a[2],a[1],False,False)
        else:xf.dung(d.k,a[1],None,True,False)
