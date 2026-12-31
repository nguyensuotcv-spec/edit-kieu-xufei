#!/usr/bin/env python3
"""Kho ảnh AVES: soát ảnh mới bỏ vào, đo chất lượng, xếp danh mục để chọn nhanh khi dựng.
  kho_anh.py quet [thư mục]                      ghi danh-muc.json và bang-anh.jpg
  kho_anh.py tim  <từ khoá...> [thư mục]         tìm theo tên thư mục con, tên file, ghi chú
Mặc định: biến môi trường AVES_ANH, hoặc ~/TinChuan_1412/aves/kho-anh. Ghi chú tay trong danh-muc.json được giữ lại khi quét lần sau."""
import sys,os,json,unicodedata,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont
MD=os.path.expanduser(os.environ.get('AVES_ANH','~/TinChuan_1412/aves/kho-anh'));DUOI=('.jpg','.jpeg','.png','.webp')
bo=lambda t:''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('đ','d')) if unicodedata.category(c)!='Mn').replace('_','-').replace(' ','-')
def quet(k):
    p=k+'/danh-muc.json';cu={x['file']:x for x in json.load(open(p))} if os.path.exists(p) else {};r=[];nho=[];lay=[]
    for g,_,F in sorted(os.walk(k)):
        for f in sorted(F):
            if not f.lower().endswith(DUOI) or f=='bang-anh.jpg':continue
            q=os.path.relpath(os.path.join(g,f),k)
            try:im=ImageOps.exif_transpose(Image.open(os.path.join(g,f))).convert('RGB')
            except Exception:print('HỎNG',q);continue
            w,h=im.size;s=im.resize((9,8),Image.BOX).convert('L');b=np.asarray(s,int);dau=(b[:,1:]>b[:,:-1]).ravel();g_=np.asarray(im.convert('L').resize((640,max(1,640*h//w))),float);net=float(np.abs(np.diff(g_,axis=1)).mean());kin=min(w/1080,h/1920);nua=min(w/1080,h/960)
            hop='kín màn' if kin>=.62 else 'nửa màn' if nua>=.62 else 'chỉ dùng nhỏ';trung=next((x for x,d in lay if (d!=dau).sum()<=4),None);lay.append((q,dau))
            r.append(dict(file=q,rong=w,cao=h,hop=hop,net=round(net,1),trung=trung,ghi_chu=cu.get(q,{}).get('ghi_chu',''),da_dung=cu.get(q,{}).get('da_dung',[])));t=im.copy();t.thumbnail((230,165));nho.append((t,r[-1]))
    json.dump(r,open(p,'w'),ensure_ascii=False,indent=1);n=7;o=Image.new('RGB',(n*240,max(1,-(-len(nho)//n))*212),'white');d=ImageDraw.Draw(o);ft=ImageFont.truetype(os.path.dirname(os.path.abspath(__file__))+'/../assets/fonts/BeVietnamPro-Bold.ttf',11)
    for i,(t,x) in enumerate(nho):X,Y=i%n*240+5,i//n*212+4;o.paste(t,(X,Y));d.text((X,Y+168),'%s\n%dx%d %s%s'%(x['file'][-36:],x['rong'],x['cao'],x['hop'],', trùng' if x['trung'] else ''),fill='black',font=ft)
    o.save(k+'/bang-anh.jpg',quality=85);dem={h:sum(x['hop']==h for x in r) for h in('kín màn','nửa màn','chỉ dùng nhỏ')};print(len(r),'ảnh',dem,'trùng',sum(bool(x['trung']) for x in r));print('Nhớ nhìn bảng ảnh: Loại ảnh có xe, logo hãng khác.')
def tim(tu,k):
    for x in json.load(open(k+'/danh-muc.json')):
        t=bo(x['file']+' '+x['ghi_chu'])
        if all(bo(z) in t for z in tu):print('%-52s %dx%d  %s  %s%s'%(x['file'],x['rong'],x['cao'],x['hop'],x['ghi_chu'],'  đã dùng: '+', '.join(x['da_dung']) if x['da_dung'] else ''))
if __name__=='__main__':
    a=sys.argv[1:]
    if not a:print(__doc__);sys.exit(1)
    k=os.path.abspath(os.path.expanduser(a.pop())) if len(a)>1 and os.path.isdir(os.path.expanduser(a[-1])) else MD
    if a[0]=='quet':os.makedirs(k,exist_ok=True);quet(k)
    elif a[0]=='tim':tim(a[1:],k)
    else:print(__doc__)
