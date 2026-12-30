"""attack_models.py's two laws with the floating-point partition: whole block must not be used."""
from h import fparts
import attack_models as am, numpy as np
am.projection=fparts
for sm in (False,True): print("smooth" if sm else "three",*np.sum([am.challenge(i,sm) for i in range(60)],axis=0),flush=True)
