"""X106 part F display cells: each (arm, case, n, kwargs) run twice; counts and bytes must agree.

Usage: python display.py  (cells below). Appends to records/display.jsonl and display.jsonl.
"""
import json, os, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
PY = '/home/user/cleverly-tmle/.venv/bin/python'
ARMS = {'base': '/home/user/wt-x106f-base', 'cand': '/home/user/wt-x106f-cand'}
CELLS = [
    ('influence', 1000000, [{}, {'max_points': 2000}, {'_rasterize': True}], ('base', 'cand')),
    ('influence_clustered', 1000000, [{}, {'max_points': 2000}, {'_rasterize': True}], ('base', 'cand')),
    ('curve_effect', 100000, [{}, {'max_rug_points': 2000}, {'max_rug_points': 0}], ('base', 'cand')),
    ('curve_effect', 300000, [{}, {'max_rug_points': 2000}], ('base', 'cand')),
    ('curve_effect_ep', 1000000, [{}, {'max_rug_points': 2000}, {'max_rug_points': 0}], ('base', 'cand')),
    ('zipper_large', 1000, [{}, {'max_intervals': 500}], ('base', 'cand')),
    ('zipper_large', 10000, [{}, {'max_intervals': 500}], ('base', 'cand')),
    ('zipper_large', 100000, [{}, {'max_intervals': 500}], ('base', 'cand')),
]
(HERE / 'records').mkdir(exist_ok=True)
for case, n, options, arms in CELLS:
    for kwargs in options:
        for arm in arms:
            if arm == 'base' and any(k in kwargs for k in ('max_points', 'max_rug_points', 'max_intervals')):
                continue
            root = ARMS[arm]
            env = dict(os.environ, ARM_WORKTREE=root, PYTHONPATH=f'{root}/src:{root}', PYTHONDONTWRITEBYTECODE='1', MPLBACKEND='Agg')
            seen = []
            for repeat in (1, 2):
                proc = subprocess.run([PY, str(HERE / 'probe.py'), case, str(n), json.dumps(kwargs)], env=env, capture_output=True, text=True, timeout=900, cwd=root)
                lines = [l for l in proc.stdout.splitlines() if '"status"' in l]
                record = json.loads(lines[-1]) if lines else {'status': 'no_record', 'stderr': proc.stderr[-2000:]}
                record.update(arm_name=arm, repeat=repeat, returncode=proc.returncode)
                with (HERE / 'records' / 'display.jsonl').open('a') as h:
                    h.write(json.dumps(record) + '\n')
                seen.append(record)
            a, b = seen
            keys = ('artists', 'svg_bytes', 'pdf_bytes', 'png_bytes', 'svg_sha256', 'pdf_sha256', 'png_sha256')
            summary = {'case': case, 'n': n, 'kwargs': kwargs, 'arm': arm, 'status': [a.get('status'), b.get('status')],
                       'deterministic': all(a.get(k) == b.get(k) for k in keys),
                       **{k: a.get(k) for k in ('artists', 'svg_bytes', 'pdf_bytes', 'png_bytes')},
                       'construction_s': [r.get('measurements', {}).get('construction', {}).get('seconds') for r in seen],
                       'draw_s': [r.get('measurements', {}).get('canvas_draw', {}).get('seconds') for r in seen],
                       'save_svg_s': [r.get('measurements', {}).get('save_svg', {}).get('seconds') for r in seen],
                       'save_pdf_s': [r.get('measurements', {}).get('save_pdf', {}).get('seconds') for r in seen],
                       'notes_tail': (a.get('notes') or [])[-2:]}
            with (HERE / 'display.jsonl').open('a') as h:
                h.write(json.dumps(summary) + '\n')
            print(json.dumps({k: summary[k] for k in ('case', 'n', 'kwargs', 'arm', 'status', 'deterministic', 'artists', 'svg_bytes', 'pdf_bytes')}), flush=True)
