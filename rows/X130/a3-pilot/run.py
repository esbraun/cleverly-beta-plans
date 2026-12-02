"""Run the X130 A3 pilot (plan-A3.md rev A3-6, section 6). Resumable; one JSONL line per sample.

Usage (CLEVERLY_TMLE must point at the cleverly-tmle checkout at design.CLEVERLY_COMMIT):

    python run.py stage0  [--out DIR] [--jobs J]   # entry simulations, then 10 P-ok2 samples per cell
    python run.py decide  [--out DIR]              # the stage 0 stop rule -> DIR/stage0/decision.json
    python run.py stage0b [--out DIR] [--jobs J]   # cell B restart: P-ok3's and P-ok4's entries and samples
    python run.py decide0b [--out DIR]             # stage 0b's stop rule -> DIR/stage0b/decision.json
    python run.py pilot   [--out DIR] [--jobs J] [--cells B]   # the gated pilot, for the GO cells asked
    python run.py summarize [--out DIR] [--cells B]            # gates -> DIR/pilot/gates.json, summary.txt
                                                               # (with --cells B: gates-B.json, summary-B.txt)
    python run.py combine --c-results DIR --b-results DIR --out DIR   # both cells' results -> one summary
    python run.py status  [--out DIR]
    python run.py smoke   --out DIR [--jobs J]     # every stage at tiny scale, stream a3-smoke

The pilot runs the arms of each outcome type that its latest stop rule marked GO: stage 0b's
decision, where it exists, replaces stage 0's for the binary type (cell B's restart).

Rerunning a stage after a stop skips every sample already in its JSONL files.
"""

from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import argparse
import json
import multiprocessing as mp
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import design as D  # noqa: E402

#: Approximate seconds per refit, for ordering tasks longest first and for the ETA.
FIT_SECONDS = {("P-ok2", 1000): 1.9, ("P-ok2", 4000): 2.5, ("P-ok", 1000): 0.85, ("P-ins", 1000): 1.0,
               ("P-ok3", 4000): 2.8, ("P-ok4", 4000): 3.0}
SELECT_SECONDS = {1000: 3.5, 4000: 14.0}


def fit_cost(pipeline, n):
    return FIT_SECONDS.get((pipeline, n), 0.08 if n == 1000 else 0.07)


# ------------------------------------------------------------------------------ tasks


def sample_tasks(stream, arms, R):
    out = []
    for a in arms:
        law, n = D.CELLS[a["cell"]]
        for i in range(a["count"]):
            out.append(dict(kind="sample", stream=stream, arm=a, index=i, R=R,
                            cost=R * fit_cost(a["pipeline"], n) + SELECT_SECONDS[n]))
    return out


def entry_tasks(stream, total, chunk, entries=None):
    out = []
    for e in (D.ENTRY if entries is None else entries):
        law, n = D.CELLS[e["cell"]]
        for c in range(total // chunk):
            out.append(dict(kind="entry", stream=stream, arm=e, index=c, draws=chunk,
                            cost=chunk * fit_cost(e["pipeline"], n)))
    return out


def _work(task):
    import core

    try:
        if task["kind"] == "sample":
            rec = core.run_sample(task["stream"], task["arm"], task["index"], task["R"])
        else:
            rec = core.run_entry(task["stream"], task["arm"], task["index"], task["draws"])
    except Exception as exc:  # recorded, never refilled
        import traceback

        rec = dict(kind=task["kind"], stream=task["stream"], arm=task["arm"]["name"], index=task["index"],
                   status="error", error=f"{type(exc).__name__}: {exc}", trace=traceback.format_exc()[-2000:])
    rec["host_commit"] = task.get("commit")
    return rec


def _load_done(folder):
    done = set()
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(folder):
        if not name.endswith(".jsonl"):
            continue
        path = os.path.join(folder, name)
        good, bad = [], 0
        for line in open(path):
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            good.append(line if line.endswith("\n") else line + "\n")
            # every recorded task is final, errors included: a lost sample is never refilled
            done.add((rec.get("stream"), rec["arm"], rec["index"]))
        if bad:  # a line cut by a crash: keep the complete lines only
            with open(path, "w") as fh:
                fh.writelines(good)
            print(f"[resume] dropped {bad} incomplete line(s) from {name}", flush=True)
    return done


def execute(tasks, folder, jobs, commit):
    done = _load_done(folder)
    todo = [t for t in tasks if (t["stream"], t["arm"]["name"], t["index"]) not in done]
    todo.sort(key=lambda t: -t["cost"])
    for t in todo:
        t["commit"] = commit
    total = len(tasks)
    print(f"[run] {folder}: {total - len(todo)} of {total} done; {len(todo)} to run on {jobs} workers; "
          f"about {sum(t['cost'] for t in todo) / 3600:.2f} CPU-h left", flush=True)
    if not todo:
        return
    t0 = time.time()
    left = sum(t["cost"] for t in todo)
    ctx = mp.get_context("spawn")
    with ctx.Pool(jobs) as pool:
        n_done = total - len(todo)
        for rec in pool.imap_unordered(_work, todo):
            path = os.path.join(folder, f"{rec['arm']}.jsonl")
            with open(path, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
            n_done += 1
            cost = next(t["cost"] for t in todo if t["arm"]["name"] == rec["arm"] and t["index"] == rec["index"])
            left -= cost
            el = time.time() - t0
            print(f"[{time.strftime('%H:%M:%S')}] {n_done}/{total} {rec['arm']}#{rec['index']} "
                  f"{rec.get('status', 'ok')} {rec.get('secs', 0):.0f}s; elapsed {el / 60:.1f} min, "
                  f"about {left / jobs / 60:.0f} min left", flush=True)


def commit_of(root):
    try:
        return subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return "unknown"


def check_commit(args):
    root = os.environ.get("CLEVERLY_TMLE")
    if not root:
        raise SystemExit("set CLEVERLY_TMLE to the cleverly-tmle checkout")
    c = commit_of(root)
    if not c.startswith(D.CLEVERLY_COMMIT):
        raise SystemExit(f"cleverly-tmle is at {c}, not {D.CLEVERLY_COMMIT}")
    return c


# ---------------------------------------------------------------------------- stages


def do_stage0(out, jobs, commit, stream="a3-entry", s0_stream="a3-stage0", entry_total=D.ENTRY_R,
              chunk=D.ENTRY_CHUNK, count=None, R=D.R):
    folder = os.path.join(out, "stage0")
    tasks = entry_tasks(stream, entry_total, chunk) + sample_tasks(s0_stream, D.scaled(D.STAGE0, count), R)
    execute(tasks, folder, jobs, commit)


def do_stage0b(out, jobs, commit, stream="a3-stage0b", entry_total=D.ENTRY_R, chunk=D.ENTRY_CHUNK,
               count=None, R=D.R):
    """Cell B's restart (rev A3-5): the new witness's entry, then its 10 reassignment samples."""
    folder = os.path.join(out, "stage0b")
    tasks = (entry_tasks(stream, entry_total, chunk, D.ENTRY0B)
             + sample_tasks(stream, D.scaled(D.STAGE0B, count), R))
    execute(tasks, folder, jobs, commit)


def _summary_lines(res, title, cells):
    lines = [title, ""]
    for name, e in res["entries"].items():
        rd = e["readings"]
        if rd is None:
            lines.append(f"{name}: no readings ({e['attempted']} draws attempted)")
            continue
        lines.append(f"{name}: draws {rd['draws']}, bias {rd['bias'][0]:+.3f} [{rd['bias'][1]:+.3f}, {rd['bias'][2]:+.3f}], "
                     f"SE ratio {rd['se_ratio'][0]:.3f} [{rd['se_ratio'][1]:.3f}, {rd['se_ratio'][2]:.3f}], "
                     f"coverage {rd['coverage'][0]:.3f} [{rd['coverage'][1]:.3f}, {rd['coverage'][2]:.3f}] -> "
                     f"{'enters' if rd['entered'] else 'FAILS ENTRY'}{'' if e['complete'] else ' (incomplete)'}"
                     f"{e.get('source', '')}")
    for name, s in res["stage0"].items():
        lines.append(f"{name}: {s['ok']} of {s['samples']} samples ok, {s['confident_fails']} confident fails "
                     f"{s['failing_indices']}{'' if s['complete'] else ' (incomplete)'}")
        for r in s["rows"]:
            lines.append(f"    #{r['index']} chosen {r['chosen']} tied {r['yours_tied']} U/s2 {r['U_over_s2']} "
                         f"bias {r['bias']} SE {r['se_ratio']} cov {r['coverage']} (plain {r['coverage_plain']})")
    for w, x in res.get("witnesses", {}).items():
        lines.append(f"WITNESS {w}: {x['decision']} {x['reasons']}")
    for cell in cells:
        lines.append(f"DECISION cell {cell}: {res['decision'][cell]} {res['decision'][cell + '_reasons']}")
    return "\n".join(lines) + "\n"


def do_decide0b(out, entry_total=D.ENTRY_R, count=10):
    import summarize as S

    s0 = os.path.join(out, "stage0", "decision.json")
    if not os.path.exists(s0):
        raise SystemExit("stage 0's decision.json is missing: stage 0b keeps stage 0's P-qg entries")
    res = S.stage0b(os.path.join(out, "stage0b"), json.load(open(s0)), entry_total, count)
    with open(os.path.join(out, "stage0b", "decision.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    text = _summary_lines(res, "X130 A3 pilot, stage 0b (cell B restart, rev A3-5)", ("B",))
    open(os.path.join(out, "stage0b", "summary_stage0b.txt"), "w").write(text)
    print(text)
    return res["decision"]


def decisions(out):
    """Each type's latest stop-rule decision: stage 0's, with stage 0b's replacing it for cell B."""
    path = os.path.join(out, "stage0", "decision.json")
    if not os.path.exists(path):
        raise SystemExit("run `run.py decide` first: the pilot runs only the cells stage 0 marked GO")
    dec = dict(json.load(open(path))["decision"])
    source = {"C": "stage0", "B": "stage0"}
    path_b = os.path.join(out, "stage0b", "decision.json")
    if os.path.exists(path_b):
        dec_b = json.load(open(path_b))["decision"]
        dec["B"], dec["B_reasons"] = dec_b["B"], dec_b["B_reasons"]
        dec["B_witnesses"] = dec_b.get("B_witnesses", {})
        source["B"] = "stage0b"
    return dec, source


def do_decide(out, entry_total=D.ENTRY_R, count=10):
    import summarize as S

    res = S.stage0(os.path.join(out, "stage0"), entry_total, count)
    with open(os.path.join(out, "stage0", "decision.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    text = _summary_lines(res, "X130 A3 pilot, stage 0", ("C", "B"))
    open(os.path.join(out, "stage0", "summary_stage0.txt"), "w").write(text)
    print(text)
    return res["decision"]


def do_pilot(out, jobs, commit, stream="a3-pilot", count=None, R=D.R, ignore_decision=False, cells=("C", "B")):
    if ignore_decision:
        go, source = set(cells), {}
    else:
        dec, source = decisions(out)
        go = {c for c in cells if dec[c] == "GO"}
        if not go:
            raise SystemExit(f"decisions {dec} (from {source}); cells asked {list(cells)}. "
                             "No asked cell is GO, so the pilot does not run.")
    stopped = {D.WITNESS_ARMS[w]["pilot"] for w, x in (dec.get("B_witnesses", {}) if not ignore_decision else {}).items()
               if x != "GO"}
    arms = [a for a in D.scaled(D.PILOT, count) if D.TYPE_OF_CELL[a["cell"]] in go and a["name"] not in stopped]
    if stopped:
        print(f"[pilot] witness arms not run (their stage 0b rule stopped them): {sorted(stopped)}", flush=True)
    print(f"[pilot] cells GO: {sorted(go)} (decisions from {source}); {len(arms)} arms", flush=True)
    execute(sample_tasks(stream, arms, R), os.path.join(out, "pilot"), jobs, commit)


def do_summarize(out, ignore_decision=False, cells=("C", "B")):
    import summarize as S

    if ignore_decision:
        dec = {"C": "GO", "B": "GO"}
    else:
        dec, _ = decisions(out)
    full = dict(dec)
    dec = {c: (dec[c] if c in cells else "not summarized") for c in ("C", "B")}
    if "B_witnesses" in full:
        dec["B_witnesses"] = full["B_witnesses"]
    tag = "" if set(cells) == {"C", "B"} else "-" + "".join(cells)
    entries = {}
    for stage in ("stage0", "stage0b"):
        path = os.path.join(out, stage, "decision.json")
        if os.path.exists(path):
            entries.update(json.load(open(path))["entries"])
    res = S.pilot(os.path.join(out, "pilot"), dec, entries)
    with open(os.path.join(out, "pilot", f"gates{tag}.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    lines = [f"X130 A3 pilot: gates (cells {', '.join(cells)}; decisions {dec})", ""]
    for k, v in res["gates"].items():
        keep = {x: v[x] for x in ("samples", "right_signed_fails", "fails", "below", "mean_bias", "t_interval",
                                  "cp", "se_ratio_fails", "blind_note", "sl_weights", "witnesses", "stopped",
                                  "claim", "passed") if x in v}
        lines.append(f"{k}: {keep}")
    lines.append(f"S6 (SE-ratio verdict): {res['S6']}")
    for k, v in res["controls"].items():
        lines.append(f"control {k}: {v}")
    for k, v in res["types"].items():
        lines.append(f"TYPE {k}: {v['verdict']}")
    lines.append("")
    lines.append("records per arm (total, ok, not ok, failed refits):")
    for k, v in res["records"].items():
        lines.append(f"  {k}: {v['total']}, {v['ok']}, {v['not_ok']}, {v['failed_refits']}")
    lines.append("")
    lines.append("printed:")
    for k, v in res["printed"].items():
        lines.append(f"  {k}: {v}")
    text = "\n".join(lines) + "\n"
    open(os.path.join(out, "pilot", f"summary{tag}.txt"), "w").write(text)
    print(text)


def do_combine(c_dir, b_dir, out):
    """Combine cell C's results folder and cell B's restart folder, then summarize both cells
    (rev A3-6, review 3 m4). Stage 0 and cell C's pilot arms come from ``c_dir``; stage 0b and
    cell B's pilot arms from ``b_dir``. Refuses if the two stage 0 decisions differ, if a source
    holds the other cell's pilot arms, or if ``out`` is a source."""
    import shutil

    c_dir, b_dir, out = (os.path.abspath(x) for x in (c_dir, b_dir, out))
    if out in (c_dir, b_dir):
        raise SystemExit("combine writes to its own --out, never into a source folder")
    a = open(os.path.join(c_dir, "stage0", "decision.json")).read()
    b = open(os.path.join(b_dir, "stage0", "decision.json")).read()
    if a != b:
        raise SystemExit("the two folders' stage0/decision.json differ: they are not the same stage 0")
    cell_of = {x["name"]: D.TYPE_OF_CELL[x["cell"]] for x in D.PILOT}
    for src, want in ((c_dir, "C"), (b_dir, "B")):
        folder = os.path.join(src, "pilot")
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if name.endswith(".jsonl") and cell_of.get(name[:-6], want) != want:
                raise SystemExit(f"{folder} holds {name}, an arm of the other cell")
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(os.path.join(c_dir, "stage0"), os.path.join(out, "stage0"))
    shutil.copytree(os.path.join(b_dir, "stage0b"), os.path.join(out, "stage0b"))
    os.makedirs(os.path.join(out, "pilot"))
    for src, want in ((c_dir, "C"), (b_dir, "B")):
        folder = os.path.join(src, "pilot")
        for name in sorted(os.listdir(folder)):
            if name.endswith(".jsonl") and cell_of.get(name[:-6]) == want:
                shutil.copy2(os.path.join(folder, name), os.path.join(out, "pilot", name))
    with open(os.path.join(out, "SOURCES.txt"), "w") as fh:
        fh.write(f"cell C and stage 0: {c_dir}\ncell B and stage 0b: {b_dir}\n")
    do_summarize(out)


def _smoke_combine(out):
    """Split the smoke's folder into a cell C folder and a cell B folder, as the two results branches
    hold them, and combine them back (exercises ``combine``; the decisions are the smoke's)."""
    import shutil

    cell_of = {x["name"]: D.TYPE_OF_CELL[x["cell"]] for x in D.PILOT}
    for cell, stages in (("C", ("stage0",)), ("B", ("stage0", "stage0b"))):
        dst = os.path.join(out, f"split-{cell}")
        if os.path.exists(dst):
            shutil.rmtree(dst)
        for st in stages:
            shutil.copytree(os.path.join(out, st), os.path.join(dst, st))
        os.makedirs(os.path.join(dst, "pilot"))
        for name in os.listdir(os.path.join(out, "pilot")):
            if name.endswith(".jsonl") and cell_of.get(name[:-6]) == cell:
                shutil.copy2(os.path.join(out, "pilot", name), os.path.join(dst, "pilot", name))
    do_combine(os.path.join(out, "split-C"), os.path.join(out, "split-B"), os.path.join(out, "combined"))


def do_status(out):
    for stage, tasks in (("stage0", entry_tasks("a3-entry", D.ENTRY_R, D.ENTRY_CHUNK) +
                          sample_tasks("a3-stage0", D.STAGE0, D.R)),
                         ("stage0b", entry_tasks("a3-stage0b", D.ENTRY_R, D.ENTRY_CHUNK, D.ENTRY0B) +
                          sample_tasks("a3-stage0b", D.STAGE0B, D.R)),
                         ("pilot", sample_tasks("a3-pilot", D.PILOT, D.R))):
        folder = os.path.join(out, stage)
        done = _load_done(folder) if os.path.isdir(folder) else set()
        n = sum(1 for t in tasks if (t["stream"], t["arm"]["name"], t["index"]) in done)
        print(f"{stage}: {n} of {len(tasks)} tasks done")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["stage0", "decide", "stage0b", "decide0b", "pilot", "summarize", "status",
                                       "smoke", "combine"])
    p.add_argument("--c-results", help="combine: cell C's results folder (stage 0 and cell C's pilot)")
    p.add_argument("--b-results", help="combine: cell B's restart results folder (stage 0b and cell B's pilot)")
    p.add_argument("--out", default=os.path.join(HERE, "results"))  # smoke: always pass a separate --out
    p.add_argument("--jobs", type=int, default=os.cpu_count())
    p.add_argument("--cells", default="CB", choices=["CB", "C", "B"],
                   help="pilot and summarize: the cells to run or summarize (cell B's restart passes B)")
    a = p.parse_args()
    out = os.path.abspath(a.out)
    if a.command == "smoke" and out == os.path.abspath(os.path.join(HERE, "results")):
        raise SystemExit("smoke must write to its own --out, never to the results folder")
    os.makedirs(out, exist_ok=True)
    if a.command == "status":
        return do_status(out)
    if a.command == "decide":
        return do_decide(out)
    if a.command == "decide0b":
        return do_decide0b(out)
    cells = tuple(a.cells)
    if a.command == "combine":
        if not (a.c_results and a.b_results) or out == os.path.abspath(os.path.join(HERE, "results")):
            raise SystemExit("combine needs --c-results, --b-results and its own --out")
        return do_combine(a.c_results, a.b_results, out)
    if a.command == "summarize":
        return do_summarize(out, cells=cells)
    commit = check_commit(a)
    if a.command == "stage0":
        do_stage0(out, a.jobs, commit)
    elif a.command == "stage0b":
        do_stage0b(out, a.jobs, commit)
    elif a.command == "pilot":
        do_pilot(out, a.jobs, commit, cells=cells)
    elif a.command == "smoke":
        if out == os.path.abspath(os.path.join(HERE, "results")):
            raise SystemExit("smoke must write to its own --out, never to the results folder")
        t0 = time.time()
        do_stage0(out, a.jobs, commit, stream="a3-smoke", s0_stream="a3-smoke", entry_total=6, chunk=3, count=1, R=5)
        do_decide(out, entry_total=6, count=1)
        do_stage0b(out, a.jobs, commit, stream="a3-smoke", entry_total=6, chunk=3, count=1, R=5)
        do_decide0b(out, entry_total=6, count=1)
        do_pilot(out, a.jobs, commit, stream="a3-smoke", count=1, R=5, ignore_decision=True)
        do_summarize(out, ignore_decision=True)
        _smoke_combine(out)
        print(f"[smoke] wall {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
