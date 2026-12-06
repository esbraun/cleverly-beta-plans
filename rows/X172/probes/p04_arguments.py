"""P04: argument validation and refusals (C4): every call must fit or raise a documented, named error before refits."""
import numpy as np, traceback
from _common import *
from cleverly.validation import refute, planned_refits, BootstrapMeasurementError, RelativeGaussianNoise, RefutationCheckpoint

df = frame(300, seed=3)
res = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=CountedReg(), treatment_learner=CountedClf(), cross_fit=False, random_state=5)
ctrl = df.W1.to_numpy() + np.random.default_rng(0).normal(size=len(df))
calls = {
    "tests as bare string": dict(tests="placebo"),
    "tests empty": dict(tests=()),
    "tests duplicated": dict(tests=("placebo", "placebo"), n_replicates=2),
    "tests unknown": dict(tests=("placebos",)),
    "n_replicates=0": dict(n_replicates=0),
    "n_replicates=1": dict(tests=("placebo",), n_replicates=1),
    "n_replicates=2.0": dict(tests=("placebo",), n_replicates=2.0),
    "n_replicates=True": dict(tests=("placebo",), n_replicates=True),
    "n_replicates=np.int64(3)": dict(tests=("placebo",), n_replicates=np.int64(3)),
    "subset_fraction=1.0": dict(tests=("subset",), subset_fraction=1.0, n_replicates=3),
    "subset_fraction=0": dict(tests=("subset",), subset_fraction=0.0, n_replicates=3),
    "subset_fraction=0.01 (m floor 20)": dict(tests=("subset",), subset_fraction=0.01, n_replicates=3),
    "subset_fraction=np.array": dict(tests=("subset",), subset_fraction=np.array([0.7, 0.5]), n_replicates=3),
    "subset_fraction='0.7'": dict(tests=("subset",), subset_fraction="0.7", n_replicates=3),
    "subset_fraction=nan": dict(tests=("subset",), subset_fraction=float("nan"), n_replicates=3),
    "placebo_mode=markov on point": dict(tests=("placebo",), placebo_mode="markov", n_replicates=3),
    "placebo_mode=bogus": dict(tests=("placebo",), placebo_mode="bogus", n_replicates=3),
    "placebo_mode=draw": dict(tests=("placebo",), placebo_mode="draw", n_replicates=3),
    "noise_nodes=True on point": dict(tests=("random_common_cause",), noise_nodes=True, n_replicates=3),
    "nco missing array": dict(tests=("negative_control_outcome",)),
    "nco wrong length": dict(tests=("negative_control_outcome",), negative_control_outcome=ctrl[:-1]),
    "nco with NaN": dict(tests=("negative_control_outcome",), negative_control_outcome=np.where(np.arange(300) == 0, np.nan, ctrl)),
    "nco with inf": dict(tests=("negative_control_outcome",), negative_control_outcome=np.where(np.arange(300) == 0, np.inf, ctrl)),
    "nco constant": dict(tests=("negative_control_outcome",), negative_control_outcome=np.ones(300)),
    "nco pandas Series": dict(tests=("negative_control_outcome",), negative_control_outcome=df.W1 + 0.0 * ctrl + np.random.default_rng(1).normal(size=300)),
    "nco string kind": dict(tests=("negative_control_outcome",), negative_control_outcome=ctrl, negative_control_kind="post"),
    "nco pre equal to W1": dict(tests=("negative_control_outcome",), negative_control_outcome=df.W1.to_numpy(), negative_control_kind="pre_treatment"),
    "nco pre W1*2+1 (affine copy)": dict(tests=("negative_control_outcome",), negative_control_outcome=2 * df.W1.to_numpy() + 1, negative_control_kind="pre_treatment"),
    "nco floor=1.5": dict(tests=("negative_control_outcome",), negative_control_outcome=ctrl, negative_control_kind="pre_treatment", negative_control_floor=1.5),
    "nco floor=-1": dict(tests=("negative_control_outcome",), negative_control_outcome=ctrl, negative_control_kind="pre_treatment", negative_control_floor=-1.0),
    "nco given but not requested": dict(tests=("placebo",), negative_control_outcome=ctrl, n_replicates=2),
    "bme missing declaration": dict(tests=("bootstrap_measurement_error",)),
    "bme unknown variable": dict(tests=("bootstrap_measurement_error",), bootstrap_measurement_error=BootstrapMeasurementError(variables=("Z9",))),
    "bme treatment as variable": dict(tests=("bootstrap_measurement_error",), bootstrap_measurement_error=BootstrapMeasurementError(variables=("A",))),
    "bme n=20 below rule 40": dict(tests=("bootstrap_measurement_error",), bootstrap_measurement_error=BootstrapMeasurementError(variables=("W1",)), n_replicates=20),
    "bs n=1": dict(tests=("bootstrap_stability",), n_replicates=1),
    "sample_limit=5": dict(sample_limit=5, n_replicates=2),
    "sample_limit=0": dict(sample_limit=0, n_replicates=2),
    "sample_limit=-1": dict(sample_limit=-1, n_replicates=2),
    "sample_limit=150.0": dict(sample_limit=150.0, n_replicates=2),
    "sampling=clusters unclustered": dict(sample_limit=100, sampling="clusters", n_replicates=2),
    "estimand unknown": dict(estimand="att", n_replicates=2),
    "estimand ey1 (level)": dict(estimand="ey1", n_replicates=2),
    "checkpoint=str": dict(tests=("bootstrap_stability",), n_replicates=2, checkpoint="dir"),
    "progress not callable": dict(tests=("bootstrap_stability",), n_replicates=2, progress=3),
    "random_state=-1": dict(tests=("placebo",), n_replicates=2, random_state=-1),
    "random_state=np.random.Generator": dict(tests=("placebo",), n_replicates=2, random_state=np.random.default_rng(0)),
}
for label, kw in calls.items():
    kw = dict(kw); kw.setdefault("random_state", 3)
    COUNT["fit"] = 0
    try:
        out = refute(res, **kw)
        msg = "OK " + "; ".join(f"{t.name}: n={len(t.values)} stat={t.statistic}" for t in out.tests)
    except Exception as e:
        msg = f"{type(e).__name__}: {str(e)[:220]}"
    pre = COUNT["fit"]
    try:
        planned_refits(res, **kw); pmsg = "plan ok"
    except Exception as e:
        pmsg = f"plan {type(e).__name__}"
    print(f"[{label}] fits={pre} {pmsg} | {msg}")
