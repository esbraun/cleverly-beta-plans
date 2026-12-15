import sys, numpy as np
from unittest import mock
from tests.studies import dose_response_npcausal as S
from tests.studies import dose_response_npcausal_law as L
import cleverly.dose_response as D
import cleverly.estimators.dose_response as E
r=int(sys.argv[1])
frame,truth=S.draw_scenario("linear_gaussian",4000,r)
W=frame[list(S.COVARIATES)].to_numpy(); A=frame.A.to_numpy()
orig=D.solve_fluctuation
def spy(y,q,h,w,om,**kw):
    out=orig(y,q,h,w,om,**kw)
    i=int(np.argmax(h)); g=w[i]/h[i]
    print(f"eps={out[0]:.3f} i={i} A={A[i]:.2f} mW={L.dose_mean(W[i:i+1])[0]:.2f} z={(A[i]-L.dose_mean(W[i:i+1])[0])/1.5:.2f} g_fit={g:.2e} g_true={L.density(A[i:i+1],W[i:i+1])[0]:.2e} Y={frame.Y[i]:.2f}")
    return out
with mock.patch.object(E,"solve_fluctuation",spy):
    res=S.estimator().fit(frame,outcome="Y",treatment="A",covariates=list(S.COVARIATES))
