from base import *
import pytest,sys
if 'mutation' in sys.argv:
    def legacy(a):
        if len(a)<a.shape[1] or not a.any(): raise np.linalg.LinAlgError
        return qr(a.T,mode='r',pivoting=True)[1][:a.shape[1]].tolist()
    new._basis_rows=legacy
    args=['-k','test_basis_rows or test_partition_weights']
elif 'parent' in sys.argv:
    cleverly._model_scope=old
    sys.modules[new.__name__]=old
    args=['-k','test_basis_rows or test_partition_weights']
else: args=[]
sys.exit(pytest.main(['-q','-p','no:cacheprovider','--basetemp=tmp/partition'+sys.argv[1],'tmle/tests/unit/test_constant_level.py','--tb=short','--disable-warnings']+args))

