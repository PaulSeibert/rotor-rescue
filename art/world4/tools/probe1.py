import numpy as np, sys
from PIL import Image
import w4lib as L, w4city as C
segs=[("water",4),("quayL",1),("cont",3,2),("street",1),("shed",5,78),("mid",2,56),("tower",4,40,{}),("mid",1,70),("tower",5,18,{2:"flat_ant"}),("mid",2,50),("tower",4,60,{1:"flat_tank"}),("mid",1,66),("tower",3,52,{}),("mid",3,60)]
city=C.City(segs,seed=3)
cam=int(sys.argv[1]) if len(sys.argv)>1 else 0
for mi,M in enumerate(L.MISSIONS[:1]):
    far=C.far_band(M,"far_a_0")
    pf2=np.zeros((256,320),np.uint8)
    for r in range(far.shape[0]):
        xs=(np.arange(320)+cam//4)%320
        row=far[r][xs]; m=row>0; pf2[L.FAR_Y+r][m]=row[m]
    for r in range(C.STRIP_H):
        row=city.strip[r][np.arange(320)+cam]; m=row>0; pf2[L.STRIP_Y+r][m]=row[m]
    pf1=np.zeros((256,320),np.uint8)
    img=C.render(M,pf2,pf1,np.zeros((256,320,3),np.uint8),np.zeros((256,320),bool))
    Image.fromarray(img).resize((960,768),Image.NEAREST).save('../out/_probe_%d.png'%mi)
