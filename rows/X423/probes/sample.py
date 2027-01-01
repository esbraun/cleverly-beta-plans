from check import check,t
import numpy as np
for name in ["drtmle","direct_ate"]:
    rows = []
    for i in range(20):
        seed = int(np.random.SeedSequence([938174623,423,i,19,7]).generate_state(1)[0])
        d = (t["s"].make_binary_outcome(n=240,seed=seed) if name=="drtmle"
             else t["direct"]._arm_law(400,seed))[0]
        z = check(name,d,"Z" if name=="drtmle" else "Zdefault")
        if z is not None:
            rows.append(abs(z))
    x=np.array(rows)
    print("summary",name,len(x),(x>1e-6).sum(0),x.max(0))
