"""Does the loss of the confounded three-node cells come from width? The same law at 3 and at 10 columns (limit .02), with more draws."""
import sys
import routes
from law import run

CELLS = [
    dict(name=f"narrow-{rt}-conf-K3-d{p + 2 * q}", route=rt, K=3, n=n, p=p, q=q, conf=.4, mech="logit")
    for rt, n in (("sdr", 4000), ("ltmle", 4000))
    for p, q in ((1, 1), (6, 2))
]
if __name__ == "__main__":
    run(CELLS, int(sys.argv[2]), sys.argv[1])
