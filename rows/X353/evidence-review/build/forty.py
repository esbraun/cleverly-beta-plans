from tests.unit.test_estimand_floors import TestAFitReadsItsOwnScope,law
from cleverly.estimators.serialize import dumps,loads
name="k2_l2_none_end"
for sizes in ["equal40","unequal40"]:
    f=law.draw(law.DESIGNS_BY_NAME[name],40,sizes,172)
    r=TestAFitReadsItsOwnScope().fit(name,frame=f)
    a=r["ey_regimen[always]"]
    print(sizes,a.n_clusters,a.effective_clusters,a.inference,a.estimand_floor,a.floor_reason)
    print(set((a.support.label,a.inference) for a in loads(dumps(r)).estimates.values()))
    print([line[:200] for line in str(r.summary(detail="full")).splitlines() if any(t in line.lower() for t in ["floor","verified","version"])][:10])
