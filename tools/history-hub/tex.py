# 한능검 3D 허브 질감 생성: 모두 타일형, 색(webp) + 노멀(webp)
import numpy as np,json,base64,io,os,sys
from PIL import Image,ImageFilter,ImageDraw
OUT=sys.argv[1];RAW=sys.argv[2]
rs=np.random.RandomState
def pn(n,f,seed):               # 주기 노이즈(값 노이즈, 3차 보간)
    r=rs(seed).rand(f,f);x=np.arange(n)*f/n;i=x.astype(int);t=x-i;t=t*t*t*(t*(t*6-15)+10)
    a=r[i%f][:,i%f];b=r[i%f][:,(i+1)%f];c=r[(i+1)%f][:,i%f];d=r[(i+1)%f][:,(i+1)%f]
    return (a*(1-t)+b*t)*(1-t)[:,None]+(c*(1-t)+d*t)*t[:,None]
def fbm(n,f,o,seed,g=.5):
    s=0;a=1;w=0
    for k in range(o):
        if f>n//2:break
        s=s+a*pn(n,f,seed+k*17);w+=a;a*=g;f*=2
    return s/w
def cell(n,c,seed):             # 주기 보로노이: F1,F2,id
    r=rs(seed);P=(np.stack(np.meshgrid(np.arange(c),np.arange(c)),-1).reshape(-1,2)+r.rand(c*c,2))/c
    y,x=np.mgrid[0:n,0:n]/n;F1=np.full((n,n),9.);F2=F1.copy();ID=np.zeros((n,n),int)
    for i,(px,py) in enumerate(P):
        dx=np.abs(x-px);dx=np.minimum(dx,1-dx);dy=np.abs(y-py);dy=np.minimum(dy,1-dy);d=np.hypot(dx,dy)
        m=d<F1;F2=np.where(m,F1,np.minimum(F2,d));ID=np.where(m,i,ID);F1=np.where(m,d,F1)
    return F1*c,F2*c,ID,r.rand(c*c)
def lerp(a,b,t):return np.asarray(a,float)[None,None]*(1-t[...,None])+np.asarray(b,float)[None,None]*t[...,None]
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def normal(h,k):
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k   # flipY=true 기준 (+y 위)
    z=np.ones_like(h);l=np.sqrt(dx*dx+dy*dy+1);return np.stack([dx/l,dy/l,z/l],-1)*.5+.5
def save(name,col,h,k,q=82):
    Image.fromarray(np.clip(col,0,255).astype('uint8')).save(f'{OUT}/{name}.webp',quality=q,method=6)
    Image.fromarray((np.clip(normal(h,k),0,1)*255).astype('uint8')).save(f'{OUT}/{name}_n.webp',quality=86,method=6)
N=1024
# 거친 화강암: 결정 알갱이 + 풍화 얼룩 + 지의류 + 갈라진 틈
big=fbm(N,3,6,1);mid=fbm(N,12,5,2);g=rs(5).rand(N,N);g=np.asarray(Image.fromarray((g*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)),float)/255
F1,F2,_,_=cell(N,6,9);wx=(fbm(N,8,4,31)-.5)*.0
crack=1-ss(.0,.05,F2-F1+ (mid-.5)*.25);crack*=ss(.45,.7,fbm(N,4,3,77))
col=lerp([118,112,102],[196,188,172],ss(.25,.75,big*.6+mid*.4))
sp=(g-.5);col+=sp[...,None]*np.array([190,188,180]);dark=ss(.62,.68,rs(8).rand(N,N)*.5+fbm(N,256,1,3)*.5);col=col*(1-.45*dark[...,None])
li=ss(.56,.7,fbm(N,7,6,40,.62));col=col*(1-.55*li[...,None])+np.array([92,94,70])*.55*li[...,None]
li2=ss(.66,.74,fbm(N,11,6,55,.6));col=col*(1-.5*li2[...,None])+np.array([196,190,150])*.5*li2[...,None]
st=ss(.55,.8,fbm(N,5,5,66));col*=(1-.38*st)[...,None];col*=(1-.3*crack)[...,None]
h=big*.9+mid*.6+fbm(N,48,4,21)*.35+sp*.10-crack*.3
save('rock',col,h,9)
# 다듬은 성돌
def masonry(name,rows,seed,ca,cb,n=1024):
    y,x=np.mgrid[0:n,0:n]/n;r=rs(seed);yy=y+ (fbm(n,5,3,seed)-.5)*.018;xx=x+(fbm(n,5,3,seed+5)-.5)*.018
    ri=np.floor(yy*rows).astype(int)%rows;fy=(yy*rows)%1;H=np.zeros((n,n));T=np.zeros((n,n))
    for k in range(rows):
        c=r.randint(4,7);w=r.rand(c)+.7;e=np.cumsum(w)/w.sum();o=r.rand();u=(xx+o)%1;i=np.searchsorted(e,u).clip(0,c-1);l=np.concatenate([[0],e])
        d=np.minimum(u-l[i],l[i+1]-u)*n;m=ri==k;H=np.where(m,d,H);T=np.where(m,r.rand(c)[i],T)
    e=np.minimum(H,np.minimum(fy,1-fy)/rows*n);b=ss(1,13,e)
    f=fbm(n,20,5,seed+9);sp=rs(seed+3).rand(n,n)-.5
    col=lerp(ca,cb,np.clip(T*.7+f*.5-.1,0,1))*(.38+.62*b)[...,None]+sp[...,None]*34
    m=ss(.55,.75,fbm(n,5,5,seed+30));col=col*(1-.4*m[...,None])+np.array([70,72,54])*.4*m[...,None]
    save(name,col,b*.9+f*.55+sp*.05,8)
masonry('masonry',7,11,[122,116,104],[190,182,164])
# 이엉(볏짚): 세로 결 + 단마다 그림자
n=512;y,x=np.mgrid[0:n,0:n]/n
s=np.zeros((n,n));
for f,a,sd in((64,.5,1),(128,.35,2),(256,.25,3)):
    base=rs(sd).rand(4,f);xx=x*f;i=xx.astype(int);t=xx-i;rw=(y*4).astype(int);s+=a*(base[rw,i%f]*(1-t)+base[rw,(i+1)%f]*t)
tier=(y*4)%1;edge=ss(.0,.16,tier+(s-.5)*.12);col=lerp([96,72,36],[214,176,104],np.clip(s*1.05-.05,0,1));col*=(.42+.58*edge)[...,None];pat=fbm(n,4,4,8);col=col*(1-.35*ss(.5,.75,pat))[...,None]
save('thatch',col,s*.8+edge*.9,6)
# 기와 표면(골은 형상으로 만든다)
sp=rs(4).rand(n,n)-.5;t=(y*16)%1;c2=fbm(n,6,5,12);col=lerp([44,50,58],[92,100,108],c2)+sp[...,None]*22;col*=(.55+.45*ss(0,.22,t))[...,None];mo=ss(.62,.8,fbm(n,9,5,90));col=col*(1-.35*mo[...,None])+np.array([86,92,70])*.35*mo[...,None]
save('giwa',col,ss(0,.3,t)*.8+c2*.3+sp*.05,5)
# 흙(잔돌), 잔디
F1,F2,ID,R=cell(n,34,3);pe=ss(.5,.25,F1+.5*(fbm(n,60,2,5)-.5))*(R[ID]>.72)*.55;f=fbm(n,8,6,6);col=lerp([58,46,34],[116,96,70],f)+(rs(2).rand(n,n)-.5)[...,None]*36;col=col*(1-pe[...,None])+lerp([92,84,72],[138,128,112],R[ID])*pe[...,None]
save('earth',col,f*.6+pe*.6+rs(2).rand(n,n)*.08,5)
bl=rs(3).rand(n,n);bl=np.asarray(Image.fromarray((bl*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.1)),float)/255;bl=(bl-bl.mean())/bl.std()*.18+.5;f=fbm(n,6,5,44)
col=lerp([46,50,30],[118,118,72],np.clip(bl*.8+f*.4-.1,0,1));dry=ss(.55,.75,fbm(n,5,5,71));col=col*(1-.4*dry[...,None])+np.array([148,132,76])*.4*dry[...,None]
save('grass',col,bl*.9+f*.4,5)
# 조가비, 거친 토기, 무명천, 가죽
f=fbm(n,10,5,2);ri=.5+.5*np.sin(x*2*np.pi*32+(f-.5)*2);gr=.5+.5*np.sin(y*2*np.pi*14+(f-.5)*5);col=lerp([150,138,120],[244,236,218],np.clip(ri*.35+f*.5+gr*.25,0,1));save('shell',col,ri*.5+gr*.2+f*.2,3)
f=fbm(n,5,6,9);sm=ss(.52,.72,fbm(n,3,4,14));sp=rs(12).rand(n,n)-.5;col=lerp([112,70,42],[186,126,82],f)+sp[...,None]*40;col=col*(1-.55*sm[...,None])+np.array([52,42,36])*.55*sm[...,None];fib=ss(.63,.7,fbm(n,90,2,31));col*=(1-.35*fib)[...,None];save('clay',col,f*.4+sp*.12-fib*.35,5)
w=.5+.25*np.sin(x*2*np.pi*128)+.25*np.sin(y*2*np.pi*128);f=fbm(n,4,5,3);col=lerp([176,166,148],[238,232,216],np.clip(f*.8+w*.25,0,1));save('cloth',col,w*.25+f*.6,3)
f=fbm(n,4,6,23);sm=fbm(n,14,4,5);col=lerp([84,58,38],[168,128,88],np.clip(f*.9+sm*.3-.1,0,1));save('hide',col,f*.6+sm*.5,6)
# 석기(규암): 뗀 자국은 형상, 표면은 고운 알갱이
f=fbm(N//2,5,6,3);sp=rs(1).rand(n,n)-.5;v=1-ss(.0,.03,np.abs(fbm(n,4,5,19)-.5));col=lerp([112,96,78],[196,180,154],f)+sp[...,None]*30+v[...,None]*26;save('quartz',col,f*.35+sp*.08,5)
# 단청·창호 벽: 한 칸(기둥 사이) = 타일 1개
c=Image.new('RGB',(512,512),(120,40,28));d=ImageDraw.Draw(c);hh=Image.new('L',(512,512),128);e=ImageDraw.Draw(hh)
d.rectangle([0,0,511,92],fill=(38,84,70));e.rectangle([0,0,511,92],fill=170)
for i in range(8):
    x0=i*64;d.ellipse([x0+8,18,x0+56,66],fill=(196,92,52));d.ellipse([x0+18,28,x0+46,56],fill=(226,186,96));d.ellipse([x0+26,36,x0+38,48],fill=(40,72,112))
d.rectangle([0,80,511,96],fill=(214,190,132));d.rectangle([0,96,511,108],fill=(70,30,22))
for k in range(2):
    a=16+k*248;d.rectangle([a,120,a+232,500],fill=(104,52,30));d.rectangle([a+14,134,a+218,380],fill=(222,206,170));e.rectangle([a+14,134,a+218,380],fill=90)
    for q in range(1,9):
        d.line([a+14+q*23,134,a+14+q*23,380],fill=(96,52,30),width=6);e.line([a+14+q*23,134,a+14+q*23,380],fill=150,width=6)
    for q in range(1,10):
        yy=134+q*25;d.line([a+14,yy,a+218,yy],fill=(96,52,30),width=5);e.line([a+14,yy,a+218,yy],fill=150,width=5)
    d.rectangle([a+14,396,a+218,486],fill=(48,88,72));e.rectangle([a+14,396,a+218,486],fill=96)
c=np.asarray(c,float);f=fbm(512,8,5,5);c=c*(.72+.5*f)[...,None]*.92;save('wall',c,np.asarray(hh,float)/255+f*.05,7)
# 비문: 화강암 + 새긴 획(읽을 수 있는 글자는 넣지 않는다)
im=Image.new('L',(512,512),0);d=ImageDraw.Draw(im);r=rs(77)
for cx in range(9):
    for cy in range(13):
        x0=34+cx*50;y0=26+cy*36
        for q in range(r.randint(4,7)):
            if r.rand()<.55:yy=y0+r.randint(0,24);d.line([x0+r.randint(0,6),yy,x0+r.randint(16,26),yy+r.randint(-1,2)],fill=255,width=3)
            else:xx=x0+r.randint(3,23);d.line([xx,y0+r.randint(0,8),xx+r.randint(-3,3),y0+r.randint(15,26)],fill=255,width=3)
e=np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),float)/255;f=fbm(512,6,6,15);wr=ss(.35,.6,fbm(512,5,4,81));e*=.35+.65*wr
col=lerp([112,108,98],[178,170,154],f)+(rs(9).rand(512,512)-.5)[...,None]*40;col*=(1-.5*e)[...,None];save('stele',col,f*.4-e*.7,7)
# 유물 20종 원본 질감 재사용
def raw(rel,key,name,size,k,tint=1,bump=None):
    j=json.load(open(f'{RAW}/{rel}.json'));T=[v for u,v in j['tex'].items() if u.startswith(key)][0];im=Image.open(io.BytesIO(base64.b64decode(T['png'].split(',')[1]))).convert('RGB').resize(size,Image.LANCZOS)
    B=[v for u,v in j['tex'].items() if u.startswith(bump)][0];b=Image.open(io.BytesIO(base64.b64decode(B['png'].split(',')[1]))).convert('L').resize(size,Image.LANCZOS)
    save(name,np.asarray(im,float)*tint,np.asarray(b,float)/255,k)
def key(rel,mesh,f):
    return json.load(open(f'{RAW}/{rel}.json'))['meshes'][mesh]['mat'][f]
def R(name,rel,mesh,size,k,tint=1):raw(rel,key(rel,mesh,'map'),name,size,k,tint,key(rel,mesh,'bump'))
S=(512,512)
R('r_granite','dolmen',0,S,5);R('r_pale','bulguksa_pagodas',0,S,5);R('r_bronze','bipa_dagger',10,S,4);R('r_text','gwanggaeto_stele',0,(1024,1024),5,1.15);R('r_grey','gwanggaeto_stele',2,S,5,1.1)
R('r_plank','geobukseon',0,S,4,1.25);R('r_wood','geobukseon',4,S,4,1.35);R('r_fence','geobukseon',7,S,4,1.25);R('r_iron','geobukseon',13,S,3,1.3);R('r_shellback','geobukseon',14,S,4,1.25);R('r_gilt','geobukseon',17,S,3,1.2);R('r_oar','geobukseon',23,S,4,1.3);R('r_sail','geobukseon',25,(256,256),3)
R('r_jikji1','jikji',0,S,2);R('r_jikji2','jikji',2,S,2);R('r_cover','jikji',4,(256,256),4);R('r_type','jikji',8,S,3)
R('r_hun1','hunminjeongeum',0,S,2);R('r_hun2','hunminjeongeum',2,S,2)
R('r_block','tripitaka_block',1,(1024,512),5,2.1);R('r_blockwood','tripitaka_block',0,S,4,1.6);R('r_comb','comb_pottery',0,(1024,1024),6,1.05)
print(sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))//1024,'KB',len(os.listdir(OUT)))
