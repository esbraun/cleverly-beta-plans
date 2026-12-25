"""M2: a treatment learner that fits one class, when the treated rows sit in two folds."""
from small_fits import *
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
k = 0
for s in range(400):
    d = frame(300, s, False, .02)
    fo = np.asarray(run(frame(300, s, False, .5), "plug", 5).repeats[0].nuisance.folds.assignment) if s == 0 else fo
    if np.unique(fo[d.A == 1]).size != 2 or d.A.sum() < 4: continue
    for kind in ("blip", "class"): attempt(f"s={s} treated={int(d.A.sum())} {kind}", d, kind, 5, treatment_learner=DecisionTreeClassifier(max_depth=2, random_state=0))
    k += 1
    if k == 6: break
