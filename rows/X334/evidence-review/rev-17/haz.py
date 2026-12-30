import numpy as np,pandas as pd
x=pd.read_csv("plans/rows/X334/evidence-review/rev-16/h.csv")
for label in ["rule","policy"]:
    g=x[x.name.str.contains(label+" vs never @ t=3")]
    f=g.se_built/g.se
    flag=f>1.3*(1+1e-9)
    for tag,a in [("off",flag&False),("half",flag),("right",flag),("twice",flag),("on",flag|True),("label",flag)]:
        m={"half":.5,"twice":2}.get(tag,1)
        r=np.sqrt(1+m*a*(f*f-1))
        supported=g.label.eq("supported") & (~a | (tag=="label"))
        hit=(g.truth-g.estimate).abs()<=r*g.length/2
        print(label,tag,round(r.mean(),3),supported.sum(),(a!=flag).sum(),round((g.se*r).mean()/g.estimate.std(),3))
