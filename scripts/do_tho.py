#!/usr/bin/env python3
"""Dựng thô: soát nguồn hình và tiếng TRƯỚC khi làm chữ, ảnh, nhạc. Chỉ đọc, không sửa dự án CapCut.
  do_tho.py nguon "<thư mục dự án CapCut | thư mục clip>" --ra bang.jpg   mọi clip trong kho phương tiện, bảng khung, lỗi hình
  do_tho.py tieng <clip hoặc wav>                                          ồn nền, ù điện, vỡ tiếng, tiếng lạ ở giây nào
  do_tho.py loc   <clip hoặc wav> <ra.wav> [--muc 100] [--nghe nghe.html]  chỉ giữ giọng nói, giữ nguyên giờ, đo trước và sau
  do_tho.py khop  <clip chính diện> <clip góc khác>                        hai máy có quay cùng lúc không, lệch mấy giây
  do_tho.py goc   <tiếng.wav> [--tranh 11.2-14.1,18-21]                    gợi ý chỗ đổi góc: 3 đến 4 lần mỗi 2 phút, mỗi lần 3 đến 4 giây"""
import sys,os,json,glob,re,subprocess,tempfile,base64,struct,wave,numpy as np
D=os.path.dirname(os.path.abspath(__file__));KHO=os.path.expanduser('~/Library/Caches/edit-kieu-xufei/');SR=44100
def cu(ten):                                    # biên dịch công cụ swift khi cần
    os.makedirs(KHO,exist_ok=True);s,b=D+'/%s.swift'%ten,KHO+ten
    if not os.path.exists(b) or os.path.getmtime(b)<os.path.getmtime(s):subprocess.run(['swiftc','-O',s,'-o',b],check=True,stderr=subprocess.DEVNULL)
    return b
def doc_wav(p):
    b=open(p,'rb').read();i=12;ch,sr=1,SR
    while i+8<=len(b):
        k,n=b[i:i+4],struct.unpack('<I',b[i+4:i+8])[0]
        if k==b'fmt ':ch,sr=struct.unpack('<HI',b[i+10:i+16])
        if k==b'data':x=np.frombuffer(b[i+8:i+8+n][:n//2*2],'<i2').astype(float)/32768;return x[:len(x)//ch*ch].reshape(-1,ch).mean(1)
        i+=8+n+n%2
    raise SystemExit('Không đọc được '+p)
def tieng(p):                                   # tiếng của clip bất kỳ, một kênh 44100
    if not os.path.exists(p):raise SystemExit('Không thấy file: '+p)
    with tempfile.TemporaryDirectory() as t:
        r=subprocess.run(['afconvert','-f','WAVE','-d','LEI16@%d'%SR,'-c','1',p,t+'/a.wav'],capture_output=True,text=True)
        if r.returncode:raise SystemExit('Clip không có tiếng hoặc không mở được: '+p)
        return doc_wav(t+'/a.wav')
def ghi_wav(p,x):
    with wave.open(p,'w') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
def muc(x,h=441):n=len(x)//h;return 20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6)    # dB mỗi 10 mili giây
def doan(m,ng,noi=.12):                         # các đoạn to hơn ngưỡng, nối khe ngắn
    o=[];q=m>ng
    for i in np.nonzero(q)[0]:
        if o and i/100-o[-1][1]<=noi:o[-1][1]=(i+1)/100
        else:o.append([i/100,(i+1)/100])
    return o
def do(x):
    m=muc(x);nen=np.percentile(m,8);g=np.percentile(m,80);ng=nen+max(6,(g-nen)*.42);d=doan(m,ng);noi=[s for s in d if s[1]-s[0]>=.22];la=[]
    for a,b in d:
        if b-a<.22 and all(b<s[0]-.15 or a>s[1]+.15 for s in noi):la.append((a,b,m[int(a*100):int(b*100)+1].max()-nen))
    f=np.abs(np.fft.rfft(x*np.hanning(len(x))))**2;fr=np.fft.rfftfreq(len(x),1/SR);P=lambda u,v:10*np.log10(f[(fr>u)&(fr<v)].mean()+1e-12)
    return dict(nen=nen,giong=g,noi=noi,la=la,vo=int((np.abs(x)>=.995).sum()),u=max(P(49.5,50.5)-P(53,60),P(99.5,100.5)-P(104,112)),xi=P(6000,12000)-P(300,3000))
def bao(r):
    k=r['giong']-r['nen'];print('Giọng %.1f dB, nền lặng %.1f dB, chênh %.0f dB: %s'%(r['giong'],r['nen'],k,'sạch' if k>=45 else 'nên lọc' if k>=25 else 'ồn nặng, lọc và nghe kỹ'))
    print('Vỡ tiếng: %s'%('không' if r['vo']<=20 else '%d mẫu chạm trần, %s'%(r['vo'],'nhẹ, nghe lại chỗ nói to' if r['vo']<400 else 'nặng, tìm lần quay khác')));print('Ù điện 50/100 Hz: %s'%('có (%.0f dB)'%r['u'] if r['u']>14 else 'không rõ'))
    print('Tiếng lạ giữa khoảng lặng: %s'%(', '.join('%.2f giây (+%.0f dB)'%(a,z) for a,b,z in r['la']) or 'không thấy'));print('Ồn, ho, đằng hắng trùng lúc nói thì máy không chắc bắt được: Phải nghe.')
def tach(x,wd=100):                             # bản chỉ còn giọng, cùng độ dài, cùng giờ
    with tempfile.TemporaryDirectory() as t:
        ghi_wav(t+'/a.wav',np.concatenate([x,np.zeros(SR//2)]));subprocess.run([cu('loc_giong'),t+'/a.wav',t+'/b.wav',str(wd)],check=True,stdout=subprocess.DEVNULL);y=doc_wav(t+'/b.wav')
    if len(y)<len(x) or np.abs(y).max()<1e-3:raise SystemExit('Bộ lọc giọng không ra tiếng. Dùng "Giảm tiếng ồn" hoặc "Tách giọng nói" trong CapCut thay thế.')
    n=min(len(x),SR*40);L=2**int(np.ceil(np.log2(n*2)));c=np.fft.irfft(np.conj(np.fft.rfft(x[:n],L))*np.fft.rfft(y[:n],L));k=int(np.argmax(c[:SR]));y=y[k:k+len(x)];return np.pad(y,(0,len(x)-len(y))),k
def la_that(a,x,y):                             # tiếng lạ thật là thứ bộ lọc bỏ đi; còn lại là âm tiết ngắn
    m0,m1=muc(x),muc(y);return [q for q in a['la'] if (m0-m1)[int(q[0]*100):int(q[1]*100)+1].min()>9]
def loc(vao,ra,wd,nghe):
    x=tieng(vao);y,k=tach(x,wd)
    a=do(x);a['la']=la_that(a,x,y);m0,m1=muc(x),muc(y);v=np.zeros(len(m0),bool)
    for s,e in a['noi']:v[int(s*100):int(e*100)]=1
    g=m0[v].mean()-m1[v].mean();y=np.clip(y*10**(min(g,3)/20),-1,1);ghi_wav(ra,y);m1=muc(y)
    F=lambda z,u,w:(lambda f,fr:10*np.log10(f[(fr>u)&(fr<w)].mean()+1e-12))(np.abs(np.fft.rfft(z))**2,np.fft.rfftfreq(len(z),1/SR));mat=(F(x,2000,7000)-F(x,200,1500))-(F(y,2000,7000)-F(y,200,1500))
    q=~v;print('Đã lọc %s: khoảng lặng %.1f → %.1f dB, giọng %.1f → %.1f dB, bù trễ %d mẫu, dài %.2f giây như cũ'%(ra,m0[q].mean(),m1[q].mean(),m0[v].mean(),m1[v].mean(),k,len(y)/SR))
    mat_noi=[(s,e) for s,e in a['noi'] if m0[int(s*100):int(e*100)].mean()-m1[int(s*100):int(e*100)].mean()>9]
    print('Độ sáng giọng: %s'%('mất %.1f dB dải cao, giọng có thể đục, thử --muc 80'%mat if mat>4 else 'giữ được'));print('Chỗ giọng bị nuốt, phải nghe lại: %s'%(', '.join('%.1f-%.1f'%z for z in mat_noi) or 'không thấy'))
    if nghe:
        ds=[('Tiếng lạ',max(0,p-.6),e+.6) for p,e,_ in a['la'][:8]]+[('Giọng bị nhỏ đi',max(0,p-.3),min(e,p+4)) for p,e in mat_noi[:6]]+[('Mẫu giọng',p,min(e+1,p+6)) for p,e in a['noi'][::max(1,len(a['noi'])//4)][:4]]
        def the(z,p,e):
            with tempfile.NamedTemporaryFile(suffix='.wav') as t:ghi_wav(t.name,z[int(p*SR):int(e*SR)]);return '<audio controls src="data:audio/wav;base64,%s"></audio>'%base64.b64encode(open(t.name,'rb').read()).decode()
        open(nghe,'w').write('<meta charset=utf-8><title>Nghe thử lọc tiếng</title><style>body{font:16px system-ui;margin:32px;max-width:900px}td{padding:8px}</style><h1>Nghe trước và sau khi lọc</h1><table><tr><th>Chỗ<th>Giây<th>Gốc<th>Đã lọc'+''.join('<tr><td>%s<td>%.1f<td>%s<td>%s'%(n,p,the(x,p,e),the(y,p,e)) for n,p,e in ds)+'</table>');print('Trang nghe:',nghe)
def khop(A,B):
    a,b=[np.diff(muc(tieng(p)).clip(-60)) for p in(A,B)];a,b=a-a.mean(),b-b.mean();L=2**int(np.ceil(np.log2(len(a)+len(b))));c=np.fft.irfft(np.fft.rfft(a,L)*np.conj(np.fft.rfft(b,L)));k=int(np.argmax(c));dinh=c[k]
    s=k-L if k>L//2 else k;p0,p1=max(0,s),min(len(a),s+len(b));tq=float(np.corrcoef(a[p0:p1],b[p0-s:p1-s])[0,1]) if p1-p0>100 else 0
    for j in range(-15,16):c[(k+j)%L]=0
    r=dinh/max(1e-9,c.max())
    if tq>.45 and r>1.6:print('CÙNG LÚC: giây 0 của góc khác = giây %.2f của chính diện (giống %.2f). Góc khác lấy ở giây = giây chính diện %+.2f; hình khớp, tiếng luôn dùng của chính diện.'%(s/100,tq,-s/100))
    else:print('KHÔNG quay cùng lúc (giống %.2f, trội %.1f): miệng sẽ lệch lời. Chỉ lấy đoạn không thấy rõ miệng (tay, lưng, góc nghiêng xa, lúc ngừng lời), hoặc tìm lần nói đúng câu đó rồi khớp lại.'%(tq,r))
def goc(p,tranh):
    x=tieng(p);T=len(x)/SR;n=do(x)['noi'];sl=max(1,round(T/120*3.5)) if T>=25 else 0;cau=[n[0][0]]+[b[0] for a,b in zip(n,n[1:]) if b[0]-a[1]>=.18] if n else [];het=[a[1] for a,b in zip(n,n[1:])]+[T];o=[]
    ung=[]
    for s in cau:
        if s<T*.12 or s>T-8:continue
        e=min([h for h in het if s+2.8<=h<=s+4.3] or [s+3.5],key=lambda h:abs(h-s-3.5));e=min(e,s+4)
        if all(e<u-1.5 or s>v+1.5 for u,v in tranh):ung.append((round(s*30)/30,round(e*30)/30))
    for i in range(sl):
        m=T*(.12+.8*(i+.5)/sl);r=[u for u in ung if all(abs(u[0]-v[0])>12 for v in o)]
        if r:o.append(min(r,key=lambda u:abs(u[0]-m)))
    o.sort();print('Dài %.0f giây, nên đổi góc %d lần:'%(T,sl));[print('  %.2f đến %.2f (%.1f giây)'%(a,b,b-a)) for a,b in o]
    if len(o)<sl:print('Chỉ tìm được %d chỗ không đụng ảnh.'%len(o))
    print('Đây là gợi ý theo nhịp. Vẫn phải xem hình góc khác ở đúng các giây này rồi mới chốt.');return o
def nguon(p,ra):
    from PIL import Image,ImageDraw,ImageFont
    p=p.rstrip('/');ds={}
    if os.path.exists(p+'/draft_info.json'):
        sua=lambda q:re.sub(r'^##_draftpath_placeholder_[^#]*_##',lambda _:p,q)
        try:
            for g in json.load(open(p+'/draft_meta_info.json')).get('draft_materials',[]):
                for x in g['value']:
                    if x.get('metetype') in('video','photo'):ds.setdefault(os.path.basename(x['file_Path']),[sua(x['file_Path']),'chưa dùng'])
        except FileNotFoundError:pass
        d=json.load(open(p+'/draft_info.json'))
        M={v['id']:v for v in d['materials']['videos']}
        for v in [M[s['material_id']] for t in d['tracks'] for s in t['segments'] if s['material_id'] in M]:
            if v.get('path'):ds[os.path.basename(v['path'])]=[sua(v['path']),'đã trên timeline']
    else:ds={os.path.basename(f):[f,''] for f in sorted(glob.glob(p+'/*')) if f.lower().endswith(('.mov','.mp4','.m4v'))}
    co=[(n,*v) for n,v in ds.items() if os.path.exists(v[0])];[print('MẤT FILE',n,v[0]) for n,v in ds.items() if not os.path.exists(v[0])]
    vid=[c for c in co if not c[0].startswith('xf_') and c[1].lower().endswith(('.mov','.mp4','.m4v'))];print('%d clip, %d ảnh'%(len(vid),sum(not c[1].lower().endswith(('.mov','.mp4','.m4v')) for c in co)))
    if not vid:return
    tt=subprocess.run([cu('thong_tin')]+[c[1] for c in vid],capture_output=True,text=True).stdout.splitlines();o=Image.new('RGB',(6*200+10,len(vid)*300),(20,22,34));dr=ImageDraw.Draw(o)
    try:ft=ImageFont.truetype(D+'/../assets/fonts/BeVietnamPro-Bold.ttf',17)
    except OSError:ft=None
    for i,(c,l) in enumerate(zip(vid,tt)):
        w,h,fps,T,am=l.split(' ',5)[:5];w,h,fps,T=int(w),int(h),float(fps),float(T);hh=240;ww=max(2,min(190,int(hh*w/max(1,h))))//2*2;hh=int(ww*h/max(1,w))//2*2;loi=[];S=[];Y=[]
        for j in range(6):
            t=T*(j+.5)/6;b=subprocess.run([cu('doan'),c[1],'%.2f'%t,'0.05',str(ww),str(hh)],capture_output=True).stdout[:ww*hh*4]
            if len(b)<ww*hh*4:continue
            im=np.frombuffer(b,'uint8').reshape(hh,ww,4)[...,2::-1];o.paste(Image.fromarray(im.copy()),(10+j*200,i*300+48));g=im.mean(2);Y.append(g.mean());S.append(np.abs(np.diff(g,axis=1)).mean())
        if min(w,h)<1080:loi.append('nhỏ hơn 1080')
        if w>h:loi.append('hình ngang')
        if am=='0':loi.append('không tiếng')
        if fps and fps<23:loi.append('%.0f hình/giây'%fps)
        if Y and np.mean(Y)<45:loi.append('tối')
        if Y and np.ptp(Y)>25:loi.append('sáng tối đổi giữa clip')
        s='%s  %dx%d  %.0f hình/giây  %.1f giây  %s  %s'%(c[0],w,h,fps,T,c[2],'LƯU Ý: '+', '.join(loi) if loi else 'ổn');print(s);dr.text((10,i*300+14),s,fill=(221,232,54),font=ft)
    o.save(ra,quality=88);print('Bảng khung:',ra,'Xem để phân góc chính diện và góc khác.')
if __name__=='__main__':
    a=sys.argv[1:];q=lambda k,m=None:a[a.index(k)+1] if k in a else m
    if len(a)<2:print(__doc__);sys.exit(1)
    if a[0]=='nguon':nguon(a[1],q('--ra','bang_nguon.jpg'))
    elif a[0]=='tieng':x=tieng(a[1]);r=do(x);r['la']=la_that(r,x,tach(x)[0]);bao(r)
    elif a[0]=='loc':loc(a[1],a[2],float(q('--muc',100)),q('--nghe'))
    elif a[0]=='khop':khop(a[1],a[2])
    elif a[0]=='goc':goc(a[1],[tuple(map(float,z.split('-'))) for z in q('--tranh','').split(',') if z])
    else:print(__doc__)
