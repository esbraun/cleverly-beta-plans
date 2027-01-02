import sys; sys.path[:0]=["src","."]
import warnings; warnings.simplefilter("ignore")
from cleverly import _inference_status as s
from tests.studies import few_cluster_point_estimands as p, few_cluster_longitudinal_record as r
from tests.studies.clustered_panel_laws import DESIGNS_BY_NAME as D
h=p.historical_floors(); m=p.measured_floors()
ok=all(h[k]==v for k,v in s.POINT_ESTIMAND_FLOORS.items()) and all(m[k]==v for k,v in s._MEASURED_POINT_FLOORS.items()) and all(h[f,"ate"]==s.CLUSTER_INTERVAL_FLOORS[f] for f,k in h if k=="ate")
H={(f,D[d].package,k):v for (f,d,k),v in r.historical_floors().items()}
print(ok,len(h),len(H),H==dict(s.LONGITUDINAL_ESTIMAND_FLOORS),len(s.LONGITUDINAL_ESTIMAND_FLOORS))
