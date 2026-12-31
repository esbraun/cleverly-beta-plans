from common import *
import numpy as np
from cleverly.inference import node_variance as nv
real=nv.cell_reach
def trace(units,order,mass,coefficient,**kw):
    read=(mass>0)|(coefficient>0)
    cuts=nv._significant(order[read])
    if order[read].min()<4:
        print("order range",repr(float(min(order[read]))),repr(float(max(order[read]))),
              "cuts, mass/n, carriers",[(float(k),round(float(mass[read][cuts==k].sum()/kw['n']),6),int((coefficient[read][cuts==k]>0).sum())) for k in np.unique(cuts)])
    return real(units,order,mass,coefficient,**kw)
nv.cell_reach=trace
def run():
    src=(first/"witness.py").read_text()
    src=src[:src.index('    for cell in sequential')]
    src=src.replace('1.000000001','heavy')
    src=src.replace('    print(len(data)','    print("SE",est.std_error)\n    print(len(data)')
    for model in ("iterated_mean","hazard"):
        sample=src if model=="iterated_mean" else src.replace("pseudo_learner=CellMeans()", "survival_model='hazard'")
        for i in (0,-1,1,-2,2,-3,3,-6,6):
            heavy=1.00000000046875+i*np.spacing(1.)
            print(model,repr(float(heavy)))
            exec(sample,dict(heavy=heavy))
save("edge",run)

