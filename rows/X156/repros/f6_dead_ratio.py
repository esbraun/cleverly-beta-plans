"""X156-F6 with a dead ratio: the class-label outcome regression removes double robustness.

Bounded outcome 0.3 + 0.4 Y, q_bounds=(0.3, 0.7), outcome learner LogisticRegression (a
classifier read through predict()), treatment learner DummyClassifier(strategy="prior").
Compare with the binary outcome (predict_proba path) times 0.4, and with the truth times 0.4.
"""
import sys, os, warnings
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "probes"))
warnings.simplefilter("ignore")
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicyEffect as MTPE
from cleverly.interventions import Shift
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression

truth = 0.4 * (L.truth(0.5) - L.truth(0.0))
print(f"truth (bounded scale) {truth:.4f}")
for seed in (1, 2, 3):
    f = L.draw(4000, seed)
    out = []
    for lab, frame, kw, scale in (("binary", f, {}, 0.4), ("bounded", f.assign(Y=0.3 + 0.4 * f.Y), {"q_bounds": (0.3, 0.7)}, 1.0)):
        r = CausalStudy(frame, design=L.design()).estimate(
            MTPE([Shift(0.0, cap=None), Shift(0.5, cap=None)]),
            outcome_learner=LogisticRegression(C=1e6, max_iter=2000),
            treatment_learner=DummyClassifier(strategy="prior"), random_state=4, **kw)
        fr = r.to_frame()
        out.append(f"{lab} {scale * fr.psi.iloc[0]:.4f} (se {scale * fr.std_err.iloc[0]:.4f})")
    print(f"seed {seed}: " + "; ".join(out))
