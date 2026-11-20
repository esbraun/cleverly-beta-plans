import sys, tracemalloc, warnings; warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np
from cleverly.estimators import TMLE
from cleverly.interventions import Support
from cleverly.validation._band_placebo import placebo_bands
from tests import dose_declarations as law
from tests.unit.test_mtp_declared_support import INSIDE, NATURAL
n = 100_000
r = TMLE(policies=[NATURAL, INSIDE], ratio="classifier", **law.point_learners()).fit(
    law.point_frame(n=n), outcome="Y", treatment="A", covariates=["W"],
    treatment_support=Support(0.0, law.upper)).single()
bands = placebo_bands(r); data = r.data; rng = np.random.default_rng(0)
data.with_treatment(bands.draw(data, rng, None))  # warm
tracemalloc.start()
kept = [data.with_treatment(bands.draw(data, rng, None)) for _ in range(5)]
cur, peak = tracemalloc.get_traced_memory()
print("retained per set bytes", cur / 5, "per row", cur / 5 / n)
