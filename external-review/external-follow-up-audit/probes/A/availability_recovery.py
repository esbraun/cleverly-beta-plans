"""Unstarted A availability work only. See briefs/A-availability-recovery.md."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path


if not (__debug__ and sys.flags.isolated):
    raise RuntimeError("requires assertions and an isolated interpreter")
spec = importlib.util.spec_from_file_location("availability", Path(__file__).with_name("availability.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)  # Definitions and fresh input only. No original driver invocation.

OLD_REV = "08a3a838885d75a27ee31491f15b45b8c9bc92cc"
DEPOSIT = "f8b0684f2dd0d82255b84d2eac480c829c39b94c"
PREFLIGHT_DEPOSIT = "45bc356f168539b81f50d0573bd7160b65e0d197"
PREFLIGHT_BLOBS = {
    "jsonl": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    "status": "d00491fd7e5bb6fa28c517a0bb32b8b506539d4d",
    "stderr": "a70379d0776fa4f3045b30da49fae508ae137d2a",
    "time": "a6c61a073d87ea4fbdce6b8d09c577d96aae1d0e",
}
BLOBS = {
    "jsonl": "eeca09a5ed235ddd947b7b7546fa2badb4a55654",
    "status": "d00491fd7e5bb6fa28c517a0bb32b8b506539d4d",
    "stderr": "f504f69410c28ede8ee6d567b3dbeebe178699a9",
    "time": "d410f0033c726370b4a7c1a610db6133637f38e9",
}
BASIS_BLOB = "1b2689070fe7fefa0c4a0528efbd477bf07bffef"
OLD = Path("runs/A-availability")
EXPECTED = [f"{axis}/{setting}/{spelling}"
            for axis, opts in (
                ("point", ("default", "budget", "invalid")), ("riesz", ("default", "budget")),
                ("wide_riesz", ("default", "budget")),
                ("trial", ("default", "budget", "jobs", "threads", "both")),
                ("dose", ("default", "budget")))
            for setting in opts for spelling in ("object", "keyword")]
STOPPED = "trial/default/object"
assert len(EXPECTED) == 28 and EXPECTED[14] == STOPPED
RESUMING = a.MODE == "runtime" and a.KIND == "source"
SKIP = EXPECTED[:15] if RESUMING else []
ALLOWED = EXPECTED[len(SKIP):] if a.MODE == "runtime" else None
assert {p.name for p in OLD.iterdir()} == {f"runtime-source.{ext}" for ext in BLOBS}
for ext, blob in BLOBS.items():
    assert a.git(".", "hash-object", "--no-filters", OLD / f"runtime-source.{ext}") == blob
assert a.git(".", "hash-object", "--no-filters", "runs/wave-a-availability.txt") == (
    "cf015d36190b205a1dee010c260514156ee96e5a")
# This second deposit failed inside identity emission, before any case callback.
failed = Path("runs/A-availability-recovery")
assert {p.name for p in failed.iterdir()} == {f"runtime-source.{ext}" for ext in PREFLIGHT_BLOBS}
for ext, blob in PREFLIGHT_BLOBS.items():
    member = failed / f"runtime-source.{ext}"
    assert a.git(".", "hash-object", "--no-filters", member) == blob, member
assert a.git(".", "hash-object", "--no-filters", "runs/wave-a-availability-recovery.txt") == (
    "46d60a72f58e019c8531f7fe4aa993fc2e49a85f")
prior = [json.loads(line) for line in (OLD / "runtime-source.jsonl").read_text().splitlines()]
assert [x["case"] for x in prior] == ["identity", *EXPECTED[:14], "stop"]
assert all(x["unchanged"] for x in prior[1:-1])
assert prior[-1] == dict(case="stop", last=[STOPPED], reason="cleverly.estimators._working_basis.fit")
assert prior[0]["revision"] == OLD_REV and prior[0]["pin"] == a.PIN
assert (OLD / "runtime-source.status").read_text().strip() == "1"
if a.MODE == "runtime":
    assert a.SEED == prior[0]["seed"] and a.BASE_HASH == prior[0]["hash"]
else:
    assert a.SEED != prior[0]["seed"] and a.BASE_HASH != prior[0]["hash"]

# Default WorkingBasis does only covariate preprocessing. Pin the exact implementation
# and call chain, and fail closed if any other fit enters the original guard.
basis_file = a.PKG / "estimators/_working_basis.py"
basis_blob = a.git(".", "hash-object", "--no-filters", basis_file) if basis_file.is_file() else None
if a.KIND == "source":
    assert basis_blob == BASIS_BLOB
CHAIN = (
    ("cleverly.estimators._working_basis", "fit"),
    ("cleverly.estimators._working_basis", "fit_basis"),
    ("cleverly.estimators.atmle", "selection_budget"),
    ("cleverly.estimators.atmle_result", "plan_trial_effect"),
    ("cleverly.study", "_counted_fits"),
    ("cleverly.study", "planned_fits"),
)
basis_rows = {}
skipped = []
original_guard, original_case, original_emit = a.guard, a.run_case, a.emit


def permits(label, chain, blob, y, basis, default_transformer, covariates_only):
    trial = label.startswith("trial/") if a.MODE == "runtime" else label in {"trial", "pooled"}
    return (trial and chain == CHAIN and blob == BASIS_BLOB and y is None and basis is None
            and default_transformer and covariates_only)


def controls():
    values = dict(label="trial/jobs/object" if a.MODE == "runtime" else "trial", chain=CHAIN,
                  blob=BASIS_BLOB, y=None, basis=None, default_transformer=True, covariates_only=True)
    assert permits(**values)
    for key, changed in dict(label="dose", chain=CHAIN[:-1], blob="changed", y=0, basis=object(),
                             default_transformer=False, covariates_only=False).items():
        assert not permits(**{**values, key: changed})


def trial_basis(frame):
    if (frame.f_code.co_name == "fit" and
            frame.f_globals.get("__name__") == "cleverly.estimators._working_basis"):
        chain = []
        here = frame
        for _ in CHAIN:
            if here is None:
                break
            chain.append((here.f_globals["__name__"], here.f_code.co_name))
            here = here.f_back
        if tuple(chain) == CHAIN and a.labels and basis_blob == BASIS_BLOB:
            values = frame.f_locals
            helper = frame.f_back.f_locals
            budget = frame.f_back.f_back.f_locals
            obj, x = values["self"], values["X"]
            builtin = (type(obj) is a.c.WorkingBasis and frame.f_code is a.c.WorkingBasis.fit.__code__
                       and obj.n_knots == 5 and obj.interactions is True)
            covariates = (x is helper["covariates"] and x is budget["w"] and budget["basis"] is None
                          and budget["form"] == "cv" and x.ndim == 2 and x.shape[1] == 2
                          and 0 < len(x) < len(a.BASE)
                          and a.np.array_equal(x, budget["covariates"][budget["selection"]]))
            if permits(a.labels[-1], tuple(chain), basis_blob, values["y"], helper["basis"],
                       builtin, covariates):
                basis_rows.setdefault(a.labels[-1], []).append(len(x))
                return True
    return False


def guarded(frame, event, arg):
    if event != "call":
        return
    if frame.f_code.co_name == "fit":
        try:
            if trial_basis(frame):
                return
        except Exception as exc:
            # Profiling is disabled on a callback error. Never let a case handler
            # convert such a failure to data and continue planning without it.
            raise a.StopFit("unrecognized basis call") from exc
    original_guard(frame, event, arg)


def remaining(label, op):
    if ALLOWED is not None:
        if len(skipped) < len(SKIP):
            assert not a.labels and label == SKIP[len(skipped)]
            skipped.append(label)
            return  # Never invoke op, including on the interrupted label.
        assert label not in SKIP and label == ALLOWED[len(a.labels)]
    original_case(label, op)


def emit(case, **data):
    if case == "identity":
        # Compare the exact JSON representation on both sides. Path.parts supplies
        # a tuple in memory, while a decoded JSON array is a list.
        data = json.loads(json.dumps(data, allow_nan=False))
        expected = {key: prior[0][key] for key in ("pin", "checkout_guides", "threads", "n", "guard")}
        expected.update(revision=a.REV, mode=a.MODE, install=a.KIND, seed=a.SEED, hash=a.BASE_HASH,
                        package=["src" if a.KIND == "source" else "site-packages", "cleverly"])
        if a.MODE == "runtime":
            expected["changed_hash"] = prior[0]["changed_hash"]
        if RESUMING:
            for key in ("versions", "python", "source_files", "package"):
                expected[key] = prior[0][key]
        for key, value in expected.items():
            assert data[key] == value, (key, data[key], value)
        data.update(deposit=DEPOSIT, original=OLD_REV, old_blobs=BLOBS, excluded=SKIP,
                    preflight_deposit=PREFLIGHT_DEPOSIT, preflight_blobs=PREFLIGHT_BLOBS,
                    basis_blob=basis_blob, permission_controls="one admitted, seven rejected")
    elif case == "end":
        assert skipped == SKIP
        if ALLOWED is not None:
            assert a.labels == ALLOWED
        data.update(basis_rows=basis_rows, excluded=skipped)
        if RESUMING:
            # The would-be full input manifest is for pairing only. It imputes no outcome.
            data["scheduled_manifest"] = hashlib.sha256(
                "".join(f"{label} {a.BASE_HASH}\n" for label in EXPECTED).encode()).hexdigest()
    elif case == "stop":
        data.update(basis_rows=basis_rows)
    else:
        data["basis_rows"] = basis_rows.get(case, [])
    original_emit(case, **data)


controls()
a.guard, a.run_case, a.emit = guarded, remaining, emit
a.main()
