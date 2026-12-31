# 지형 음영: Natural Earth 음영기복(공유 저작물) + 허브 내장 표고 → 2112×2048 (경도 118~134.5, 위도 30.6~46.6)
import numpy as np,sys
from PIL import Image,ImageFilter
SRC,DEM,OUT=sys.argv[1:4];W,H=2112,2048;ext=(118,134.5,30.6,46.6)
im=Image.open(SRC).convert('L');k=60
box=((ext[0]-108)*k,(54-ext[3])*k,(ext[1]-108)*k,(54-ext[2])*k)
a=np.asarray(im.resize((W,H),Image.BICUBIC,box=box),float)-128
d=np.asarray(Image.open(DEM).convert('L').resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)),float)/255
# 원본 해상도 너머의 잔주름: 산지에서만, 능선 방향 노이즈
rs=np.random.RandomState(7)
def n(f,s):
    q=np.random.RandomState(s).rand(int(16*f)+2,int(16.5*f)+2);return np.asarray(Image.fromarray((q*255).astype('uint8')).resize((W,H),Image.BICUBIC),float)/255
h=sum(w*(1-np.abs(2*n(f,i)-1)) for i,(f,w) in enumerate(((9,1),(18,.55),(36,.3),(60,.16))))
g=(np.roll(h,-1,0)-np.roll(h,1,0)+np.roll(h,-1,1)-np.roll(h,1,1))
rough=np.asarray(Image.fromarray(np.clip(np.abs(a)*5,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)),float)/255
a=np.asarray(Image.fromarray(np.clip(a+128,0,255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.1)),float)-128
o=a*1.12+g*rough*40
hp=o-np.asarray(Image.fromarray(np.clip(o+128,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)),float)+128
o=o+hp*.3
o=128+np.tanh(o/70)*84
Image.fromarray(np.clip(o,0,255).astype('uint8')).save(OUT,quality=80,method=6)
import os;print(os.path.getsize(OUT)//1024,'KB',o.std())
