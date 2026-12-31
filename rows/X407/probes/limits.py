from grid import *
from cleverly.longitudinal import SequentialGComputation, SequentialIPW
from cleverly.interventions import RiskRatioTilt

warnings.simplefilter("ignore")
if root.name == "tmle":
    for code in [
        "RT",
        "TR",
        "RF",
        "FR",
        "RS",
        "SR",
        "RH",
        "HR",
        "RR",
        "RD",
        "DR",
        "RP",
        "PR",
    ]:
        for k in (1, 5):
            nodes, kw = case(code.replace("R", "S"))
            nodes = tuple(
                RiskRatioTilt(0.75) if z == "R" else n for z, n in zip(code, nodes)
            )
            try:
                print(code, k, est(run(nodes, k, **kw)).psi)
            except Exception as e:
                print(code, k, type(e).__name__, str(e)[:50])


def boundaries():
    if root.name == "x369":
        LTMLE._resolve_tilts = patch
    frame = panel()
    for det in (True, False):

        def g(w):
            return np.where(w > 0, 1.0 if det else 0.7, 0.0)

        p = g(frame.W)
        a = np.random.default_rng(18).binomial(1, p)
        d = frame.assign(A1=a, Y=frame.Y - frame.A1 + a, G=p, B=1 - p)

        def density(h):
            z = g(h["W"])
            return np.column_stack([(1 - z) / (1 + z), 2 * z / (1 + z)])

        for t in (T, Stochastic(density, "q", density_kind="known")):
            try:
                b = est(
                    run(
                        mixed(t)[0],
                        frame=d,
                        cols=dict(treatment_probabilities={"A1": {0: "B", 1: "G"}}),
                    )
                )
                print(det, type(t).__name__, b.psi, b.inference, b.variance)
            except Exception as e:
                print(type(e).__name__, str(e)[:180])


boundaries()
for cls in (SequentialGComputation, SequentialIPW):
    for t in (T, S):
        try:
            opt = (
                dict(
                    outcome_learner=LinearRegression(),
                    pseudo_learner=LinearRegression(),
                    q_bounds=(-9.0, 9.0),
                )
                if cls is SequentialGComputation
                else {}
            )
            b = est(
                cls(
                    [DynamicRegimen("p", mixed(t)[0])], n_folds=5, random_state=0, **opt
                ).fit(
                    panel(),
                    outcome="Y",
                    baseline=["W"],
                    treatment=["A1", "A2"],
                    treatment_probabilities={
                        "A1": {0: "P", 1: "P"},
                        "A2": {0: "P", 1: "P"},
                    },
                )
            )
            print(cls.__name__, b.psi)
        except Exception as e:
            print(cls.__name__, type(e).__name__, str(e)[:150])
