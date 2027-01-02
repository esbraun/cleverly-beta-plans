"""Bound the impact search to test code and retain the file list for continuation."""
import re
from pathlib import Path
direct=re.compile(r'\b(?:package_floor|over_package|moment_floor_keys|_judged|replacement_tables|RERUNS_PENDING|pending_limits|_reruns_pending|few_cluster_point_estimands|few_cluster_longitudinal_record|support_dispositions|red_cells|recorded_before|reruns_pending|docs_map)\b')
broad=re.compile(r'\b(?:support_for|SupportRow|SupportKey|_support|support_label|estimand_floor|CLUSTER_INTERVAL_FLOORS|LONGITUDINAL_ESTIMAND_FLOORS|POINT_ESTIMAND_FLOORS|memory_guard|reviewed_functions)\b')
for p in sorted(Path('tests/unit').rglob('test_*.py')):
    s=p.read_text()
    if direct.search(s): print('record or pending',p)
    elif broad.search(s) or 'memory_guard' in p.name: print('wider registry and guard',p)
