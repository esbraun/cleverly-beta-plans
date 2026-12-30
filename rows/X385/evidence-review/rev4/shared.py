from cleverly import _inference_status as S
from tests.studies import clustered_panel_laws as law
from collections import Counter
b={(f,d.name,k):v for d in law.DESIGNS_BY_NAME.values() for (f,p,k),v in S.LONGITUDINAL_ESTIMAND_FLOORS.items() if p==d.package}
low={q for q,v in b.items() if v<40}; des={q for q in low if not q[2].startswith("msm")}
sh={q for q in des if q[2].startswith(("rule","stoch")) and not law.DESIGNS_BY_NAME[q[1]].continuous}
print(len(low),len(des),len(sh),Counter(q[2] for q in des))
