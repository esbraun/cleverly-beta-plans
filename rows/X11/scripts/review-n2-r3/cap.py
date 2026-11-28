import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[1])  # worktree root, for tests.*
from tests.studies import ovb_limit_coverage as st
from cleverly.sensitivity import omitted_variable as ov
for cell in ("O1","O2","O3","O4","O5"):
    frame, _ = st.draw_scenario(cell, 2000, 0)
    fitted = st.fit(cell, frame)
    spec = st.CELLS[cell]
    for label in spec.parameters:
        result, name = st.parameter_result(cell, fitted, label)
        b = ov.omitted_variable_bounds(result, name, cf_y=spec.cf_y, cf_d=spec.cf_d, rho=1.0)
        est = result.estimates[name] if hasattr(result, "estimates") else None
        try:
            sup = result[name].support if est is None else est.support
        except Exception as e:
            sup = f"? {e}"
        lr = b.limit_reading
        print(cell, label, name, "estimate:", getattr(sup, "label", sup), "| limit licensed:", None if lr is None else lr.licensed)
