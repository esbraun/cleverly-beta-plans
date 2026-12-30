"""Run from either checkout. Use separate run IDs for fresh temporary directories."""
from pathlib import Path
import sys,os,re
out=Path(__file__).parent
cwd=Path.cwd()
import cleverly
assert Path(cleverly.__file__).resolve()==cwd/"src/cleverly/__init__.py"
print(cwd.name,"src/cleverly/__init__.py",flush=True)
what,run=sys.argv[1:3]
if what=="select":
    search=r"\b(ParameterEstimate|LTMLE|LongitudinalTMLE|median_derived|median_estimates|smooth_contrast|transform_estimate|PolicyRecord|_added|_hidden|carry_support|interval_reference|SimultaneousBands|BootstrapBand|_narrow_bands|_narrow_bootstrap_band|_with_support_of|with_target_check|_derived_support|as_reported|_one_reference_kind|_record_of|_with_fewest_rows_support|_policy_record|with_precedent_status|with_sparse_note|_support_of|_qualify_restricted|_draw_estimates|_targets|_band_support|_carry_support|_longitudinal_record|_input_records|_with_width|hazard_time_varying_multinode|LongitudinalTreatment|LongitudinalDesign|fit_ltmle|fit_longitudinal)\b|\.contrast\(|reviewed functions|REVIEWED_FUNCTIONS|\.longitudinal\("
    files=sorted(p.as_posix() for p in Path("tests").rglob("test_*.py") if p.name!="test_method_evidence.py" and ("memory" in p.name or re.search(search,p.read_text(encoding="utf8"))))
    (out/"selection.txt").write_text("\n".join(files)+"\n",newline="\n")
    print(len(files))
else:
    import pytest
    (out.parents[4]/"tmp"/run).mkdir(exist_ok=True)
    if what=="static":os.environ["CLEVERLY_TEST_TIER"]="static"
    paths={"static":["tests/unit","--ignore=tests/unit/test_method_evidence.py"],"extra":(out/"extra.txt").read_text().splitlines(),"selected":(out/"selection.txt").read_text().splitlines()}.get(what,sys.argv[3:])
    sys.exit(pytest.main(["-q","-n","4","--dist","loadgroup","--tb=short","--disable-warnings","-o","cache_dir="+str(out.parents[4]/"tmp"/run/"cache"),"--basetemp",str(out.parents[4]/"tmp"/run/"temp"),*paths]))
