import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import warnings; warnings.simplefilter("ignore")
import numpy as np, collections
from tests.studies import clustered_in_sample_tmle as s
for J in (40,60,100):
    c=collections.Counter(); k=[]
    for i in range(25):
        f=s.draw("unequal_crt",J,10_000+i); e=s.fit_result(f,("ate",))["ate"]
        z=f.groupby("cluster").size().to_numpy(float); k.append(z.sum()**2/(z**2).sum()); c[(e.support.row,e.support.label,e.inference)]+=1
    print("crt",J,dict(c),"kish size min/mean",round(min(k),1),round(np.mean(k),1),"3/m",round(3/min(k),3))
for J in (40,60):
    c=collections.Counter()
    for i in range(10):
        e=s.fit_result(s.draw("unequal_informative",J,10_000+i),("ate",))["ate"]; c[(e.support.row,e.support.label)]+=1
    print("byrow",J,dict(c))
