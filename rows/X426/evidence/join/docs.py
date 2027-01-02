from pathlib import Path
docs=Path('tmle/docs')
def change(f,old,new):
    p=docs/f
    t=p.read_text()
    assert t.count(old)==1
    p.write_text(t.replace(old,new))
anchor='For binary outcomes, [missingness tilts]'
change('development/releases.md',anchor,'''With binary outcomes and missing responses, TMLE now allows for sampling
error beyond the possible change in a mean or difference when nobody in a
group responds. Point estimates stay the same.

'''+anchor)
change('technical-reference/evidence.md','''Two of the 16 proposed groups compare coverage of the risk difference
with and without sampling noise beyond an empty group's endpoint. The
`tests/studies/mar_hidden.md` coverage criteria await a reviewed run.''','''Two of the 16 groups in `tests/studies/mar_hidden.md` compare coverage of the
risk difference with and without sampling noise beyond an empty group's
endpoint. The study rows have yet to be added to this repository.''')
change('technical-reference/inference.md','''boundary nodes and keep the larger of this allowance and the existing one.''','''boundary nodes and keep the larger of this allowance and the existing one.
The [constant-level check](#a-difference-with-a-constant-treatment-level)
runs first. If it restores a difference or ratio, the missing-outcome
allowance can widen that interval. It cannot restore a withheld interval.''')
change('technical-reference/method-evidence/ctmle-derivative.md',
       '**Recorded before** X426. The new allowance can widen binary mean, difference and ratio intervals with missing outcomes.',
       '''**Recorded before** X426 and X427. The missing-outcome allowance can widen
intervals for binary means, differences and ratios. The [ordinary TMLE
comparison](#the-ordinary-tmle-on-the-same-fit) also predates the retargeting correction.''')
change('technical-reference/method-evidence/ctmle-derivative.md',
       '**Recorded before** X427. The ordinary TMLE comparison used `TMLE.retarget` before it',
       'The ordinary TMLE comparison used `TMLE.retarget` before X427, when it had not yet')
ledger=Path('tmle/tests/canonical/recorded-before.md')
ledger.write_text(ledger.read_text().replace('X427 applies arm leverage to a single retargeted split and X426','X427 applies arm leverage to a single retargeted split. X426 accounts for missing binary outcomes.'))
