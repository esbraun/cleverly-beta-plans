"""Pilot of learned-regimen-ltmle-three-node (X11 (b2)(1), plan section 5).

Run from a cleverly-tmle checkout:  PYTHONPATH=src python <this file> <label> <start> <stop> <out.jsonl>

Labels: 20271961 draws `three_node` (declared) and its `fold_locality` control on the same sample
and fold seed; 20271962 draws `squared_w1`; 20271963, the extension of the declared arm, draws
`three_node` alone; 20271966, the extension of the `squared_w1` arm (study design review S1),
draws `squared_w1` alone, and its rows record the reported interval. Draw i's sample seed and fold
seed are the first two words of numpy's SeedSequence([label, i]).
"""

import json
import sys
import time
import warnings

import numpy as np

sys.path.insert(0, ".")
warnings.filterwarnings("ignore")
from tests.studies import _learned_regimen_k3_law as law  # noqa: E402
from tests.studies.evidence.schema import reported_inference  # noqa: E402

N = law.DECLARED_N
ARMS = {
    20271961: (("declared", False), ("declared", True)),
    20271962: (("squared_w1", False),),
    20271963: (("declared", False),),
    20271966: (("squared_w1", False),),
}


def main() -> None:
    label, start, stop, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    with open(out, "a") as handle:
        for i in range(start, stop):
            sample_seed, fold_seed = (int(x) for x in np.random.SeedSequence([label, i]).generate_state(2))
            frame = law.draw(N, sample_seed)
            for pseudo, mutation in ARMS[label]:
                began = time.time()
                row = {"label": label, "draw": i, "pseudo": pseudo, "mutation": mutation}
                try:
                    fitted = law.measured(frame, pseudo, fold_seed, mutation=mutation)
                    estimate = fitted.estimate
                    row.update(
                        psi=float(estimate.psi),
                        se=float(estimate.std_error),
                        ci=[float(v) for v in reported_inference(estimate)[1:]],
                        truth=fitted.truth.truth,
                        untargeted=law.untargeted_estimate(fitted.result),
                        **{k: (int(v) if isinstance(v, (int, np.integer)) else float(v)) for k, v in law.harness_columns(fitted).items()},
                    )
                except Exception as error:  # a failed fit is a reading
                    row["error"] = f"{type(error).__name__}: {error}"
                row["seconds"] = time.time() - began
                handle.write(json.dumps(row) + "\n")
                handle.flush()


if __name__ == "__main__":
    main()
