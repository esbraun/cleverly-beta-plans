"""X17: RM36 design numbers of the joint cell (p0, oracle critical value, control power)."""
import sys, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
import numpy as np
from tests.studies import ctmle_oat_per_arm_properties as props
from tests.studies import default_band_properties as band
from tests.studies.canonical_ctmle_oat_per_arm import STUDY
from tests.studies.evidence.seeds import stream_seed
from tests.studies import oat_per_arm_laws as laws
t = time.time()
total = None
for index in range(10):
    frame, _ = laws.THREE_ARM_ACTIVE.sample(props.JOINT_N, stream_seed(STUDY, "design", props.JOINT_LABEL, index))
    result = props.fit_joint(frame)
    curves = np.column_stack([result[name].influence_curve for name in props.JOINT_NAMES])
    centred = curves - curves.mean(axis=0)
    cov = centred.T @ centred / len(centred)
    total = cov if total is None else total + cov
sd = np.sqrt(np.diag(total))
corr = total / np.outer(sd, sd)
print(np.round(corr, 4))
for r in (2400, 4000, 9600):
    d = band.design(corr, r)
    print(r, d, flush=True)
print("time", time.time() - t)
