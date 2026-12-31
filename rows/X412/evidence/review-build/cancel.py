import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np
from scipy.stats import binom
from tests.studies.interval_laws import fit_law
from tests.studies import interval_reference as ref
from cleverly.validation import interval_check as ic
P=[];mn=[]
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    f,n=fit_law("cancel",np.random.default_rng([55,i]),i)
    g,m=ic._predictions(f);_,w,_=ic._populations(f.data,ic._target(f,n),g,m)
    try:c=[ref.exact(g[:,1],x.risks,x.truth) for x in w]
    except ValueError as e:print(e);continue
    mn.append(min(c));P.append(binom.cdf(359,400,min(c)))
print("lowest exact",np.quantile(mn,[0,.1,.5,.9,1]).round(3),"mean P(low row)",np.mean(P),"n",len(P))
np.save(f"/tmp/rv/P{sys.argv[1]}.npy",P)
