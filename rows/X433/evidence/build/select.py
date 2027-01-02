from pathlib import Path
import re,json
root=Path(__file__).parent
files=sorted([p for d in ("unit","e2e") for p in (Path("tests")/d).rglob("test_*.py")])
specific=r"observed_variance|_with_arm_components|_PolicyInterval|targeted_tilt_estimates|_empty_squared|_ratio_reach|_cluster_noise|_ratio_inputs|_risk_moves|_moved_means|reviewed functions|reviewed sites"
dur=json.loads(Path('tests/ci-durations.json').read_text())['units']
sets={'selected':[],'others':[],'near':[]}
for p in files:
    s=p.read_text()
    direct=re.search(specific,s,re.I) or re.search("point_memory_guard|baseline_memory_guard|ctmle_search_memory|attributable|test_x(399|428|433)_design|test_recorded_before|test_test_tiers|test_study_provenance|test_x424_design|test_tilted_attributable|test_missingness_tilt_targeted|test_policy_ratio_interval|test_point.*memory|test_inference_status_registry|test_cluster_centring_sites",p.stem)
    near=re.search(r'\battributable\b|\bpar\b|\bpaf\b',s,re.I)
    if not (direct or near or re.search(r"\b(?:TMLE|CTMLE|DRTMLE|tmle|missingness_tilt)\b",s)):continue
    key='selected' if direct else 'near' if near else 'others'
    sets[key].append(str(p))
    if key!='others':
        print(key,p.name,round(sum(v for k,v in dur.items() if k.startswith(str(p)+'::'))))
for key,v in sets.items():
    print(key,len(v))
    (root/f'{key}.txt').write_text('\n'.join(v)+'\n')
