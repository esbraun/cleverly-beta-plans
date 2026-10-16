"""Gauss-Hermite orders of the G2 truths, for the design test's convergence pin."""
import time

from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_laws as laws

if __name__ == "__main__":
    G = laws.G2
    for order in (8, 12, 16, 20, 24):
        t = time.time()
        values = {
            label: G.g_formula(s._node_plans("G2", label), order=order, chunks=order)
            for label in ("treat_all", "treat_none", "policy_b")
        }
        print(order, {k: round(v, 9) for k, v in values.items()}, round(time.time() - t, 1), flush=True)
