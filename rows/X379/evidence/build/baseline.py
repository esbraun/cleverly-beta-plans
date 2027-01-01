"""Count raw failures on BASE using panel.py's inputs."""
import numpy as np
from scipy.special import expit
from cleverly.learners.parametric import ParametricMechanism,DataError
for c in (0,-4,-7,-9):
    for s in (.1,.3,1):
        failed=0
        for i in range(200):
            rng=np.random.default_rng(i)
            x=rng.normal(size=400)
            try: ParametricMechanism().fit(expit(c+s*x),rng.binomial(1,expit(x)))
            except (DataError,np.linalg.LinAlgError): failed+=1
        print(c,s,failed)
