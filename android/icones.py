# Icônes de lancement à partir de icone.png (cerveau détouré, 1024 px)
from PIL import Image, ImageDraw
import os
im=Image.open('icone.png').convert('RGBA'); im=im.crop(im.getbbox())
def poser(n,part):
    k=n*part/max(im.size); j=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); c=Image.new('RGBA',(n,n),(0,0,0,0)); c.alpha_composite(j,((n-j.width)//2,(n-j.height)//2)); return c
for d,f in dict(mdpi=1,hdpi=1.5,xhdpi=2,xxhdpi=3,xxxhdpi=4).items():
    os.makedirs(f'res/mipmap-{d}',exist_ok=True)
    poser(int(108*f),.54).save(f'res/mipmap-{d}/ic_fg.png')
    n=int(48*f); N=n*4; b=Image.new('RGBA',(N,N),(0,0,0,0)); ImageDraw.Draw(b).rounded_rectangle((N*.03,N*.03,N*.97,N*.97),N*.24,fill=(74,46,82,255)); b.alpha_composite(poser(N,.74)); b.resize((n,n),Image.LANCZOS).save(f'res/mipmap-{d}/ic_launcher.png')
os.makedirs('res/mipmap-anydpi-v26',exist_ok=True)
open('res/mipmap-anydpi-v26/ic_launcher.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/icone" /><foreground android:drawable="@mipmap/ic_fg" /></adaptive-icon>\n')
