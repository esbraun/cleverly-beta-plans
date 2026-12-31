from common import *
from concurrent.futures import ThreadPoolExecutor
with pytest.MonkeyPatch.context() as m:
 d=temp()
 calls=t.given_fits.__wrapped__(m,d)
 m.setattr(p,'ProcessPoolExecutor',ThreadPoolExecutor)
 b=('C5',2,4)
 rec=p._fit(b,d)
 meta=p._path(b,d).with_suffix('.json')
 # Four slots, 20 CPU hours booked and a longest completed block of 900 wall seconds.
 # Use two records here only to check the arithmetic of the reserve.
 for seconds in (900,899):
  meta.write_text(json.dumps(rec|dict(cpu=20*3600,elapsed=seconds)))
  calls.clear()
  result=p.fit(d,[b,('C5',4,6)],4)
  print('longest',seconds,'stop',repr(result),'new IDs',calls)
