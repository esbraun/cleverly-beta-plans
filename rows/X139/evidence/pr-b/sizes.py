import sys, warnings, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from tests.unit._continuous_longitudinal_support import simulate_ct, CT_COLUMNS
import tests.unit.test_continuous_longitudinal as T
from cleverly.survival import longitudinal as L
from cleverly.survival import _longitudinal_nuisance as nu
from cleverly.survival import _longitudinal_targeting as tg
from cleverly.survival import ContinuousLongitudinalTMLE
from cleverly.survival._longitudinal_data import ContinuousLongitudinalData
n = int(sys.argv[1]); p = int(sys.argv[2])
fr = simulate_ct(n, 1); rng = np.random.default_rng(0)
cols = dict(CT_COLUMNS); extra = [f"V{k}" for k in range(p - 2)]
ids = fr["id"].to_numpy(); vals = rng.normal(size=(ids.max() + 1, len(extra)))
for k, c in enumerate(extra): fr[c] = vals[ids, k]
cols["baseline"] = ["W1", "W2", *extra]
est = ContinuousLongitudinalTMLE([10.0, 20.0], regimes=T.REGIMES, reference="never", cross_fit=False, random_state=0, **T.COX)
data = ContinuousLongitudinalData.from_frame(fr, causes=None, decision=None, **{k: v for k, v in cols.items() if k not in ("baseline","time_varying")}, baseline=cols["baseline"], time_varying=cols["time_varying"])
f = L._Fit(est, data); f._preflight()
last = 20.0
vk = nu.kept_visits(data, last)
g = np.unique(np.concatenate([data.time[data.time <= last], data.visit_time[vk & (data.visit_index > 0)], np.asarray(est.horizons)]))
later = vk & (data.visit_index > 0)
U = np.searchsorted(g, np.unique(data.visit_time[later])).size
node_rows = [int(np.count_nonzero(data.visit_index == k)) for k in range(max(f.caps) + 1)]
d = nu.design(data, f.coded, np.arange(1)).shape[1]
pred = L.longitudinal_peak_bytes(node_rows=node_rows, times=g.size, causes=2, visit_times=U, targets=4, bins=2, units=n*2, covariates=d, block_cells=tg.NODE_CELLS)
print(dict(n=n, p=p, rows=int(data.visit_time.size), M=int(g.size), U=int(U), caps=f.caps, node_rows=node_rows, d=d, pred_gib=pred/2**30))
cs = []
for r in range(2):
    c = []
    for k in range(f.caps[r] + 1):
        at = np.flatnonzero((data.visit_index == k) & vk)
        if k > 0: at = at[f.followed[r][at - 1]]
        c.append(int(at.size))
    cs.append(c)
print("followers per node per regime", cs)
J=2;E=3;B=2;P=4;M=g.size
def gb(x): return x/2**30
for r in range(2):
    tot_cm = sum(cs[r]) * M
    print(f"regime {r}: sum_k c_k*M = {tot_cm:.3e} cells; one float (c,M) over all nodes = {gb(tot_cm*8):.2f} GiB; "
          f"exits (E,c,M) all nodes = {gb(tot_cm*8*E):.2f} GiB; node0 (c,M) float = {gb(cs[r][0]*M*8):.2f} GiB; "
          f"node0 cont (J,c,U,B) = {gb(J*cs[r][0]*U*B*8):.2f} GiB; node0 Xr (cU,d) = {gb(cs[r][0]*U*d*8):.2f} GiB; "
          f"node0 stacked features (cUB,d+1+B) = {gb(cs[r][0]*U*B*(d+1+B)*8):.2f} GiB")
