from common import *
for test in sys.argv[2:]:
 print(test)
 with pytest.MonkeyPatch.context() as m:
  m.setattr(ec,'_pair_lost',ec._pair_lost)
  runpy.run_path('scratch/'+test+'.py',run_name='__main__')
