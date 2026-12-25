"""X314 frozen-acceptance rev 4. Schedule and input attestations only.

No library imports, sample generation or fit execution. Before reading outcomes,
the caller supplies trusted SHA-256 digests computed independently of the fit
records, checks registration_overlaps and retains every overlap in the report.
"""

from collections import defaultdict
from dataclasses import dataclass
import json
import re

import numpy as np


HARNESS = "e8935ffeb594e797dd2a3c1a1ab9a61d0c29073e"
PROBE = "e48ebdc75465539764bfd737c6bec9487225a230"
DEFAULT = "eccc61e254dce3543b2926218b3b6694e913a477"
SCENARIOS = ("outcome_correct", "treatment_correct", "both_correct")
CELLS = ("M1000", "M2000", *SCENARIOS)
# Distinct phases even where the data seeds and index are identical.
_STRESS = {"stress_b01": (40, .01), "stress_loose": (200, .0001)}


def _indices(cell, phase):
    if cell in CELLS:
        canonical = cell in SCENARIOS
        if phase == "diagnostic":
            return range(20 if canonical else 200)
        if phase == "acceptance":
            return range(800, 1600) if canonical else range(200, 1000)
        if cell == "M2000" and phase in _STRESS:
            return range(_STRESS[phase][0])
    raise ValueError(f"unknown panel {cell}/{phase}")


def _canonical_seed(cell, i):
    # e8935ffeb594 tests/studies/evidence/seeds.py replicate_seed, own scenario.
    seq = np.random.SeedSequence(entropy=20260824, spawn_key=(SCENARIOS.index(cell), i))
    return int(seq.generate_state(1)[0])


@dataclass(frozen=True)
class Key:
    cell: str
    phase: str
    i: int

    def __post_init__(self):
        if type(self.i) is not int or self.i not in _indices(self.cell, self.phase):
            raise ValueError(f"off schedule {self}")

    @property
    def n(self):
        return 3000 if self.cell in SCENARIOS else int(self.cell[1:])

    @property
    def draw_seed(self):
        return _canonical_seed(self.cell, self.i) if self.cell in SCENARIOS else 930000 + self.i

    @property
    def fold_seed(self):
        return self.draw_seed + 1 if self.cell in SCENARIOS else 940000 + self.i

    @property
    def roles(self):
        return ("D", "C") if self.phase == "acceptance" else ("R", "D", "C")

    @property
    def requested(self):
        """JSON form of explicit constructor and fit arguments, omitting defaults.

        ColumnLogistic denotes the pinned harness class with its fixed solver
        and hyperparameters. Fold contents are checked via a separate digest.
        """
        settings = dict(
            treatment="A", outcome="Y", cross_fit=True, reduction="univariate",
            reduced_outcome_learner="LinearRegression",
            reduced_mechanism_residual_learner="LinearRegression",
            nogate=False,
        )
        if self.cell in SCENARIOS:
            q = [0, 1, 2] if self.cell == "treatment_correct" else None
            g = [0, 1] if self.cell == "outcome_correct" else None
            return dict(
                settings, model="FixedFoldDRTMLE", covariates=["W1", "W2", "W12"],
                estimands=["ey0", "ey1", "ate"], simultaneous=False,
                outcome_learner=dict(name="ColumnLogistic", columns=q),
                treatment_learner=dict(name="ColumnLogistic", columns=g),
                reduced_treatment_learner=dict(name="ColumnLogistic", columns=None),
                assignment="fold", n_folds=10, stratify_folds="none", random_state=0,
                g_bounds=[.01, .99], max_outer=100, max_iter=100, tol=1e-10,
                guard=["Q", "g"], reduced_crossfit="pooled", update_order="drtmle",
            )
        bounds = "auto"
        if self.phase in _STRESS:
            lower = _STRESS[self.phase][1]
            bounds = [lower, 1 - lower]
        learner = dict(name="LogisticRegression", C=1e4, max_iter=1000)
        return dict(
            settings, model="DRTMLE", covariates=["w1", "w2", "w3"],
            estimands=["ate", "ey1"], random_state=self.fold_seed,
            reduced_crossfit="foldwise", g_bounds=bounds,
            outcome_learner=learner, treatment_learner=learner.copy(),
        )


def panel(cell, phase="acceptance"):
    """One complete cell in reading order. Read diagnostic [:10] first."""
    return tuple(Key(cell, phase, i) for i in _indices(cell, phase))


def registration_overlaps(keys):
    """Report all draw/fold intersections, including cross-regime and cross-use.

    Canonical diagnostics belong to the registration and should match themselves.
    Include all requested keys as supplied, with no filtering or reseeding.
    """
    registered = defaultdict(list)
    for cell in SCENARIOS:
        for i in range(800):
            draw = _canonical_seed(cell, i)
            registered[draw].append((cell, i, "draw"))
            registered[draw + 1].append((cell, i, "fold"))
    hits = []
    for key in keys:
        for use, seed in (("draw", key.draw_seed), ("fold", key.fold_seed)):
            for cell, i, registered_use in registered.get(seed, ()):
                hits.append(dict(cell=key.cell, phase=key.phase, i=key.i, use=use, seed=seed,
                                 registered_cell=cell, registered_i=i, registered_use=registered_use))
    return hits

# All hashes are lowercase SHA-256. A reader must recompute these from the
# ordered inputs and metadata, never copy them from the records under test.
SHARED = ("environment", "data", "row_order", "folds", "raw_q", "raw_g", "truths")
PER_ROLE = ("modules", "resolved")


def _check_hashes(values, names, where):
    if not isinstance(values, dict) or set(values) != set(names):
        raise ValueError(f"{where} requires {names}")
    for name, digest in values.items():
        if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError(f"{where} invalid {name} digest")


def verify_inputs(key, records, *, candidate, expected):
    """Return one verified record per role, retaining all outcome/failure fields.

    expected = {"shared": {name: hash for name in SHARED},
                "D": {"modules": hash, "resolved": hash}, ...} for key.roles.
    The per-role digests cover loaded modules with isolated package roots and
    actual resolved settings (including defaults and stage-specific bounds).
    Supply them from independent pinned manifests. Records contain "digests"
    combining the shared and role fields, plus the identity fields below.
    Missing attestations block pairing, including on a failed fit. The caller
    must preserve the original failure record for the availability audit.
    """
    if (not isinstance(candidate, str) or not re.fullmatch("[0-9a-f]{40}", candidate)
            or candidate in (DEFAULT, HARNESS)):
        raise ValueError("require distinct full candidate commit")
    commits = {"R": HARNESS, "D": DEFAULT, "C": candidate}
    if set(expected) != {"shared", *key.roles}:
        raise ValueError(f"{key} incorrect expected roles")
    _check_hashes(expected["shared"], SHARED, key)
    identity = dict(cell=key.cell, phase=key.phase, i=key.i, n=key.n,
                    draw_seed=key.draw_seed, fold_seed=key.fold_seed,
                    harness=HARNESS, probe=PROBE if key.cell not in SCENARIOS else None,
                    requested=key.requested)
    paired = {}
    for record in records:
        role = record.get("role")
        if role not in key.roles or role in paired:
            raise ValueError(f"{key} unexpected or duplicate role {role}")
        for name, value in dict(identity, commit=commits[role]).items():
            # JSON equality distinguishes false from 0 and true from 1.
            if name not in record or json.dumps(record[name], sort_keys=True) != json.dumps(
                value, sort_keys=True
            ):
                raise ValueError(f"{key} {role} wrong {name}")
        _check_hashes(expected[role], PER_ROLE, f"{key} {role}")
        _check_hashes(record.get("digests"), SHARED + PER_ROLE, f"{key} {role}")
        for name, digest in (expected["shared"] | expected[role]).items():
            if record["digests"][name] != digest:
                raise ValueError(f"{key} {role} wrong {name} digest")
        paired[role] = record
    if set(paired) != set(key.roles):
        raise ValueError(f"{key} missing roles {sorted(set(key.roles) - set(paired))}")
    return {role: paired[role] for role in key.roles}
