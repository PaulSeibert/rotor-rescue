import numpy as np
import w4lib as L, w4city as C, w4maps as MP
def metrics(city):
    log=city.body_log
    ids=[int(n[1:]) for n in log]
    best=0;bl=0
    for lag in range(2,13):
        m=np.mean([ids[i]==ids[i+lag] for i in range(len(ids)-lag)])
        if m>best: best,bl=m,lag
    rows=np.array([city.surface[c] for c in range(city.ncols) if city.kind[c] in ("tower","ruin")],float)
    rows=rows-rows.mean()
    ac=[(rows[:-l]*rows[l:]).mean()/(rows.var()+1e-9) for l in range(8,25)]
    # roof-furniture type sequence
    tn=[city.topname[c] for c in range(city.ncols) if city.kind[c]=="tower"]
    return best,bl,max(ac),len(ids),len(set(tn))
for key,mi in (("m10",0),("m11",1),("m12",2)):
    c=C.City(MP.MAPS[key](),seed=40+mi)
    print(key,metrics(c))
