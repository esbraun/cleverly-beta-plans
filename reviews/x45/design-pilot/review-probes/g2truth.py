from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_laws as laws
G=laws.G2
for lab in ("treat_all","treat_none"):
    plan=s._node_plans("G2",lab)
    print(lab, s.truths("G2")[f"ey_regimen[{lab}]"], [G.g_formula(plan, order=o, chunks=o) for o in (8,16,24)])
