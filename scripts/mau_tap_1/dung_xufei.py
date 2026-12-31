"""Bản "a Thanh kiểu Xu Fei": Dựng lại theo skill edit-kieu-xufei. Hình gốc và lời giữ nguyên, chỉ thay chữ, trám, zoom, tiếng, nhạc.
  tach | nhac | anh <giây...> | mov <i> | xem <mp4> | thu <json> "<dự án>" | ghi "<dự án>" """
import os,sys,subprocess,wave,numpy as np
import sua_duoc as sd
from PIL import Image,ImageFilter,ImageOps
xf,cc,k,fh,R,FT=sd.xf,sd.cc,sd.k,sd.fh,sd.R,sd.FT;W,H=1080,1920;HET,CUOI=sd.HET,sd.CUOI;LIME,TR=cc.LIME,cc.TR;NV=(31,38,67);f30=lambda t:round(t*30)/30
KHO=os.path.expanduser('~/Library/Caches/edit-kieu-xufei/');GOC=sd.G+'goc_hai_tai/';AM=sd.G+'am_thanh/xufei/'
hc=lambda v:1-(1-min(1,max(0,v)))**3
def nguon(t):   # giây trên timeline -> (clip, giây trong clip)
    c=next(c for c in k['canh'] if c['t']<=t+1e-4<c['den']);return c['clip'],c['loi']+t-c['t']
# ---------- chữ ----------
C=[];M=[];TOI=[]
def chu(a,b,t,px,mau,y,x=540,kf=None,tang=8,**q):C.append(xf.Lop('chu',f30(a),f30(b),tang,None,x,y,kf if kf is not None else {'a':[(0,0),(.2,1)]},chu=t,co=px,font=FT,mau=mau,ten='chu',sang=mau==TR,**q))
def D(a,b,t,tk=None,px=52,y=320,cao=78):     # dòng dẫn: đứng ở chỗ chữ khoá, nhích lên nhường chỗ ngay trước khi khoá vào
    px=sd.vua(t,px);kf={'a':[(0,0),(.2,1)]}
    if tk and tk-a>.5:z=f30(tk)-f30(a);kf['y']=[(z-.2,y+cao),(z,y)]
    chu(a,b,t,px,TR,y,kf=kf)
def N(kieu,a,b,t,px=92,y=412,x=540,mau=LIME):
    px=sd.vua(t,px);w=R(t,px)
    kf={'troi':{'a':[(0,0),(.17,1)],'y':[(0,y+60),(.23,y)]},'no':{'a':[(0,0),(.17,1)],'s':[(0,.65),(.23,1)]},'phai':{'x':[(0,W+w/2),(.2,x)]},'trai':{'x':[(0,-w/2),(.2,x)]}}[kieu];chu(a,b,t,px,mau,y,x,kf)
def tung(b,px,y,*q,x=540,sau=False,mau=None):   # từng từ theo lời; sau=True thì nằm sau đầu người
    t=' '.join(z for z,_ in q);x0=x-R(t,px)/2;i=0
    for j,(z,a) in enumerate(q):
        xx=x0+R(t[:i],px)+R(z,px)/2;i+=len(z)+1
        chu(a,b,z,px,(mau or {}).get(j,LIME),y,xx,{'a':[(0,0),(.1,1)],'y':[(0,y+(135 if sau else 60)),(.23,y)]},5.5 if sau else 8)
def go(a,b,t,px,y):      # gõ từng nhịp, mỗi nhịp 0,1 giây
    n=min(6,len(t));x0=540-R(t,px)/2;e=[round(len(t)*(j+1)/n) for j in range(n)]
    for j,m in enumerate(e):chu(a+.1*j,a+.1*(j+1) if j<n-1 else b,t[:m],px,LIME,y,x0+R(t[:m],px)/2,{})
def vien(a,b,t,y,px=50):
    w=int(R(t,px)+66);h=94;M.append(xf.Mov(f30(a),f30(b),7.5,[(xf.giua(xf.bo_goc(Image.new('RGB',(w,h),(254,254,254)),47)),540,y,0,'bung')],'vien'));chu(a+.07,b,t,px,NV,y,kf={'a':[(0,0),(.13,1)]},phang=True)
D(.1,1.97,'Chào mọi người, tôi là',1.41);N('phai',1.41,1.97,'Thanh',108)
D(2.0,3.97,'Nhà sáng lập',px=62)
D(4.03,6.9,'Tôi sẽ làm một',4.8);N('no',4.8,6.9,'chuỗi video')
YS=584                                     # tâm chữ nằm sau đầu: chân chữ khuất sau tóc khoảng 20 px
D(7.0,9.53,'Hành trình khởi nghiệp từ',8.33,y=458);tung(9.53,140,YS,('0',8.33),('đến',8.6),('1',8.77),sau=True,mau={1:TR})
D(9.87,12.37,'Mỗi video sẽ là một',11.17);N('troi',11.17,12.37,'cột mốc',108)
go(12.95,16.2,'04.12.2026',92,1345)
D(16.2,17.7,'Cùng theo dõi hành trình',y=458);tung(17.7,140,YS,('0',16.3),('đến',16.47),('1',16.6),sau=True,mau={1:TR})
vien(17.97,19.94,'Chủ đề 1',430);tung(19.94,124,578,('Con người',18.8),sau=True)
D(19.98,21.63,'Chúng tôi tìm thấy nhau',20.88);N('troi',20.88,21.63,'như thế nào?')
N('troi',22.9,24.5,'Đội ngũ AVES',78,1440)
D(24.55,26.22,'Cách mà chúng tôi',25.41);N('trai',25.41,26.22,'tìm tới nhau')
D(26.4,27.83,'Cũng như',px=52);tung(27.83,84,412,('làm việc',26.76),('cùng nhau',27.21))
vien(28.05,32.07,'Chủ đề 2',300);N('no',29.7,32.07,'Quyết định',104,425)
D(34.22,35.83,'Mỗi quyết định thì',35.0);N('phai',35.0,35.83,'đánh đổi gì?')
vien(36.0,38.72,'Chủ đề 3',300);N('troi',37.45,38.72,'Cột mốc',104,425)
D(38.76,40.97,'Đánh dấu nên',39.5);N('no',39.5,40.97,'sự nghiệp AVES')
D(41.75,44.37,'sự hình thành của',y=905);N('troi',42.42,44.37,'sản phẩm',104,1005)
D(44.9,47.41,'Chỉ đơn giản là',45.84);N('no',45.84,47.41,'chia sẻ',108)
for a,t,x in((49.43,'Mốc 1',240),(50.69,'Mốc 2',540),(51.33,'Mốc 3',838)):N('no',a,51.7,t,58,385,x)
N('troi',51.77,52.8,'khác nhau thế nào?',y=400)
vien(53.07,56.23,'Chủ đề 4',345);D(54.0,56.23,'Những câu chuyện',y=462);tung(56.23,130,576,('đằng sau',54.74),sau=True)
D(56.4,59.8,'Câu chuyện của những',57.67);N('no',57.67,59.8,'người sáng lập')
D(59.9,61.62,'Và tất cả những người',60.65);N('trai',60.65,61.62,'đang tham gia')
D(61.65,62.74,'Đang tham gia',px=62)
D(63.12,HET,'Những câu chuyện chưa từng',65.25);N('no',65.25,HET,'công khai',108)
CO=[l for l in sd.C if l.t0>=HET]          # chữ outro giữ như bản trước
# ---------- người nằm trên chữ ----------
SAU=[(8.3,9.5333),(16.2667,17.7),(18.7667,19.9333),(54.7,56.2333)]
class Nguoi(xf.Mov):
    def __init__(s,a,b):xf.Lop.__init__(s,'mov',f30(a),f30(b),5.7,ten='nguoi%d'%round(a*100));s.phan=[];s._yen=None;s._f=None
    def ve(s,u):
        if s._f is None:s._f=np.load(KHO+'%s.npz'%s.ten)['f']
        o=np.zeros((H,W,4),'uint8');o[540:1040]=s._f[min(len(s._f)-1,int(u*30+.5))];return Image.fromarray(o)
NG=[Nguoi(a,b) for a,b in SAU]
def tach(i):
    a,b=NG[i].t0,NG[i].t1;v,t=nguon(a);m=KHO+NG[i].ten+'_tho.mov';d=b-a
    subprocess.run([cc.S+'tach_nguoi',v,'%.4f'%t,'%.4f'%d,m],check=True,stdout=subprocess.DEVNULL)
    x=np.frombuffer(subprocess.run([KHO+'doan',m,'0','%.4f'%(d+.05),str(W),str(H)],capture_output=True).stdout,'uint8');x=x[:len(x)//(W*H*4)*(W*H*4)].reshape(-1,H,W,4)[:,540:1040][...,[2,1,0,3]].copy()
    al=x[...,3:].astype('float32');x[...,:3]=np.clip(x[...,:3].astype('float32')*255/np.maximum(al,1),0,255)      # bỏ nhân alpha sẵn
    m2=np.ones(500,'float32');m2[-120:]=np.linspace(1,0,120);x[...,3]=(al[...,0]*m2[None,:,None]).astype('uint8');np.savez(KHO+NG[i].ten+'.npz',f=x);os.remove(m);print(NG[i].ten,x.shape,'alpha tối đa',x[...,3].max())
_y=np.arange(H);_a=(.55*np.clip((1150-_y)/550,0,1)**1.0*255)[:,None]+np.random.default_rng(4).random((H,W));_n=np.zeros((H,W,4),'uint8');_n[...,:3]=NV;_n[...,3]=np.clip(_a,0,255)*(_y[:,None]<1150)
for a,b in SAU:TOI.append(xf.Lop('anh',f30(a),f30(b),5.2,Image.fromarray(_n),kf={'a':[(0,0),(.27,1)]},ten='nentoi'))
# ---------- trám ----------
ANH=lambda f:Image.open(cc.HA+f).convert('RGB')
class Tram(xf.Mov):
    """Nền là chính anh Thanh đang nói, mờ và tối; ảnh đặt lên trên. Dựng sẵn thành clip kín khung."""
    def __init__(s,a,b,ten):xf.Lop.__init__(s,'mov',f30(a),f30(b),3,ten=ten);s.phan=[];s._yen=None;s._n=None
    def nen(s,u):
        if s._n is None:
            s._n=[];t=s.t0
            while t<s.t1-1e-3:
                v,q=nguon(t);e=min(s.t1,next(c['den'] for c in k['canh'] if c['t']<=t+1e-4<c['den']));n=round((e-t)*30)
                b=subprocess.run([KHO+'doan',v,'%.4f'%q,'%.4f'%(e-t+.1),'270','480'],capture_output=True).stdout
                for i in range(n):s._n.append(Image.frombytes('RGBA',(270,480),b[i*518400:(i+1)*518400],'raw','BGRA').convert('RGB').filter(ImageFilter.GaussianBlur(7)))
                t=e
        x=np.asarray(s._n[min(len(s._n)-1,int(u*30+.5))].resize((W,H),Image.BICUBIC),'float32');return x*.45+np.array(NV,'float32')*.3
    def ve(s,u):return Image.fromarray(np.dstack([np.clip(s.hinh(u)+.5,0,255),np.full((H,W),255)]).astype('uint8'))
def cat(im,w,h,z,x=.5,y=.5):     # cắt kín ô, phóng dưới điểm ảnh nên lia chậm vẫn mịn
    q=min(im.width/w,im.height/h)/z;a,b=w*q,h*q;l=min(max(0,x*im.width-a/2),im.width-a);t=min(max(0,y*im.height-b/2),im.height-b)
    return im.transform((w,h),Image.AFFINE,(q,0,l,0,q,t),Image.BICUBIC)
def net(im,w):q=w/im.width;return im.resize((w,int(im.height*q)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,50,2)) if q>1 else im
class Lat(Tram):         # áp phích lật mở như trang giấy, 15 khung, mép phải cong rồi phẳng
    def hinh(s,u):
        w,h,x0,y0=1000,667,40,500
        if not hasattr(s,'im'):
            s.im=ANH('vir2.jpg');m=Image.new('L',(w*2,h*2));xf.ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),80,fill=255);s.mk=np.asarray(m.resize((w,h),Image.LANCZOS),'float32')/255
            b=np.zeros((H,W),'uint8');b[y0+18:y0+18+h,x0:x0+w]=(s.mk*120).astype('uint8');s.bong=np.asarray(Image.fromarray(b).filter(ImageFilter.GaussianBlur(24)),'float32')/255
        o=s.nen(u);p=np.asarray(cat(s.im,w,h,1+.035*min(1,u/(s.t1-s.t0))),'float32');e=1-(1-min(1,(u+1/30)/.6))**2.2
        if e>=.9999:o*=1-s.bong[...,None];g=o[y0:y0+h,x0:x0+w];o[y0:y0+h,x0:x0+w]=g*(1-s.mk[...,None])+p*s.mk[...,None];return o
        q=np.linspace(0,1,801);th=np.radians(86)*(1-e)*(.45+.55*q);X=np.concatenate([[0],np.cumsum((np.cos(th[1:])+np.cos(th[:-1]))/2)/800]);Z=np.concatenate([[0],np.cumsum((np.sin(th[1:])+np.sin(th[:-1]))/2)/800]);sc=1/(1-.38*Z);sx=np.maximum.accumulate(X*sc)
        o*=1-s.bong[...,None]*e;cx=np.arange(W)-x0;ok=(cx>=0)&(cx<sx[-1]*w);xs=np.arange(W)[ok];S=np.interp(cx[ok]/w,sx,q);sv=np.interp(S,q,sc);sh=1-.55*np.sin(np.interp(S,q,th));yy=np.arange(H)[:,None];cy=y0+h/2
        v=(yy-cy)/sv[None]+h/2;tr=(v>=0)&(v<=h-1);v=np.clip(v,0,h-1.001);c=np.clip(S*w,0,w-1.001)[None].repeat(H,0);i,j=v.astype(int),c.astype(int);fy,fx=(v-i)[...,None],(c-j)[...,None]
        lay=lambda z:(z[i,j]*(1-fx)+z[i,j+1]*fx)*(1-fy)+(z[i+1,j]*(1-fx)+z[i+1,j+1]*fx)*fy
        a=lay(s.mk[...,None])*tr[...,None];o[:,xs]=o[:,xs]*(1-a)+lay(p)*sh[None,:,None]*a;return o
class Tang(Tram):        # các ô trượt vào lần lượt từ hai bên, 12 khung, có nhoè chuyển động
    som=1/30
    def hinh(s,u):
        o=s.nen(u)
        for im,y0,h,vao,ben,(x,y) in s.o:
            if u<vao-1e-4:continue
            p=np.asarray(cat(im,W,h,1+.05*(u-vao)/(s.t1-s.t0),x,y),'float32');v=u-vao
            if v>=.4:o[y0:y0+h]=p;continue
            n=np.zeros((h,W,3),'float32')
            for f in np.linspace(0,1,13)[:-1]:
                d=int(round((1-hc((v+s.som-f/60)/.4))*W));z=o[y0:y0+h].copy()
                if d<W:
                    if ben>0:z[:,d:]=p[:,:W-d]
                    else:z[:,:W-d]=p[:,d:]
                n+=z
            o[y0:y0+h]=n/12
        return o*s.toi
def dai_toi(*q):y=np.arange(H,dtype='float32');a=np.zeros(H,'float32')+0.;[np.maximum(a,m*np.exp(-((y-c)/r)**4),out=a) for c,r,m in q];return (1-a)[:,None,None]
CHOP=(13.87,14.17,15.03)      # đèn chớp của phóng viên, trùng tiếng màn trập
class LatChop(Lat):
    def hinh(s,u):
        o=Lat.hinh(s,u);v=0
        for j,t in enumerate(CHOP):
            q=u+s.t0-t
            if q>=-1e-3:v+=(.55,.4,.5)[j]*np.exp(-q*13)
        if v>.01:g=o[500:1167,40:1040];o[500:1167,40:1040]=g+(255-g)*(min(.7,v)*s.mk)[...,None];o*=1+.12*v
        return o
class Han(Tang):               # chia đôi, điểm hàn nháy sáng trong lúc có tiếng xẹt
    def hinh(s,u):
        o=Tang.hinh(s,u);q=u-1.17
        if q>0:
            yy,xx=np.mgrid[1100:1700,480:1080].astype('float32');d=np.hypot(xx-HAN[0],yy-HAN[1]);k=(.35+.65*np.random.default_rng(int(u*30+.5)).random())*min(1,q/.1)*(1 if q<1.5 else max(.35,1-(q-1.5)))
            o[1100:1700,480:1080]+=(np.exp(-(d/42)**2)*150+np.exp(-(d/150)**2)*70)[...,None]*k*np.array((.85,.95,1.1),'float32')
        return o
HAN=(790,1372)
A1=LatChop(12.3667,16.2,'lat0412c')
A2=Tang(21.6333,24.5,'baTang');A2.o=[(net(ANH('web_gallery-team-meeting.jpg'),1300),0,640,.07,1,(.5,.42)),(net(ANH('web_gallery-clay-modeling.jpg'),1300),640,640,.63,-1,(.45,.40)),(net(ANH('web_gallery-wiring.jpg'),1300),1280,640,1.2,1,(.55,.40))];A2.toi=dai_toi((200,130,.35),(1440,110,.45))
A3=Han(40.9667,44.3667,'chiaDoic');A3.o=[(net(ANH('web_gallery-design-sketch.jpg'),1500),0,960,.17,1,(.52,.5)),(ANH('web_fact-frame-welding.jpg'),960,960,.77,-1,(.52,.5))];A3.toi=dai_toi((200,130,.35),(960,190,.6))
TRAM=[A1,A2,A3]
# ---------- logo: biểu tượng bật nở, chữ AVES quét ra, vệt sáng chạy qua; điểm chạm trùng tiếng ----------
class LogoMov(xf.Mov):
    def __init__(s,a,b,y,w):xf.Lop.__init__(s,'mov',f30(a),f30(b),6,ten='logodong_%d_%d'%(y,w));s.phan=[];s._yen=None;s.y,s.w=y,w;s.im=cc.logo.resize((w,int(w*cc.logo.height/cc.logo.width)),Image.LANCZOS);s.moc=int(w*340/1154)
    def ve(s,u):
        u+=1/30
        if u>1.3 and s._yen is not None:return s._yen
        o=Image.new('RGBA',(W,H));w,h=s.im.size;x0,y0=(W-w)//2,int(s.y-h/2)
        g=np.exp(-max(0,u-.12)*4.5)*min(1,u/.12)*.55+(.0 if u>1.25 else 0)      # quầng lime bùng lúc chạm rồi tan
        if g>.01:
            R0=int(w*.75);yy,xx=np.mgrid[-R0:R0:4,-R0:R0:4]/R0;al=(np.clip(1-np.hypot(xx,yy*2.1),0,1)**2*255*g).astype('uint8');q=Image.new('RGBA',al.shape[::-1],LIME+(0,));q.putalpha(Image.fromarray(al));q=q.resize((2*R0,2*R0),Image.BICUBIC);o.alpha_composite(q,(W//2-R0,int(s.y)-R0))
        a=s.im.crop((0,0,s.moc,h));e=min(1,u/.27);z=(.45+.67*hc(e/.62) if e<.62 else 1.12-.12*(lambda v:v*v*(3-2*v))((e-.62)/.38));q=a.resize((max(1,round(s.moc*z)),max(1,round(h*z))),Image.LANCZOS);q.putalpha(q.getchannel('A').point(lambda v:int(v*min(1,u/.08))));o.alpha_composite(q,(int(x0+s.moc/2-q.width/2),int(s.y-q.height/2)))
        v=hc((u-.12)/.4)
        if u>.12:
            b=s.im.crop((s.moc,0,w,h));n=np.asarray(b).copy();xx=np.arange(b.width);n[...,3]=(n[...,3]*np.clip((v*(b.width+60)-xx)/60,0,1)[None]).astype('uint8');o.alpha_composite(Image.fromarray(n),(int(x0+s.moc-26*(1-v)),y0))
        t=(u-.5)/.55
        if 0<t<1:
            n=np.asarray(s.im).astype('float32');xx=np.arange(w)[None]+np.arange(h)[:,None]*.5;m=np.exp(-((xx-(t*(w+240)-60))/28)**2)[...,None];n[...,:3]+=(255-n[...,:3])*m*.95;o.alpha_composite(Image.fromarray(n.astype('uint8')),(x0,y0))
        if u>1.3:s._yen=o
        return o
LOGO=[LogoMov(2.35,3.97,412,350),LogoMov(61.75,62.74,412,350),LogoMov(HET+1.0,CUOI,1035,330)]
class Moc(xf.Mov):             # đường thời gian: vạch chạy tới đúng lúc đọc mốc kế tiếp
    def __init__(s,a,b):xf.Lop.__init__(s,'mov',f30(a),f30(b),6,ten='duongmoc');s.phan=[];s._yen=None
    def ve(s,u):
        k2=2;o=Image.new('RGBA',(W*k2,140*k2));d=xf.ImageDraw.Draw(o);X=(240,540,838);T_=(0,50.69-s.t0,51.33-s.t0);y=70*k2;t=u+1/30;x=X[0]
        for j in(1,2):x+=(X[j]-X[j-1])*hc((t-T_[j]+.2)/.26)
        d.line((X[0]*k2,y,X[2]*k2,y),fill=(255,255,255,60),width=5);d.line((X[0]*k2,y,x*k2,y),fill=LIME+(255,),width=9)
        for j in range(3):
            q=t-T_[j]
            if q<=0:d.ellipse([X[j]*k2-9,y-9,X[j]*k2+9,y+9],fill=(255,255,255,130));continue
            r=(9+9*hc(q/.14))*(1+.35*np.exp(-q*9))*1.3;R1=18+70*hc(q/.5);al=int(200*max(0,1-q/.5));al>8 and q<.45 and d.ellipse([X[j]*k2-R1,y-R1,X[j]*k2+R1,y+R1],outline=LIME+(al,),width=5);d.ellipse([X[j]*k2-r,y-r,X[j]*k2+r,y+r],fill=LIME+(255,))
        z=Image.new('RGBA',(W,H));z.alpha_composite(o.resize((W,140),Image.LANCZOS),(0,392));return z
MOC=Moc(49.43,51.7)
# ---------- zoom: ít, êm, neo ở đỉnh đầu nên chỗ của chữ không đổi ----------
Z={0:[(0,1.12),(.47,1.0)],2:[(1.5,1.0),(1.93,1.12)],5:[(0,1.10),(6.2,1.10)],6:[(1.8,1.0),(2.23,1.12)],10:[(2.6,1.0),(3.03,1.12)],13:[(1.37,1.0),(1.8,1.12)],14:[(.4,1.0),(2.6,1.09)]}
NX,NY=546,612
def cac_lop(kb):
    L=[l for l in sd._goc(kb) if l.ten!='canh15']
    for l in L:
        if l.tieng:l.tieng=fh.GIONG
        if l.loai=='video' and l.ten.startswith('loi') and int(l.ten[3:]) in Z:
            q=[(f30(a),z) for a,z in Z[int(l.ten[3:])]]
            if q[0][1]==q[1][1]:l.tinh=z=q[0][1];l.cx=W/2+(W/2-NX)*(z-1);l.cy=H/2+(H/2-NY)*(z-1);l.kf={}
            else:l.kf={'s':q,'x':[(t,W/2+(W/2-NX)*(z-1)) for t,z in q],'y':[(t,H/2+(H/2-NY)*(z-1)) for t,z in q]}
    return L+TRAM+[sd.OUT,sd.NAVY,sd.SER,sd.TAP]+TOI+NG+M+LOGO+[MOC]+C+CO
xf.cac_lop=cac_lop;k['ten']='a Thanh kiểu Xu Fei';sd.SER.t1=sd.TAP.t1=HET
# ---------- tiếng: mỗi loại hình một loại tiếng; đa số cú cắt, chữ trồi, dòng dẫn không có tiếng ----------
SU=[(1.41,'bup_gio',-15),(4.80,'bup_mem',-17),(8.36,'hai_not_tinh',-19),(12.37,'xoet_giay',-15),(16.33,'hai_not_tinh',-19),(17.70,'vut_tram',-15),(17.99,'tach',-14),
 (21.72,'man_trap',-16),(22.28,'man_trap',-17),(22.85,'man_trap',-17),(28.07,'ting',-20),(29.72,'chuong_am',-19),(35.02,'bup_gio',-15),(36.02,'ting',-20),(39.52,'ting_doi',-21),(41.15,'xoet_giay',-15),
 (45.86,'bup_mem',-16),(49.45,'poc',-15),(50.71,'poc',-15),(51.35,'poc',-15),(52.80,'vut_tram',-15),(53.09,'ting',-20),(57.70,'lap_lanh',-20),(65.27,'chuong_chay_len',-20),(HET+.62,'hai_not_tinh',-19)]
def wav(p):
    b=open(p,'rb').read();sr=int.from_bytes(b[24:28],'little');return np.frombuffer(b[44:],'<i2').reshape(-1,2)/32768,sr
def giong_dinh():x=np.abs(xf.doc_wav(KHO+'giong7.wav'));x=x/32768 if x.max()>2 else x;return np.percentile(x,99.95)*fh.GIONG
def lich_cu():
    g=giong_dinh();r=[]
    for t,n,d in SU:
        x,sr=wav(AM+n+'.wav')
        if n=='vut_tram':t-=.2                       # gió dâng trước, đỉnh trùng khung sáng nhất
        r.append((t,n,round(g*10**(d/20)/np.abs(x).max(),3),len(x)/sr))
    return r
NH=sd.G+'am_thanh/nhac_xufei.wav';VN=.107      # dải giữa dưới giọng khoảng 25 dB, trong khoảng Xu Fei
def nhac():
    import am_moi as am
    s=open(sd.G+'am_moi.py').read().split('# ---------- tiếng động')[0].replace('trong=False','trong=(s>=3.9 and not moi)').replace(',s+p*b,.55)',',s+p*b,.17)').replace(',s+p*b,.13)',',s+p*b,.045)').replace('.05 if k%2 else .028','.016 if k%2 else .009')
    g={'__file__':sd.G+'am_moi.py','__name__':'nhac'};exec(compile(s,'nhac','exec'),g);x=g['nhac']();SR=44100;T=np.arange(len(x))/SR
    cu,_=wav(sd.G+'am_thanh/nhac_nen_em.wav');duc=am.loc(x,am.lp(650));m=np.zeros(len(x))
    for a,b in((16.9,17.97),(27.3,28.05),(35.0,36.0),(52.0,53.07)):m=np.maximum(m,np.interp(T,[a,a+.3,b-.05,b+.03],[0,1,1,0]))      # đóng tiếng cao trước mỗi chủ đề rồi mở lại
    x=x*(1-m)[:,None]+duc*m[:,None]
    e=np.interp(T,[0,2.2,2.3,8.05,8.2,8.33,8.4,54.35,54.5,54.70,54.76,64.35,64.6,65.22,65.28,68.8],[0,0,1,1,.15,.15,1,1,.12,.12,1,1,0,0,1,1]);x=x*e[:,None]
    i=slice(20*SR,50*SR);x*=np.sqrt((cu[i]**2).mean()/(x[i]**2).mean());print('đỉnh nhạc %.2f'%np.abs(x).max());x/=max(1,np.abs(x).max()/.95)
    w=wave.open(NH,'wb');w.setparams((2,2,SR,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
def lich():
    import tieng_them;return tieng_them.lich()
def them_tieng(D,U,SEC):
    us=lambda s:int(round(s*SEC));n=us(CUOI);D.add_track('audio',[D.music(NH,'Nhạc nền AVES (bản 3)',n,0,n,volume=VN)],'XF nhac');hang=[]
    for a,ten,v,d in sorted(lich()):
        s=D.music(AM+ten+'.wav',ten,us(d),us(a),us(a)+us(min(d,CUOI-a)),volume=v)
        for q in hang:
            z=q[-1]['target_timerange']
            if z['start']+z['duration']<=us(a):q.append(s);break
        else:hang.append([s])
    for j,q in enumerate(hang):D.add_track('audio',q,'XF tieng %d'%j)
    i=0                                              # thứ tự vẽ theo đúng thứ tự track: chữ sau đầu < người < chữ thường
    for j,t in enumerate(D.d['tracks']):
        if t['type']=='audio':continue
        for s in t['segments']:s['render_index']=0 if j==0 else 11000+j;s['track_render_index']=j
    print([(t['name'],t['type'],len(t['segments'])) for t in D.d['tracks']])
if __name__=='__main__':
    a=sys.argv[1:]
    for l in C:
        x0,x1=l.cx-R(l.chu,l.co)/2,l.cx+R(l.chu,l.co)/2
        if x0<119 or x1>961:print('LE',l.chu,round(x0),round(x1))
    if a[0]=='tach':tach(int(a[1]))
    if a[0]=='nhac':nhac()
    if a[0]=='tieng':[print('%.2f %-16s mức %.3f'%(t,n,v)) for t,n,v,_ in lich()];print('giọng đỉnh %.2f'%giong_dinh())
    if a[0]=='anh':
        xf.BUOC=30;L=cac_lop(k);ts=[float(x) for x in a[2:]];n=7;o=Image.new('RGB',(n*274,-(-len(ts)//n)*484),'white')
        for j,t in enumerate(ts):q=xf.khung(L,t).convert('RGB').resize((270,480),Image.LANCZOS);xf.ImageDraw.Draw(q).text((200,460),'%.2f'%t,fill='yellow');o.paste(q,(j%n*274,j//n*484))
        o.save(cc.S+a[1])
    if a[0]=='mov':[l.ghi() for l in (TRAM+NG+M+LOGO+[MOC])[int(a[1])::4]]
    if a[0]=='kiem':print('\n'.join(xf.giat(cac_lop(k))) or 'không giật')
    if a[0]=='xem':xf.xem(k,a[1])
    if a[0] in('thu','ghi'):
        import capcut_lib as Q;_sv=Q.Draft.save
        def save(D,*x,**y):them_tieng(D,Q.U,Q.SEC);return _sv(D,*x,**y)
        Q.Draft.save=save
        if a[0]=='thu':xf.dung(k,a[2],a[1],False,False)
        else:xf.dung(k,a[1],None,True,False)
