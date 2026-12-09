"""Cross-check of support labels against the registered evidence (plan C5; read by X182).

Run from the audit folder with the cleverly venv; it imports the cleverly checkout's ``tests``
package (the study register and the red-cell machinery), so the checkout must be the commit
being audited:

    $PY -m harness crosscheck --out $SCRATCH/crosscheck [--fuzz $SCRATCH/fuzz/fuzz.jsonl]

It judges nothing. It writes ``crosscheck.json`` and ``crosscheck.md`` that join five surfaces
and list every place where they do not line up, for X182 and each row's C5 to read:

1. **Rows.** Each support row of ``cleverly._support.registered_rows()``: kinds, evidence
   slugs, cells, shortfalls. For each slug: registered? publication policy (``gated`` or
   ``reporting``)? on the validation grid? linked from the implementation matrix? The positive
   red rows of the committed verdict tables
   (``tests.studies.evidence.support_dispositions.positive_red_rows``) that fall in the row's
   evidence, with their recorded disposition. Listed: a row licensing an interval kind
   (``wald``, ``wald_t``, ``band``, ``bootstrap``, ``derived``) whose every evidence study is
   ``reporting``; a positive red row of a row's study with no disposition; an evidence slug that
   is not registered.
2. **Studies.** Every registered study: on a row, exempt (``EXEMPT_STUDIES``), on the grid,
   on the matrix. Listed: a study on no row and not exempt; a grid study not registered; a
   registered study whose page the matrix never links.
3. **The implementation matrix.** Each family row and the method-evidence pages it links;
   pages that are not a registered study's page.
4. **Label emitters.** Every source line that writes the literal ``supported`` (either quote),
   by module, outside ``_support.py`` and ``_support_rows.py``: a label set outside the row
   machinery is a place to check that a registered row stands behind it. A label passed through
   a constant is not found; the support module's own exports are the place to read for those.
5. **Fitted labels** (with ``--fuzz``): the fuzzer records the library's own classification of
   each fit (``CLEVERLY_SUPPORT_RECORD``: matched row id, nearest row, conditions, classifier
   errors) beside each estimate's reported label. Listed: a classification that reads
   ``supported`` on a row id that is not registered (exact match); an estimate reading
   ``supported`` with no supported classification behind it; a classification that matched a row
   while every estimate reads experimental (often a correct per-estimate downgrade, but X182
   reads why); a classifier failure (the label silently falls back to experimental). The
   matched rows' evidence is checked in section 1.
6. **Surfaces** (with ``--fuzz``): ``available_methods`` parity is listed by the fuzzer itself
   (``fuzz.md``); here, the ``diagnostics`` and ``sensitivity`` capabilities each fitted result
   reported, tabulated by operation, status and availability, for X182 to set against the rows.

Pages are compared by file name, so two study pages with one name in different folders would be
confused; none do at the audited commit (the run lists duplicates if any appear).
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

INTERVAL_KINDS = frozenset({"wald", "wald_t", "band", "bootstrap", "derived"})


def _cleverly_root() -> Path:
    import cleverly

    root = Path(cleverly.__file__).resolve().parents[2]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    return root


def _links(text: str) -> set[str]:
    return {m for m in re.findall(r"\(([A-Za-z0-9_./-]+\.md)(?:#[^)]*)?\)", text)}


def _grid_pages(root: Path) -> set[str]:
    grid = root / "docs/technical-reference/method-evidence/validation-grid.md"
    return {os.path.basename(p) for p in _links(grid.read_text(encoding="utf-8"))}


def _matrix(root: Path) -> list[dict[str, Any]]:
    text = (root / "docs/technical-reference/index.md").read_text(encoding="utf-8")
    start = text.index("## Implementation matrix")
    end = text.index("\n## ", start + 5)
    rows = []
    for line in text[start:end].splitlines():
        if not line.startswith("| ") or line.startswith("| ---") or line.startswith("| implementation family"):
            continue
        family = line.split("|")[1].strip()
        pages = sorted({os.path.basename(p) for p in _links(line) if "method-evidence/" in p})
        rows.append({"family": family, "pages": pages})
    return rows


def _emitters(root: Path) -> list[dict[str, Any]]:
    out = []
    src = root / "src/cleverly"
    skip = {"_support.py", "_support_rows.py"}
    for path in sorted(src.rglob("*.py")):
        if path.name in skip:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if re.search(r"""["']supported["']""", line) and not line.lstrip().startswith("#"):
                out.append({"file": str(path.relative_to(root)), "line": number, "text": line.strip()[:160]})
    return out


def _outermost(support: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The classification of the outermost entry point of one fit: the source written last (a
    wrapper such as the case-control fit classifies after the engine it calls, and its
    classification sets the label), its ``fit_outcome`` record if it wrote one, else its
    ``classification``."""
    kept = [x for x in support if x.get("record") in ("classification", "fit_outcome")]
    last = kept[-1].get("source")
    mine = [x for x in kept if x.get("source") == last]
    return [x for x in mine if x.get("record") == "fit_outcome"] or mine


def crosscheck(fuzz_path: str | None = None) -> dict[str, Any]:
    root = _cleverly_root()
    from cleverly._support import registered_rows
    from cleverly._support_rows import EXEMPT_STUDIES
    from tests.studies.evidence.registry import registered

    studies = {s.slug: s for s in registered()}
    page_of = {s.slug: os.path.basename(s.document) for s in studies.values()}
    grid = _grid_pages(root)
    matrix = _matrix(root)
    matrix_pages = {p for row in matrix for p in row["pages"]}

    positives_by_slug: dict[str, list[dict[str, Any]]] = defaultdict(list)
    positives_error = None
    try:
        from tests.studies.evidence.support_dispositions import DISPOSITIONS, positive_red_rows

        for positive in positive_red_rows():
            key = positive.red.key
            disposition = DISPOSITIONS.get(key)
            positives_by_slug[key.slug].append({
                "kind": key.kind, "key": key.key, "role": positive.red.role,
                "owner": positive.owner, "measured": positive.red.measured,
                "disposition": None if disposition is None else {
                    "row": disposition.row, "kinds": list(disposition.kinds),
                    "disposition": disposition.disposition, "limit": disposition.limit},
            })
    except Exception as exc:  # noqa: BLE001 - reported, not fatal
        positives_error = f"{type(exc).__name__}: {exc}"

    rows_out = []
    listed: dict[str, list[Any]] = defaultdict(list)
    named = set()
    for row in registered_rows():
        named.update(row.evidence)
        evidence = []
        for slug in row.evidence:
            study = studies.get(slug)
            evidence.append({
                "slug": slug,
                "registered": study is not None,
                "policy": getattr(study, "publication_policy", None),
                "on_grid": page_of.get(slug) in grid,
                "on_matrix": page_of.get(slug) in matrix_pages,
                "positive_red_rows": positives_by_slug.get(slug, []),
            })
            if study is None:
                listed["evidence slug not registered"].append((row.id, slug))
        interval = sorted(set(row.kinds) & INTERVAL_KINDS)
        if interval and evidence and all(e["policy"] == "reporting" for e in evidence):
            listed["(information) interval kinds resting only on reporting-policy studies"].append((row.id, interval))
        for e in evidence:
            for red in e["positive_red_rows"]:
                if red["disposition"] is None:
                    listed["positive red row with no disposition"].append((row.id, e["slug"], red["key"]))
        rows_out.append({
            "id": row.id, "kinds": sorted(row.kinds), "evidence": evidence, "cells": list(row.cells),
            "shortfalls": [list(s) for s in row.shortfalls], "limits": list(row.limits),
        })

    studies_out = []
    for slug, study in studies.items():
        entry = {"slug": slug, "page": page_of[slug], "policy": study.publication_policy,
                 "on_row": slug in named, "exempt": slug in EXEMPT_STUDIES,
                 "on_grid": page_of[slug] in grid, "on_matrix": page_of[slug] in matrix_pages}
        studies_out.append(entry)
        if not entry["on_row"] and not entry["exempt"]:
            listed["registered study on no row and not exempt"].append(slug)
        if not entry["on_matrix"]:
            listed["registered study page not linked from the matrix"].append(slug)
    registered_pages = set(page_of.values())
    for page in sorted(grid - registered_pages - {"index.md", "validation-grid.md"}):
        listed["grid page that is no registered study's page"].append(page)
    for row in matrix:
        for page in row["pages"]:
            if page not in registered_pages and page not in ("validation-grid.md", "index.md"):
                listed["matrix page that is no registered study's page"].append((row["family"][:60], page))

    fitted = []
    capabilities: dict[tuple[str, str, str, bool], int] = defaultdict(int)
    row_ids = {r.id for r in registered_rows()}
    if fuzz_path and not os.path.exists(fuzz_path):
        raise FileNotFoundError(f"--fuzz {fuzz_path} does not exist; the fitted-label join needs it")
    if fuzz_path:
        with open(fuzz_path, encoding="utf-8") as handle:
            for line in handle:
                rec = json.loads(line)
                if rec.get("fit") != "fit":
                    continue
                where = (rec.get("case"), rec.get("estimand"), rec.get("method"), rec.get("options"))
                support = rec.get("support_records")
                if support is None:
                    listed["fuzz record without the support classification (rerun the fuzzer)"].append(where)
                    continue
                if not [x for x in support if x.get("record") in ("classification", "fit_outcome")]:
                    listed["fit with no support classification record (label set outside the rows)"].append(
                        (*where, sorted({e.get("support") for e in rec.get("estimates") or []}, key=str)))
                    continue
                finals = _outermost(support)
                rows_matched = {x.get("row") for x in finals if x.get("label") == "supported"}
                sources = {x.get("source") for x in support if x.get("record") in ("classification", "fit_outcome")}
                if len(sources) > 1:
                    inner = {(x.get("source"), x.get("row") or None) for x in support
                             if x.get("record") in ("classification", "fit_outcome")}
                    if len({row for _, row in inner}) > 1:
                        listed["entry points of one fit classify to different rows"].append((*where, sorted(inner, key=str)))
                for x in support:
                    if x.get("record") == "classification_error":
                        listed["support classifier failed"].append((*where, x.get("source"), str(x.get("error"))[:200]))
                for row in rows_matched:
                    if row not in row_ids:
                        listed["classification reads supported on an unregistered row"].append((*where, row))
                labels = [e.get("support") for e in rec.get("estimates") or []]
                if "supported" in labels:
                    fitted.append({"case": where[0], "estimand": where[1], "method": where[2],
                                   "options": where[3], "rows": sorted(r for r in rows_matched if r)})
                    if not rows_matched:
                        listed["estimate reads supported with no supported classification"].append(
                            (*where, [x.get("nearest") for x in finals][:1]))
                elif rows_matched and labels:
                    listed["classification matched a row but every estimate reads experimental"].append(
                        (*where, sorted(r for r in rows_matched if r)))
                for facade in ("diagnostics_capabilities", "sensitivity_capabilities"):
                    caps = (rec.get("surfaces") or {}).get(facade)
                    if isinstance(caps, list):
                        for op, available, status, *_ in caps:
                            capabilities[(facade.split("_")[0], op, status, bool(available))] += 1
    pages = defaultdict(list)
    for slug, page in page_of.items():
        if page:
            pages[os.path.basename(page)].append(slug)
    for name, slugs in pages.items():
        if len(slugs) > 1:
            listed["study pages sharing one file name (the page join may confuse them)"].append((name, slugs))

    return {
        "cleverly_root": str(root),
        "counts": {"rows": len(rows_out), "studies": len(studies), "grid_pages": len(grid),
                   "matrix_rows": len(matrix), "emitters": None, "supported_fits": len(fitted)},
        "positives_error": positives_error,
        "listed": {k: v for k, v in listed.items()},
        "rows": rows_out,
        "studies": studies_out,
        "matrix": matrix,
        "emitters": _emitters(root),
        "supported_fits": fitted,
        "capabilities": [{"facade": k[0], "operation": k[1], "status": k[2], "available": k[3], "fits": v}
                         for k, v in sorted(capabilities.items())],
    }


def render(report: dict[str, Any]) -> str:
    counts = report["counts"]
    counts["emitters"] = len(report["emitters"])
    lines = ["# Support-label cross-check", "",
             f"cleverly checkout: `{report['cleverly_root']}`", "",
             "| measure | count |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in counts.items()]
    if report.get("positives_error"):
        lines += ["", f"The red-row machinery failed: `{report['positives_error']}`"]
    lines += ["", "## Listed for review", ""]
    if not report["listed"]:
        lines.append("Nothing listed.")
    for title, items in report["listed"].items():
        lines += [f"### {title} ({len(items)})", ""]
        lines += [f"- `{item}`" for item in items[:400]]
        lines.append("")
    if report.get("capabilities"):
        lines += ["## Capabilities reported on fitted results", "",
                  "| facade | operation | status | available | fits |", "| --- | --- | --- | --- | --- |"]
        lines += [f"| {c['facade']} | {c['operation']} | {c['status']} | {c['available']} | {c['fits']} |"
                  for c in report["capabilities"]]
        lines.append("")
    lines += ["## Label emitters outside the row machinery", ""]
    by_file: dict[str, list[int]] = defaultdict(list)
    for e in report["emitters"]:
        by_file[e["file"]].append(e["line"])
    lines += [f"- `{f}`: lines {', '.join(map(str, ls))}" for f, ls in sorted(by_file.items())]
    return "\n".join(lines) + "\n"


def main(out: str, fuzz: str | None = None) -> int:
    report = crosscheck(fuzz)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "crosscheck.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=1, default=str)
    text = render(report)
    with open(os.path.join(out, "crosscheck.md"), "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text[:6000])
    return 0
