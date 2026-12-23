**Verdict: amend then implement.** No blocker and no major finding. The edits below are to the plan text. None needs a
new design, but findings 1 to 3 must be in the plan before study D is declared.

# X321 plan review 2

Plans commit read: `7a8f1c09` (rev 2, against rev 1 at `6a414956`). Code: cleverly-tmle main `6a08da3d`.
Counts: 0 blocker, 0 major, 8 minor, 3 nit.

All 16 findings of review 1 are addressed in rev 2. Four of them leave a remainder (findings 1, 3, 4 and 5 here).
Commands ran in the cleverly-tmle checkout with one thread.

## Findings

### 1. Minor: the sentence on the object can still omit the width

Section 3, item 4 moves the width half of `cap_tilt` into `cap_width`. `cap_tilt` returns its input when the reading is not licensed
(`interp`, first lines of its body). After step 1 every `ovb_limit` row names .975 only, so at the default level `resolve` has
already withdrawn the license. A `cap_width` built the same way then changes nothing, and `limit_sentence` names the level and not the
width. The same happens on the robustness value, where the strength is the common fault. `causes` reaches the notes, but
`limit_reading.sentence`, `to_dict()`, `value["limit_sentence"]` and the "Evidence for ..." lines read the sentence. The first
acceptance criterion asks for the width on the object and in both summaries. (By reading.)

**Fix.** Say that when `causes` is not empty, `sentence` and `plain` are built from all causes, whichever check withdrew the license. The
pairs test reads `limit_sentence` as well as the notes.

### 2. Minor: the finite-sample reading of a red cell can never apply

Section 5 calls a red `default_level_coverage` cell finite-sample "only when its 99% interval contains .95". At 20,000 draws the
interval is about .008 wide. I checked every count from 17,000 to 19,999: none is red and has an interval that contains .95. So a
cell that truly covers .925 from a known bias (S7 upper has -.10 SD) is always called a "defect suspect". The effect on the
license is the same in both branches, so nothing is gamed, but a declared reading must be able to occur. `guide/studies.md`, "Red
cells", also needs the SE ratio, which this text leaves out.

**Fix.** Declare the outcome without the empty branch. For example: every red `default_level_coverage` cell is diagnosed; the rule names
.975 only; the page reports the cell's standardized bias and SE ratio and says whether they explain the coverage; no class of
red restores the license.

### 3. Minor: neither control has the level that was really confused

The fault of this row is a .975 limit read as a .95 one. The controls read .85 and .995. With the stored draws and the plan's
predictive method, a .975 limit passes the .95 gate with probability above .5 in 38 of 44 cells (median .82):

```
.975 limit under the .95 gate: cells passing with prob>.5: 38 of 44 median 0.8219 min 0.0443 joint 88 6.9e-16
.95 limit under the .975 gate: cells passing >.5 0 0.9585
paired .975-.95 min 0.01875 max 0.03325
```

If all cells read .975, the family as a whole still goes red, so a false license for every rule is not likely. But most single cells
would not show the fault, and licenses are given per rule.

**Fix.** Add a paired check that costs no draws: in each cell and strength, the share covered at .975 minus the share covered at .95 has a 99%
lower end above zero. Add a harness test that the limit stored under each level equals the package's call at that level, with a
mutation that passes .975 for .95. Keep both controls.

### 4. Minor: the row sentences and one test do not follow the dropped cells

- `intermediate`: the estimand kind is `ate` for both levels of Z, so without `cde_z1` the row still licenses the effect at z = 1 on any fit
  above the arm floor. No cited cell measures that now. The sentence (`interp`, `_SG_OVB_CELLS["O2"]`) says "a binary law with a binary
  intermediate Z", and the table in `validation-methods.md` says "the CDE at a level of a binary intermediate".
- `stratum`: the sentence says "in each of three strata".
- With both cells dropped by monkeypatch, `test_sensitivity_limit_coverage_registry.py` gives 1 failed, 32 passed. The failure is
  `test_a_fresh_study_fit_reads_its_own_evalue_row[E3]`, through the `rr[V=2]` branch of `_check_scope`.

**Fix.** Item 8 of section 3 also names these: "at level z = 0 of a binary intermediate" with a clause that the other level was not measured
above the arm floor, and "two strata". The docs table gets the same words. List the test edit, and make the dropped `rr[V=2]` the
witness that a sparse-arm fit stays descriptive.

### 5. Minor: the cost is still low, now by about 40%

The plan's 22 hours come from four bound calls per parameter. The design needs six: .95 and .975 at two strengths, and .85 and .995 at one.
The primary phase is left out too. Measured, 5 draws per S cell and 15 per O cell:

```
fit 1.42 truth 1.50 one bound pass 0.45; 4 calls 26.1 h, 6 calls 31.1 h at 20000; primary 4000 with 2 calls 4.2 h
O fit 0.18, one bound pass 0.12, 6 calls 4.9 h at 20000
```

That is about 40 CPU-hours, so at least 5 hours on two 4-core runners. The primary figure includes S5, which the plan leaves out, so it is
slightly high. **Fix.** Correct the budget and the wall time, or derive the extra limits from one call and check them against the
package's call. Do not cut draws.

### 6. Minor: ".95 is named exactly when study D is cited" is the wrong rule

Study D has two gated families. If a rule's .95 cells are red and its .975 cells pass, section 5 leaves the rule at .975. The row should
then still cite D's `upper_level_coverage` cells, because they are the evidence that ends the normal-limit caveat and measure
the default strength. The test in section 4 forbids that. **Fix.** The rule is by family: .95 is named exactly when every
`default_level_coverage` cell of the rule is cited and passed. State which sentence such a row prints.

### 7. Minor: the estimate cap is not among the causes

For learned-rule rows, `cap_by_estimate` withdraws the license when the estimate is experimental, but only from a licensed reading.
`LimitCauses` has levels, strength and width. So at an unmeasured level, or past the strength, the experimental label goes unnamed. A
user who fixes the level then meets a new reason. When it is the only cause, the short summary prints "No validation study licenses ... for
this kind of fit", which is false, since the cap acts only on a covered fit. **Fix.** Add a fourth cause, `estimate`, set for the
features that `cap_by_estimate` reads, and leave it out beside a `width` as `TiltCauses.between` does. Or say in the plan why it
stays out.

### 8. Minor: what counts as in scope for a refused limit is not defined

S5 at z = 0 refuses about 5% of its limits. The plan does not say whether such a draw is in the numerator or the denominator of the
in-scope share. If it counted as outside, 5.2% refusals plus a few percent below the event floor would leave the 99% lower end close to the
gate of .90. In my 60 draws one was refused, and all 60 readings were licensed. **Fix.** Define the share over reported limits, or over all
draws from the configuration alone, and use that definition in the joint probability.

### 9. Nit: the test edits from `studies` and the width rule are not listed

Twenty test modules read `row.study` (`grep -lE "row\.study|item\.study" tests/unit/*.py`), many by position: `study[1]` is the
size cell and `study[2]` the power cell. The plan names only "the registry tests". The width rule also breaks
`test_omitted_variable_part_g.py::TestTheLimitReading::test_a_registered_row_licenses_exactly_its_configuration`, whose small in-sample
fit is wide. It needs a narrower fit, not a weaker assertion. **Fix.** Name both in section 4 and in the PR body.

### 10. Nit: "all causes print" and the marginal rule disagree

Section 3, item 6 prints every cause. The text after the table drops the gamma note on a marginal grid at an unmeasured level. A gamma above
1.5 is still a second fault there. `msm_bound_limit` also has its own `limits_descriptive_gamma` note, which would stand beside the new
strength note. **Fix.** Say that the marginal helper prints the gamma note for gammas above the measured one, at any level, and
never the strength note.

### 11. Nit: the causes of a saved robustness value would be lost

`RobustnessValue.__reduce__` (`sensitivity/_objects.py`) lists each attribute by name. An attribute `causes` that is not added there disappears when
the value is pickled, and the saved report then prints the generic text. **Fix.** Name `__reduce__` in section 3, item 6, with a
pickle round trip in the tests.

## Judgment on the two decisions

- **The width on the plain bound and plain E-value: agree.** A reading that appears only for a wide or unread width is a warning and not a
  license, so it claims nothing for the narrow fits. The docstrings of `limit_licensed` should say that an absent value means "not
  assessed". I applied the rule by monkeypatch and ran 18 test files on the bounds and the E-value. It fired on the plain
  bound twice, both times on a wide label, never through an unreadable one, and broke only the test of finding 9.
- **The plain bound's level goes to X326: agree.** No row claims coverage there, so X321 has no wrong license to remove. A row would
  turn many fits descriptive that print no note today, and needs its own cells. X326's scope names the two studies, the .975 fault and the
  E-value. The docs sentence in section 7 keeps the gap visible until then.

## Checked and sound

| claim | result | how |
| --- | --- | --- |
| finding 1: the control at .85 | fixed: pass probability 1.000 in all 44 cells, largest stored coverage .8735 | ran `size.py` |
| the table of section 5 | reproduced: .983/.967/.993/.960 at 16,000 and .990/.979/.997/.976 at 20,000 | ran `size.py` |
| 44 gated ends, `cde_z1` left out | holds | ran `size.py` ("44 ends") |
| both controls fail the gates the plan names | holds: an upper end under .92 fails both gates, a lower end over .98 fails the first | arithmetic |
| finding 5: the .955 gate | fixed: no .95 limit passes it with probability above .5 | ran a check on the stored draws |
| one row per rule in the three instruments | holds: 13 `ovb_limit`, 2 `evalue_limit`, 2 `msm_bound_limit`, each once | counted in the registry |
| finding 4: strength, level and width together | fixed in the design, apart from finding 1 here | read |
| finding 6: the readers of `study` in `src` | complete: `__post_init__`, `_band_design`, `resolve` (two places), `check_scope_containment` (three places), all in `interp` | grep |
| `rr[V=2]` measured refused fits | holds: 148 of 150 draws are `sparse_arm_plugin` | ran E3 |
| the other E-value cells lie in their rows | `rr[V=0]` 144 of 150, `rr[V=1]` 143 of 150, E4 30 of 30 | ran E3 and E4 |
| S cells lie in their rows | S1 57 of 60, S2 57 of 60, S3 47 of 50, S5 60 of 60 at both levels, at strength .0305 | ran each cell; S4, S6 and S7 not run |
| dropping the two cells is not gaming | agree: the package refuses those fits, both stay published, and the claim shrinks for `stratum`. For `intermediate` see finding 4 | read |
| other readers of `cde_z1` and `rr[V=2]` | the other hits belong to other studies. `test_evalue_part_g`, `test_omitted_variable_part_g`, `test_reruns_pending`, `test_refutation_gate` and `test_sensitivity_limit_coverage_design` pass without the two cells | grep, and ran them |
| rows kept | 46 x 2 x 20,000 = 1.84 million, and 21 bytes each gives 39 MB; the largest replicate file is 77 MB | arithmetic, file listing |
| the primary phase | one end's center with both .975 limits, as `EndReading.interval`; the page says the far side is no output | read |
| red upper cells and empty rows | a rule can end with no level, the row is then deleted, and an empty set is refused | read |
| gates against the guide | no band is widened and no floor lowered. Draws can rise only before the declaration | read `guide/studies.md` |

Not checked: that the shared study harness accepts one row per draw with later expansion, and the size on disk. The plan's smoke
covers both.

## Remediation, plan rev 3

Every finding was accepted. The row [X326](../X326/scope.md) had the number X325 when this review was written.

| finding | what changed in [plan.md](plan.md) |
| --- | --- |
| 1 | Section 3, item 6: the sentence is built from all causes. Section 4 has the control |
| 2 | Section 5: the empty finite-sample branch is gone. Every red cell is a defect suspect, and its bias and SE ratio are reported |
| 3 | Section 5: a paired .975 minus .95 check in each cell, and a harness test with a mutation. Both controls stay |
| 4 | Section 3, item 8: both sentences follow the dropped cells. Section 4 lists the E3 test |
| 5 | Section 5: 40 CPU-hours, 5 to 6 hours on two runners |
| 6 | Section 4: the rule is by family |
| 7 | Section 3, item 6: a fourth cause, `estimate` |
| 8 | Section 5: the share is over reported limits |
| 9 to 11 | Sections 3 and 4: the test edits, the marginal gamma note and `__reduce__` |

No blocker or major finding was open, so the plan review is closed.
