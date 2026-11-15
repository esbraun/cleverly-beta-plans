"""Render latest attempt per configuration; raw earlier attempts remain in results.jsonl."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
latest={}
for line in (root/'results.jsonl').read_text().splitlines():
    row=json.loads(line)
    latest[(row['case'],row['n'])]=row
lines=['| Case | Subjects | Status | Operation seconds | Process seconds | Peak RSS MiB |',
       '| --- | ---: | --- | ---: | ---: | ---: |']
for (case,n),row in sorted(latest.items()):
    op=row.get('operation',{}).get('operation_s')
    status='allocation refusal before fit' if 'quadrature nodes need' in row.get('stderr_tail','') else row['status']
    lines.append(f"| {case} | {n:,} | {status} | {op:.3f} | {row['wall_process_s']:.3f} | {row['peak_rss_polled_mib']:.1f} |" if op is not None else f"| {case} | {n:,} | {status} | — | {row['wall_process_s']:.3f} | {row['peak_rss_polled_mib']:.1f} |")
(root/'measurements.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
