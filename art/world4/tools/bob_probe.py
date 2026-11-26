import numpy as np
from PIL import Image
import w4lib as L, w4bobs as BO, w4bobs2 as B2, w4bobs3 as B3
items=[]
for s in ("closed","open","shot","burn"): items.append(("pent_"+s,B3.penthouse(s)))
items.append(("slbase",B3.sl_base()))
for f in range(5): items.append(("slhead%d"%f,B3.sl_head(f)))
items.append(("crane",B3.crane()))
for s in (1,2,3,4): items.append(("fire%d"%s,B3.fire(s)))
items.append(("smoke",B3.smoke_col())); items.append(("flare",B3.flare())); items.append(("pool",B3.pool())); items.append(("poolL",B3.pool(True)))
for f in range(4): items.append(("gs%d"%f,B3.gunship(f)))
for f in range(2): items.append(("rotor%d"%f,B3.gunship_rotor(f)))
for f in range(2): items.append(("beacon%d"%f,B3.beacon(f)))
items.append(("nest",BO.aa_nest(0))); items.append(("nestT",BO.aa_nest(1)))
items.append(("heli",B2.enemy_heli(0,False,"right"))); items.append(("helit",B2.enemy_heli(0,True,"left")))
bg=L.rgb12(0x335)
W_,H_=520,400
img=np.zeros((H_,W_,3),np.uint8); img[:]=bg
x=4;y=4;rowh=0
lut=np.array([(0,0,0)]+[L.rgb12(c) for c in L.PF1],np.uint8)
for n,a in items:
    h,w=a.shape
    if x+w+4>W_: x=4;y+=rowh+4;rowh=0
    rgb=lut[a]; m=a>0
    sub=img[y:y+h,x:x+w]; sub[m]=rgb[m]
    x+=w+6; rowh=max(rowh,h)
img=img[:y+rowh+4]
Image.fromarray(img).resize((img.shape[1]*3,img.shape[0]*3),Image.NEAREST).save('../out/_bobs.png')
print(img.shape)
