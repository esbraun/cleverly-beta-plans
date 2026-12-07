"""X159-F3 repro: any declared EP schedule reads supported, a constant or zero one included.

ep-cate measured one schedule, k(n) = 3 + floor(log2(n / 1000)). A schedule that returns 5 at
every n (the same computation as ``size=5``, which reads experimental) and one that returns 0
(a constant curve) both read ``supported``.
"""

import sys
import warnings

warnings.simplefilter("ignore")
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from _law import make  # noqa: E402
from cleverly import CausalStudy, ConditionalContrast, PointTreatment  # noqa: E402
from cleverly.bases import Cosine, Modifiers, Sieve  # noqa: E402

M1 = Modifiers(["x1"], domains={"x1": (-1, 1)})
frame, _ = make(1500, seed=5)
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
for label, size in (("size=5", 5), ("lambda n: 5", lambda n: 5), ("lambda n: 0", lambda n: 0),
                    ("lambda n: 3 (ep-cate value at 1,500 only)", lambda n: 3),
                    ("ep-cate schedule", lambda n: max(1, 3 + int(__import__("math").floor(__import__("math").log2(n / 1000) + 1e-9))))):
    fit = study.identify(ConditionalContrast(M1)).estimate(
        "ep", sieve=Sieve(Cosine(["x1"], 6), size=size), outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000), outcome_by_arm=True,
        q_bounds=(-8, 8), random_state=0)
    print(f"{label:42s} {fit.status:13s} curve at -0.5, 0, 0.5: {fit.predict({'x1': [-0.5, 0.0, 0.5]}).round(3)}")
print("truth at -0.5, 0, 0.5:", [1 + 0.5 * x for x in (-0.5, 0.0, 0.5)])
