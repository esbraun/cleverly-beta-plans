from common import *
from fractions import Fraction
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE
from cleverly.inference import node_variance as nv
from tests.discrete_law_longitudinal import CellMeans
original=nv.cell_reach
def record(units,order,mass,coefficient,**kw):
    active=(mass>0)|(coefficient>0)
    level=nv._significant(order[active])
    reach=original(units,order,mass,coefficient,**kw)
    print("range",float(min(order[active])),float(max(order[active])),"reach",reach)
    for k in np.unique(level):
        selected=level==k
        print(float(k),"mass/n",float(mass[active][selected].sum()/kw["n"]),
              "carriers",int((coefficient[active][selected]>0).sum()))
    return reach
nv.cell_reach=record
def run():
    heavy=1.000000000468753
    h=Fraction(heavy)
    exact=h*6/(4+2*h)*2*(3+2*h)/3
    print("exact heavy order minus midpoint",float(exact-Fraction("3.333333335")))
    rows=[(g%2,a,j%2 if j else np.nan,float(j==0),float(j==0 or (not a and j==1)),
           heavy if j in (2,4) else 1.) for g in range(32) for a in (0,1) for j in range(6)]
    for model in ("iterated_mean","hazard"):
        for n in (0,5):
            print(model,n)
            d=pd.DataFrame(rows+[(i%2,1,1,0.,1.,0.) for i in range(n)],columns="W A B Y1 Y2 wt".split())
            kw=dict(pseudo_learner=CellMeans()) if model=="iterated_mean" else {}
            r=LTMLE({"a":1,"b":0},reference="b",horizons=[2],n_folds=1,random_state=31,
                    simultaneous=False,survival_model=model,outcome_learner=CellMeans(),
                    treatment_learner=CellMeans(),**kw).fit(d,outcome=["Y1","Y2"],
                    treatment=["A","B"],baseline=["W"],weights="wt")
            for key,e in r.estimates.items():
                print(key,e.inference,e.support.label,float(e.psi),float(e.std_error),
                      tuple(map(float,e.ci)),float(e.node.node_variance if e.node else 0))
save("five",run)
