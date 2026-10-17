import sys, warnings, json
import numpy as np
from joblib import Parallel, delayed
from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
law = sys.argv[1]; R = int(sys.argv[2])
names = {"G4": ["ey_regimen[shift_half]", "ey_regimen[dose_half]", "ey_regimen[natural course]"],
         "G1": ["ey_regimen[treat_all]", "ey_regimen[treat_none]"],
         "G2": ["ey_regimen[treat_all]", "ey_regimen[treat_none]"]}[law]
truth = s.truths(law)
def one(r):
    warnings.simplefilter("ignore")
    frame = p.draw(law, 2000, 555_000_000 + r)
    static = law != "G4"
    a = s.fit("nice", law, frame, seed=10_000_000 + r, n_draws=1, static_only=static)
    b = s.fit("nice", law, frame, seed=20_000_000 + r, n_draws=10, static_only=static)
    c = s.fit("nice", law, frame, seed=30_000_000 + r, n_draws=1, static_only=static)
    return [(a[k].psi, b[k].psi, c[k].psi, a[k].std_error, b[k].std_error) for k in names]
out = np.array(Parallel(n_jobs=2)(delayed(one)(r) for r in range(R)))
res = {}
for j, k in enumerate(names):
    m1, m10, m1b, se1, se10 = out[:, j].T
    sd = m10.std(ddof=1)
    d = m1 - m10; d2 = m1 - m1b
    res[k] = dict(truth=truth[k], sd10=sd, bias1=(m1.mean()-truth[k])/sd, bias10=(m10.mean()-truth[k])/sd,
                  bias1b=(m1b.mean()-truth[k])/sd,
                  paired_d_over_sd=d.mean()/sd, paired_z=d.mean()/(d.std(ddof=1)/np.sqrt(R)),
                  rep_z=d2.mean()/(d2.std(ddof=1)/np.sqrt(R)),
                  ratio1=se1.mean()/m1.std(ddof=1), ratio10=se10.mean()/sd)
print(json.dumps(res, indent=1))
