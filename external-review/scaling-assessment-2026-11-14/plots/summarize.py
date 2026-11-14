import pathlib,json
root=pathlib.Path(__file__).resolve().parent
rows=[json.loads(x) for x in (root/'results.jsonl').read_text().splitlines()]
lines=['# Plot benchmark measurements','', 'Exploratory single runs. Times in seconds; RSS is absolute MiB, not allocation above the fit.','Fresh subprocess, one BLAS thread;180s wall/4096MiB RSS guard. Stage RSS is sampled every5ms, whole-process outer RSS every25ms; kernel ru_maxrss is also in raw JSON.','Construction includes any internal layout/draw-without-rendering. Actual Agg canvas.draw() is timed separately after construction. PNG/SVG saves include their own render/layout; in-memory output bytes retained in raw results. Imports are excluded from the stage table.','', '| Case | n (or fixture label) | Setup incl fit | Fit only | Summary prep | Construct | Agg draw | PNG save | SVG save | Process peak MiB | PNG KiB | SVG KiB | Status |','| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |']
for r in rows:
 if r['case']=='auc_compare':continue
 m=r.get('measurements',{}); val=lambda key:f"{m[key]['seconds']:.3f}" if key in m else '—'
 prep=sum(v['seconds'] for k,v in m.items() if k in ('summary_preparation','sensitivity_preparation'))
 peak=r.get('process_peak_rss_kib',r.get('outer_peak_rss_bytes',0)/1024)/1024
 lines.append(f"|{r['case']}|{r['n']:,}|{val('fixture_total')}|{val('estimation')}|{prep:.3f}|{val('construction')}|{val('canvas_draw')}|{val('save_png')}|{val('save_svg')}|{peak:.1f}|{r.get('png_bytes',0)/1024:.1f}|{r.get('svg_bytes',0)/1024:.1f}|{r['status']}|")
for r in rows:
 if r['case']=='auc_compare':
  lines.extend(['','## Existing-library AUC candidate','','Single observations in one process; order and equivalence fixtures in raw JSON. Not plot timings.','','| Distribution | Implementation | Seconds | AUC |','| --- | --- | ---: | ---: |'])
  for item in r.get('candidates',[]):lines.append(f"|{item['distribution']}|{item['implementation']}|{item['seconds']:.3f}|{item['value']:.12f}|")
(root/'measurements.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
