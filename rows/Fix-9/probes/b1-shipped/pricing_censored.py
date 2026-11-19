"""mtp-pricing-censored: replicate 0 of each scenario refitted against the committed rows."""
import sys
sys.path.insert(0, ".")
import numpy as np, pandas as pd
from tests.studies import canonical_mtp_pricing_censored as m
committed = pd.read_parquet("tests/canonical/mtp_pricing_censored/replicates.parquet")
n = int(committed["n"].iloc[0])
for scenario in m.SCENARIOS:
    drawn = m.draw_scenario(scenario, n, 0)
    _, _, rows = m._replicate((scenario, 0, n), drawn)
    new = pd.DataFrame(rows).set_index("estimand")
    old = committed[(committed.scenario == scenario) & (committed.replicate == 0)].set_index("estimand")
    for c in ("estimate", "std_error", "initial_estimate", "ci_lower", "ci_upper"):
        rel = np.max(np.abs(new[c] - old.loc[new.index, c]) / np.maximum(1e-300, np.abs(old.loc[new.index, c])))
        print(scenario, c, f"max rel {rel:.2e}", "ok" if rel <= 1e-12 else "MOVED")
