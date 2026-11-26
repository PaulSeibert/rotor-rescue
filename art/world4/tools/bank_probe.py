import numpy as np
from PIL import Image
import w4lib as L, w4bank as B
M=L.M10
tops=B.build_tops(); fills=B.build_fills()
lut=np.array([(0,0,0)]+[L.rgb12(c) for c in M['strip']],np.uint8)
bg=L.rgb12(M['H'])
names=list(fills)
W=len(names)*18+8
img=np.zeros((126+40+60,max(W,len(tops)*18+8),3),np.uint8); img[:]=bg
for i,n in enumerate(names):
    f=fills[n]
    rgb=lut[f]; rgb[f==0]=bg
    img[0:126,4+i*18:4+i*18+16]=rgb
for i,(n,t) in enumerate(tops.items()):
    rgb=lut[t]; rgb[t==0]=bg
    img[130:154,4+i*18:4+i*18+16]=rgb
Image.fromarray(img).resize((img.shape[1]*4,img.shape[0]*4),Image.NEAREST).save('../out/_bank.png')
print(len(tops),len(fills))
