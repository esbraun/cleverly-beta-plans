import sys, warnings
from pathlib import Path
WT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1")
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "src"))
import numpy as np
warnings.simplefilter("ignore")
from tests import discrete_law_longitudinal_multivalue as law
from tests.studies import stochastic_categorical_ltmle_properties as props
from tests.studies import canonical_stochastic_categorical_ltmle as study
from tests.studies.default_band_properties import design, control_power
from tests.studies.evidence.seeds import stream_seed
total = None
for index in range(10):
    frame = law.sample(law.PROBS, study.PRIMARY_N, stream_seed(study.STUDY, "design", "primary", index))
    result = study.fit(frame)
    curves = np.column_stack([result[name].influence_curve for name in study.ESTIMANDS])
    centred = curves - curves.mean(axis=0)
    cov = centred.T @ centred / len(centred)
    total = cov if total is None else total + cov
sd = np.sqrt(np.diag(total))
corr = total / np.outer(sd, sd)
np.set_printoptions(precision=4, suppress=True)
print(corr)
for reps in (2000, 2400, 3000, 4000):
    d = design(corr, reps)
    print(reps, d, "power at p0+0.005", control_power(d.p0 + 0.005, reps))
