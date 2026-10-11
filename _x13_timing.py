import sys, time, warnings
warnings.simplefilter("ignore")
import numpy as np
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE
from tests.studies import point_survival_common as c
from tests.studies.fractional_glm import QuasiBinomialGLM
glm = dict(outcome_learner=QuasiBinomialGLM(), pseudo_learner=QuasiBinomialGLM(), treatment_learner=LogisticRegression(penalty=None, max_iter=1000), censoring_learner=LogisticRegression(penalty=None, max_iter=1000))
cell = dict(outcome_learner=c.CellMeans(), treatment_learner=c.CellProbabilities(), censoring_learner=c.CellMeans())
for sc, regs in [(c.SURVIVAL, {"arm0":0,"arm1":1}), (c.COMPETING, {"arm0":0,"arm1":1}), (c.THREE_ARM, {"arm0":0,"arm1":1,"arm2":2}), (c.CONTINUOUS, {"arm0":0,"arm1":1}), (c.END_OF_STUDY, {"arm0":0,"arm1":1})]:
    for name, learners in (("glm", glm), ("cell", cell)):
        for folds in (1, 5):
            data = sc.container(sc.draw(2000, 1))
            t0 = time.time()
            for _ in range(3):
                LTMLE(regs, n_folds=folds, random_state=0, **learners).fit(data)
            print(sc.name, name, folds, round((time.time()-t0)/3, 3), "s/fit", flush=True)
