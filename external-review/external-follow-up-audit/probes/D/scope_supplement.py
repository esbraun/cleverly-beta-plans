"""Deterministic follow-up on D-scope, no fitting, sampling or verdict recalculation."""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

random.seed(712)
root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root/"src")]
from tests.studies.evidence import descriptions
from tests.studies.evidence.registry import registered

runs = Path(__file__).resolve().parents[2]/"runs"
out = runs/"D-supplement"
assert not out.exists()
base = runs/"D-scope"


def read(path):
    with path.open(encoding="utf8") as f:
        yield from map(json.loads, f)


def dump(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def declarations(rec):
    """Only known property design maps. No generated sample, estimate or regrading."""
    slug = rec.slug
    p = rec.properties()

    def d(family, cell, target, n, R, setting, role="positive"):
        return (str(family), str(cell)), dict(target=str(target), n=int(n), R=int(R),
                                               setting=str(setting), role=str(role))

    if slug in {"conditional-projection", "projection-methods", "projection-evidence",
                "projection-compositions"}:
        s = p.study
        for g in s.GROUPS:
            def emit(f, cell, name):
                return d(f, cell, name, g.n, g.replicates, g.label)
            if slug == "conditional-projection":
                if g.law == "assess":
                    pairs = [(name, s.ASSESS_LABELS[name]) for name in s.assess_names()]
                elif g.calibration:
                    pairs = [(f"{s.stem(g)}[{t}]", s.TERM_LABELS[t]) for t in s.TERMS]
                else:
                    pairs = []
                for name, tag in pairs:
                    yield emit(s.CALIBRATION, f"{g.label}_{tag}__{s.POSITIVE}", name)
                for t in g.bias_rows:
                    yield emit(s.BIAS, s.bias_cell(g.label, t), f"{s.stem(g)}[{t}]")
            elif slug == "projection-compositions":
                if not g.reporting:
                    for a in g.arms:
                        for name in g.names():
                            yield emit(s.CALIBRATION, s.calibration_cell(g, a, name), name)
            elif slug == "projection-evidence":
                for a in g.arms:
                    for t in g.terms:
                        yield emit(s.CALIBRATION, s.calibration_cell(g, a, t),
                                   g.name(t, s.arm_level(a)))
            else:
                for t in g.terms:
                    if t in g.arms:
                        yield emit(s.CALIBRATION, s.calibration_cell(g, t), g.name(t))
                    if g.bias_rows:
                        yield emit(s.BIAS, s.bias_cell(g, t), g.name(t))
                    if g.one_wrong.get(t) in ("conservative", "valid"):
                        yield emit(s.ONE_WRONG, s.one_wrong_cell(g, t), g.name(t))
    elif slug == "two-phase-tmle":
        for family in p.law.FAMILIES:
            for arm in p.study.PRIMARY_ARMS:
                f, b, role = p._placement(arm, family)
                yield d(f, b, p.law.ESTIMAND[family], p.CALIBRATION_N,
                        p.CALIBRATION_REPLICATES, f"{arm}_{family}", role)
    elif slug == "case-control-known-prevalence":
        for design in p.law.DESIGNS:
            for t in p.law.TARGETS:
                f, b, role = p._placement(p.study.PRIMARY_ARM, design, t)
                yield d(f, b, t, p.CALIBRATION_N, p.CALIBRATION_REPLICATES, design, role)
    elif slug == "point-shift-learned-density":
        s = p.study
        for tag, name in p.law.CONTRASTS.items():
            yield d(p.FAMILY, f"{s.GATED_ARM}_{tag}__{s.POSITIVE}", name, p.CALIBRATION_N,
                    p.CALIBRATION_REPLICATES, s.GATED_ARM)
    elif slug == "learned-rule-intermediate":
        for label, R in [(p.LEARNED_DRAW, p.LEARNED_REPLICATES), (p.KNOWN_DRAW, p.KNOWN_REPLICATES)]:
            for z in p.law.LEVELS:
                yield d("interval_calibration", f"{label}_z{int(z)}__{p.POSITIVE}",
                        f"fitted.estimate(z={z})", p.CALIBRATION_N, R, label)
    elif slug == "learned-rule-contrast-comparators":
        for f, scenario, tags, R in [("interval_calibration", p.PRIMARY_LAW, p.CALIBRATION_TAGS,
                                      p.CALIBRATION_REPLICATES),
                                     (p.COVERAGE_FAMILY, p.COVERAGE_LAW, p.COVERAGE_TAGS,
                                      p.COVERAGE_REPLICATES)]:
            for report in p.REPORTS:
                for tag in tags:
                    fit, name = p.law.TAGS[tag]
                    yield d(f, f"{scenario}_{report}_{tag}__{p.POSITIVE}", name, p.PRIMARY_N,
                            R, f"{fit}/{report}/{tag}")
    elif slug == "drtmle-one-wrong":
        for setting, n, R in [(k, p.PAIRED_N, p.PAIRED_REPLICATES) for k in p.PAIRED] + [
                (p.CROSS_FIT, p.CROSS_FIT_N, p.CROSS_FIT_REPLICATES)]:
            for t, (b, f) in p._positive_cells(setting).items():
                yield d(f, b, t, n, R, setting, p._role(b))
        for t, (b, f) in p.LAW_M_CELLS.items():
            role = p.DIAGNOSTIC_ROLE if f == p.REPORTED_FAMILY else p._role(b)
            yield d(f, b, t, p.LAW_M_N, p.LAW_M_REPLICATES, p.LAW_M, role)
    elif slug in ("riesz-point", "riesz-direct", "riesz-regimen"):
        for group, n in p.GROUPS:
            for f, b, role, *_, arm, t in p._cells(group, n):
                yield d(f, b, t, n, p.REPLICATES, f"{group}/{arm}", role)
    elif slug == "canonical-tmle":
        # canonical_properties.py:361-448, PropertyCell defaults to ATE. The
        # assertion after the declaration fits a design regression. Skip it.
        for name in ("both_correct", "outcome_correct", "treatment_correct", "both_wrong"):
            n = p.DOUBLE_ROBUST_TREATMENT_N if name == "treatment_correct" else p.DOUBLE_ROBUST_N
            yield d("double_robustness", name, "ate", n, p.DOUBLE_ROBUST_REPLICATES,
                    "nonlinear", p.control_role(name))
        for n in p.RATE_SIZES:
            yield d("root_n_and_efficiency", f"n_{n}", "ate", n, p.RATE_REPLICATES, "linear")
        yield d("interval_calibration", "correctly_specified", "ate", p.CALIBRATION_N,
                p.CALIBRATION_REPLICATES, "linear")
        yield d("type_i_error", "sharp_null", "ate", 1000, p.NULL_REPLICATES, "sharp_null")
        yield d("power", "alternative", "ate", 1000, p.NULL_REPLICATES, "alternative")


def reconcile(c, ds):
    if len(ds) != 1:
        return "no independent map" if not ds else "multiple declarations"
    d = ds[0]
    if not d.get("target") or d["target"] in ("None", "?"):
        return "no target"
    if any(d[k] != c[k] for k in ("role", "n")):
        return "role or n mismatch"
    if d["R"] == c["R"]:
        return "same n,R,role"
    if c.get("failed_draws") and c.get("R") and c["R"] + c["failed_draws"] == d["R"]:
        return "R plus failures balances"
    return "R mismatch"


def inventory(rec, prior, linked, missing_adapter):
    slug = rec.slug
    declared = defaultdict(list)
    exception = None
    if missing_adapter:
        try:
            for pair, d in declarations(rec):
                declared[pair].append(d)
        except Exception as e:
            declared.clear()
            exception = [type(e).__name__, str(e)[:200]]
    reg = Counter((a, b) for a, labels in rec.property_cells.items() for b in labels)
    observed = Counter()
    details = {}
    path = rec.artifacts/"properties.csv"
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as f:
            for i, v in enumerate(csv.DictReader(f), 2):
                if v.get("implementation", rec.implementation) != rec.implementation:
                    continue
                loc = f"{rec.artifacts.name}/properties:{i}"
                a, b, role = v["property"], v["cell"], v["role"]
                observed[a, b] += 1
                c = prior.get(loc)
                if c:
                    assert (a, b, role) == (c["a"], c["b"], c["role"]), loc
                    assert (v.get("passed", "").lower(), v.get("property_passed", "").lower()) == (
                        c.get("pass", ""), c.get("family_pass", "")), loc
                if not missing_adapter and (not c or c["status"] != "check"):
                    continue
                ds = declared[a, b] if missing_adapter else c["declarations"]
                try:
                    exact = v.get("efficiency_empirical_ci_lower", "").strip().lower() not in (
                        "", "nan", "none", "na", "null")
                    label = descriptions.cell(a, b, exact_efficiency=exact, role=role,
                                              nuisance_count=rec.nuisance_count, slug=slug,
                                              response_nuisance="response_correct" in rec.property_cells.get(a, ()))
                except Exception as e:
                    label = {"error": [type(e).__name__, str(e)[:180]]}
                item = dict(a=a, b=b, role=role, registered=reg[a, b], description=label,
                            linked=sorted(linked.get(loc, ())), declarations=ds)
                if c:
                    item.update(source=c["status"], issues=c.get("issues", []), n=c.get("n"), R=c.get("R"),
                                failed=c.get("failed_draws"), passed=c.get("pass"),
                                family_pass=c.get("family_pass"), match=reconcile(c, ds))
                details[loc] = item
    for loc, item in details.items():
        item["observed"] = observed[item["a"], item["b"]]
    for loc, c in prior.items():
        if c["status"] == "check" and loc not in details:
            assert "/summary:" in loc, loc
            details[loc] = dict(source="check", match="summary review", linked=sorted(linked.get(loc, ())),
                                summary=c)
    def remainder(diff):
        return [[a, b, count] for (a, b), count in sorted(diff.items())]
    return dict(slug=slug, missing_adapter=missing_adapter, exception=exception,
                registry_less_csv=remainder(reg-observed), csv_less_registry=remainder(observed-reg),
                map_less_csv=remainder(Counter({k:len(v) for k,v in declared.items() if v})-observed),
                records=details)


def relation(row, c, loc, old, decl):
    """Row literals and declared design blocks only. Never expand a bare prefix across variants."""
    rid, a, b = row["id"], c["a"], c["b"]
    tokens = row["cells"]
    if c["role"] not in ("positive", "primary", "point_only") or c.get("gated") is False:
        return "ineligible"
    if rid.startswith("G46."):
        return "ineligible"
    if rid.startswith("T58."):
        return "transfer" if old == "transfer" else "outside"
    if "/summary:" in loc:
        return "scenario" if a in tokens else "outside"
    if a+"/"+b in tokens:
        return "literal"
    stem = b.split("__", 1)[0]
    if rid.startswith(("T49.", "T50.")):
        return "group" if decl and decl.get("setting") in tokens else "outside"
    if rid.startswith("T16."):
        for token in tokens:
            prop, group = token.split("/", 1)
            if prop == a and stem.startswith(group+"_"):
                return "coefficient"
        return "outside"
    expansion = {
        "G24.survival.cross_fitted": {"survival_h2"},
        "G24.competing": {"competing_h2"},
        "G24.mtp.cross_fitted": {"mtp_up"},
        "G24.policy.cross_fitted": {"policy_mix"},
        "G24.msm": {"msm_logit", "msm_identity"},
        "G25": {"selection_weighted", "selection_weighted_n2400"},
        "G61.cross_fitted": {"gaussian_crossfit_risk", "gaussian_crossfit_contrast"},
    }
    if rid in expansion:
        return "design" if stem in expansion[rid] else "outside"
    return "label" if stem in tokens else "outside"


def follow(row, prior, cells, slugs, add):
    locations = {x:group for group, ls in prior["links"].items() if group != "excluded" for x in ls}
    rows = {}
    for loc, origin in locations.items():
        c = cells[loc]
        assert slugs[loc] in row["evidence"]
        item = add.get(loc, {})
        ds = item.get("declarations", [])
        d = ds[0] if len(ds) == 1 else None
        kind = relation(row, c, loc, origin, d)
        target = d["target"] if d else c.get("target")
        match = item.get("match", "D-scope")
        rows[loc] = dict(origin=origin, relation=kind, a=c["a"], b=c["b"], slug=slugs[loc],
                         target=target, n=c.get("n"), R=c.get("R"), failures=c.get("failed_draws"),
                         role=c["role"], status=c["status"], passed=c.get("pass"),
                         family_pass=c.get("family_pass"), match=match, setting=d and d.get("setting"),
                         coverage=c.get("coverage"), legs=c.get("legs"), disposition=c.get("disposition"))
    return dict(id=row["id"], key=row["key"], kinds=row["kinds"], cells=row["cells"],
                limits=row["limits"], excluded=prior["excluded"], unmatched=prior["unmatched"],
                records=rows)


def table_row(v):
    groups = defaultdict(set)
    for c in v["records"].values():
        r = c["relation"]
        if r in ("outside", "ineligible"):
            continue
        gate = c["a"]
        if gate == "interval_calibration" and "__boot" in c["b"]:
            gate += " (boot)"
        verdict = c["status"]
        if verdict == "check":
            verdict += " cell=" + str(c["passed"]) + " family=" + str(c["family_pass"])
        group = (r, gate, verdict, c["match"], c["n"], c["R"])
        groups[group].add(c["target"] or "? "+c["b"])
    details = [f"{r} {a} {s}, {m}, n={n}, R={R} " + ", ".join(sorted(values))
               for (r,a,s,m,n,R),values in groups.items()]
    fields = [v["id"], "/".join(v["kinds"]), "<br>".join(details) or "No retained candidate",
              str(sum(c["relation"] in ("outside", "ineligible") for c in v["records"].values()))]
    return "| "+" | ".join(f.replace("|", "&#124;").replace("\n", " ") for f in fields)+" |"


def controls(rows, weak, details):
    c = dict(role="positive", n=2000, R=15599, failed_draws=1)
    d = dict(role="positive", n=2000, R=15600, target="ate")
    def probe(rid, name, role="positive", decl=None):
        return relation(rows[rid], dict(a="interval_calibration", b=name+"__correctly_specified",
                                       role=role), "folder/properties:2", "stem", decl)
    def keep(rid):
        return [v for v in weak[rid]["records"].values() if v["relation"] not in {"outside","ineligible"}]
    def targets(rid):
        return {v["target"] for v in keep(rid)}
    return {
        "balance": reconcile(c,[d]) == "R plus failures balances" and
                   reconcile(c|{"failed_draws":2},[d]) == "R mismatch",
        "blank": reconcile(c,[d|{"target":""}]) == "no target",
        "duplicate": reconcile(c,[d,d]) == "multiple declarations",
        "negative": probe("G31.weighted","weighted_t5","control") == "ineligible",
        "horizon": probe("G31.weighted","weighted_t5") == "label" and
                   probe("G31.weighted","weighted_t5_per_horizon") == "outside",
        "split": probe("G34.cross_fitted","dropout_contrast_x2_in_sample") == "outside" and
                 probe("G34.cross_fitted","dropout_contrast_x2") == "label",
        "projection": probe("T49.known","trial_2k_W1",decl={"setting":"trial_2k"}) == "group" and
                      probe("T49.known","trial_2k_W1",decl={"setting":"trial_4k"}) == "outside",
        "optional_setting": probe("T49.known","trial_2k_W1",decl=d) == "outside" and
                            len(keep("G63.multinode.cross_fitted")) == 2 and
                            all(c["setting"] is None and c["target"] for c in keep("G63.multinode.cross_fitted")),
        "d07": targets("D07.estimated_g") == {"ate","ey0","ey1"} and
               all(x["setting"] == "q_wrong_g_glm" for x in keep("D07.estimated_g")),
        "d08": sorted(x["role"] for x in details.values()
                      if x.get("b","").startswith("mar_q_wrong_pi_slow__")) == ["control","control","diagnostic"],
        "g46": all(not keep(r) for r in weak if r.startswith("G46.")),
        "transfer": all(keep(r) and all(c["relation"]=="transfer" for c in keep(r))
                        for r in weak if r.startswith("T58.")),
        "sample_design": targets("T-two-phase-tmle.case-cohort.declared") == {"ate"} and
                         targets("T-case-control.design-i") == {"ate","ey0","ey1","rr"},
        "failed": any(c["status"] == "failed" for c in keep("G34.competing")),
        "multinode": len(keep("G63.multinode.cross_fitted")) == 2 and
                     all(c["match"] == "R plus failures balances" for c in keep("G63.multinode.cross_fitted")),
        "joint": all(any(c["a"] == "simultaneous_coverage" for c in keep(r)) and
                     any(c["a"] == "interval_calibration" for c in keep(r))
                     for r in weak if r.startswith("G66.")),
    }


def main():
    original = json.loads((base/"checks.json").read_text(encoding="utf8"))
    adapters = {s for s,t,msg in original["issues"] if t=="AttributeError" and
                msg.endswith("has no attribute 'declared_cells'")}
    assert len(adapters) == len(original["issues"]) == 72
    rows = dict(read(runs/"D/grid_rows.jsonl"))
    prior = {v["id"]:v for v in read(base/"cells.jsonl")}
    studies = {v["slug"]:v for v in read(base/"studies.jsonl")}
    records = {r.slug:r for r in registered()}
    cells = {loc:c for study in studies.values() for loc,c in study["records"].items()}
    slugs = {loc:s for s,study in studies.items() for loc in study["records"]}
    linked = defaultdict(set)
    for rid, item in prior.items():
        for group, ls in item["links"].items():
            if group != "excluded":
                for loc in ls:
                    linked[loc].add(rid)
    assert len(studies)==157 and len(rows)==len(prior)==459 and len(linked)==3694
    issues = {}
    for slug, study in studies.items():
        if slug in adapters or any(c["status"]=="check" for c in study["records"].values()):
            issues[slug] = inventory(records[slug], study["records"], linked, slug in adapters)
    details = {k:v for issue in issues.values() for k,v in issue["records"].items()}
    checks = {k:v for k,v in details.items() if v.get("source")=="check"}
    assert checks.keys() == {k for k,c in cells.items() if c["status"]=="check"}
    used = {k:v for k,v in checks.items() if v["linked"]}
    assert len(used)==714
    weak = {r:follow(rows[r],prior[r],cells,slugs,details) for r in original["no_fit_or_case"]}
    assert len(weak)==77
    tests = controls(rows,weak,details)
    summary = dict(adapter_count=len(adapters), checks=len(checks), linked=len(used),
                   all_matches=Counter(v["match"] for v in checks.values()),
                   linked_matches=Counter(v["match"] for v in used.values()),
                   linked_raw_verdicts=Counter(str(cells[k].get("pass")) for k in used),
                   linked_flags=Counter(f for k in used for f in cells[k]["issues"]),
                   weak=len(weak), unmatched=original["unresolved_studies"], controls=tests,
                   empty=[r for r,row in weak.items() if not any(c["relation"] not in
                          ("outside","ineligible") for c in row["records"].values())],
                   unknown=[r for r,row in weak.items() if any(c["relation"] not in
                            ("outside","ineligible") and not c["target"] for c in row["records"].values())],
                   exceptions={s:v["exception"] for s,v in issues.items() if v["exception"]},
                   description_errors=sorted(k for k,v in details.items() if isinstance(v.get("description"),dict)),
                   differences={s:[len(v[f]) for f in ("registry_less_csv","csv_less_registry","map_less_csv")]
                                for s,v in issues.items() if any(v[f] for f in
                                ("registry_less_csv","csv_less_registry","map_less_csv"))},
                   by_adapter={s:dict(total=len(v["records"]), linked=Counter(x["match"] for x in
                                      v["records"].values() if x.get("source")=="check" and x["linked"]))
                               for s,v in issues.items()})
    md = ["# D scope supplement", "",
          "Read the [brief](../../briefs/D-supplement.md) and [interpretation](../../D-scope-results.md). "
          "Cells remain under their original status. A design or label match does not establish row coverage.",
          "", "| Row | Advertised kinds | Relationship, family, source verdict and target | Set aside |",
          "|---|---|---|---|", *(table_row(v) for v in weak.values())]
    files = {"checks.json":json.dumps(summary, sort_keys=True, indent=2)+"\n", "weak.md":"\n".join(md)+"\n",
             "issues.jsonl":"".join(dump(v)+"\n" for v in issues.values()),
             "links.jsonl":"".join(dump(v)+"\n" for v in weak.values())}
    print(dump(summary), flush=True)
    out.mkdir()
    for name, body in files.items():
        (out/name).write_text(body, encoding="utf8", newline="\n")
    print("Bytes", {k:len(v.encode()) for k,v in files.items()})
    if not all(tests.values()) or summary["exceptions"]:
        print("INCONCLUSIVE. Preserve outputs for investigation.")


if __name__ == "__main__":
    main()
