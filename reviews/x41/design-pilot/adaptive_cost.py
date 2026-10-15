import time, warnings, sys
warnings.simplefilter("ignore")
from cleverly.learners import SuperLearner
from tests.studies import canonical_sequential_baselines as s
from tests.studies import sequential_baselines_properties as p
n = int(sys.argv[1])
frame = p.draw("X", n, 12345)
for name, call in (
    ("ice", lambda: s.fit("ice", "X", frame, outcome=SuperLearner(random_state=0))),
    ("hajek", lambda: s.fit("hajek", "X", frame, mechanism=SuperLearner(random_state=0))),
    ("ltmle", lambda: p.adaptive_ltmle(frame)),
):
    t = time.process_time(); w = time.perf_counter()
    r = call()
    print(n, name, "cpu", round(time.process_time() - t, 1), "wall", round(time.perf_counter() - w, 1), r.inference_status if hasattr(r, "inference_status") else "", flush=True)
