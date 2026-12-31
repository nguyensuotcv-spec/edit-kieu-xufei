#!/usr/bin/env python3
"""Bộ dựng clip anh Thanh (AVES) theo đúng video đã duyệt ngày 31/12/2026. Điền kịch bản JSON là ra, mỗi thứ một lớp riêng trong CapCut.
  aves.py kiem kb.json                               vùng an toàn TikTok, giật, chữ đè, ảnh quá nhanh, mật độ
  aves.py anh  kb.json ra.png [giây...]              bảng khung
  aves.py xem  kb.json ra.mp4                        video xem thử có đủ tiếng
  aves.py thu  kb.json "<thư mục dự án>" ra.json      chạy thử việc ghi, không đụng dự án
  aves.py ghi  kb.json "<thư mục dự án CapCut>"      ghi vào dự án (phải là bản nhân bản, CapCut phải tắt)
Định dạng kịch bản: references/kich-ban-aves.md"""
import sys,os,json,wave,subprocess,hashlib,shutil,numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import xf,icon,dien_chu as V
from PIL import Image,ImageDraw,ImageFilter
W,H=1080,1920;LIME,TR,NV=(221,232,54),(255,255,255),(31,38,67);SR=44100;f30=lambda t:round(t*30)/30;hc=lambda v:1-(1-min(1,max(0,v)))**3
KH=os.path.expanduser('~/Library/Containers/com.lemon.lvoverseas/Data/Library/Fonts/MontserratAVES-ExtraBold.ttf');FA=xf.ROOT+'/assets/fonts/MontserratAVES-ExtraBold.ttf'
if not os.path.exists(KH) and os.path.isdir(os.path.dirname(KH)):shutil.copy(FA,KH)       # CapCut chỉ đọc font trong thư mục của nó
FT=KH if os.path.exists(KH) else FA;xf.PX[FT]=6.2;TG=xf.ROOT+'/assets/tieng/xufei/';Z=1.2
R=lambda t,px:xf.rong(t,FT,px)
rong=lambda t,px,ng=False:R(t,px)+(px*.14 if ng else 0)
def vua(t,px,mx,ng):r=rong(t,px,ng);return px if r<=mx else int(px*mx/r)
def loc(x,a,b):X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*((f>a)&(f<b)),len(x))
class Mv(xf.Mov):
    def __init__(s,a,b,tang,ten,khoa):xf.Lop.__init__(s,'mov',f30(a),f30(b),tang,ten=ten+'_'+hashlib.md5(repr(khoa).encode()).hexdigest()[:8]);s.phan=[];s._yen=None
class Anh(Mv):                       # một ảnh = một clip: trượt vào 12 khung có nhoè, rồi tiến rất chậm
    def __init__(s,a,b,file,o,tam,ben):
        s.y0,s.h={'kin':(0,H),'tren':(0,H//2),'duoi':(H//2,H//2)}[o];s.f,s.o,s.tam,s.ben,s.im=file,o,tam,ben,None
        Mv.__init__(s,a,b,{'kin':3,'tren':3.1,'duoi':3.2}[o],'anh',(file,os.path.getmtime(file),o,tam,ben,round(b-a,2),1))
    def cat(s,z):
        if s.im is None:
            i=xf.mo(s.f).convert('RGB');q=max(W/i.width,s.h/i.height)*1.06;s.im=i.resize((int(i.width*q)+1,int(i.height*q)+1),Image.LANCZOS)
            if q>1:s.im=s.im.filter(ImageFilter.UnsharpMask(3,50,2))
            y=np.arange(H,dtype='float32');c=.35*np.exp(-((y-200)/130)**4) if s.o!='duoi' else 0*y;c=np.maximum(c,.5*np.exp(-((y-1250)/220)**4) if s.o!='tren' else 0);s.toi=(1-c)[s.y0:s.y0+s.h,None,None]      # tối nhẹ đúng chỗ đặt chữ
        w,h=s.im.size;q=min(w/W,h/s.h)/z;a,b=W*q,s.h*q;l=min(max(0,s.tam[0]*w-a/2),w-a);t=min(max(0,s.tam[1]*h-b/2),h-b)
        return np.asarray(s.im.transform((W,s.h),Image.AFFINE,(q,0,l,0,q,t),Image.BICUBIC),'float32')*s.toi
    def ve(s,u):
        p=s.cat(1+.05*u/(s.t1-s.t0));o=np.zeros((H,W,4),'float32');Y=slice(s.y0,s.y0+s.h);v=u+1/30
        if v>=.4:o[Y,:,:3]=p;o[Y,:,3]=255
        else:
            for f in np.linspace(0,1,9):
                d=int(round((1-hc((v-f/60)/.4))*W))
                if d>=W:continue
                if s.ben>0:o[Y,d:,:3]+=p[:,:W-d];o[Y,d:,3]+=255
                else:o[Y,:W-d,:3]+=p[:,d:];o[Y,:W-d,3]+=255
            n=np.maximum(o[...,3:]/255,1);o[...,:3]/=n;o[...,3]/=9
        return Image.fromarray(np.clip(o+.5,0,255).astype('uint8'))
class Logo(Mv):                      # biểu tượng bật nở, chữ AVES quét ra, vệt sáng chạy qua
    def __init__(s,a,b,y,w):
        Mv.__init__(s,a,b,6,'logo',(y,w,round(b-a,2)));i=Image.open(xf.ROOT+'/assets/thuong-hieu/aves-ngang-nen-toi.png').convert('RGBA');s.y,s.w=y,w;s.im=i.resize((w,int(w*i.height/i.width)),Image.LANCZOS);s.moc=int(w*340/1154)
    def ve(s,u):
        u+=1/30
        if u>1.3 and s._yen is not None:return s._yen
        o=Image.new('RGBA',(W,H));w,h=s.im.size;x0,y0=(W-w)//2,int(s.y-h/2);g=np.exp(-max(0,u-.12)*4.5)*min(1,u/.12)*.55 if u<1.25 else 0
        if g>.01:
            r=int(w*.75);yy,xx=np.mgrid[-r:r:4,-r:r:4]/r;al=(np.clip(1-np.hypot(xx,yy*2.1),0,1)**2*255*g).astype('uint8');q=Image.new('RGBA',al.shape[::-1],LIME+(0,));q.putalpha(Image.fromarray(al));V.ve(o,q.resize((2*r,2*r),Image.BICUBIC),W/2,s.y)
        e=min(1,u/.27);z=.45+.67*hc(e/.62) if e<.62 else 1.12-.12*(lambda v:v*v*(3-2*v))((e-.62)/.38);V.ve(o,s.im.crop((0,0,s.moc,h)),x0+s.moc/2,s.y,s=z,a=u/.08);v=hc((u-.12)/.4)
        if u>.12:n=np.asarray(s.im.crop((s.moc,0,w,h))).copy();xx=np.arange(n.shape[1]);n[...,3]=(n[...,3]*np.clip((v*(len(xx)+60)-xx)/60,0,1)[None]).astype('uint8');o.alpha_composite(Image.fromarray(n),(int(x0+s.moc-26*(1-v)),y0))
        t=(u-.5)/.55
        if 0<t<1:n=np.asarray(s.im).astype('float32');xx=np.arange(w)[None]+np.arange(h)[:,None]*.5;n[...,:3]+=(255-n[...,:3])*np.exp(-((xx-(t*(w+240)-60))/28)**2)[...,None]*.95;o.alpha_composite(Image.fromarray(n.astype('uint8')),(x0,y0))
        if u>1.3:s._yen=o
        return o
class Icon(Mv):                      # icon bật ra cạnh chữ, chậm hơn chữ 2 khung, rồi đứng yên
    def __init__(s,a,b,ten,x,y,co,mau):Mv.__init__(s,a,b,8.6,'icon_'+ten,(x,y,co,mau,round(b-a,2)));s.im,s.x,s.y=icon.ve(ten,co,mau),x,y
    def ve(s,u):
        if u>.3 and s._yen is not None:return s._yen
        o=Image.new('RGBA',(W,H));v=min(1,(u+1/30)/.23);z=.6+.48*hc(v/.7) if v<.7 else 1.08-.08*(v-.7)/.3;V.ve(o,s.im,s.x,s.y,s=z,a=(u+1/30)/.1)
        if u>.3:s._yen=o
        return o
class TheoDoi(Mv):
    def __init__(s,a,b,y):
        Mv.__init__(s,a,b,8.5,'theodoi',(y,round(b-a,2)))
        def chu(t,px,m):f=xf.font(FT,px);w=int(R(t,px))+px;h=int(px*1.7);c=Image.new('L',(w,h));ImageDraw.Draw(c).text((w/2,h/2),t,font=f,fill=255,anchor='mm');o=Image.new('RGBA',(w,h),tuple(m)+(0,));o.putalpha(c);return o
        s.f=V.nut_theo_doi(V.Bo(lambda t,px,m=LIME:chu(t,px,m),lambda t,px:chu(t,px,TR),R,LIME,NV),540,y)
    def ve(s,u):o=Image.new('RGBA',(W,H));s.f(o,u+1/30,s.t1-s.t0);return o
class Ket(Mv):                       # khung cuối của người dẫn mờ dần và tối lại
    def __init__(s,a,b,im,k):Mv.__init__(s,a,b,.5,'ket',k);s.im=im
    def ve(s,u):
        e=min(1,u/.6);e=e*e*(3-2*e)
        if e>=1:s._k=q=getattr(s,'_k',None) or s.im.filter(ImageFilter.GaussianBlur(30))
        else:q=s.im.filter(ImageFilter.GaussianBlur(30*e)) if e>.01 else s.im
        z=1+.05*u/(s.t1-s.t0);q=q.transform((W,H),Image.AFFINE,(1/z,0,W/2-W/2/z,0,1/z,H/2-H/2/z),Image.BICUBIC);x=np.asarray(q,'float32')*(1-.42*e)+np.array(NV,'float32')*.25*e;return Image.fromarray(np.dstack([np.clip(x,0,255),np.full((H,W),255)]).astype('uint8'))
class Nguoi(Mv):                     # người tách nền, chỉ phần đầu, đặt trên chữ để chữ nằm sau đầu
    def __init__(s,a,b,file,tu,den):Mv.__init__(s,a,b,5.7,'nguoi',(file,round(tu,3),round(b-a,3),den));s.g=(file,tu);s.y=den;s.f=None
    def tach(s):
        import do_tho;d=s.t1-s.t0;m=xf.CACHE+'/tach_%d.mov'%os.getpid();n=[do_tho.cu(x) for x in('tach_nguoi','doan')];subprocess.run([n[0],s.g[0],'%.4f'%s.g[1],'%.4f'%d,m],check=True,stdout=subprocess.DEVNULL);y0,y1=s.y
        x=np.frombuffer(subprocess.run([n[1],m,'0','%.4f'%(d+.05),str(W),str(H)],capture_output=True).stdout,'uint8');os.remove(m);x=x[:len(x)//(W*H*4)*(W*H*4)].reshape(-1,H,W,4)[:,y0:y1][...,[2,1,0,3]].astype('float32');al=x[...,3:].copy();x[...,:3]=np.clip(x[...,:3]*255/np.maximum(al,1),0,255)
        f=np.asarray(phu(),'float32')[y0:y1];a=f[...,3:]/255;x[...,:3]=x[...,:3]*(1-a)+f[...,:3]*a;c=np.ones(y1-y0,'float32');c[-120:]=np.linspace(1,0,120);x[...,3]=al[...,0]*c[None,:,None];s.f=x.astype('uint8')
    def ve(s,u):
        if s.f is None:s.tach()
        o=np.zeros((H,W,4),'uint8');o[s.y[0]:s.y[1]]=s.f[min(len(s.f)-1,int(u*30+.5))];return Image.fromarray(o)
def phu():                           # lớp xanh AVES suốt clip: mỏng đều 12%, tan êm và đậm dần về mép trên và dưới
    y=np.arange(H,dtype=float);em=lambda u:(lambda u:u*u*(3-2*u))(np.clip(u,0,1));a=np.maximum.reduce([np.full(H,.12),.44*em((620-y)/620),.5*em((y-1380)/540)])*255
    o=np.zeros((H,W,4),'uint8');o[...,:3]=(27,40,92);o[...,3]=np.floor(a[:,None]+np.random.default_rng(3).random((H,W)));return Image.fromarray(o)
# ---------- ráp ----------
class Bo:
    def __init__(s,p):
        kb=s.kb=json.load(open(p));goc=os.path.dirname(os.path.abspath(p));s.P=lambda f:os.path.join(goc,os.path.expanduser(f));s.L=[];s.C=[];s.S=[];s.nh=0;t=0;s.D=[]
        for d in kb['doan']:b=f30(t+d['dai']);s.D.append(dict(t=t,den=b,file=s.P(d['file']),tu=float(d['tu'])));t=b
        s.HET=t;s.KET=f30(t+kb.get('ket',2.6)) if kb.get('ket',2.6) else t;s.neo=kb.get('neo',[546,612]);s.chu_()
        if s.KET>s.HET:s.ket_()
        s.series();s.L+=[xf.Lop('anh',0,s.KET,5,phu(),540,960,{},ten='phuxanh')]
    def tieng(s,t,ten,bac):
        if ten:s.S.append((t,ten,bac))
    def vao(s,t,a,b,y,px,mau=LIME,x=540,mx=824,ng=True,trai=None,cao=60,tang=8):
        px=vua(t,px,mx,ng);w=rong(t,px,ng);x=x if trai is None else trai+w/2;a=f30(a);s.C.append(xf.Lop('chu',a,f30(b),tang,None,x,y,{'a':[(0,0),(.2,1)],'y':[(0,y+cao),(.3,y)]},chu=t,co=px,font=FT,mau=mau,nghieng=ng,ten='khoa' if mau==LIME else 'chu',sang=mau==TR));return px,x,w
    def bup(s):s.nh+=1;return 'bup_nho_%d'%((s.nh-1)%3+1)
    def tren_anh(s,a):return any(q['t']-.01<=a<q['den'] for q in s.kb.get('anh',[]) if q.get('o','kin')!='tren') or any(q['t']-.01<=a<q['den'] for q in s.kb.get('anh',[]))
    def chu_(s):
        kb=s.kb
        for q in kb.get('anh',[]):
            i=kb['anh'].index(q);ben=-1 if i%2 else 1;s.L.append(Anh(q['t'],q['den'],s.P(q['file']),q.get('o','kin'),q.get('tam',[.5,.5]),ben));s.tieng(q['t'],q.get('tieng','vut_anh_trai' if i%2 else 'vut_anh_phai'),-7)
        for q in kb.get('chu',[]):
            duoi=s.tren_anh(q['t']) and not q.get('tren');mx=620 if duoi else 824;ng=not q.get('dung',False)
            if 'khoa' in q:
                y=q.get('y',1290 if duoi else 430);px=q.get('px',110 if duoi else 135);ic=q.get('icon');co=int(px*1.05)
                if ic:px=vua(q['khoa'],px,mx-co-24,ng);co=int(px*1.05);w=rong(q['khoa'],px,ng);x0=540-(w+co+24)/2;s.vao(q['khoa'],q['t'],q['den'],y,px,trai=x0+co+24,mx=9999,ng=ng);s.L.append(Icon(f30(q['t'])+2/30,q['den'],ic,x0+co/2,y,co,q.get('mau_icon','trang')))
                else:s.vao(q['khoa'],q['t'],q['den'],y,px,mx=mx,ng=ng)
                s.tieng(q['t'],q.get('tieng',s.bup()),q.get('bac',-8))
            else:s.vao(q['dan'],q['t'],q['den'],q.get('y',1190 if duoi else 320),q.get('px',54),TR,mx=mx,ng=False,cao=40);s.tieng(q['t'],q.get('tieng'),-10)
        for i,q in enumerate(kb.get('chu_de',[])):
            w=R(q['so'],230)+40;kh=q['khoa'];px=min(vua(z,128,820-w,True) for z,_ in kh);rg=max([rong(z,px,True) for z,_ in kh]+[R(q['dan'],50)]);x0=540-(w+rg)/2;m=len(kh);Y=[410] if m==1 else [375,490];y0=300 if m==1 else 270
            s.vao(q['so'],q['t'],q['den'],(y0+Y[m-1])/2+18,230,TR,trai=x0,ng=False);s.vao(q['dan'],q['t'],q['den'],y0,50,TR,trai=x0+w,ng=False,cao=40);s.tieng(q['t'],s.bup(),-8)
            for j,(z,t) in enumerate(kh):s.vao(z,t,q['den'],Y[j],px,trai=x0+w)
            s.tieng(kh[0][1]+.05,'chu_de_%d'%(i%4+1),-4)
        for q in kb.get('vien',[]):
            im=Image.new('RGBA',(400,188),TR+(0,));ImageDraw.Draw(im).rounded_rectangle([0,0,399,187],94,fill=TR+(255,));a=f30(q['t']-.05);K=lambda:{'a':[(0,0),(.2,1)]};x,y=q['x'],q.get('y',310)
            s.C.append(xf.Lop('anh',a,f30(q['den']),7,xf.giua(im.resize((200,94),Image.LANCZOS)),x,y,K(),ten='vien'));s.C.append(xf.Lop('chu',a,f30(q['den']),8,None,x,y,K(),chu=q['chu'],co=46,font=FT,mau=NV,ten='chu',phang=True));s.tieng(q['t'],s.bup(),-6)
        for q in kb.get('ten_series',[]):                       # "0 đến 1": mỗi từ vào đúng lúc đọc, luôn một tiếng riêng
            px=vua('0 đến 1',q.get('px',170),824,False);tt=q.get('chu','0 đến 1').split();i=0;t_=' '.join(tt)
            sau=q.get('sau_dau',False);y=q.get('y',540 if sau else 430)
            if sau:s.sau(q)
            for z,t in zip(tt,q['moc']):s.vao(z,t,q['den'],y,px,TR if z=='đến' else LIME,cao=110 if sau else 60,tang=5.5 if sau else 8,x=540-R(t_,px)/2+R(t_[:i],px)+R(z,px)/2,ng=False);i+=len(z)+1
            s.tieng(q['moc'][0],'hai_not_tinh',-4)
        for q in kb.get('logo',[]):s.L.append(Logo(q['t']-.12,q['den'],q.get('y',432),q.get('rong',720)));s.tieng(q['t'],'logo',-2)
        for q in kb.get('theo_doi',[]):a=q['t']-.55;s.L.append(TheoDoi(a,q['den'],q.get('y',440)));s.tieng(a+.05,'bup_nho_2',-8);s.tieng(q['t'],'tach',-11);s.tieng(q['t']+.06,'ting_doi',-9)
        for q in kb.get('tieng',[]):s.tieng(q['t'],q['ten'],q.get('bac',-8))
    def sau(s,q):                    # chữ nằm sau đầu: chỉ làm lúc hình đang ở cỡ rộng và không đổi cỡ
        a,b=f30(q['moc'][0]-.05),f30(q['den']);d=next((d for d in s.D if d['t']<=a+1e-3 and b<=d['den']+1e-3),None);z=[v for t,v in s.moc()];Q=s.moc();g=lambda t:float(np.interp(t,[x for x,_ in Q],z))
        if not d:raise SystemExit('Chữ sau đầu ở giây %.2f vắt qua hai đoạn quay, dời hoặc bỏ sau_dau'%a)
        if max(g(t) for t in np.arange(a,b-.04,1/30))>1.01:raise SystemExit('Chữ sau đầu ở giây %.2f trùng lúc hình phóng to, thêm zoom "ve" trước đó'%a)
        y=np.arange(H);n=np.zeros((H,W,4),'uint8');n[...,:3]=NV;n[...,3]=(.55*np.clip((1150-y)/550,0,1)*255)[:,None];s.L.append(xf.Lop('anh',a,b,5.2,Image.fromarray(n),540,960,{'a':[(0,0),(.2,1)]},ten='nentoi'));s.L.append(Nguoi(a,b,d['file'],d['tu']+a-d['t'],tuple(s.kb.get('dau',[540,1040]))))
    def ket_(s):
        d=s.D[-1];z=[v for _,v in s.moc()][-1];nx,ny=s.neo;im=xf.khung_video(d['file'],d['tu']+d['den']-d['t']-1/30);im=xf.kin(im).transform((W,H),Image.AFFINE,(1/z,0,nx-nx/z,0,1/z,ny-ny/z),Image.BICUBIC);a,b=s.HET,s.KET
        s.L.append(Ket(a,b,im,(d['file'],d['tu'],d['den']-d['t'],z,b-a)));s.vao(s.kb.get('ket_dan','Hành trình khởi nghiệp từ'),a+.35,b,800,54,TR,ng=False,cao=40);px=vua('0 đến 1',150,824,False);i=0
        for j,z_ in enumerate(('0','đến','1')):s.vao(z_,a+.62+j*.1,b,930,px,TR if j==1 else LIME,x=540-R('0 đến 1',px)/2+R('0 đến 1'[:i],px)+R(z_,px)/2,ng=False);i+=len(z_)+1
        s.L.append(Logo(a+.75,b,1075,620));s.tieng(a+.62,'hai_not_tinh',-4);s.tieng(a+.87,'logo',-3)
    def series(s):
        t=s.kb.get('series','Series hành trình từ 0 đến 1 cùng AVES')
        for x,y,q,m in ((t,190,24,{'0 đến 1':LIME} if '0 đến 1' in t else None),(s.kb['tap'].upper(),224,22,None)):s.C.append(xf.Lop('chu',0,s.HET,9,None,126+R(x,q)/2,y,{},chu=x,co=q,font=FT,mau=TR,sang=True,doan=m,ten='series'))
    # ---- zoom: hai cỡ, đỉnh đầu đứng yên ----
    def moc(s):
        q=[(0,Z),(.3,1.001)] if s.kb.get('mo_lui',True) else [(0,1.001)];co=q[-1][1]
        for t,k in s.kb.get('zoom',[]):
            t=float(t);n=[]
            if k=='vao':n=[(f30(t-.07),1.001),(f30(t-.07)+8/30,Z)]
            elif k=='ve':n=[(f30(t),Z),(f30(t)+.3,1.001)]
            elif k=='vao_ngay':n=[(f30(t)-1/30,1.001),(f30(t),Z)]
            elif k=='ve_ngay':n=[(f30(t)-1/30,Z),(f30(t),1.001)]
            elif k=='chu_de':n=([(f30(t)-1/30,Z)] if co==Z else [])+[(f30(t),1.001),(f30(t)+13/30,Z)]
            elif k=='cham':n=[(f30(t),1.001),(f30(t)+1.2,Z)]
            else:raise SystemExit('Không có kiểu zoom '+k)
            if n[0][1]!=co:raise SystemExit('Zoom ở giây %.2f kiểu "%s" không khớp: hình đang ở cỡ %s'%(t,k,'gần' if co==Z else 'rộng'))
            if n[0][0]<q[-1][0]-1e-6:raise SystemExit('Zoom ở giây %.2f sát cú trước quá'%t)
            q+=n;co=q[-1][1]
        return q
    def hinh(s):
        Q=s.moc();z_=lambda t:float(np.interp(t,[a for a,_ in Q],[b for _,b in Q]));nx,ny=s.neo;L=[];g=s.kb.get('giong')
        for d in s.D:
            # cú đổi cỡ tức thì thành một vết cắt; chỗ hình đứng yên thì chỉ tách khi đoạn sắp quá 4 keyframe
            nhay={round(y[0],3) for x,y in zip(Q,Q[1:]) if y[0]-x[0]<.04 and x[1]!=y[1]};cat=[d['t']];dem=0
            for x,y in zip(Q,Q[1:]):
                if y[0]<=d['t']+.02 or x[0]>=d['den']-.02:continue
                if round(y[0],3) in nhay:
                    if d['t']+.05<y[0]<d['den']-.05:cat.append(f30(y[0]));dem=0
                elif x[1]==y[1]:
                    m=f30((x[0]+y[0])/2)
                    if dem>=2 and cat[-1]+.1<m<d['den']-.1:cat.append(m);dem=0
                else:dem+=2
            cat.append(d['den'])
            for a,b in zip(cat,cat[1:]):
                q=[(a,z_(a))]+[x for x in Q if a+.02<x[0]<b-.02]+[(b,z_(b-1/30 if round(b,3) in nhay else b))];q=[x for j,x in enumerate(q) if not(0<j<len(q)-1 and abs(q[j-1][1]-x[1])<1e-6 and abs(q[j+1][1]-x[1])<1e-6)]
                while len(q)>2 and abs(q[0][1]-q[1][1])<1e-6:q=q[1:]
                while len(q)>2 and abs(q[-1][1]-q[-2][1])<1e-6:q=q[:-1]
                cx=lambda z:W/2+(W/2-nx)*(z-1);cy=lambda z:H/2+(H/2-ny)*(z-1);im=len({round(x[1],5) for x in q})==1;kf={} if im else {'s':[(t-a,z) for t,z in q],'x':[(t-a,cx(z)) for t,z in q],'y':[(t-a,cy(z)) for t,z in q]}
                l=xf.Lop('video',a,b,-1,None,cx(q[0][1]),cy(q[0][1]),kf,file=d['file'],tu=d['tu']+a-d['t'],ten='loi',tieng=0.,tinh=q[0][1] if im else 1.);l.nhan=True;L.append(l)
        for q in s.kb.get('goc_khac',[]):L.append(xf.Lop('video',f30(q['t']),f30(q['den']),2,None,540,960,{},file=s.P(q['file']),tu=float(q['tu']),ten='gockhac'))
        return L
    def lop(s):return s.hinh()+s.L+s.C
    # ---- tiếng ----
    def giong(s):                    # (giây, dài, file, giây trong file): cắt đúng theo hình, mỗi đoạn một mảnh riêng
        g=s.kb.get('giong',{});r=[]
        for d,x in zip(s.D,s.kb['doan']):
            f=g.get(x['file']);p=s.P(f) if f else xf.CACHE+'/tieng_%s.wav'%hashlib.md5((d['file']+str(os.path.getmtime(d['file']))).encode()).hexdigest()[:10]
            if not f and not os.path.exists(p):subprocess.run(['afconvert','-f','WAVE','-d','LEI16@%d'%SR,'-c','1',d['file'],p],check=True)
            r.append((d['t'],d['den']-d['t'],p,d['tu']))
        return r
    def tron(s):
        import do_tho;N=int(s.KET*SR);v=np.zeros(N);nho={}
        for t,dai,p,tu in s.giong():
            if p not in nho:nho[p]=do_tho.tieng(p)
            x=nho[p][int(tu*SR):int((tu+dai)*SR)].copy();n=min(220,len(x)//2);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);i=int(t*SR);x=x[:N-i];v[i:i+len(x)]+=x
        v*=s.G();K=loc(v,250,9000);m=lambda z,i,n:20*np.log10(max([np.sqrt((z[j:j+1764]**2).mean()) for j in range(i,max(i+1,i+n-1764),882) if len(z[j:j+1764])] or [0])+1e-9);nen=20*np.log10(np.sqrt((K[np.abs(K)>.01]**2).mean()))-3;tr=np.percentile(np.abs(v),99.95);SOM={'vut_tram':.2,'logo':.35,'lap_lanh':.27};o=[];tg=np.zeros(N)
        for t,n,b in sorted(s.S):
            x=do_tho.tieng(TG+n+'.wav');a=max(0,t-SOM.get(n,0));g=10**((np.clip(m(K,int((a+SOM.get(n,0))*SR),min(len(x),13000)),nen-7,nen+3)+b-m(loc(x,250,9000),0,len(x)))/20);g=float(min(g,tr*.75/np.abs(x).max()));o.append((a,n,round(g,3),min(len(x)/SR,s.KET-a)));i=int(a*SR);x=x[:N-i]*g;tg[i:i+len(x)]+=x
        nh=np.zeros(N);vn=0
        if s.kb.get('nhac'):x=do_tho.tieng(s.P(s.kb['nhac']));x=np.tile(x,-(-N//len(x)))[:N] if len(x)<N else x[:N];gv=loc(v,300,3400);gm=loc(x,300,3400);vn=float(10**((20*np.log10(np.sqrt((gv[np.abs(gv)>.01]**2).mean()))-s.kb.get('nhac_duoi_giong',23)-20*np.log10(np.sqrt((gm**2).mean())+1e-9))/20));nh=x*vn
        return v,tg,nh,o,round(min(vn,2),4)
    def G(s):return s.kb.get('muc_giong',.82)
    def ghi_tieng(s,Dr,U,SEC):
        us=lambda t:int(round(t*30))*SEC//30;u6=lambda t:int(round(t*SEC));_,_,_,o,vn=s.tron();q=[];gop=[]
        for t,dai,p,tu in s.giong():
            if gop and gop[-1][2]==p and abs(gop[-1][3]+gop[-1][1]-tu)<.012:gop[-1][1]+=dai
            else:gop.append([t,dai,p,tu])
        for t,dai,p,tu in gop:x=Dr.music(p,'Giọng',u6(tu+dai),us(t),us(t+dai),volume=s.G());x['source_timerange']={'start':u6(tu),'duration':us(t+dai)-us(t)};q.append(x)
        Dr.add_track('audio',q,'XF giong')
        import do_tho
        if vn:
            import_=s.P(s.kb['nhac']);dn=len(do_tho.tieng(import_))/SR;q=[];t=0
            while t<s.KET-.05:e=min(s.KET,t+dn);q.append(Dr.music(import_,'Nhạc nền',u6(dn),us(t),us(e),volume=vn));t=e
            Dr.add_track('audio',q,'XF nhac')
        hang=[]
        for a,n,g,dai in sorted(o):
            x=Dr.music(TG+n+'.wav',n,u6(dai),u6(a),u6(a+dai),volume=g)
            for z in hang:
                e=z[-1]['target_timerange']
                if e['start']+e['duration']<=u6(a):z.append(x);break
            else:hang.append([x])
        for j,z in enumerate(hang):Dr.add_track('audio',z,'XF tieng %d'%j)
        for j,t in enumerate(Dr.d['tracks']):
            if t['type']!='audio':
                for x in t['segments']:x['render_index']=0 if j==0 else 11000+j;x['track_render_index']=j
def kiem(b):
    e=xf.giat(b.lop());n=[];C=[l for l in b.C if l.loai=='chu']
    for l in C:
        w=rong(l.chu,l.co,l.nghieng);x0,x1=l.cx-w/2,l.cx+w/2;t='%s ở giây %.2f'%(l.chu,l.t0)
        if x0<118 or x1>962:e.append('SÁT MÉP '+t)
        if l.cy>820 and l.t0<b.HET and (x1>862 or l.cy+l.co*.5>1420):e.append('TIKTOK CHE '+t)
        if l.cy<175:e.append('SÁT MÉP TRÊN '+t)
        if l.t1-l.t0<.45:n.append('chữ hiện quá nhanh: '+t)
        if l.ten!='series' and l.tang!=5.5 and 560<l.cy-l.co*.4<1180 and l.t0<b.HET and not b.tren_anh(l.t0):e.append('CHE MẶT hoặc ngực '+t)
        if l.t0<b.HET<l.t1-.01:e.append('CHỮ LẤN SANG ĐOẠN KẾT '+t)
    for i,l in enumerate(C):
        for m in C[i+1:]:
            if min(l.t1,m.t1)-max(l.t0,m.t0)>.04 and abs(l.cx-m.cx)<(rong(l.chu,l.co)+rong(m.chu,m.co))/2-8 and abs(l.cy-m.cy)<(l.co+m.co)*.36:e.append('CHỮ ĐÈ NHAU %s / %s ở giây %.2f'%(l.chu,m.chu,max(l.t0,m.t0)))
    for q in b.kb.get('anh',[]):
        if q['den']-q['t']<2.5:n.append('ảnh ở giây %.1f chỉ giữ %.1f giây, nên khoảng 3'%(q['t'],q['den']-q['t']))
    ph=b.HET/60;gk=b.kb.get('goc_khac',[]);tb=round(b.HET/120*3.5)
    if len(gk)>tb+1:n.append('đổi góc %d lần, nên khoảng %d'%(len(gk),tb))
    for q in gk:
        if not 2.5<=q['den']-q['t']<=4.5:n.append('góc khác ở giây %.1f dài %.1f giây, nên 3 đến 4'%(q['t'],q['den']-q['t']))
    che=sum(q['den']-q['t'] for q in b.kb.get('anh',[]) if q.get('o','kin')!='duoi')
    if che>.4*b.HET:n.append('ảnh chiếm %.0f%% video, nên dưới 40%%'%(100*che/b.HET))
    if len(b.kb.get('zoom',[]))/ph>30:n.append('zoom dày quá')
    if not b.kb.get('giong'):n.append('chưa có giọng đã lọc ồn, chạy do_tho.py loc trước')
    if not b.kb.get('nhac'):n.append('chưa có nhạc nền')
    print('Dài %.2f giây + kết %.1f. %d chữ, %d clip, %d tiếng'%(b.HET,b.KET-b.HET,len(C),len(b.L)-1,len(b.S)));[print('LỖI',x) for x in e];[print('NHẮC',x) for x in n]
    if not e:print('Không có lỗi')
    return not e
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2:print(__doc__);sys.exit(1)
    b=Bo(a[1]);xf.cac_lop=lambda kb:b.lop();kb={'canh':[{'t':0,'den':b.KET,'loai':'nguoi','loi':0}]}
    if a[0]=='kiem':sys.exit(0 if kiem(b) else 1)
    if a[0]=='anh':
        L=b.lop();xf.BUOC=30;ts=[float(x) for x in a[3:]] or list(np.arange(.5,b.KET,max(1,b.KET/27)));o=Image.new('RGB',(9*212,-(-len(ts)//9)*376),'white')
        for j,t in enumerate(ts):q=xf.khung(L,t).convert('RGB').resize((209,372),Image.LANCZOS);ImageDraw.Draw(q).text((165,355),'%.2f'%t,fill='yellow');o.paste(q,(j%9*212,j//9*376))
        o.save(a[2])
    if a[0]=='xem':
        t=xf.CACHE+'/aves_%d'%os.getpid();xf.xem(kb,t+'.mp4');v,s,m,_,_=b.tron();o=v+s+m;o*=min(1,.95/np.abs(o).max());import do_tho;do_tho.ghi_wav(t+'.wav',o)
        if not os.path.exists(xf.CACHE+'/ghep'):subprocess.run(['swiftc','-O',D+'/ghep.swift','-o',xf.CACHE+'/ghep'],check=True)
        subprocess.run([xf.CACHE+'/ghep',t+'.mp4',a[2],t+'.wav','0','%.4f'%b.KET,'0'],check=True);os.remove(t+'.mp4');os.remove(t+'.wav');print('Đã xuất',a[2])
    if a[0] in('ghi','thu'):
        if not kiem(b):raise SystemExit('Còn lỗi, chưa ghi.')
        import capcut_lib as Q;cu=Q.Draft.save
        def save(Dr,*x,**y):Dr.d['tracks']=[t for t in Dr.d['tracks'] if t['type']!='audio' or not str(t.get('name','')).startswith('XF ')];b.ghi_tieng(Dr,Q.U,Q.SEC);return cu(Dr,*x,**y)
        Q.Draft.save=save;xf.dung(kb,a[2],a[3] if a[0]=='thu' else None,a[0]=='ghi',False)
