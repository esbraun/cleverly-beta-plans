from pathlib import Path
import cleverly
from tests.studies import sdr_repeated_properties as p, canonical_thin_node_supplement as thin
from tests.studies.fold_floor import few_folds_allowed

assert Path(cleverly.__file__).is_relative_to(Path.cwd() / "src")
with few_folds_allowed():
    for scenario, folds in p.SCENARIO_FOLDS.items():
        for i in range(2):
            frame, _ = p.make_longitudinal_repeated(
                n=1000,
                seed=p.stream_seed(p.STUDY, "pilot", "primary", scenario, 1000, i),
                censoring=True,
                backend="pandas",
            )
            fit = p.fit_cleverly(frame, folds=folds)
            print(
                scenario,
                i,
                [(k, v.inference) for k, v in fit.estimates.items() if not v.supplies_inference],
            )
    for i in range(4):
        frame, _ = thin.draw_scenario(thin.PRIMARY_SCENARIO, thin.design.N, i)
        fit = thin.design.fit(thin.design.PRIMARY, frame)
        print("thin", i, fit.estimates[thin.PRIMARY_ESTIMAND].inference)
