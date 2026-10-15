"""Generate the RM39b2 inventory from the code: one row per property module, then the loops,
the pairing sites and each (study, family) rule's accountability."""
import ast, importlib, inspect, re, subprocess
from pathlib import Path
import pandas as pd
from tests.canonical import python_phase_identity as ident
from tests.canonical import property_differential as job
from tests.studies.evidence import property_failures as pf
from tests.studies.evidence.registry import registered

ROOT = Path(".").resolve()
STUDIES = ROOT / "tests" / "studies"
head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
mods = ident._property_modules(None)

def calls(path):
    tree = ast.parse(path.read_text())
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", None)) == "fit_properties":
            kw = {k.arg: ast.unparse(k.value) for k in node.keywords}
            worker = ast.unparse(node.args[1]) if len(node.args) > 1 else kw.get("fit_one", "")
            out.append((node.lineno, kw.get("label", '"properties"'), worker, kw.get("draw", "-"), kw.get("cells_of", ""), kw.get("cell_of", ""), kw.get("replicate_of", ""), "derived" in kw, "rows_at" in kw, "extra" in kw, kw.get("checkpoint", "")))
    return out

PAIRING = [
    ("paired(", r"\bpaired\("),
    ("paired_spread_ratio_interval", r"paired_spread_ratio_interval\("),
    ("paired_displacement", r"paired_displacement\("),
    ('"not paired"', r"not paired"),
    ("array_equal on replicate", r"array_equal\([^\n]*replicate"),
    ("column_stack", r"np\.column_stack"),
    ("seed_key", r"seed_key"),
]

def pairing(text):
    found = []
    for label, pattern in PAIRING:
        lines = [str(i + 1) for i, line in enumerate(text.splitlines()) if re.search(pattern, line)]
        if lines:
            found.append(f"{label} ({', '.join(lines)})")
    return "; ".join(found) or "-"

rows, loops = [], []
for m in mods:
    path = STUDIES / f"{m.name}.py"
    module = importlib.import_module(f"tests.studies.{m.name}")
    text = path.read_text()
    cs = calls(path)
    # loops of a shared generator the module delegates to
    imported = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.ImportFrom) and node.module == "tests.studies":
            imported |= {alias.name for alias in node.names}
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("tests.studies.") and not node.module.startswith("tests.studies.evidence"):
            imported.add(node.module.rsplit(".", 1)[-1])
    shared = sorted(name for name in imported if name != m.name and (STUDIES / f"{name}.py").exists() and calls(STUDIES / f"{name}.py"))
    if "run_cells(" in text or ".run(n_jobs" in text or "sampling_batch(" in text:
        shared.append("PropertyBatch.run (evidence run_cells)")
    mode = "budget" if m.kw else ("batches" if m.batches else "truncated (fail mode), payload")
    exc = ident.WORKER_EXCEPTIONS.get(m.name, "")
    exc = "E3" if exc == ident._E3 else ("draw split (F5)" if exc == ident._DRAW else "-")
    draws = sorted({c[3] for c in cs})
    rows.append({
        "module": m.name, "slug": m.slug, "loops": len(cs),
        "via": ", ".join(shared) or "-",
        "labels": ", ".join(sorted({c[1].strip('"f') for c in cs})) or "-",
        "draw": ", ".join(draws) or "-",
        "DERIVED_CELLS": "yes" if getattr(module, "DERIVED_CELLS", None) else "no",
        "FAILURE_BOUND": getattr(module, "FAILURE_BOUND", "missing"),
        "witness": getattr(getattr(module, "PROPERTY_WITNESS", None), "name", "missing"),
        "PROPERTY_RULES": len(getattr(module, "PROPERTY_RULES", ()) or ()),
        "PROPERTY_GROUPS": "yes" if getattr(module, "PROPERTY_GROUPS", None) else "no",
        "SUMMARY_ROWS": "yes" if getattr(module, "SUMMARY_ROWS", None) else "no",
        "identity mode": mode, "worker change": exc, "pairing sites": pairing(text),
    })
    for c in cs:
        loops.append({"module": m.name, "line": c[0], "label": c[1], "worker": c[2], "draw": c[3], "cells_of": c[4], "cell_of": c[5], "replicate_of": c[6], "derived": c[7], "rows_at": c[8], "extra": c[9], "checkpoint": c[10] or "default"})

# shared generators and helper modules that call fit_properties but are no registered module
seen = {m.name for m in mods}
for path in sorted(STUDIES.rglob("*.py")):
    if path.stem in seen or path.stem == "replication":
        continue
    for c in calls(path):
        loops.append({"module": str(path.relative_to(STUDIES))[:-3], "line": c[0], "label": c[1], "worker": c[2], "draw": c[3], "cells_of": c[4], "cell_of": c[5], "replicate_of": c[6], "derived": c[7], "rows_at": c[8], "extra": c[9], "checkpoint": c[10] or "default"})

# family accountability per committed subject
acc = []
for subject in job.SUBJECTS:
    module, record = job.subject_of(subject)
    summ_rows = job.subject_rows(subject)
    if summ_rows.empty:
        continue
    for family in sorted(set(summ_rows["property"].astype(str))):
        rule = pf.rule_for(family, module)
        local = any(family in r.families for r in (getattr(module, "PROPERTY_RULES", ()) or ()))
        if rule is None:
            acc.append((subject, family, "none", "-", "-", "not accountable: no rule"))
            continue
        unacc = [c.name for c in rule.clauses if not c.accountable]
        stats = sorted({c.statistic for c in rule.clauses})
        acc.append((subject, family, "module" if local else rule.shared, rule.group, " ".join(stats), ("not accountable: " + "; ".join(unacc)) if unacc else "accountable"))

def table(frame):
    cols = list(frame.columns)
    out = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for r in frame.itertuples(index=False):
        out.append("| " + " | ".join(str(v).replace("|", "\\|") for v in r) + " |")
    return "\n".join(out)

reasons = job.read_reasons()
bindings = job.read_bindings()
md = [f"# RM39b2 inventory, regenerated from the code at `{head}`", "",
      "Generated by an AST scan and imports of `tests/studies` on branch `rm39b2-props` (review M4, rev 2 section 3.1).",
      "It replaces the hand draft `.claude/worktrees/rm39b2-props-inventory.md`.", "",
      "## Modules", "",
      "`loops` counts the module's own `fit_properties` calls; `via` names a shared generator it delegates to. `identity mode` is how `tests/canonical/python_phase_identity.py` compares the module. `worker change` is its `WORKER_EXCEPTIONS` entry.", "",
      table(pd.DataFrame(rows)), "",
      "## Every `fit_properties` call", "",
      f"{len(loops)} calls. Every call but `repeated_crossfit_properties._stability_trial` passes `draw=` (pinned by `tests/unit/test_property_loops.py::UNSPLIT_LOOPS`).", "",
      table(pd.DataFrame(loops)), "",
      "## Pairing sites", "",
      "The `pairing sites` column above lists, per module, the lines that pair two cells: the shared helpers `paired`, `paired_spread_ratio_interval` and `paired_displacement`, and the rev 2 section 3.3 greps (`\"not paired\"`, `array_equal` on replicate ids, `np.column_stack`, `seed_key`). The accounting reads cross-key pairs through `Clause.reads` (S7 `coverage_gain_clause`, S9, S12, S13, S14), and `tests/unit/test_method_evidence.py::test_each_paired_clause_reads_one_positive_and_one_control` checks each S7 group's shape.", "",
      "## Family rules and accountability, per committed subject", "",
      table(pd.DataFrame(acc, columns=["subject", "family", "rule", "group", "statistics", "accountability"])), "",
      "## Clause binding", "",
      f"`tests/canonical/clause-bindings.csv` holds {len(bindings)} per-subject witnesses. `tests/canonical/clause-binding-reasons.csv` holds {len(reasons)} verified reasons:", "",
      table(reasons), ""]
Path("/home/claude/cleverly-beta-plans/RM39b2-inventory-b2.md").write_text("\n".join(md))
print(len(rows), len(loops), len(acc))
