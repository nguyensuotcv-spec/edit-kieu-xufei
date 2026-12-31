#!/usr/bin/env python3
"""Bộ 29 tiếng động tự tổng hợp theo số đo 11 video @xufei.xiaomi. Không chép âm thanh của ai.
python3 tieng.py <thư mục ra>          tạo các file wav 48 kHz
python3 tieng.py <thư mục ra> --trang nghe.html   thêm trang nghe thử có nút bấm"""
import sys,os,wave,base64,html
import numpy as np
SR=48000
def T(d):return np.arange(int(d*SR))/SR
def loc(x,g):
    n=len(x);X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(n,1/SR);w=g(f);return np.fft.irfft(X*(w[:,None] if x.ndim>1 else w),n,axis=0)
def dai(a,b,k=6):return lambda f:1/np.sqrt((1+(a/np.maximum(f,1))**k)*(1+(f/b)**k))
def nhieu(n,s,a,b):
    q=np.random.default_rng(s).standard_normal((n+4096,2));q=loc(q,dai(a,b))[2048:2048+n];return q/np.abs(q).max()
def hai(x,p=0):return np.stack([x*np.sqrt((1-p)/2)*1.414,x*np.sqrt((1+p)/2)*1.414],1)
def dat(o,x,t,g=1):
    i=int(t*SR);n=min(len(x),len(o)-i);o[i:i+n]+=x[:n]*g;return o
def nen(d):return np.zeros((int(d*SR),2))
def vang(x,d,s,mix):   # vang ngắn cho đuôi mềm
    n=int(d*SR);h=nhieu(n,s,900,9000)*np.exp(-T(d)[:n]*5/d)[:,None];L=len(x)+n
    y=np.fft.irfft(np.fft.rfft(x,L,axis=0)*np.fft.rfft(h,L,axis=0),L,axis=0);y=y/np.abs(y).max()*np.abs(x).max()*mix;y[:len(x)]+=x;return y
def not_(f,d,v,hai_am=((1,1),(2,.25),(3,.12)),a=.002,p=0):
    t=T(d);return hai(sum(g*np.sin(2*np.pi*f*k*t)*np.exp(-v*(1+.35*(k-1))*t) for k,g in hai_am)*np.minimum(1,t/a)*np.minimum(1,(d-t)/.02),p)
def nhap(s=1,d=.03,f=(3100,5600)):
    t=T(d);q=nhieu(len(t),s,1800,14000)
    return q*np.exp(-t*260)[:,None]+hai(.5*sum(np.sin(2*np.pi*k*t) for k in f)*np.exp(-t*330))
def gio(d,s,a,b,dinh,rong):
    n=int(d*SR);u=np.linspace(0,1,n);e=np.exp(-((u-dinh)/rong)**2)*np.minimum(1,np.minimum(u,1-u)/.06);x=nhieu(n,s,a,b)*e[:,None];x[:,0]*=1.15-.4*u;x[:,1]*=.75+.4*u;return x
def quet(d,s,f0,f1,mu,e):   # nhiễu quét tần: chồng các dải hẹp
    n=int(d*SR);u=np.linspace(0,1,n);c=np.log2(f0)+(np.log2(f1/f0))*u**mu;x=np.zeros((n,2))
    for i,f in enumerate(np.geomspace(min(f0,f1)/1.5,max(f0,f1)*1.5,26)):x+=nhieu(n,s+i,f/1.12,f*1.12)*np.exp(-((np.log2(f)-c)/.35)**2)[:,None]
    return x*e(u)[:,None]
def bo():
    k={}
    k['tach']=nhap(1)
    o=nen(.16);dat(o,nhap(1),0);dat(o,nhap(5),.08,.85);k['tach_doi']=o
    n=int(.09*SR);t=np.arange(n)/SR;h=np.abs(nhieu(n,9,20,420)[:,0]);x=nhieu(n,21,1000,8000)*(.35+1.3*h/h.max())[:,None]*(np.minimum(1,t/.004)*np.where(t<.05,1,np.exp(-(t-.05)*60)))[:,None];k['xoet_giay']=loc(x,lambda f:1/(1+(f/1500)**2)**.7)
    t=T(.6);f=3000+960*np.minimum(1,t/.045);x=.9*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)+.45*np.sin(2*np.pi*1980*t)*np.exp(-t*12)+.2*np.sin(2*np.pi*7920*t)*np.exp(-t*20);k['ting']=vang(hai(x*np.minimum(1,t/.0015)*np.minimum(1,(.6-t)/.05)),.4,2,.15)
    o=nen(1.0);dat(o,not_(2600,.85,5,p=-.5),0);dat(o,not_(3200,.85,5,p=.5),.08,.95);k['ting_doi']=vang(o,.5,3,.2)
    o=nen(.8);dat(o,not_(1100,.6,7,((1,1),(3.82,.5)),p=-.2),0);dat(o,not_(1100,.6,7,((1,.6),(3.82,1)),p=.2),.15);k['hai_not_tinh']=vang(o,.4,4,.18)
    o=nen(1.1)
    for i,(f,g) in enumerate(((1108,1),(1319,.8),(1568,.7))):dat(o,not_(f,1.0,4,((1,1),(2,.18)),.006,(-.4,0,.4)[i]),i*.012,g)
    k['chuong_am']=vang(o,.6,5,.25)
    o=nen(1.5);dat(o,quet(.32,40,5000,13000,.8,lambda u:u**.6*np.minimum(1,(1-u)/.15))*.5,0)
    r=np.random.default_rng(3)
    for i in range(10):dat(o,not_(r.uniform(6000,11500),.12,45,((1,1),),p=r.uniform(-.8,.8)),i*.028,.16)
    for i,f in enumerate((2093,2637,3136,3520)):dat(o,not_(f,1.1,4,((1,1),(2,.2)),p=(-.5,.5,-.2,.2)[i]),.27+i*.02,.4)
    k['lap_lanh']=vang(o,.7,6,.25)
    o=nen(1.3)
    for i,f in enumerate((2000,2300,2700,3300,4200)):dat(o,not_(f,.9,5,((1,1),(2,.2)),p=(-.6,.6,-.3,.3,0)[i]),i*.055,.5+.1*i)
    k['chuong_chay_len']=vang(o,.6,7,.25)
    x=gio(.5,60,90,900,.45,.2);t=T(.5);x+=hai(.5*np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-((t-.24)/.1)**2));k['vut_tram']=x*.35/np.abs(x).max()+gio(.5,61,260,1500,.45,.17)*.65
    k['bup_gio']=loc(gio(.09,70,500,14000,.35,.3),lambda f:1/(1+(f/1100)**2)**.7)
    t=T(.06);f=500+500*np.minimum(1,t/.03);k['poc']=hai(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*70)*np.minimum(1,t/.0015))+nhap(8,.06)*.12
    t=T(.12);f=950-350*np.minimum(1,t/.08);k['bup_mem']=vang(hai(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*38)*np.minimum(1,t/.004)),.15,9,.2)
    o=nen(.16);dat(o,nhap(11,.03,(2300,4800)),0);dat(o,nhieu(int(.04*SR),12,900,12000)*np.exp(-T(.04)*90)[:,None],.008,.4);dat(o,nhap(13,.03,(1900,4100)),.052,.9);k['man_trap']=o
    # ---- thêm cho kênh AVES: logo, chủ đề, bụp nhỏ, gõ chữ
    for i,f0 in enumerate((620,740,880)):
        t=T(.16);f=f0*(1-.32*np.minimum(1,t/.07));k['bup_nho_%d'%(i+1)]=vang(hai((np.sin(2*np.pi*np.cumsum(f)/SR)+.25*np.sin(4*np.pi*np.cumsum(f)/SR))*np.exp(-t*30)*np.minimum(1,t/.002))+nhap(30+i,.16)*.10,.15,31+i,.15)
    for i,f in enumerate((1568,1760,1976,2349)):      # bốn chủ đề cùng một tiếng, nốt cao dần
        o=nen(1.0);dat(o,nhap(40),0,.45);dat(o,not_(f,.9,5.5,((1,1),(2,.3),(3,.1))),.02);dat(o,not_(f*1.5,.8,6,((1,1),(2,.2)),p=.3),.10,.7);k['chu_de_%d'%(i+1)]=vang(o,.5,41+i,.2)
    o=nen(2.0);dat(o,quet(.37,50,700,7000,1.3,lambda u:u**1.8*np.minimum(1,(1-u)/.08))*.5,0);t=T(.4)      # logo: gió dâng, chạm, hợp âm sáng ngân; điểm chạm ở 0,35 giây
    dat(o,hai(np.sin(2*np.pi*(150*t+30*(1-np.exp(-30*t))/30*4))*np.exp(-t*11)*np.minimum(1,t/.003)*np.minimum(1,(.4-t)/.05)),.35,.55)
    for i,(f,g) in enumerate(((1046.5,1),(1318.5,.8),(1568,.8),(2093,.7),(3136,.35))):dat(o,not_(f,1.5,3.2,((1,1),(2,.22),(3,.08)),.003,(-.5,.5,-.25,.25,0)[i]),.35+i*.022,.42*g)
    r=np.random.default_rng(8)
    for i in range(9):dat(o,not_(r.uniform(5200,9500),.14,35,((1,1),),p=r.uniform(-.8,.8)),.42+i*.05,.07)
    k['logo']=vang(o,.9,52,.28)
    o=nen(.62)
    for i in range(6):dat(o,nhap(60+i,.03,(2300+150*i,4300+200*i)),i*.1,(.8,.65,.75,.6,.7,1)[i])
    k['go_chu']=o
    # ---- tiếng dài đúng bằng chuyển động: to nhất lúc chạy nhanh nhất, chạy từ mép vào giữa hai tai, có tiếng chạm khi dừng
    def truot(d,s,a,b,ben,cham=0,giay=0):
        n=int(d*SR);u=np.linspace(0,1,n);e=np.minimum(1,u/.12)*(1-u)**1.35;c=np.log2(b)+(np.log2(a)-np.log2(b))*u;x=np.zeros((n,2))
        for i,f in enumerate(np.geomspace(a/1.5,b*1.5,20)):x+=nhieu(n,s+i,f/1.15,f*1.15)*np.exp(-((np.log2(f)-c)/.8)**2)[:,None]
        x*=e[:,None];g=.85*(1-u)**1.5;x[:,0]*=1-g*(ben>0);x[:,1]*=1-g*(ben<0);x/=np.abs(x).max()
        if giay:x+=giay*quet(d,s+40,1400,6500,.7,lambda v:np.minimum(1,v/.1)*(1-v)**1.2)*(.5+.5*np.abs(nhieu(n,s+70,20,300)[:,:1])*2)
        o=np.zeros((n+int(.2*SR),2));o[:n]=x
        if cham:t=T(.18);f=230-90*np.minimum(1,t/.06);dat(o,hai(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*26)*np.minimum(1,t/.003))+nhap(s+3,.18)*.12,d*.82,cham)
        return o
    k['vut_anh_phai']=truot(.42,300,170,1300,1,.55);k['vut_anh_trai']=truot(.42,340,170,1300,-1,.55);k['vut_lat']=truot(.6,380,170,1500,-1,.5,.35)
    k['luot_phai']=truot(.24,420,380,3200,1,.3);k['luot_trai']=truot(.24,460,380,3200,-1,.3)
    t=T(.5);u=t/.5;x=quet(.5,500,180,1100,1.0,lambda u:np.sin(np.pi*u**1.4)**1.6);k['zoom_vao']=x
    r=np.random.default_rng(17);n=int(1.5*SR);x=nhieu(n,600,1500,11000)*.16*(1+.7*np.sign(np.sin(2*np.pi*100*np.arange(n)/SR)))[:,None]      # tia hàn: rè 100 Hz và nổ lách tách
    for i in range(70):dat(x,nhieu(240,601+i,2500,13000)*np.exp(-np.arange(240)/45)[:,None],r.uniform(0,1.4),r.uniform(.2,1))
    k['tia_han']=x*np.interp(np.arange(n)/n,[0,.03,.55,1],[0,1,.7,0])[:,None]
    return k
MO={'tach':('Tách','Viên nhãn trắng mở ra','7644117285057121553',26.7),'tach_doi':('Tách đôi','Viên nhãn quan trọng, chữ phụ hiện','7642242048489196818',7.2),'xoet_giay':('Xoẹt giấy','Khung hình trượt ngang nhường chỗ cho chữ','7651450765516508434',5.15),'ting':('Ting','Nhãn đánh số ý, chữ có tin vui','7651450765516508434',6.8),'ting_doi':('Ting đôi','Chữ khoá của một ý mới','7712008847023525141',12.7),'hai_not_tinh':('Hai nốt tinh','Tên riêng, tên series, luôn dùng lại đúng tiếng này','7644117285057121553',16.95),'chuong_am':('Chuông ấm','Chữ khoá kết quả, lợi ích','7712008847023525141',25.8),'lap_lanh':('Lấp lánh rồi ting','Chữ đẹp nhất bài, có hạt sáng','7712008847023525141',23.5),'chuong_chay_len':('Chuông chạy lên','Khoảnh khắc lớn, bất ngờ','7682171772438990101',50.65),'vut_tram':('Vút trầm','Cú loé sang ý mới','7679017453686426901',3.85),'bup_gio':('Bụp gió','Chữ lao ngang hoặc trượt vào','7679017453686426901',20.57),'poc':('Pốc','Nhãn nhỏ, icon bật ra','7679017453686426901',7.6),'bup_mem':('Bụp mềm','Chữ cảm xúc nở ra','7644117285057121553',6.55),'bup_nho_1':('Bụp nhỏ 1','Chữ highlight nở hoặc trồi','7644117285057121553',6.55),'bup_nho_2':('Bụp nhỏ 2','Như trên, nốt cao hơn để không lặp','7644117285057121553',45.87),'bup_nho_3':('Bụp nhỏ 3','Như trên','7644117285057121553',45.87),'chu_de_1':('Chủ đề 1','Nhãn Chủ đề 1','7651450765516508434',6.8),'chu_de_2':('Chủ đề 2','Nhãn Chủ đề 2','7651450765516508434',10.82),'chu_de_3':('Chủ đề 3','Nhãn Chủ đề 3','7651450765516508434',10.82),'chu_de_4':('Chủ đề 4','Nhãn Chủ đề 4','7651450765516508434',10.82),'logo':('Logo AVES','Mỗi lần logo hiện, luôn đúng tiếng này','7712008847023525141',23.5),'go_chu':('Gõ chữ','Ngày tháng, chữ gõ từng ký tự','7611255133673901319',35.27),'vut_anh_phai':('Vút ảnh từ phải','Ảnh trượt vào từ phải','7679017453686426901',20.57),'vut_anh_trai':('Vút ảnh từ trái','Ảnh trượt vào từ trái','7679017453686426901',32.08),'vut_lat':('Lật áp phích','Áp phích lật như trang giấy','7679017453686426901',3.85),'luot_phai':('Lướt chữ từ phải','Chữ lao vào từ phải','7679017453686426901',35.65),'luot_trai':('Lướt chữ từ trái','Chữ lao vào từ trái','7679017453686426901',29.27),'zoom_vao':('Zoom vào','Hình phóng nhẹ theo từ khoá','7712008847023525141',17.87),'tia_han':('Tia hàn','Ảnh xưởng hàn, tiếng thật của vật','7654042046558162192',15.53),'man_trap':('Màn trập','Ảnh chụp hiện ra, chùm ảnh','7625603284002147591',3.28)}
def ghi(p,x):
    x=x/np.abs(x).max()*.5;i=np.nonzero(np.abs(x).max(1)>.0015)[0][-1]+1;x=x[:i];f=min(i,240);x[-f:]*=np.linspace(1,0,f)[:,None]
    with wave.open(p,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
    m=np.abs(x).max(1);e=np.convolve(m,np.ones(96)/96,'same');q=np.nonzero(e>e.max()*.1)[0];P=np.abs(np.fft.rfft(x.mean(1)))**2;fr=np.fft.rfftfreq(len(x),1/SR);return (q[-1]-q[0])/SR,(P*fr).sum()/P.sum(),fr[P.argmax()]
if __name__=='__main__':
    ra=sys.argv[1];os.makedirs(ra,exist_ok=True);h=''
    for n,x in bo().items():
        p=os.path.join(ra,n+'.wav');d,c,m=ghi(p,x);print('%-16s dài %.0f ms, tâm %.0f Hz, mạnh nhất %.0f Hz'%(n,d*1000,c,m))
        ten,dung,v,s=MO[n];h+='<tr><td><button data-s="data:audio/wav;base64,%s">Nghe</button></td><td><b>%s</b><br><small>%s</small></td><td>%s</td><td><a href="https://www.tiktok.com/@xufei.xiaomi/video/%s" target="_blank">…%s</a><br>giây <b>%s</b></td></tr>'%(base64.b64encode(open(p,'rb').read()).decode(),ten,n,html.escape(dung),v,v[-6:],('%.2f'%s).replace('.',','))
    if '--trang' in sys.argv:
        open(sys.argv[sys.argv.index('--trang')+1],'w').write('<!DOCTYPE html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Nghe thử sound effect</title><style>body{font:16px/1.5 system-ui;margin:24px auto;max-width:820px;padding:0 16px;color:#1F2643}h1{font-size:24px}table{border-collapse:collapse;width:100%}td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left;vertical-align:top}button{background:#DDE836;color:#1F2643;border:0;border-radius:8px;padding:10px 16px;font-weight:700;cursor:pointer}small{color:#667}</style><h1>Nghe thử 29 tiếng</h1><p>Bấm Nghe, rồi mở video Xu Fei tới đúng giây bên phải để so. Tiếng nào khác, bạn ghi tên tiếng và nói khác thế nào.</p><table><tr><th></th><th>Tiếng</th><th>Dùng khi</th><th>So với video</th></tr>'+h+'</table><script>let a;document.onclick=e=>{const s=e.target.dataset.s;if(s){a&&a.pause();a=new Audio(s);a.play()}}</script></html>')
