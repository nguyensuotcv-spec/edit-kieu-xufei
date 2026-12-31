"""Đóng Montserrat biến thiên thành một file tĩnh ExtraBold, khoảng chữ -45/1000, chỉ số dòng bằng CapCut Sans để cỡ chữ trong CapCut đoán được."""
import struct,sys
goc,net,ra=sys.argv[1:]
d=open(goc,'rb').read();n=struct.unpack('>H',d[4:6])[0];T={}
for i in range(n):t,_,o,l=struct.unpack('>4sIII',d[12+i*16:28+i*16]);T[t.decode()]=bytearray(d[o:o+l])
for k in('HVAR','MVAR','STAT','avar','cvar','fvar','gvar','cvt ','fpgm','prep','gasp'):T.pop(k,None)
G=[];cur=None
for l in open(net):
    q=l.split()
    if q[0]=='G':cur=[];G.append((round(float(q[2])),cur))
    elif q[0]=='M':cur.append([(round(float(q[1])),round(float(q[2])),1)])
    elif q[0]=='L':cur[-1].append((round(float(q[1])),round(float(q[2])),1))
    elif q[0]=='Q':cur[-1]+=[(round(float(q[1])),round(float(q[2])),0),(round(float(q[3])),round(float(q[4])),1)]
glyf=b'';loca=[0];hmtx=b'';mp=mc=0;am=0;bb=[9999,9999,-9999,-9999]
for adv,cs in G:
    c2=[]
    for c in cs:
        r=[]
        for p in c:
            if not r or r[-1]!=p:r.append(p)
        if len(r)>1 and r[0]==r[-1]:r.pop()
        if len(r)>2:c2.append(r)
    adv=max(0,adv-45) if adv>45 else adv;lsb=0
    if c2:
        P=[p for c in c2 for p in c];x0,y0=min(p[0] for p in P),min(p[1] for p in P);x1,y1=max(p[0] for p in P),max(p[1] for p in P);lsb=x0;bb=[min(bb[0],x0),min(bb[1],y0),max(bb[2],x1),max(bb[3],y1)]
        e=[];k=-1
        for c in c2:k+=len(c);e.append(k)
        fl=bytes(p[2]|(0x40 if i==0 else 0) for i,p in enumerate(P));xs=ys=b'';px=py=0
        for x,y,_ in P:xs+=struct.pack('>h',x-px);ys+=struct.pack('>h',y-py);px,py=x,y
        b=struct.pack('>hhhhh',len(c2),x0,y0,x1,y1)+struct.pack('>%dH'%len(e),*e)+b'\0\0'+fl+xs+ys;b+=b'\0'*(-len(b)%4);glyf+=b;mp=max(mp,len(P));mc=max(mc,len(c2))
    loca.append(len(glyf));hmtx+=struct.pack('>Hh',adv,lsb);am=max(am,adv)
T['glyf']=glyf;T['loca']=struct.pack('>%dI'%len(loca),*loca);T['hmtx']=hmtx
h=T['head'];h[36:44]=struct.pack('>hhhh',*bb);h[44:46]=b'\0\1';h[50:52]=struct.pack('>h',1);h[8:12]=b'\0'*4
m=T['maxp'];m[6:14]=struct.pack('>HHHH',mp,mc,0,0);m[14:32]=struct.pack('>9H',1,0,0,0,0,0,0,0,0)
hh=T['hhea'];hh[4:12]=struct.pack('>hhhH',910,-212,0,am);hh[34:36]=struct.pack('>H',len(G))
o=T['OS/2'];o[4:6]=struct.pack('>H',800);o[68:78]=struct.pack('>hhhHH',788,-212,112,910,212);fs=struct.unpack('>H',o[62:64])[0];o[62:64]=struct.pack('>H',(fs&~0x1)|0x40)
ten={1:'Montserrat AVES ExtraBold',2:'Regular',3:'MontserratAVES-ExtraBold-1',4:'Montserrat AVES ExtraBold',5:'Version 1.000',6:'MontserratAVES-ExtraBold',13:'SIL Open Font License 1.1',14:'https://openfontlicense.org',0:'Copyright The Montserrat Project Authors. Ban tinh, khoang chu -45'}
rec=b'';s=b''
for i in sorted(ten):v=ten[i].encode('utf-16-be');rec+=struct.pack('>6H',3,1,0x409,i,len(v),len(s));s+=v
T['name']=struct.pack('>HHH',0,len(ten),6+len(rec))+rec+s
def cs(b):b=bytes(b)+b'\0'*(-len(b)%4);return sum(struct.unpack('>%dI'%(len(b)//4),b))&0xffffffff
K=sorted(T);nt=len(K);import math;er=int(math.log2(nt));out=struct.pack('>IHHHH',0x10000,nt,16<<er,er,nt*16-(16<<er));off=12+16*nt;body=b''
for k in K:b=bytes(T[k]);out+=struct.pack('>4sIII',k.encode(),cs(b),off+len(body),len(b));body+=b+b'\0'*(-len(b)%4)
f=bytearray(out+body);i=off+sum(len(bytes(T[k]))+(-len(T[k])%4) for k in K if k<'head');f[i+8:i+12]=struct.pack('>I',(0xB1B0AFBA-cs(f))&0xffffffff);open(ra,'wb').write(f);print(ra,len(f),bb)
