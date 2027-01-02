import time
import numpy as np
from unittest.mock import patch
from tests.studies import x424
rng=np.random.default_rng
start=time.process_time()
for j in range(8):
    for i in range(5):
        fresh=rng([433928675,j+1,i,53,16])
        with patch.object(np.random,"default_rng",lambda key: fresh if isinstance(key,list) else rng(key)):
            x424.one(j,i,True)
print(time.process_time()-start)
