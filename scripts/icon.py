#!/usr/bin/env python3
"""Bộ icon nét cho chữ minh hoạ: cùng một kiểu nét, tự vẽ nên không vướng bản quyền.
  icon.py bang <ra.png>                         xem cả bộ
  icon.py <tên> <ra.png> [--mau lime|trang|navy] [--co 256]   một icon nền trong suốt
Trong mã: from icon import ve; im = ve('y_tuong', 160, 'lime')"""
import sys,math
from PIL import Image,ImageDraw,ImageFilter
MAU={'lime':(221,232,54),'trang':(255,255,255),'navy':(31,38,67)};N=9        # nét dày 9 trên khung 100
def _ve(d,k):
    f=k/100;q=lambda *p:[(x*f,y*f) for x,y in p];w=int(N*f)
    def net(*p):
        p=q(*p);d.line(p,fill=255,width=w,joint='curve');[d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=255) for x,y in p]
    def tron(x,y,r,dac=0):b=[(x-r)*f,(y-r)*f,(x+r)*f,(y+r)*f];d.ellipse(b,fill=255) if dac else d.ellipse(b,outline=255,width=w)
    def cung(x,y,r,a,b):net(*[(x+r*math.cos(math.radians(t)),y+r*math.sin(math.radians(t))) for t in range(a,b+1,6)])
    def hop(a,b,c,e,r=8):d.rounded_rectangle([a*f,b*f,c*f,e*f],r*f,outline=255,width=w)
    def dac(*p):d.polygon(q(*p),fill=255)
    return net,tron,cung,hop,dac
def _nguoi(net,tron,cung,hop,dac):tron(50,31,16);cung(50,84,29,180,360)
def _doi(net,tron,cung,hop,dac):tron(50,30,13);cung(50,80,22,180,360);tron(17,42,9);cung(15,80,15,215,300);tron(83,42,9);cung(85,80,15,240,325)
def _bat_tay(net,tron,cung,hop,dac):tron(35,50,23);tron(65,50,23)
def _co(net,tron,cung,hop,dac):net((26,12),(26,90));net((26,16),(80,16),(66,33),(80,50),(26,50))
def _re(net,tron,cung,hop,dac):net((50,90),(50,58),(24,32),(24,14));net((50,58),(76,32),(76,14));net((12,26),(24,14),(36,26));net((64,26),(76,14),(88,26))
def _den(net,tron,cung,hop,dac):cung(50,40,27,130,410);net((33,61),(38,72),(62,72),(67,61));net((42,87),(58,87))
def _hop(net,tron,cung,hop,dac):net((50,10),(86,30),(86,70),(50,90),(14,70),(14,30),(50,10));net((14,30),(50,50),(86,30));net((50,50),(50,90))
def _xe(net,tron,cung,hop,dac):tron(22,72,14);tron(78,72,14);net((36,72),(62,72),(70,26),(58,26));net((70,26),(78,58));net((18,48),(46,48),(56,72))
def _set(net,tron,cung,hop,dac):dac((58,6),(20,56),(46,56),(40,94),(80,42),(54,42))
def _pin(net,tron,cung,hop,dac):hop(8,28,82,72);net((92,43),(92,57));dac((48,34),(30,52),(43,52),(40,66),(60,47),(46,47))
def _la(net,tron,cung,hop,dac):net((18,86),(38,62),(62,38));net((26,72),(18,46),(34,24),(84,14),(76,62),(54,80),(26,72))
def _mt(net,tron,cung,hop,dac):tron(50,50,17);[net((50+31*math.cos(t*math.pi/4),50+31*math.sin(t*math.pi/4)),(50+41*math.cos(t*math.pi/4),50+41*math.sin(t*math.pi/4))) for t in range(8)]
def _song(net,tron,cung,hop,dac):tron(50,78,7,1);cung(50,78,26,222,318);cung(50,78,46,222,318);cung(50,78,66,224,316)
def _chip(net,tron,cung,hop,dac):hop(26,26,74,74);tron(50,50,8,1);[net(a,b) for v in(38,62) for a,b in(((v,8),(v,20)),((v,80),(v,92)),((8,v),(20,v)),((80,v),(92,v)))]
def _loi(net,tron,cung,hop,dac):hop(10,16,90,70,16);dac((28,66),(28,92),(54,66));[tron(x,43,5,1) for x in(32,50,68)]
def _lich(net,tron,cung,hop,dac):hop(12,20,88,88);net((12,42),(88,42));net((32,10),(32,26));net((68,10),(68,26));dac((40,56),(60,56),(60,74),(40,74))
def _dich(net,tron,cung,hop,dac):tron(46,54,36);tron(46,54,14);net((46,54),(86,14));net((74,12),(74,26),(88,26))
def _len(net,tron,cung,hop,dac):net((10,80),(36,52),(54,66),(88,24));net((64,22),(88,22),(88,46))
def _ten_lua(net,tron,cung,hop,dac):net((50,8),(68,30),(68,64),(32,64),(32,30),(50,8));tron(50,36,7);net((32,46),(16,68),(32,68));net((68,46),(84,68),(68,68));net((42,78),(42,86));net((58,78),(58,92))
def _nha_may(net,tron,cung,hop,dac):net((10,88),(10,46),(34,60),(34,46),(58,60),(58,14),(74,14),(78,88),(10,88));net((90,88),(78,88));net((28,74),(34,74));net((48,74),(54,74))
def _banh_rang(net,tron,cung,hop,dac):tron(50,50,27);tron(50,50,8);[net((50+30*math.cos(t*math.pi/4),50+30*math.sin(t*math.pi/4)),(50+41*math.cos(t*math.pi/4),50+41*math.sin(t*math.pi/4))) for t in range(8)]
def _mat(net,tron,cung,hop,dac):cung(50,83,54,218,322);cung(50,17,54,38,142);tron(50,50,12)
def _can(net,tron,cung,hop,dac):net((50,12),(50,88));net((30,88),(70,88));net((14,28),(86,20));cung(14,52,14,0,180);net((0+2,52),(14,28),(26,52));cung(86,44,13,0,180);net((74,44),(86,20),(97,44))
def _ghim(net,tron,cung,hop,dac):cung(50,39,30,156,384);net((23,51),(50,92),(77,51));tron(50,39,10)
def _khoa(net,tron,cung,hop,dac):tron(30,50,20);net((50,50),(92,50),(92,68));net((74,50),(74,64))
def _tich(net,tron,cung,hop,dac):tron(50,50,40);net((31,52),(45,66),(70,36))
def _choi(net,tron,cung,hop,dac):hop(8,18,92,82,14);dac((40,34),(40,66),(68,50))
BO={'con_nguoi':_nguoi,'doi_ngu':_doi,'gan_ket':_bat_tay,'cot_moc':_co,'quyet_dinh':_re,'y_tuong':_den,'san_pham':_hop,'xe_dien':_xe,'nang_luong':_set,'pin':_pin,'xanh':_la,'mat_troi':_mt,'ket_noi':_song,'cong_nghe':_chip,'chia_se':_loi,'thoi_gian':_lich,'muc_tieu':_dich,'tang_truong':_len,'khoi_nghiep':_ten_lua,'nha_may':_nha_may,'ky_thuat':_banh_rang,'nhin_lai':_mat,'danh_doi':_can,'dia_diem':_ghim,'chia_khoa':_khoa,'hoan_thanh':_tich,'video':_choi}
def ve(ten,co=160,mau='lime',bong=.35):
    """Icon nền trong suốt, có bóng rất nhẹ để đọc được trên nền sáng tối."""
    if ten not in BO:raise SystemExit('Không có icon %s. Có: %s'%(ten,', '.join(BO)))
    k=co*4;m=Image.new('L',(k,k));BO[ten](*_ve(ImageDraw.Draw(m),k));m=m.resize((co,co),Image.LANCZOS);l=max(6,co//10);W=co+2*l;o=Image.new('RGBA',(W,W));a=Image.new('L',(W,W));a.paste(m,(l,l))
    if bong:o.paste((8,12,28),(0,0,W,W));o.putalpha(a.filter(ImageFilter.GaussianBlur(l*.45)).point(lambda v:int(v*bong)))
    c=Image.new('RGBA',(W,W),(MAU[mau] if mau in MAU else tuple(mau))+(0,));c.putalpha(a);o.alpha_composite(c);return o
if __name__=='__main__':
    a=sys.argv[1:];g=lambda k,m:a[a.index(k)+1] if k in a else m
    if len(a)<2:print(__doc__);print(', '.join(BO));sys.exit(1)
    if a[0]=='bang':
        o=Image.new('RGB',(9*150,-(-len(BO)//9)*165),(27,34,66));d=ImageDraw.Draw(o)
        for i,t in enumerate(BO):im=ve(t,100,('lime','trang')[i%2]);o.paste(im,(i%9*150+15,i//9*165+8),im);d.text((i%9*150+30,i//9*165+138),t,fill='white')
        o.save(a[1])
    else:ve(a[0],int(g('--co',256)),g('--mau','lime')).save(a[1])
