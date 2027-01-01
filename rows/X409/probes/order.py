import challenge
from common import np, pd, assess, key, ec
from base import seed, DummyClassifier

rng = np.random.default_rng([seed, 984])
for k in [2, 3, 4]:
    w, a, u = np.tile(np.indices((k, 2, 4)).reshape(3, -1), 40)
    s = w / 4
    y = (u < 2 + (2*a-1)*(w % 2)).astype(float)
    d = pd.DataFrame(dict(W=w, A=a, Y=y, S=s, psu=np.arange(len(w))//(k*8)))
    for shift in (.25, .125, -.125, .5):
        seen = set()
        for j in range(100):
            t = d.assign(Z=s+shift).iloc[rng.permutation(len(w))].reset_index(drop=True)
            x, z = [ec._axis(c, t[c].to_numpy(), np.ones(len(w))) for c in ("S","Z")]
            same = np.array_equal(x.z, z.z)
            if same in seen:
                continue
            seen.add(same)
            print(k, shift, j, max(abs(x.z-z.z)), end=" ")
            try:
                r = assess(t, "log_ratio", cluster="psu",
                           outcome_learner=DummyClassifier(strategy="uniform"),
                           treatment_learner=DummyClassifier(strategy="uniform"))
                print(r.span["rank"], r[key].psi)
            except Exception as exc:
                print(str(exc)[:50])
            if len(seen) == 2:
                break
