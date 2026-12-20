"""Synthetic protocol controls only. No study creation or model calls."""
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import grouped_cell as g
from post_main import require, dump, sha


def fixture(reader, key, ref):
    fields, baseline, folds = ref
    decision = g.gate(key)
    cell = g.configure(key)
    raw = cell["kind"] == "raw"
    n, q = cell["n"], cell["encoded"]
    env = g.p.environment(cell, 1 if raw else 4)
    rows = [dict(env, gate=decision)]
    peak = 2**29
    status = "refused" if raw else "completed"

    def sample(name, i, largest, **payload):
        size = 8*max(n*q, math.prod(largest))
        rows.append(dict(stage=name, i=i, largest=largest, base=peak-4096, peak=peak,
                         delta=4096, design_bytes=size, design_equiv=4096/size,
                         samples=3, children=0, **payload))

    numeric = [] if raw else reader.proxy(key)["fits"]
    for stage in ("plan", "estimate"):
        for i in range(1 if raw or stage == "plan" else 4):
            sample("frame", i, [0, 0], status="completed", numeric_s=.125, replace_s=.125, **fields)
            call = dict(status=status, path="construction" if raw else stage, warnings=[])
            evidence = dict(status=status, wall=.25, pools=[["openblas", 1]])
            calls = []
            if raw:
                call.update(error="DataError", message="covariate 'x99' has 500 levels; "
                            "encode it yourself (target/frequency encoding) before handing "
                            "it to LongitudinalData")
            elif stage == "plan":
                evidence.update(baseline=baseline, min=len(numeric)-4, max=len(numeric),
                                exact=False, rendered="synthetic bounds")
            else:
                alias = "ate_regimen[always vs never]" if cell["family"] == "long" else (
                    "ate_regimen[always vs never @ t=2]")
                evidence.update(baseline=baseline, method="tmle", folds=folds,
                                params={alias: ["always vs never", None, 2]},
                                estimates={alias: .125})
                for role, m, width in numeric:
                    for method in ("fit", "predict" if role == "Q" else "predict_proba"):
                        left = len(calls)/64
                        calls.append([left, left+1/64, role, method, m, width+48,
                                      5 if cell["level"] == "L0" else width+48, None])
            wall = 1.+i
            largest = max((c[4:6] for c in calls), key=math.prod, default=[0, 0])
            sample(stage, i, largest, calls=calls, start=0., end=wall, wall=wall,
                   cpu_s=.25, raw_bytes=8*n*100, learner=len(calls)/64,
                   overhead=wall-len(calls)/64, **call)
            sample("audit", i, [0, 0], **evidence)
        rows.append(dict(stage="exit", during=stage, status=status, peak=peak, active=None,
                         returncode=0, threads=1))
    rows.append(dict(stage="summary", elapsed=20., peak=peak))
    return json.loads(dump(rows)), decision


def preflight(reader):
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        reader.manifest(g.KEYS, root)
        reader.rejected("manifest", reader.manifest, reader.ORDER[:-1]+reader.ORDER[:1], root)
        prior = root / "H-grouped-1a" / "earlier"
        prior.mkdir(parents=True)
        for suffix in (".started", ".gate", ".jsonl"):
            path = prior / (reader.ORDER[0]+suffix)
            path.touch()
            reader.rejected("collision", reader.manifest, g.KEYS, root)
            path.unlink()

    passed = []
    for key in reader.ORDER:
        ref = reader.reference(key)
        rows, decision = fixture(reader, key, ref)
        report = reader.controls(key, rows, ref, decision)
        reader.receipt_checks(json.loads(dump(report)), report)
        if "warm" in report:
            require(report["warm"]["wall"] == 3., "synthetic warm median")
        else:
            seen = []

            def launch(stage):
                seen.append(stage)
                j = 1 if stage == "plan" else 5
                return rows[j+1]["status"], rows[j:j+3]

            g.dispatch(True, launch)
            require(seen == ["plan", "estimate"], "both raw paths")
            rows[2]["status"] = "unexpected_admission"
            seen.clear()
            reader.rejected("raw dispatch", g.dispatch, True, launch)
            require(seen == ["plan"], "admitted constructor continued")
        passed.append(dict(key=key, controls="passed", report_sha256=sha(dump(report).encode())))
    return dict(manifest="passed", nested_attempts="passed", cases=passed)
