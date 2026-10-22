import sys, warnings, json
warnings.filterwarnings("ignore")
sys.path.insert(0, ".")
from tests.unit import _capability_sweep_support as S
out = {}
for name, kind in S.KINDS.items():
    try:
        result = kind.build()
    except Exception as e:
        out[name] = {"error": repr(e)[:200]}; print(name, "ERR", e, flush=True); continue
    args = {}
    for _ in range(3):
        if not S.fill_deferred(result, args): break
    rows = {}
    for facade in S._facades(result):
        for declared in facade.capabilities:
            row = facade._capability_for_arguments(declared.operation, args.get(declared.operation, {}))
            reason = ""
            if row.refusal is not None:
                reason = (getattr(row.refusal, "roadmap", None) or "") + " | " + str(getattr(row.refusal, "condition", row.refusal))[:160]
            rows[declared.operation] = [str(row.status), reason]
    out[name] = {"method": getattr(result, "fitted_method", "?"), "rows": rows}
    print(name, out[name]["method"], {k: v[0] for k, v in rows.items()}, flush=True)
json.dump(out, open("/tmp/claude-0/x82/matrix.json", "w"), indent=1)
