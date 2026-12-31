"""Bảng tiếng của bản Xu Fei. Mức tự tính theo giọng ngay lúc đó: Mỗi tiếng chỉ to đủ nghe, không át lời.
Bậc: DINH (logo, chủ đề, tên series, câu chốt) > ANH (hình trượt) > CHU (chữ nhấn) > NEN (tiếng thật của vật)."""
import numpy as np,dung_xufei as d
from am_moi import loc
H=d.HET;DINH,ANH,CHU,NEN=-4,-6,-8,-13
SU=[(1.41,'luot_phai',CHU),(2.47,'logo',DINH),(4.80,'bup_nho_1',CHU),(8.36,'hai_not_tinh',DINH),(11.17,'bup_nho_2',CHU),
 (12.37,'vut_lat',ANH),(12.95,'go_chu',CHU-3),*[(t,'man_trap',ANH-3) for t in d.CHOP],(16.33,'hai_not_tinh',DINH),
 (17.72,'vut_tram',ANH),(17.98,'chu_de_1',DINH),(18.82,'chuong_am',CHU),(20.88,'bup_nho_1',CHU),
 (21.70,'vut_anh_phai',ANH),(22.26,'vut_anh_trai',ANH),(22.83,'vut_anh_phai',ANH),(25.41,'luot_trai',CHU),(26.76,'bup_nho_1',CHU),(27.21,'bup_nho_3',CHU),
 (27.85,'vut_tram',ANH),(28.06,'chu_de_2',DINH),(29.71,'ting_doi',CHU),(35.00,'luot_phai',CHU),(35.85,'vut_tram',ANH),(36.01,'chu_de_3',DINH),(37.46,'chuong_am',CHU),(39.51,'bup_nho_2',CHU),
 (41.13,'vut_anh_phai',ANH),(41.73,'vut_anh_trai',ANH),(42.13,'tia_han',NEN),(42.43,'bup_nho_3',CHU),(45.85,'bup_mem',CHU),
 (49.44,'bup_nho_1',CHU+2),(50.70,'bup_nho_2',CHU+2),(51.34,'bup_nho_3',CHU+2),(51.78,'tach_doi',CHU-2),(52.82,'vut_tram',ANH),(53.08,'chu_de_4',DINH),(54.76,'chuong_am',CHU),
 (57.68,'lap_lanh',CHU),(60.65,'luot_trai',CHU),(61.87,'logo',DINH),(65.27,'chuong_chay_len',DINH),(H+.62,'hai_not_tinh',DINH),(H+1.12,'logo',DINH+1)]
SOM={'vut_tram':.2,'logo':.35,'lap_lanh':.27}      # đỉnh tiếng nằm sau đầu file bấy nhiêu giây
_l=None
def lich():
    global _l
    if _l:return _l
    v=d.xf.doc_wav(getattr(d,'GIONGF',d.KHO+'giong7.wav'));v=v.astype('float64');v=v/32768 if np.abs(v).max()>2 else v;v=v*d.fh.GIONG;K=lambda x:loc(x,lambda f:((f>250)&(f<9000))*1.);v=K(v)
    m=lambda z,i,n:20*np.log10(max(np.sqrt((z[j:j+1764]**2).mean()) if len(z[j:j+1764]) else 0 for j in range(i,max(i+1,i+n-1764),882))+1e-9)
    nen=20*np.log10(np.sqrt((v[np.abs(v)>.01]**2).mean()))-3;g0=d.giong_dinh();r=[]
    for t,n,b in SU:
        x,sr=d.wav(d.AM+n+'.wav');l=len(x)/sr;y=np.interp(np.arange(int(l*44100))/44100,np.arange(len(x))/sr,x.mean(1));a=max(0,t-SOM.get(n,0));i=int((a+SOM.get(n,0))*44100)
        dich=np.clip(m(v,i,min(len(y),13000)),nen-7,nen+3)+b      # mức cần đạt theo lời lúc đó
        g=10**((dich-m(K(y),0,len(y)))/20);g=min(g,g0*.75/np.abs(x).max());r.append((a,n,round(float(g),3),l))
    _l=sorted(r);return _l
