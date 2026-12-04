import warnings, numpy as np, sys
warnings.filterwarnings("ignore")
from tests.studies import _learner_assessment_longitudinal_laws as laws
t = laws.ipsi_truth(1, draws=2_000_000); print("truth", t)
r = laws.fit("P-ok-IPSI", laws.draw_lc(1000, 5), 5)
print(list(r.estimates)); a = laws.estimand("P-ok-IPSI", r); print("alias read:", a)
est=[]
for s in range(int(sys.argv[1])):
    r = laws.fit("P-ok-IPSI", laws.draw_lc(1000, 1000+s), s)
    e = r.estimates
    est.append([float(e[k].psi) for k in list(e)[:3]])
est=np.array(est); print("means", est.mean(0), "sds", est.std(0))
print("bias/SD contrast-col0", (est[:,0]-t["contrast"]).mean()/est[:,0].std())
