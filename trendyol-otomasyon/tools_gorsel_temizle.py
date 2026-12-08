import sys, numpy as np
from PIL import Image
src, out, kod = sys.argv[1], sys.argv[2], sys.argv[3]
SEAM=int(sys.argv[4]) if len(sys.argv)>4 else 812
a=np.array(Image.open(src).convert('RGB')).astype(float); H,W,_=a.shape
mx=a.max(2); mn=a.min(2); sat=(mx-mn)/(mx+1)
# background: low saturation & bright. child columns = many "non-bg" pixels in rows 250-1500
bgref=np.median(a[200:1400,5:40].reshape(-1,3),0)
diff=np.abs(a-bgref).sum(2)
mask=(diff>70)
prof=mask[250:1500,:SEAM-10].sum(0)
xs=[x for x in range(SEAM-10) if prof[x]>60]
left,right=320,800
print(kod,'child',left,right)
srcR=max(20,left-20)
o=a.copy(); L=W-SEAM
for x in range(SEAM-25,W):
    t=(x-(SEAM-25))/(L+25)          # 0..1
    sx=int(round((srcR-1)*(1-t)))     # near seam take pixels just left of child
    w=min(1,(x-(SEAM-25))/25)
    o[:,x]=(1-w)*a[:,x]+w*a[:,sx]
img=Image.fromarray(o.clip(0,255).astype('uint8'))
cx=(left+right)//2; w2=1067; x0=max(0,min(W-w2,cx-w2//2))
img=img.crop((x0,0,x0+w2,H)).resize((1200,1800),Image.LANCZOS)
img.save(out,quality=92)
