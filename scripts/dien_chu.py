"""Chữ khoá biết diễn: mỗi từ một chuyển động đúng nghĩa. Mỗi hàm nhận (o tờ vẽ, u giây kể từ lúc đọc, D thời lượng)."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
W,H=1080,1920
class Bo:
    def __init__(s,to_chu,to_trang,R,LIME,NV):s.to,s.tr,s.R,s.L,s.N=to_chu,to_trang,R,LIME,NV;s.kho={}
    def t(s,z,px,mau=None):
        k=(z,px,mau)
        if k not in s.kho:s.kho[k]=s.to(z,px,mau or s.L)
        return s.kho[k]
    def cai(s,z,px,x=540):                                # từng chữ cái: (tờ, tâm x)
        x0=x-s.R(z,px)/2;return [(c,x0+s.R(z[:i+1],px)-s.R(c,px)/2) for i,c in enumerate(z) if c!=' ']
hc=lambda v:1-(1-min(1,max(0,v)))**3
def nay(v,k=1.70158):v=min(1,max(0,v))-1;return v*v*((k+1)*v+k)+1          # vượt nhẹ rồi về
def tat(u,f,g):return np.sin(2*np.pi*f*u)*np.exp(-g*u)                      # rung tắt dần
kep=lambda v:min(1,max(0,v))
def ve(o,im,x,y,s=1.,sx=1.,sy=1.,r=0.,a=1.):
    a=kep(a)
    if a<=.01 or s*sx<=.01 or s*sy<=.01:return
    w,h=max(1,round(im.width*s*sx)),max(1,round(im.height*s*sy))
    if (w,h)!=im.size:im=im.resize((w,h),Image.BICUBIC)
    if abs(r)>.2:im=im.rotate(r,Image.BICUBIC,expand=True)
    if a<1:im=im.copy();im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    x,y=round(x-im.width/2),round(y-im.height/2);p,q=max(0,-x),max(0,-y)
    if p<im.width and q<im.height and x<W and y<H:o.alpha_composite(im,(max(0,x),max(0,y)),(p,q))
def nhoe(im,k,doc=False):                                 # nhoè chuyển động
    k=int(k)
    if k<3:return im
    q=np.asarray(im).astype('float32');q[...,:3]*=q[...,3:]/255
    if doc:q=q.transpose(1,0,2)
    s=np.zeros((q.shape[0],q.shape[1]+2*k,4),'float32')
    for j in np.linspace(0,2*k,11).astype(int):s[:,j:j+q.shape[1]]+=q/11
    if doc:s=s.transpose(1,0,2)
    s[...,:3]*=255/np.maximum(s[...,3:],1);return Image.fromarray(np.clip(s,0,255).astype('uint8'))
def lop(ham,x0,y0,x1,y1):                                 # vẽ hình nét mịn gấp đôi trong một ô
    im=Image.new('RGBA',(int(x1-x0)*2,int(y1-y0)*2),(0,0,0,0));ham(ImageDraw.Draw(im));return im.resize((int(x1-x0),int(y1-y0)),Image.LANCZOS)
def dan_lop(o,im,x,y):ve(o,im,x+im.width/2,y+im.height/2)
def net_vien(im):a=im.getchannel('A');v=ImageChops.subtract(a.filter(ImageFilter.MaxFilter(5)),a.filter(ImageFilter.MinFilter(3)));o=im.copy();o.putalpha(v);return o
def quet_sang(o,b,u,t0,box):                              # vệt sáng chạy qua chữ, chỉ sáng trên nét chữ
    v=(u-t0)/.45
    if not 0<v<1:return
    x0,y0,x1,y1=map(int,box);q=np.asarray(o.crop((x0,y0,x1,y1))).astype('float32').copy();w,h=x1-x0,y1-y0;xx=np.arange(w)[None]-np.arange(h)[:,None]*-.35;m=np.exp(-((xx-v*(w+h))/34)**2)[...,None];q[...,:3]+=(255-q[...,:3])*m*.9;o.paste(Image.fromarray(q.astype('uint8')),(x0,y0))
# ---------- các vai diễn ----------
def roi_chu(B,z,px,x,y,so=.028):                          # THANH: từng chữ rơi xoay rồi đứng thẳng, vệt sáng quét qua
    L=B.cai(z,px,x)
    def f(o,u,D):
        for i,(c,cx) in enumerate(L):
            v=(u-i*so)/.24
            if v>0:e=nay(v,2.2);ve(o,B.t(c,px),cx,y-150*(1-e),s=1+.35*(1-hc(v)),r=(38 if i%2 else -34)*(1-e),a=v*4)
        quet_sang(o,B,u,.42,(x-B.R(z,px)/2-60,y-px*.8,x+B.R(z,px)/2+60,y+px*.8))
    return f
def giai_ma(B,z,px,x,y,T=.62):                            # CÔNG TY CÔNG NGHỆ: ký tự nhảy mã rồi chốt từ trái sang
    x0=x-B.R(z,px)/2;r=np.random.default_rng(3);K='01#%<>/X7E'
    def f(o,u,D):
        for i,c in enumerate(z):
            if c==' ':continue
            cx=x0+B.R(z[:i+1],px)-B.R(c,px)/2;t=T*i/len(z)
            if u>=t+.12:ve(o,B.t(c,px),cx,y,s=1+.25*(1-hc((u-t-.12)/.12)))
            elif u>=t-.10:ve(o,B.t(K[int(r.integers(len(K)))],px,(255,255,255)),cx,y,a=.75)
        if u<T+.15:
            w=x0+B.R(z,px)*kep(u/T)+14;dan_lop(o,Image.new('RGBA',(int(px*.42),int(px*.86)),B.L+(255,)),w,y-px*.43)
    return f
def may_quay(B,z,px,x,y):                                 # VIDEO: khung ngắm chụm vào, chấm REC nháy
    im=B.t(z,px);w=B.R(z,px)
    def f(o,u,D):
        e=hc(u/.26);ve(o,im,x,y,s=.6+.4*nay(u/.24),a=u*9);k=1+.8*(1-e)+.018*np.sin(u*5);a=w/2*k+34;b=px*.62*k+22;q=int(255*kep(u/.1))
        def g(d):
            m=lambda X,Y:((X-x+W/2)*2,(Y-y+400)*2)
            for sx in(-1,1):
                for sy in(-1,1):X,Y=x+sx*a,y+sy*b;d.line([m(X-sx*46,Y),m(X,Y),m(X,Y-sy*34)],fill=(255,255,255,q),width=11,joint='curve')
            if u>.2 and (u*2.2)%1<.62:X,Y=x+a-20,y-b-26;d.ellipse([*m(X-11,Y-11),*m(X+11,Y+11)],fill=(255,70,60,255))
        dan_lop(o,lop(g,0,0,W,800),x-W/2,y-400)
    return f
def con_duong(B,z1,z2,px,x,y,buoc):                       # HÀNH TRÌNH: đường chạy vẽ ra, chấm sáng đi trước, chữ đi theo
    A,C=B.cai(z1,px,x),B.cai(z2,px,x);xa,xb=x-172,x+172
    def f(o,u,D):
        for L,yy,t0 in((A,y,0),(C,y+px*.95,.17)):
            for i,(c,cx) in enumerate(L):
                v=(u-t0-i*.035)/.22
                if v>0:ve(o,B.t(c,px),cx+190*(1-hc(v)),yy,r=-14*(1-hc(v)),a=v*4)
        v=hc((u-.10)/max(.5,D*.8));Y=y+px*1.62;pt=[(xa+(xb-xa)*q,Y-26*np.sin(q*np.pi*2.2)-q*14) for q in np.linspace(0,v,40)]
        if u>.1:
            def g(d):
                m=[((X-xa+30)*2,(Z-Y+80)*2) for X,Z in pt];d.line(m,fill=(255,255,255,235),width=10,joint='curve');X,Z=m[-1];p=20+5*np.sin(u*14);d.ellipse([X-p-14,Z-p-14,X+p+14,Z+p+14],fill=B.L+(90,));d.ellipse([X-p,Z-p,X+p,Z+p],fill=B.L+(255,))
            dan_lop(o,lop(g,0,0,404,160),xa-30,Y-80)
    return f
def khong_mot(B,px,x,y,t1,t2):                            # 0 đến 1: số 0 nảy lên, vạch chạy, số 1 vọt cao
    L=B.cai('0 đến 1',px,x);w={'0':0,'1':t2}
    def f(o,u,D):
        for i,(c,cx) in enumerate(L):
            t=w.get(c,t1+.03*i);v=(u-t)/.26
            if v<=0:continue
            m=B.L if c in w else (255,255,255);e=nay(v,2.4 if c in w else 1.2);dy=170*(1-e);z=1
            if c=='1':z=1+.16*np.exp(-max(0,u-t-.05)*3.2)+.0;dy-=14*np.exp(-max(0,u-t)*3)
            if c=='0' and u>.3:z=1+.03*np.sin((u-.3)*6)*np.exp(-(u-.3)*2)
            ve(o,B.t(c,px,m),cx,y+dy,s=z,a=v*5)
    return f
def cam_moc(B,z1,z2,px,x,y,t2):                           # CỘT MỐC: hai chữ nện xuống, cờ cắm bật lên, vòng sóng toả
    A,C=B.t(z1,px),B.t(z2,px)
    def f(o,u,D):
        q=8*tat(max(0,u-.1),13,11)+8*(tat(u-t2-.1,13,11) if u>t2+.1 else 0)
        for im,yy,t in((A,y,0),(C,y+px*1.03,t2)):
            v=(u-t)/.13
            if v>0:ve(o,im,x,yy+q,s=1+1.1*(1-hc(v)),a=v*2.5)
        t=u-t2-.12
        if t>0:
            e=nay(t/.3,2.5);h=118*e;X,Y=x+128,y-px*.42+q
            def g(d):
                R0=20+100*hc(t/.5);al=int(200*(1-kep(t/.5)))
                if al>6:d.ellipse([240-R0*2,360-R0*.7,240+R0*2,360+R0*.7],outline=B.L+(al,),width=8)
                d.line([(240,360),(240,360-h*2)],fill=(255,255,255,255),width=12);s=9*np.sin(u*9);d.polygon([(246,360-h*2),(246+116*e,360-h*2+34+s),(246,360-h*2+72)],fill=B.L+(255,))
            dan_lop(o,lop(g,0,0,240,220),X-120,Y-180)
    return f
def so_quay(B,z,px,x,y):                                  # ngày tháng: từng số quay như công tơ rồi dừng
    x0=x-B.R(z,px)/2
    def f(o,u,D):
        for i,c in enumerate(z):
            cx=x0+B.R(z[:i+1],px)-B.R(c,px)/2
            if c=='.':ve(o,B.t(c,px),cx,y,a=u*8);continue
            T_=.28+.05*i;v=kep(u/T_);p=(1-hc(v))*(5+i%3);j=int(np.floor(p));q=p-j;b=Image.new('RGBA',(int(px*1.6),int(px*1.12)))
            for k,Y in((j,q),(j+1,q-1)):im=B.t(str((int(c)+k)%10),px);ve(b,im,b.width/2,b.height/2+Y*px*1.1)
            ve(o,b,cx,y,a=u*8)
    return f
def nut_theo_doi(B,x,y,px=66):                            # THEO DÕI: nút bấm nở ra, con trỏ tới bấm, nút đổi màu có dấu tích
    t='Theo dõi';im1=B.tr('+  '+t,px);im2=B.tr('Đang theo dõi',px-8);w1,w2=B.R('+  '+t,px)+96,B.R('Đang theo dõi',px-8)+176
    def f(o,u,D):
        tb=.55;c=u>=tb;v=nay(u/.28,2);b=1-.10*np.exp(-((u-tb)/.05)**2);w=w1+(w2-w1)*(hc((u-tb)/.2) if c else 0);z=max(.01,v*b);h=128;m=B.L if c else (255,255,255)
        def g(d):d.rounded_rectangle([40,40,40+w*2,40+h*2],h,fill=m+(255,))
        k=lop(g,0,0,w+40,h+40);q=(im2 if c else im1).copy();q=Image.composite(Image.new('RGBA',q.size,B.N+(255,)),Image.new('RGBA',q.size,B.N+(0,)),q.getchannel('A'));ve(k,q,20+w/2+(42 if c else 0),20+h/2,a=1 if not c else (u-tb)/.1)
        if c:
            e=hc((u-tb-.05)/.18);P=[(20+62,20+66),(20+76,20+82),(20+104,20+48)];r=ImageDraw.Draw(k);r.line(P[:2] if e<.5 else P,fill=B.N+(255,),width=9,joint='curve')
        ve(o,k,x,y,s=z,a=u*9);t=u-tb
        if 0<t<.45:
            def g2(d):a=int(220*(1-t/.45));p=30+hc(t/.45)*60;d.rounded_rectangle([140-p,140-p,140+w*2+p,140+h*2+p],h+p,outline=B.L+(a,),width=8)
            dan_lop(o,lop(g2,0,0,w+140,h+140),x-w/2-70,y-h/2-70)
        e=hc((u-.12)/.36);X,Y=x+w1*.30+260*(1-e),y+40+230*(1-e);al=kep((u-.12)/.1)*(1-kep((u-tb-.45)/.2))
        if al>0:
            def g3(d):P=[(10,6),(10,118),(38,92),(58,136),(80,126),(60,84),(98,82)];d.polygon(P,fill=(255,255,255,255));d.line(P+P[:1],fill=B.N+(255,),width=7,joint='curve')
            ve(o,lop(g3,0,0,60,76),X+24,Y+30,s=1.25*(b if t>-.06 else 1),a=al)
    return f
def gap_nhau(B,trai,phai,px,x,y,giua=None,t2=.30,xa=560):  # hai cụm chạy lại, chạm nhau thì nảy và loé
    full=trai+(' '+giua if giua else '')+(' ' if giua or not trai.endswith('-') else '')+phai if giua else trai+phai
    x0=x-B.R(full,px)/2;cx1=x0+B.R(trai,px)/2;cx2=x0+B.R(full,px)-B.R(phai,px)/2;cg=x0+B.R(trai+' ',px)+B.R(giua,px)/2 if giua else 0
    def f(o,u,D):
        p=1-kep(u/t2)**2.4;k=u-t2;d=26*np.exp(-k*9)*abs(np.cos(k*16)) if k>0 else 0;sp=abs(xa*(kep((u+.03)/t2)**2.4-kep(u/t2)**2.4))
        ve(o,nhoe(B.t(trai,px),sp*.6),cx1-xa*p-d,y,a=u*8);ve(o,nhoe(B.t(phai,px),sp*.6),cx2+xa*p+d,y,a=u*8)
        if k>0:
            if giua:ve(o,B.t(giua,px,(255,255,255)),cg,y,s=nay(k/.22,3),a=k*10)
            if k<.4:
                def g(q):
                    for i in range(8):t=i*np.pi/4+.2;a,b=60+150*hc(k/.3),110+230*hc(k/.3);q.line([400+np.cos(t)*a,400+np.sin(t)*a*.7,400+np.cos(t)*b,400+np.sin(t)*b*.7],fill=(255,255,255,int(230*(1-k/.4))),width=9)
                dan_lop(o,lop(g,0,0,400,400),(cg or (cx1+cx2)/2)-200,y-200)
    return f
def bai_toan(B,px,x,y):                                   # BÀI TOÁN: chữ xáo trộn lộn xộn rồi tự xếp thành hàng, dấu hỏi lắc
    L=B.cai('BÀI TOÁN?',px,x);r=np.random.default_rng(11);P=[(r.uniform(-300,300),r.uniform(-190,60),r.uniform(-120,120)) for _ in L]
    def f(o,u,D):
        for i,((c,cx),(dx,dy,g)) in enumerate(zip(L,P)):
            e=nay((u-.05-i*.018)/.40,1.3) if u>.05 else 0
            if c=='?':ve(o,B.t(c,px,(255,255,255)),cx,y+150*(1-nay((u-.45)/.25,2.5)),r=11*np.sin((u-.45)*8)*np.exp(-max(0,u-.45)*.9),a=(u-.42)*9)
            else:ve(o,B.t(c,px),cx+dx*(1-e),y+dy*(1-e),r=g*(1-e),a=u*9)
    return f
def dan_nhau(B,z1,z2,px,x,y,t2):                          # hai dòng lao ngược chiều rồi khoá vào nhau
    def f(o,u,D):
        for im,yy,t,h in((B.t(z1,px),y,0,1),(B.t(z2,px),y+px*1.0,t2,-1)):
            v=(u-t)/.24
            if v>0:e=nay(v,1.6);e0=nay(v-.1,1.6);ve(o,nhoe(im,abs(e-e0)*260 if v<.9 else 0),x+h*820*(1-e)+h*10*np.exp(-u*.9),yy)
    return f
def hoi(B,z,px,x,y):                                      # câu hỏi: chữ nở, dấu hỏi to lên, lắc như đang nghĩ
    w=B.R(z+' ',px);q=B.R('?',px);x0=x-(w*.96+q)/2
    def f(o,u,D):ve(o,B.t(z,px),x0+w*.48,y,s=.6+.4*nay(u/.24,2),a=u*9);v=(u-.16)/.3;ve(o,B.t('?',px,(255,255,255)),x0+w*.96+q*.7,y-10,s=1.35*nay(v,3),r=13*np.sin(max(0,u-.3)*7)*np.exp(-max(0,u-.3)*.8),a=v*5)
    return f
def ke_chuyen(B,z1,z2,px,x,y):                            # CÂU CHUYỆN: dấu ngoặc mở, chữ được gõ ra như đang kể, con trỏ nháy
    q=B.t('“',int(px*2.0),(255,255,255));t=z1+z2
    def f(o,u,D):
        ve(o,q,x-118,y-px*.42,s=nay(u/.25,2.5),r=-10*(1-hc(u/.3)),a=kep(u*9)*.95);m=int(kep((u-.04)/.42)*len(t)+1e-6)
        for z,yy,k in((z1,y,min(m,len(z1))),(z2,y+px*.95,m-len(z1))):
            x0=x-B.R(z,px)/2
            for i,c in enumerate(z[:max(0,k)]):ve(o,B.t(c,px),x0+B.R(z[:i+1],px)-B.R(c,px)/2,yy)
        z,yy,k=(z1,y,m) if m<=len(z1) else (z2,y+px*.95,m-len(z1))
        if m<len(t) or (u*2.4)%1<.5:dan_lop(o,Image.new('RGBA',(9,int(px*.86)),(255,255,255,255)),x-B.R(z,px)/2+B.R(z[:k],px)+12,yy-px*.42)
    return f
def can_do(B,z1,z2,px,x1,x2,y,t2):                        # ĐÁNH | ĐỔI: hai bên bập bênh như cán cân, bên này lên bên kia xuống
    def f(o,u,D):
        k=max(0,u-t2-.1);g=78*np.sin(k*5.2+.0)*np.exp(-k*.75);v1,v2=u/.18,(u-t2)/.18
        ve(o,nhoe(B.t(z1,px),180*(1-hc(v1))),x1-420*(1-hc(v1)),y+g,r=-g*.10,s=1+g/900)
        if v2>0:ve(o,nhoe(B.t(z2,px),180*(1-hc(v2))),x2+420*(1-hc(v2)),y-g,r=-g*.10,s=1-g/900)
        if k>0:
            for xx,s in((x1,1),(x2,-1)):
                h=int(26+abs(g)*.8);up=g*s<0
                def q(d):a=[(60,20),(20,70),(100,70)] if up else [(60,70),(20,20),(100,20)];d.polygon(a,fill=(B.L if up else (255,255,255))+(int(240*kep(abs(g)/26)),))
                dan_lop(o,lop(q,0,0,60,45),xx-30,y+g*s+(-px*.95 if up else px*.62))
    return f
def len_doc(B,z,px,x,y):                                  # SỰ NGHIỆP: chữ dựng thành bậc thang đi lên, mũi tên vọt theo
    L=B.cai(z,px,x);w=B.R(z,px)
    def f(o,u,D):
        for i,(c,cx) in enumerate(L):
            v=(u-i*.032)/.24
            if v>0:q=np.exp(-max(0,u-.62)*4) if u>.62 else 1;ve(o,B.t(c,px),cx,y+210*(1-nay(v,1.8))-(i-3.5)*9*q*kep(v),a=v*4)
        v=hc((u-.15)/.55)
        if v>0:
            P=[(0,150),(.22,118),(.40,134),(.68,62),(1,14)];q=[]
            for s in np.linspace(0,v,50):q.append((40+s*w*2,2*(20+np.interp(s,[a for a,_ in P],[b for _,b in P]))))
            def g(d):
                d.line(q,fill=(255,255,255,235),width=13,joint='curve');X,Y=q[-1];d.polygon([(X+34,Y-24),(X-22,Y-26),(X+14,Y+30)],fill=(255,255,255,255))
            dan_lop(o,lop(g,0,0,w+70,200),x-w/2-20,y-px*.75-175)
    return f
def hinh_thanh(B,z,px,x,y):                               # SẢN PHẨM: nét phác hiện trước, màu đổ đầy từ dưới lên, vạch thước chạy
    im=B.t(z,px);nv=net_vien(B.t(z,px,(255,255,255)));bb=im.getbbox();w=B.R(z,px)
    def f(o,u,D):
        a=hc(u/.22);n2=nv.crop((0,0,max(1,int(nv.width*a)),nv.height));dan_lop(o,n2,x-im.width/2,y-im.height/2);v=hc((u-.18)/.38)
        if v>0:
            h=int(bb[3]-(bb[3]-bb[1])*v);q=im.crop((0,h,im.width,im.height));dan_lop(o,q,x-im.width/2,y-im.height/2+h)
            if v<.99:dan_lop(o,Image.new('RGBA',(int(w+60),5),(255,255,255,255)),x-w/2-30,y-im.height/2+h)
        quet_sang(o,B,u,.7,(x-w/2-40,y-px*.7,x+w/2+40,y+px*.7))
    return f
def lan_toa(B,z,px,x,y):                                  # CHIA SẺ: chữ phát ra từng lớp sóng lan rộng
    im=B.t(z,px);nv=net_vien(im)
    def f(o,u,D):
        for k in range(4):
            t=u-.12-k*.34
            if 0<t<.75:ve(o,nv,x,y,s=1+.62*hc(t/.75),a=.75*(1-t/.75))
        ve(o,im,x,y,s=(.5+.5*nay(u/.24,2.4))*(1+.035*np.exp(-((u-.12)%.34)*14)),a=u*9)
    return f
def nhin_lai(B,px,x,y):                                   # NHÌN LẠI: chữ nhoè được lấy nét, LẠI quay ngược một vòng về chỗ
    A,C=B.t('NHÌN',px),B.t('LẠI',px)
    def f(o,u,D):
        r=22*(1-hc(u/.32));im=A
        if r>.6:p=Image.new('RGBA',(A.width+80,A.height+80),B.L+(0,));p.alpha_composite(A,(40,40));q=p.getchannel('A').filter(ImageFilter.GaussianBlur(r));im=Image.new('RGBA',p.size,B.L+(255,));im.putalpha(q)
        ve(o,im,x,y,s=1.35-.35*hc(u/.32),a=u*7);v=(u-.14)/.38
        if v>0:e=hc(v);t=(1-e)*np.pi*1.2;ve(o,C,x+190*np.sin(t),y+px*.95-60*(1-np.cos(t)),r=-200*(1-e),a=v*4)
    return f
def ba_moc(B,cac,px):                                     # MỐC 1, 2, 3: ba cột cao dần mọc lên, mốc đang đọc sáng xanh
    def f(o,u,D):
        for j,(z,x,y,t,h) in enumerate(cac):
            v=(u-t)/.26
            if v<=0:continue
            nx=cac[j+1][3] if j<2 else 1e9;s=1-.6*kep((u-nx)/.15);e=nay(v,2);m=tuple(int(235*(1-s)+c*s) for c in B.L);hh=max(4,h*e)
            def g(d):d.rounded_rectangle([20,(h*1.2-hh)*2,20+300,h*2.4-4],26,fill=m+(int(150+90*s),))
            dan_lop(o,lop(g,0,0,170,h*1.2),x-85,y-h*1.2+0);ve(o,B.t(z,px,m if s>.5 else (255,255,255)),x,y-hh-px*.72,s=nay(v,2.6),a=v*5)
            q=u-t
            if q<.4:
                def g2(d):R0=30+90*hc(q/.4);d.ellipse([240-R0*2,240-R0*2,240+R0*2,240+R0*2],outline=B.L+(int(210*(1-q/.4)),),width=8)
                dan_lop(o,lop(g2,0,0,240,240),x-120,y-hh-px*.72-120)
    return f
def khac_nhau(B,z,px,x,y):                                # KHÁC NHAU: mỗi chữ cái một cỡ, một độ cao, một màu, cứ nửa giây đổi lại
    L=B.cai(z,px,x);r=np.random.default_rng(6);S=[[(r.uniform(.72,1.22),r.uniform(-30,30),r.uniform(-13,13),r.random()<.5) for _ in L] for _ in range(6)]
    def f(o,u,D):
        k=u/.3;i=min(5,int(k));w=hc((k-i)/.45)
        for (c,cx),a,b in zip(L,S[i-1] if i else S[0],S[i]):
            p=[a[q]*(1-w)+b[q]*w for q in range(3)];v=kep((u-.02*L.index((c,cx)))/.2);ve(o,B.t(c,px,B.L if b[3] else (255,255,255)),cx,y+p[1],s=p[0]*nay(v,2),r=p[2],a=v*5)
    return f
def phong(B,z,px,x,y):                                    # KHỞI NGHIỆP: phóng từ dưới lên như tên lửa, để lại vệt
    im=B.t(z,px)
    def f(o,u,D):
        v=kep(u/.36);e=hc(v);yy=y+980*(1-e);sp=980*(hc((u+.033)/.36)-e)
        for i in range(5):
            if v<1:ve(o,im,x,yy+sp*(i+1)*.55,a=.20*(1-i/5))
        ve(o,nhoe(im,sp*.5,True),x,yy+(9*tat(u-.36,9,7) if u>.36 else 0),a=1);t=u-.05
        if 0<t<.6:
            def g(d):
                r=np.random.default_rng(1)
                for i in range(16):X=60+r.random()*(W-120);l=r.uniform(120,420);Y=2300*(1-kep(t/.6)**.8)+r.uniform(-300,400);d.line([X*2-200,Y,X*2-200,Y+l],fill=(255,255,255,int(120*(1-t/.6))),width=5)
            dan_lop(o,lop(g,0,0,W,1150),0,y)
    return f
def den_roi(B,z1,z2,px,x,y,t2):                           # NGƯỜI SÁNG LẬP: chữ tối, đèn rọi quét qua làm sáng dần từng chữ
    A,C=B.t(z1,px),B.t(z2,px);A0,C0=B.t(z1,px,(120,126,150)),B.t(z2,px,(120,126,150))
    def f(o,u,D):
        for im,im0,yy,t in((A,A0,y,0),(C,C0,y+px*.95,t2)):
            q=u-t
            if q>0:
                ve(o,im0,x,yy,a=q*8);v=q/.4;w=im.width;m=np.clip((v*(w+160)-np.arange(w)-0)/110,0,1);n=np.asarray(im).copy();n[...,3]=(n[...,3]*m[None]).astype('uint8');ve(o,Image.fromarray(n),x,yy)
                if 0<v<1.1:
                    X=v*(w+160)-60;yy2,xx=np.mgrid[0:150,0:w];g=(np.clip(1-np.hypot((xx-X)/120,(yy2-75)/75),0,1)*130).astype('uint8');h=Image.new('RGBA',(w,150),(255,255,255,0));h.putalpha(Image.fromarray(g));ve(o,h,x,yy)
    return f
def ra_tu_sau(B,z1,z2,px,x,y,t2):                         # ĐẰNG SAU: chữ chui ra từ sau người
    def f(o,u,D):
        for im,yy,t in((B.t(z1,px),y,0),(B.t(z2,px),y+px*.95,t2)):
            v=(u-t)/.42
            if v>0:ve(o,im,x-430*(1-nay(v,1.2)),yy)
    return f
def tu_hoi(B,z,px,x,y):                                   # ĐANG THAM GIA: chữ cái từ mọi phía chạy về đứng chung hàng
    L=B.cai(z,px,x);m=len(L)
    def f(o,u,D):
        for i,(c,cx) in enumerate(L):
            t=2*np.pi*(i*.618%1);v=(u-i*.012)/.36;e=nay(v,1.2)
            if v>0:ve(o,B.t(c,px),cx+np.cos(t)*620*(1-e),y+np.sin(t)*520*(1-e),r=90*np.cos(t)*(1-e),a=v*4)
        q=(u-.5)
        if q>0:quet_sang(o,B,u,.5,(x-B.R(z,px)/2-40,y-px*.7,x+B.R(z,px)/2+40,y+px*.7))
    return f
def mo_kin(B,z,px,x,y):                                   # CÔNG KHAI: thanh che phủ kín như tài liệu mật, kéo ra lộ chữ
    im=B.t(z,px);w=int(B.R(z,px)+px*.4);h=int(px*1.12)
    def f(o,u,D):
        a=hc(u/.12);v=hc((u-.15)/.32);x0=x-w/2
        if v>0:q=im.crop((0,0,max(1,int(im.width/2-w/2+w*v)),im.height));dan_lop(o,q,x-im.width/2,y-im.height/2)
        if v<1:X0=x0+w*v;X1=x0+w*a;(X1-X0>2) and dan_lop(o,Image.new('RGBA',(int(X1-X0),h),B.L+(255,)),X0,y-h/2)
        if u>.45:quet_sang(o,B,u,.5,(x0-20,y-h*.7,x0+w+20,y+h*.7))
    return f
def khung_mat(B,z,px,x,y,mat=(535,800,215,262)):          # VIDEO: khung ngắm máy quay chụm vào đúng mặt người đang nói, chữ nằm trên
    im=B.t(z,px)
    def f(o,u,D):
        e=hc(u/.30);k=1+.55*(1-e)+.012*np.sin(u*5);a,b=mat[2]*k,mat[3]*k;q=int(255*kep(u/.1));ve(o,im,x,y,s=.6+.4*nay(u/.24),a=u*9)
        def g(d):
            m=lambda X,Y:(X*2,(Y-300)*2)
            for sx in(-1,1):
                for sy in(-1,1):X,Y=mat[0]+sx*a,mat[1]+sy*b;d.line([m(X-sx*70,Y),m(X,Y),m(X,Y-sy*70)],fill=(255,255,255,q),width=14,joint='curve')
            if u>.2 and (u*2.2)%1<.62:X,Y=mat[0]+a-34,mat[1]-b+36;d.ellipse([*m(X-13,Y-13),*m(X+13,Y+13)],fill=(255,70,60,255))
        dan_lop(o,lop(g,0,0,W,900),0,300)
    return f
def _nguoi(d,x,y,r,m):d.ellipse([x-r,y-r*2.5,x+r,y-r*.5],fill=m);d.pieslice([x-r*1.7,y-r*.2,x+r*1.7,y+r*3.6],180,360,fill=m)
def chu_de(B,so,kieu,tk,px=330):                          # chủ đề: số vẽ nét bên cạnh người, tới từ khoá thì đổ màu, hình nhỏ bên kia diễn đúng nghĩa
    trai=so in '13';xs,xh=(235,840) if trai else (840,235);im=B.t(so,px);nv=net_vien(B.t(so,px,(255,255,255)));nv.putalpha(nv.getchannel('A').filter(ImageFilter.MaxFilter(3)))
    def f(o,u,D):
        v=hc(u/.35);k=u-tk;ve(o,nv,xs,770+130*(1-v),s=.8+.2*nay(u/.35,2),a=u*7)
        if k>0:
            q=im.crop((0,int(im.height*(1-hc(k/.3))),im.width,im.height));z=1+.10*np.exp(-k*9)
            if q.height>1:dan_lop(o,q,xs-im.width/2,770-im.height/2+im.height-q.height)
        k-=.12
        if k<=0:return
        L=B.L+(255,);T=(255,255,255,255)
        def g(d):
            if kieu=='nguoi':                             # từng người một đứng vào đội hình
                for i,(x,y) in enumerate(((130,70),(75,190),(185,190),(30,310),(130,310),(230,310))):
                    e=nay((k-i*.09)/.2,2.6)
                    if e>0:_nguoi(d,(x+10)*2,y*2,21*2*e,L if i==0 else T)
            if kieu=='quyet':                             # ngã rẽ: đường chạy tới chỗ rẽ, chọn một nhánh thì sáng lên
                e=hc(k/.25);d.line([(270,680),(270,680-260*e)],fill=T,width=26)
                for sx,c in((-1,L),(1,(255,255,255,int(255-150*hc((k-.5)/.2))))):
                    w=hc((k-(.22 if sx>0 else .30))/.25)
                    if w>0:
                        X,Y=270+sx*150*w,420-250*w;d.line([(270,428),(X,Y)],fill=c,width=26 if sx>0 or k<.5 else 34);n=(sx*.51,-.86);t=(-n[1],n[0]);d.polygon([(X+n[0]*62,Y+n[1]*62),(X+t[0]*40,Y+t[1]*40),(X-t[0]*40,Y-t[1]*40)],fill=c)
            if kieu=='moc':                               # các mốc sáng dần từ dưới lên, cờ cắm ở đỉnh
                e=hc(k/.6);d.line([(200,690),(200,690-520*e)],fill=T,width=12)
                for i in range(4):
                    q=nay((k-i*.14)/.18,3)
                    if q>0:r=(25 if i<3 else 32)*q;Y=690-i*173;d.ellipse([200-r,Y-r,200+r,Y+r],fill=L)
                q=nay((k-.55)/.22,2)
                if q>0:d.line([(200,170),(200,170-140*q)],fill=T,width=12);s=9*np.sin(u*9);d.polygon([(206,170-140*q),(206+130*q,170-140*q+38+s),(206,170-140*q+80)],fill=L)
            if kieu=='chuyen':                            # bong bóng lời, ba chấm nhấp nháy như đang kể
                e=nay(k/.25,2.2);w,h=230*e,150*e;d.rounded_rectangle([270-w,330-h,270+w,330+h],70*max(e,.1),fill=T);d.polygon([(200,330+h-6),(300,330+h-6),(190,330+h+90*e)],fill=T)
                for i in range(3):r=27*(1+.35*np.sin(k*9-i*1.1));d.ellipse([270+(i-1)*105-r,330-r,270+(i-1)*105+r,330+r],fill=B.N+(255,) if e>.8 else T)
        dan_lop(o,lop(g,0,0,280,380),xh-135,590)
    return f
def hai_tu(B,z,px,x,y,t2):                                # từ khoá chủ đề: từng từ trồi lên có nhoè dọc, vạch chân chạy ra, vệt sáng quét
    w1,w2=z.split(' ',1);x0=x-B.R(z,px)/2;w=B.R(z,px);L=((B.t(w1,px),x0+B.R(w1,px)/2,0),(B.t(w2,px),x0+w-B.R(w2,px)/2,t2))
    def f(o,u,D):
        for im,cx,t in L:
            v=(u-t)/.27
            if v>0:e=nay(v,1.5);ve(o,nhoe(im,60*(1-hc(v)),True),cx,y+230*(1-e),a=v*5)
        k=hc((u-t2-.12)/.4)
        if k>0:
            a=(np.linspace(1,.0,int(w))*255).astype('uint8')[None].repeat(7,0);g=Image.new('RGBA',(int(w),7),(255,255,255,0));g.putalpha(Image.fromarray(a));dan_lop(o,g.crop((0,0,max(1,int(w*k)),7)),x0,y+px*.62)
        quet_sang(o,B,u,t2+.35,(x0-30,y-px*.7,x0+w+30,y+px*.55))
    return f
def len_sau(B,z,px,x,y):                                  # trồi lên từ sau đầu
    im=B.t(z,px)
    def f(o,u,D):v=u/.32;ve(o,im,x,y+190*(1-nay(v,1.6)),a=v*5)
    return f
