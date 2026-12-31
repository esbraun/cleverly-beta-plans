from common import *
for mult in (1,1024):
 with pytest.MonkeyPatch.context() as m:
  m.setattr(ec,'_PAIR_ROUNDING',mult*float(np.finfo(float).eps))
  print('multiplier',mult)
  runpy.run_path('scratch/checktests.py')
