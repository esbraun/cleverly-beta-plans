from pathlib import Path
OLD = "The split reads none of the data, so trying fold counts or seeds until one fits"
NEW = "The split reads no treatment, outcome or covariate, so trying fold counts or seeds until one fits"
p = Path("src/cleverly/longitudinal/sequential.py")
s = p.read_text(encoding="utf-8")
old_block = '''#: What a refusal about one outer training fold may offer.  The split is drawn from the
#: seed alone and reads no treatment, outcome or covariate, so a fold count or a seed
#: found by trying them until one fits would choose the partition by the values it must
#: not read.  ``n_folds=1`` is the in-sample fit, which draws no split at all.
_CROSS_FIT_NODE_REMEDY = (
    "The split reads none of the data, so trying fold counts or seeds until one fits "
    "would choose the partition by the values it must not read. Fit in sample "'''
new_block = '''#: What a refusal about one outer training fold may offer.  The split is drawn from the
#: seed and, with ``id=``, the cluster labels, and reads no treatment, outcome or
#: covariate, so a fold count or a seed found by trying them until one fits would choose
#: the partition by the values it must not read.  ``n_folds=1`` is the in-sample fit,
#: which draws no split at all.
_CROSS_FIT_NODE_REMEDY = (
    "The split reads no treatment, outcome or covariate, so trying fold counts or seeds "
    "until one fits would choose the partition by the values it must not read. Fit in sample "'''
assert s.count(old_block) == 1
s = s.replace(old_block, new_block)
p.write_text(s, encoding="utf-8", newline="\n")
