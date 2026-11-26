import numpy as np, sys
from PIL import Image, ImageDraw
import w4lib as L
pal=[L.rgb12(c) for c in [0x011,0x123,0x234,0x456,0xC93,0xFC6,0xFFD]]
def pens(name):
    im=Image.open(L.RAW+'/'+name+'.png').convert('RGB'); px=im.load()
    a=np.zeros((128,128),np.uint8)
    for y in range(128):
        for x in range(128):
            a[y,x]=L.nearest(px[x,y],pal)+1
    return a
srcs={'fac_b_0':(34,92),'fac_b_1':(30,98),'fac_b_2':(32,96),'fac_b_3':(22,90),'fac_a_0':(10,120),'fac_a_1':(20,110)}
cell=[]
sheet=Image.new('RGB',(1500,900),(40,40,40))
d=ImageDraw.Draw(sheet)
yy=0
for ni,(n,(xa,xb)) in enumerate(srcs.items()):
    a=pens(n)
    lut=np.array([(0,0,0)]+[L.rgb12(c) for c in [0x011,0x123,0x234,0x456,0xC93,0xFC6,0xFFD]],np.uint8)
    rgb=lut[a]
    big=Image.fromarray(rgb).resize((384,384),Image.NEAREST)
    sheet.paste(big,((ni%3)*500,(ni//3)*450))
    d.text(((ni%3)*500,(ni//3)*450+388),n,fill=(255,255,255))
sheet.save('../out/_slices_probe.png')
