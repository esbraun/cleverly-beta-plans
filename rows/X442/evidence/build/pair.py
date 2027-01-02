"""A three-arm projection whose requested difference omits C."""
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.estimators import DRTMLE, TMLE, CTMLE
from sklearn.linear_model import LinearRegression, LogisticRegression
from tests.unit.test_drtmle_flexible import support_frame

f = support_frame()
f["A"] = ["ABC"[i % 3] for i in f.index]
f.loc[f.A == "C", "weight"] = 0
for cls in (TMLE, CTMLE, DRTMLE):
    for delete in (False, True):
        x = f[f.A != "C"].reset_index(drop=True) if delete else f
        settings = dict(cross_fit=False, outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression(), random_state=0, simultaneous=False,
            effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]),
                "difference", treatment="B", reference="A"))
        if cls is DRTMLE:
            settings.update(reduced_outcome_learner=LinearRegression(),
                            reduced_mechanism_residual_learner=LinearRegression())
        if cls is CTMLE:
            settings.update(strategy="oat", oat_design="per_arm")
        try:
            r = cls(**settings).fit(x, outcome="Y", treatment="A", covariates=["V","W"],
                weights="weight").single()
            print(cls.__name__, delete, {k:e.psi for k,e in r.estimates.items()})
        except Exception as exc:
            print(cls.__name__, delete, type(exc).__name__, str(exc)[:250])
