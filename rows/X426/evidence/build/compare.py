"""Compare unrounded outputs in extraction order, with the plan's tolerances."""
import numpy as np
for case in ("tests","routes","combined","cde","edges"):
    a,b=[np.load(t+"-"+case+".npy") for t in ("before","after")]
    assert a.shape==b.shape
    error=abs(a-b)
    print(case,len(a),"different",np.count_nonzero(error),"max abs",np.max(error),
          "max scaled",np.max(error/(1+abs(a))),flush=True)
    np.testing.assert_allclose(a,b,rtol=1e-11,atol=1e-11)
