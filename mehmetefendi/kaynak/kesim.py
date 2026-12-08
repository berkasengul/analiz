# Beyaz zeminli ürün fotoğraflarını kenardan taşma dolgusuyla keser, yumuşak kenarlı şeffaf webp/png üretir.
import numpy as np, sys
from PIL import Image, ImageFilter
from scipy import ndimage
def kes(src, dst, thr=26, keep_shadow=False):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(int)
    d=(255-a).max(2)               # beyazdan uzaklık
    near=d<thr
    lab,n=ndimage.label(near)
    edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bgm=np.isin(lab,list(edge))
    fg=~bgm
    fg=ndimage.binary_fill_holes(fg)
    fg=ndimage.binary_opening(fg,iterations=2)
    # en büyük parça
    lab2,n2=ndimage.label(fg); sizes=ndimage.sum(fg,lab2,range(1,n2+1)); fg=lab2==(np.argmax(sizes)+1)
    al=Image.fromarray((fg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    out=im.convert('RGBA'); out.putalpha(al)
    out=out.crop(out.getbbox()); out.save(dst); print(dst,out.size)
if __name__=='__main__':
    kes(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 26)
