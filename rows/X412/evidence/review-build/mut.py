import subprocess,sys
F="src/cleverly/validation/interval_check.py"; o=open("/tmp/rv/orig.py").read()
M={
"att_group_weights":("moves = [_group(data, a, g[:, a], m[:, a], weights) for a in arms]","moves = [_group(data, a, g[:, a], m[:, a], np.ones(len(g))) for a in arms]"),
"swap_low_high":('if high < world.truth:\n        return "too_low"\n    if low > world.truth:\n        return "too_high"','if high < world.truth:\n        return "too_high"\n    if low > world.truth:\n        return "too_low"'),
"rare_is_cases":("rare = np.minimum(cases, total(p * (1 - risk)))","rare = cases"),
"declared_key_dropped":("keys = np.column_stack((keys, g))","pass"),
"larger_set_on_tie":("best = int(np.argmax(change / np.sqrt(1 + rare)))","s_ = change / np.sqrt(1 + rare); best = int(np.flatnonzero(s_ == s_.max())[-1])"),
"only_up_scored":("change = np.maximum(down * total(weights * risk), up * total(weights * (1 - risk)))","change = up * total(weights * (1 - risk))"),
"bootstrap_kept":("    engine.n_bootstrap = 0\n",""),
"same_draw_seeds":("tasks = [(engine, result.data, name, g, world, s) for s in seeds]","tasks = [(engine, result.data, name, g, world, seeds[0]) for s in seeds]"),
"atc_weight_as_att":('"value" if stem == "att" else "reference" if stem == "atc" else "all"','"value" if stem in ("att","atc") else "all"'),
"split_ties":("ends = np.r_[np.flatnonzero(np.diff(p[order])), len(p) - 1]","ends = np.arange(len(p))"),
"limits_90":("0.025, np.maximum(events, 1)","0.05, np.maximum(events, 1)"),
}
sel=sys.argv[1:] or M
try:
    for k in sel:
        a,b=M[k]; assert o.count(a)==1,(k,o.count(a))
        open(F,"w").write(o.replace(a,b))
        r=subprocess.run(['python','-m','pytest','-q','-x','--disable-warnings','--tb=no','-rf','tests/unit/test_interval_check.py','-k','not test_sweep','-p','no:cacheprovider'],capture_output=True,text=True)
        print(k,"SURVIVED" if r.returncode==0 else "caught",r.stdout.strip().splitlines()[-3:],flush=True)
finally: open(F,"w").write(o)
