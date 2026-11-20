import collections
from cleverly.longitudinal.data import LongitudinalData
_real = LongitudinalData.history_design
SEEN = collections.Counter()
def spy(self, time, *, treatment=None, include_current=False):
    out = _real(self, time, treatment=treatment, include_current=include_current)
    w = self.history_width(time, include_current=include_current)
    kinds = tuple(sorted({self.node_kind(t) for t in range(1, self.n_times + 1)}))
    SEEN[(kinds, self.markov_order is not None, any(self.is_held_node(t) for t in range(1, self.n_times + 1)))] += 1
    assert out.shape[1] == w, (out.shape, w, kinds)
    return out
LongitudinalData.history_design = spy
def pytest_terminal_summary(terminalreporter):
    for k, v in sorted(SEEN.items(), key=str):
        terminalreporter.write_line(f"HW {k} {v}")
