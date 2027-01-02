from tests.unit.test_cluster_attributable import fit,extrap
from cleverly.inference import _hidden as h
from unittest.mock import patch
import numpy as np
import warnings
warnings.simplefilter('ignore')
for i in (1,3,4,5,7):
    d=extrap(i)
    f=fit(d,id='Z')
    with patch.object(h,'_empty_squared',side_effect=lambda d,s,m:np.zeros_like(d)):
        old=fit(d,id='Z')
    print(i,[(x['par']._contrast.bound,x['par'].ci) for x in (f,old)])
