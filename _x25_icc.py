import numpy as np
from tests.studies import clustered_longitudinal_laws as law
from cleverly.datasets.longitudinal import _outcome_probability
def icc(frame):
    obs = frame["Y"].notna() & (frame["A1"] == 1)
    f = frame[obs]
    p = _outcome_probability(f.W1.to_numpy(), f.W2.to_numpy(), f.L2.to_numpy(), f.A1.to_numpy(), f.A2.to_numpy())
    r = f.Y.to_numpy() - p
    ids = f.id.to_numpy().astype(int)
    # one-way ANOVA ICC
    groups = [r[ids == g] for g in np.unique(ids)]
    k = len(groups); N = len(r); ni = np.array([len(g) for g in groups])
    grand = r.mean()
    msb = sum(len(g)*(g.mean()-grand)**2 for g in groups)/(k-1)
    msw = sum(((g-g.mean())**2).sum() for g in groups)/(N-k)
    n0 = (N - (ni**2).sum()/N)/(k-1)
    return (msb-msw)/(msb+(n0-1)*msw)
for lat in law.LATENTS:
    f,_ = law.draw_end_of_study(100, "equal40", 20261101, latent=lat)
    print(lat, round(icc(f),4))
