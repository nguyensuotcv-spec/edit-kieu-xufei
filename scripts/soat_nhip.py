"""Soát nhịp: từ nhấn nào, giọng bật lúc nào, lệch mấy khung. Đo trên sóng giọng gốc với bước 5 mili giây."""
import numpy as np,truc_nhanh as T
v=T.v/32768;h=220;w=882;i=np.arange(0,len(v)-w,h);E=20*np.log10(np.sqrt(np.array([(v[a:a+w]**2).mean() for a in i]))+1e-5);t=(i+w/2)/44100
TU=[('Thanh',1.41),('công ty',2.64),('AVES',3.48),('video',5.04),('hành trình',7.05),('không',8.40),('một',8.76),('cột',11.19),('mốc',11.28),('theo dõi',16.08),('con',18.84),('người',19.02),('tìm',20.31),('bài',22.86),('tìm tới',25.41),('làm việc',26.76),('cùng',27.21),('quyết',29.73),('quyết',31.11),('câu chuyện',32.70),('đánh',35.07),('đổi',35.25),('cột',37.47),('sự nghiệp',39.51),('sản',42.42),('chia',45.84),('nhìn',48.84),('mốc 1',49.47),('mốc 2',50.91),('khác',51.87),('câu chuyện',54.27),('đằng',54.72),('khởi',55.86),('người',57.66),('đằng',58.41),('đang',60.63),('công khai',65.25)]
for z,s in TU:
    c=T.cu(s);k=(t>c-.16)&(t<c+.16);q=np.nonzero(k)[0];d=np.array([E[j+6]-E[j-6] for j in q]);top=sorted(zip(-d,t[q]))[:1][0];muc=E[q]
    print('%-11s %.2f  bật mạnh nhất %+.0f ms (%.0f dB)  quanh đó: %s'%(z,c,(top[1]-c)*1000,-top[0],' '.join('%d'%E[j] for j in q[::6])))
