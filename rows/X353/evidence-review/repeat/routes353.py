"""Three single-fit checks. Run with replay.ps1 on each revision."""
from ordinary import draw, plan, rev, LTMLE, quiet, logistic, np, LinearRegression, DecisionTreeClassifier
from cleverly import ReplicateDesign
from cleverly.longitudinal import LongitudinalData
from cleverly.longitudinal.sequential import boundary_cells, boundary_coefficient
import pandas as pd
from cleverly.msm import MSM
from ordinary import DynamicRegimen, drawn, share_of


def fit(df, policy=plan, **options):
    model = LTMLE({"plan": policy}, outcome_learner=logistic(),
                  treatment_learner=DecisionTreeClassifier(min_samples_leaf=25, random_state=7),
                  pseudo_learner=LinearRegression(), n_folds=1, horizons=[2], random_state=0,
                  simultaneous=False, **({"replicate_variance": "linearized"} if "replicates" in options else {}))
    return quiet(lambda: model.fit(LongitudinalData.from_frame(df, treatment=["A1", "A2"], outcome=["Y1", "Y2"],
                                   baseline=["W", "X"], **options)))


def report(r):
    for k, e in r.estimates.items():
        print(k, e.psi, e.variance, e.inference, e.ci if e.supplies_inference else "-",
              e.support.row, e.support.label, "node", e.node is not None)
        if e.node:
            print(e.node.loadings.nodes, "supplement", e.node.node_variance)


def check(r):
    f = r.fits["plan @ t=2"]
    cell, = boundary_cells(f)
    c = np.abs(boundary_coefficient(f, 2)) * cell.rows
    positive = c > 0
    e = r["risk_regimen[plan @ t=2]"]
    node, = e.node.loadings.nodes
    print("positive", positive.sum(), "zero-weight survivors",
          ((f.obs_weights == 0) & (df.Y1 == 0)).sum())
    assert not c[f.obs_weights == 0].any()
    loading = e.node.loadings.loadings[:, 0, 0]
    replicate = r.data.replicates is not None
    np.testing.assert_allclose(np.sort(loading / loading.sum()), np.sort(c / c.sum()))
    if replicate:
        variance = np.var(counts @ e.influence_curve / len(c), ddof=1)
        print("replicates", variance, "total minus node", e.variance - e.node.node_variance)
        np.testing.assert_allclose(e.variance, variance + e.node.node_variance)
    else:
        np.testing.assert_array_equal(loading > 0, positive)
    if rev == "head":
        assert node.units == positive.sum() and cell.order is None
        rounded = np.array([float(format(x, ".9g")) for x in c])
        def reach(cut):
            rows = rounded >= cut
            m = (positive & rows).sum()
            return (1 - .025 ** (1 / m)) * max(c[rows].sum(), cell.mass[rows].sum()) / len(c)
        best = max(map(reach, np.unique(rounded)))
        print("whole, row, positive mass without coefficient", reach(0), best,
              ((cell.mass > 0) & ~positive).sum())
        np.testing.assert_allclose(best, node.reach)
        assert best > reach(0)
    report(r)


df, _ = draw(2000, 35300)
df["wt"] = 1.
names = tuple("rw" + str(j) for j in range(40))
counts = np.random.default_rng(354).multinomial(len(df), np.full(len(df), 1/len(df)), len(names))
assert np.unique(counts.T, axis=0).shape[0] == len(df)
df = df.join(pd.DataFrame(counts.T, columns=names))
design = ReplicateDesign(columns=names, type="bootstrap", degf=39)
print("replicate")
check(fit(df, weights="wt", replicates=design))

print("zero")
df, _ = draw(2000, 35300)
df["wt"] = np.where((df.A1 == 1) & (df.A2 == 1) & (df.W == 1), 0., 1.)
policy = DynamicRegimen("plan", (
    drawn(lambda h: share_of(.5, h), "first"),
    drawn(lambda h: share_of(np.where(h["W"] == 1, 1., .9), h), "second"),
))
check(fit(df, policy, weights="wt"))
print("working model")
rng = np.random.default_rng(353)
n = 2000
data = {"W1": rng.integers(2, size=n)}
alive = np.ones(n, bool)
path = np.zeros(n, int)
for k in (1, 2, 3):
    a = rng.integers(2, size=n)
    path = 2 * path + a
    event = (rng.random(n) < .17) & (path != 7)
    data[f"A{k}"] = np.where(alive, a, np.nan)
    kept = rng.random(n) > .05
    data[f"C{k}"] = np.where(alive, kept, np.nan)
    alive &= kept
    data[f"Y{k}"] = np.where(alive, event, np.nan)
    print(k, [(int((alive & (path == v)).sum()), int((alive & (path == v) & event).sum()))
              for v in range(2**k)])
    alive &= ~event


def design_row(label, horizon, frame):
    w = frame["W1"].to_numpy()
    d = label[1:horizon + 1].count("1")
    return np.column_stack([np.ones(n := len(w)), np.full(n, d), np.full(n, horizon), d*w])


msm = MSM(design=design_row, terms=("(intercept)", "dose", "t", "dose_W1"),
          link="logit", design_kind="known")
plans = {"p" + format(j, "03b"): tuple(map(int, format(j, "03b"))) for j in range(8)}
r = quiet(lambda: LTMLE(plans, msm=msm, n_folds=1, random_state=0, simultaneous=False,
                        survival_model="hazard", targeting="one_step", outcome_learner=logistic(),
                        treatment_learner=logistic(), censoring_learner=logistic(), g_bounds=.001).fit(
                        pd.DataFrame(data), baseline=["W1"], censoring=["C1", "C2", "C3"],
                        treatment=["A1", "A2", "A3"], outcome=["Y1", "Y2", "Y3"]))
report(r)
print(r["msm_regimen[dose]"].support.reason)
print([(k, f.hazard_constant_nodes) for k, f in r.fits.items() if f.hazard_constant_nodes])
print("passes status and node screen", all(e.node is None and e.inference in
      ("influence_curve", "sparse_arm_plugin") for e in r.estimates.values()))
