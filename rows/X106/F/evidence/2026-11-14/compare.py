"""X106 part F paired comparison driver (plan section 0, plan.md 2.2).

Usage: python compare.py <label> <mode> <threshold> <case> <n> [plot_kwargs_json]
mode: "accept" (pilot of 5 ABAB pairs at the cell, n from the s_80 formula, acceptance on the
lower 95% bound of mean log(base/cand) of the construction stage) or "small" (10k
nonregression: upper 95% bound of mean log(cand/base) <= log(1.10) with a 0.05 s floor; RSS
incremental ratio <= 1.05 with a 20 MiB floor). Every subprocess record is appended to
records/<label>.jsonl; the verdict to verdicts.jsonl.
"""
import json, math, os, subprocess, sys
from pathlib import Path
from scipy import stats

HERE = Path(__file__).resolve().parent
PY = '/home/user/cleverly-tmle/.venv/bin/python'
ARMS = {'base': '/home/user/wt-x106f-base', 'cand': os.environ.get('CAND_WORKTREE', '/home/user/wt-x106f-cand')}
label, mode, threshold, case, n = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
kwargs = sys.argv[6] if len(sys.argv) > 6 else '{}'
(HERE / 'records').mkdir(exist_ok=True)
log = HERE / 'records' / f'{label}.jsonl'

def run(arm, phase, index):
    root = ARMS[arm]
    env = dict(os.environ, ARM_WORKTREE=root, PYTHONPATH=f'{root}/src:{root}', PYTHONDONTWRITEBYTECODE='1', MPLBACKEND='Agg')
    # The baseline has no display options: it is called with its defaults.
    options = '{}' if arm == 'base' else kwargs
    proc = subprocess.run([PY, str(HERE / 'probe.py'), case, n, options], env=env, capture_output=True, text=True, timeout=300, cwd=root)
    lines = [line for line in proc.stdout.splitlines() if line.startswith('{"export_settings"') or line.startswith('{"arm"') or '"status"' in line]
    record = json.loads(lines[-1]) if lines else {'status': 'no_record', 'stderr': proc.stderr[-2000:]}
    record.update(phase=phase, index=index, arm_name=arm, returncode=proc.returncode)
    with log.open('a') as handle:
        handle.write(json.dumps(record) + '\n')
    if record.get('status') != 'ok':
        raise SystemExit(f'{arm} {phase} {index}: {record.get("status")} {record.get("error") or record.get("reason") or record.get("stderr")}')
    expected = arm == 'cand'
    assert record['arm']['sentinel_max_points'] is expected, record['arm']
    m = record['measurements'][os.environ.get('COMPARE_STAGE', 'construction')]
    return m['seconds'], m['incremental_peak_rss_bytes']

def pairs(count, phase, start=0):
    out = []
    for i in range(start, start + count):
        order = ('base', 'cand') if i % 2 == 0 else ('cand', 'base')
        got = {arm: run(arm, phase, i) for arm in order}
        out.append((got['base'], got['cand']))
    return out

def mean_ci(values, upper):
    k = len(values); mean = sum(values) / k
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (k - 1))
    half = stats.t.ppf(0.975, k - 1) * sd / math.sqrt(k)
    return mean, sd, (mean + half if upper else mean - half)

def size(pilot_logs, limit_log):
    k = len(pilot_logs); mean = sum(pilot_logs) / k
    sd = math.sqrt(sum((v - mean) ** 2 for v in pilot_logs) / (k - 1))
    s80 = sd * math.sqrt((k - 1) / stats.chi2.ppf(0.20, k - 1))
    margin = (abs(mean) - abs(limit_log)) / 2 if mode == 'accept' else (abs(limit_log) - mean) / 2
    if margin <= 0:
        return None, s80, mean
    for m in range(7, 31):
        if stats.t.ppf(0.975, m - 1) * s80 / math.sqrt(m) <= margin:
            return m, s80, mean
    return 31, s80, mean

pilot = pairs(5, 'pilot')
if mode == 'accept':
    logs = [math.log(b[0] / c[0]) for b, c in pilot]
    need, s80, pilot_mean = size(logs, math.log(threshold))
else:
    logs = [math.log(c[0] / b[0]) for b, c in pilot]
    need, s80, pilot_mean = size(logs, math.log(1.10))
verdict = {'label': label, 'case': case, 'n': n, 'kwargs': kwargs, 'mode': mode, 'threshold': threshold,
           'pilot_mean_log': pilot_mean, 's80': s80, 'pairs_needed': need}
if need is None or need > 30:
    small_pass = None
    if mode == 'small':
        # within the absolute floor the ratio limit does not apply
        diffs = [c[0] - b[0] for b, c in pilot]
        if max(abs(d) for d in diffs) < 0.05:
            need = 7
    if need is None or need > 30:
        verdict['verdict'] = 'REVISE'
if 'verdict' not in verdict:
    main = pairs(need, 'acceptance', start=100)
    if mode == 'accept':
        logs = [math.log(b[0] / c[0]) for b, c in main]
        mean, sd, bound = mean_ci(logs, upper=False)
        verdict.update(mean_log=mean, sd=sd, lower95=bound, ratio=math.exp(mean), ratio_lower95=math.exp(bound),
                       time_pass=bool(bound >= math.log(threshold)))
    else:
        logs = [math.log(c[0] / b[0]) for b, c in main]
        mean, sd, bound = mean_ci(logs, upper=True)
        diff = sum(c[0] - b[0] for b, c in main) / len(main)
        verdict.update(mean_log=mean, upper95=bound, ratio_upper95=math.exp(bound), mean_seconds_diff=diff,
                       time_pass=bool(bound <= math.log(1.10) or diff < 0.05))
    rss = [(b[1], c[1]) for b, c in main]
    base_rss = sum(r[0] for r in rss) / len(rss); cand_rss = sum(r[1] for r in rss) / len(rss)
    verdict.update(base_incremental_rss_mib=base_rss / 2**20, cand_incremental_rss_mib=cand_rss / 2**20,
                   rss_pass=bool((cand_rss - base_rss) < 20 * 2**20 or cand_rss <= 1.05 * base_rss))
    verdict['verdict'] = 'READY' if verdict['time_pass'] and verdict['rss_pass'] else 'REVISE'
with (HERE / 'verdicts.jsonl').open('a') as handle:
    handle.write(json.dumps(verdict) + '\n')
print(json.dumps(verdict))
