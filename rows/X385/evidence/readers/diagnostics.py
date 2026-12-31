"""Witness the explicit diagnostic sites with finite retained limits and a small p-value."""
from pathlib import Path
from types import SimpleNamespace as Record
from unittest.mock import patch

import cleverly
from tests.studies import adaptive_iptw_properties as adaptive
from tests.studies import adaptive_iptw_repeats as repeats
from tests.studies import canonical_adaptive_iptw as original
from tests.studies import fold_evaluated_strata_properties as sparse
from tests.studies.evidence.properties import replicate_row

assert Path(cleverly.__file__).is_relative_to(Path.cwd() / "src")


def held(point, status):
    return Record(psi=point, inference=status, plugin_std_error=0.1,
                  plugin_interval=(point-0.2, point+0.2), _plugin_pvalue=lambda:0.001)


def ordinary(**args):
    return replicate_row(**dict(args, diagnostic=False))


def check(module, label, read):
    rows = read()
    assert rows and all(r["covered"] == r["rejected"] == 1 for r in rows)
    with patch.object(module, "replicate_row", ordinary):
        changed = read()
    assert len(changed) == len(rows)
    assert all(r["covered"] == r["rejected"] == 0 for r in changed)
    print(label, len(rows), "diagnostic hits and rejections, zero without the explicit argument")


for study in (original, repeats):
    reader = next(r for r in study.READERS if r.family == "spread")
    value = held(0.5, "constant_node_plugin")
    check(adaptive, study.STUDY.slug, lambda: [
        adaptive._estimate_row(reader, {reader.key:value}, {reader.key:value.psi},
                               replicate=0, n=1000, requested=2)
    ])

law = sparse.law
frame = law.draw(law.SPARSE, 1000, 741)
values = {key:held(truth, "constant_arm_cell_plugin") for key,truth in law.truths(law.SPARSE).items()}
fit = Record(result=Record(estimates=values), warnings=0)
paired = Record(declared=fit, stacked=fit)
check(sparse, sparse.STUDY.slug, lambda: sparse.sparse_rows(paired,frame,(0,1000,2)))
