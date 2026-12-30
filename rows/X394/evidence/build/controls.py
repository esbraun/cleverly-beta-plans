"""Continue past probes' uncaught refusals and read the scales from real estimates."""

from pathlib import Path
import sys, warnings
from dataclasses import replace
from itertools import permutations
import cleverly as c
from cleverly.longitudinal.estimator import IPSI, LTMLE
from cleverly.interventions.incremental import Incremental
from cleverly.validation._learner_longitudinal import _ipsi_deltas

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from reproduce import cols, opts, make, f, name

warnings.simplefilter("ignore")
print(Path(c.__file__).relative_to(Path.cwd()).as_posix())
for lab in ("half", "up vs natural"):
    r = IPSI(
        {"natural": Incremental(1.0), "up": Incremental(2.0), lab: Incremental(0.5)},
        reference="natural",
        **opts,
    ).fit(f, **cols)
    for key, (label, _, t) in r.parameter_index.items():
        if t == 1 and label in (lab, f"{lab} vs natural", "up vs natural"):
            print(lab, key, _ipsi_deltas(r, key))
for lab in ("switch", "switch vs usual", name):
    for rev in (False, True):
        d = (
            {"never": 0, lab: (1, 0), "always": 1}
            if rev
            else {"never": 0, "always": 1, lab: (1, 0)}
        )
        for target in (c.RegimeMean, c.RegimeContrast):
            try:
                r = c.CausalStudy(f, design=c.LongitudinalTreatment(**cols)).estimate(
                    target(d, reference="never", restricted_horizons=(2,)), **opts
                )
                print(lab, rev, target.__name__, len(r.estimates), len(r.restricted_index))
            except c.exceptions.DataError as err:
                print(lab, rev, target.__name__, err)
for lab, ref in (
    ("never vs always", "always"),
    ("never vs always", "never"),
    (name, "always"),
    ("never vs never", "never"),
    ("always vs Never", "never"),
):
    d = {"never": 0, lab: 1} if lab == "never vs never" else {"never": 0, "always": 1, lab: (1, 0)}
    try:
        print(
            lab,
            ref,
            len(
                LTMLE(d, reference=ref, restricted_horizons=(2,), **opts)
                .fit(f, **cols)
                .restricted_index
            ),
        )
    except c.exceptions.DataError as err:
        print(lab, ref, err)
r = make("switch vs usual").fit(f, **cols)
scaled = make("switch vs usual", restricted_horizons=(14,)).fit(
    replace(r.data, time_grid=(7.0, 14.0))
)
for key in r.restricted_index:
    a, b = r.estimates[key], scaled.estimates[key]
    print(
        key,
        "components",
        a.components is not None,
        b.components is not None,
        "7x",
        tuple(7 * x for x in (a.psi, *a.plugin_interval)),
        "scaled",
        (b.psi, *b.plugin_interval),
    )
if Path.cwd().name == "tmle":
    hits = total = 0
    for names in permutations(("a", "b", "a vs b", "b vs a", "a vs b vs a", "a vs a"), 3):
        for ref in names:
            model = LTMLE(
                dict(zip(names, (0, 1, (1, 0)))), reference=ref, restricted_horizons=(2,), **opts
            )
            rows = list(names) + [a + " vs " + ref for a in names if a != ref]
            try:
                model._planned_refit(r.data)
            except c.exceptions.DataError as exc:
                assert "Duplicate parameter" in str(exc)
                refused = True
            else:
                refused = False
            assert refused == (len(set(rows)) != len(rows))
            total += 1
            hits += refused
    print("preview refusals", hits, total)
