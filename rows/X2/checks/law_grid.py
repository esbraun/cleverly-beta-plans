import numpy as np
exec(open('law_check.py').read().split('for L in')[0])
for kw in ({'sc':1.2},{'sc':1.5},{'sc':0.3},{'sc':0.3,'gam':0.3},{'sc':1.2,'gam':0.3},{'alpha':1.5,'sc':1.0}):
    res=np.array([draw(31,**kw) for _ in range(150)])
    print(kw,'iid/str',round(np.sqrt(res[:,1].mean()/res[:,3].mean()),3),'cl/str',round(np.sqrt(res[:,2].mean()/res[:,3].mean()),3))
