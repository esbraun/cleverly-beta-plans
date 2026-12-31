"""The fixed-window reading of rule 6 on the study's own gate."""
import numpy as np
from tests.studies import working_model_few_events as m

def left_out(gate, name, hits, size, band, flagged):
    """``hits`` and ``flagged`` in stream order. No later fit replaces one left out."""
    window, drop = np.asarray(hits)[:size], np.asarray(flagged)[:size]
    if len(window) < size:
        return m._share_gate(gate, name, window, size, band)
    return m._share_gate(gate, name, window[~drop], size - int(drop.sum()), band)

n, cell = m.LOSS_SAMPLE, m.CELLS["loss_confounded"]
band = (0.0, cell.loss_limit)
flag = np.zeros(n + 50, bool); flag[7] = True
assert not m._share_gate("loss", "x", [0] * (n - 1), n, band)[-1]
assert left_out("loss", "x", [0] * (n + 50), n, band, flag)[-1]
assert not left_out("loss", "x", [0] * (n - 1), n, band, flag)[-1]          # run stopped early
bad = np.zeros(n + 50, int); bad[: int(cell.loss_limit * n) + 40] = 1
assert not left_out("loss", "x", bad, n, band, flag)[-1]                     # over the limit
late = np.zeros(n + 50, int); late[n:] = 1
assert left_out("loss", "x", late, n, band, flag)[2] == 0.0                  # nothing moves in
print("PASS")
