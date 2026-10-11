import numpy as np, time
from tests.studies import clustered_crossfit_ltmle as A
from tests.studies.default_band_properties import design, control_power, _curves
from tests.studies.evidence.seeds import stream_seed
t=time.time()
total=None
for i in range(10):
    frame, _ = A.law.draw_end_of_study(A.CLUSTERS, "equal40", stream_seed(A.STUDY, "design", A.BAND_LABEL, i))
    r = A.fit_cleverly(frame, simultaneous=True)
    c = _curves(r); c = c - c.mean(axis=0); cov = c.T @ c / len(c)
    total = cov if total is None else total + cov
sd=np.sqrt(np.diag(total)); corr = total/np.outer(sd,sd)
print(np.round(corr,3))
for R in (2400, 4000, 9600):
    d = design(corr, R)
    print(R, d, control_power(d.p0+0.005, R))
print(time.time()-t)
