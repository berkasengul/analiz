# 3D teneke dokusu: ön yüz 500 g teneke fotoğrafının silindir açılımı, arka yüz tasarım paneli.
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src=Image.open('site/img/sahne/teneke-500.webp').convert('RGBA'); A=np.asarray(src).astype(float)
CX,R=226.0,222.5; Y0,Y1=112,862          # gövde satırları
W,H=2048,1024
tex=np.zeros((H,W,3))
# taban altın: fotoğrafın kenar dışı altın tonundan
gold=np.array([178,128,62.])
def rowgold():
    cols=[]
    for deg in list(range(56,71))+list(range(-70,-55)):
        x=CX+R*math.sin(math.radians(deg)); cols.append(A[np.clip(np.round(np.linspace(Y0,Y1,H)).astype(int),0,src.height-1),int(x),:3])
    g=np.median(np.stack(cols),0)
    from scipy.ndimage import gaussian_filter1d
    g=gaussian_filter1d(g,60,axis=0)
    k=1/max(0.55,math.cos(math.radians(63))**0.35)
    return np.clip(g*k,0,255)
yy=np.linspace(Y0,Y1,H)
PH=math.radians(72)
def samp(x,y):
    x0=np.clip(np.floor(x).astype(int),0,src.width-2); fx=x-x0
    return A[y,x0,:3]*(1-fx)[...,None]+A[y,x0+1,:3]*fx[...,None]
yi=np.clip(np.round(yy).astype(int),0,src.height-1)
for i in range(W):
    th=(i/W)*2*math.pi - math.pi         # -pi..pi, 0 = ön
    if abs(th)<=PH:
        x=CX+R*math.sin(th)
        col=samp(np.full(H,x),yi)
        # kenar kararmasını telafi
        k=1/max(0.55,math.cos(th)**0.35); col=np.clip(col*k,0,255)
        tex[:,i]=col
    else:
        tex[:,i]=gold
# arka yüz tasarım paneli
img=Image.fromarray(tex.astype(np.uint8))
# metalik altın zemin dokusu (yatay fırça izi)
rng=np.random.default_rng(3); noise=rng.normal(0,0.6,(H,1)).repeat(W,1); GR=rowgold()
base=np.asarray(img).astype(float); back=np.zeros_like(base)
for i in range(W):
    th=(i/W)*2*math.pi-math.pi
    if abs(th)>PH: back[:,i]=GR+noise[:,i,None]
m=np.zeros((1,W))
for i in range(W):
    th=abs((i/W)*2*math.pi-math.pi); m[0,i]=np.clip((th-(PH-math.radians(14)))/math.radians(14),0,1)
blend=base*(1-m[...,None])+np.where(back.sum(2,keepdims=True)>0,back,base)*m[...,None]
img=Image.fromarray(np.clip(blend,0,255).astype(np.uint8))
d=ImageDraw.Draw(img)
F='site/fonts/'
from PIL import ImageFont
try:
    fb=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',40)
    fr=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',50)
    fs=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',26)
except Exception as e: print(e); raise
maroon=(92,34,30); cream=(240,222,180)
cx=W//2 + W//2  # arka merkez u=0 -> i=0 / W ; panel i=0 kenarında olur, ikiye böl
def panel(cx):
    pw=440; x0=cx-pw//2
    d.rectangle([x0,150,x0+pw,880],fill=cream)
    d.rectangle([x0+12,162,x0+pw-12,868],outline=maroon,width=3)
    logo=Image.open('site/img/marka/logo.png'); logo.thumbnail((270,270)); img.paste(logo,(cx-logo.width//2,200),logo)
    for t,y,f in [('KURUKAHVECİ',480,fb),('MEHMET EFENDİ',540,fb)]:
        w=d.textlength(t,font=f); d.text((cx-w/2,y),t,fill=maroon,font=f)
    for t,y in [('Türk Kahvesi',620),('Turkish Coffee',690)]:
        w=d.textlength(t,font=fr); d.text((cx-w/2,y),t,fill=maroon,font=fr)
    for t,y in [('TAHMİS SOKAĞI · EMİNÖNÜ',790),('İSTANBUL · 1871',826)]:
        w=d.textlength(t,font=fs); d.text((cx-w/2,y),t,fill=maroon,font=fs)
# arka merkez th=±pi -> i=0 ve i=W. Paneli geçici tuvalde ortala, sonra kaydır
tmp=img.copy(); img=Image.new('RGB',(W,H)); img.paste(tmp.crop((W//2,0,W,H)),(0,0)); img.paste(tmp.crop((0,0,W//2,H)),(W//2,0))
d=ImageDraw.Draw(img); panel(W//2)
tmp=img.copy(); img=Image.new('RGB',(W,H)); img.paste(tmp.crop((W//2,0,W,H)),(0,0)); img.paste(tmp.crop((0,0,W//2,H)),(W//2,0))
img.save('site/img/sahne/teneke-doku.jpg',quality=88)
# kapak üst dokusu: fotoğraftaki kapak rengi
print('ok')
