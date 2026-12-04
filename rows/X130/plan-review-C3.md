# X130 Part C plan review C3 (Opus, short check of the touched sections)

**Verdict: amend (two edits of a few lines each), then implement with no further review.**

- Plans commit read: `901e2935` (`plan-C.md` rev C3), with the diff from `ad0aa683`.
- Also read: `sources-C.md` sec. 8 and the `rows/X132/scope.md` note.
- Code: cleverly-tmle `ba0dfeb9`.
- Counts: 0 major, 2 minor, 2 nits. Both minors need only text changes.

## Status of re-review C2's findings

| finding | status |
| --- | --- |
| M-new-1, R-C11 on censored data | **fixed, and the planner's departure is right.** `known_censoring_nodes` are nodes "whose factor is the declared known retention probability" (`sequential.py:348-349`). At `:1659-1665` the declared `divided` retention goes into `censoring_observed` and the node joins `known_censoring_nodes`, but units are still censored there. The IPSI weight therefore still carries `1{C_t = 1}/omega_t` with a known `omega_t`, and `phi` still reads every `m_t` and `pi_hat` through `mbar_t`. My C2 exemption of known censoring was wrong. Restricting R-C11 to fits with no censored unit or competing event, read from `no_censoring_nodes` and its competing equivalent, is correct. The T1 cases (an uncensored witness; estimated and known censoring with nonzero drift; a mutation that drops the weight factor) can fail where they should |
| M-new-2, demotion of level gates | **fixed in kind:** no pilot demotion of any level gate, demotion kept for G10, and a pilot that drags a separation gate down is a stop rather than a demotion. G8 at 4,000 oracle data sets with a cap of 243 checks out: P(pass) is 0.9989 at 0.05 and 0.947 at 0.055, with power 0.86 at 0.065 and 0.99 at 0.07. **G4s's resolution should rise** (m-c3-1) |
| m-new-1, redraw cost | **fixed** with a sequential stop and a redraw-time warning. The claim "same flags as fixed `M`" needs a tie rule (m-c3-2) |
| exchangeability caveat, sources-C sec. 8 | **fixed.** Neither the fixed-`M` nor the sequential redraw p-value is called exact on a fitted mechanism. Exactness is claimed only for the oracle's fixed `g`, which validates the statistic, the redraws, the tie break and the stop. The level on shipped fits rests on measured rates. One wording nit (n-c3-1) |
| m-new-2, G3a and G4a | **fixed:** named reproducibility guards, and the docs quote measured rates with their intervals |
| m-new-3, separation pass probabilities | **fixed:** pilot posteriors for G2, G5, G7 and G9 |
| m-new-4, R-C11's form | **fixed:** `LearnerCheck(status="refused")` with the reason in `reading`, the existing form (`_learner_assessment.py:104`, `:822-830`, `:1546-1554`), with no raise and no reason code |
| n-new-1 to n-new-3 | **fixed** |
| X132 note | **fixed:** the sandwich reference inside Part C's family is stated, and the family size counts both kinds |

## Findings

### m-c3-1 (minor). G4s should read 4,000 data sets; its 1,000-data-set resolution is weaker than the cost justifies

At 1,000 data sets with a cap of 71, G4s has power 0.20 at a family level of 0.065 and 0.42 at
0.07. Its effective tolerance is about 0.07, coarser than G8's declared 0.06.

The cost is small:

- P-ok-SDR is about 0.1 s per fit at `T = 3`, so 4,000 data sets cost about 0.11 CPU-h.
- On P-ok-SDR-SL (2.3 s per fit, if C2's rule switches to it) 4,000 data sets cost about 2.6
  CPU-h.

On statistical merit over cost, the counts should rise.

**Fix:**

- G4s on 4,000 data sets with G8's cap of 243 of 4,000. That gives P(pass) 0.9989 at 0.05 and
  power 0.86 at 0.065, the same tolerance as G8.
- Budget: plus about 0.1 CPU-h, or plus about 2 CPU-h on the SL pipeline.
- **If C2's rule moves G4s to P-ok-SDR-SL**, the gate becomes a false-flag cap on an adaptive
  pipeline, whose correct rate is not the nominal 0.05. So the design test computes its pass
  probability from the pilot's Jeffreys posterior, as for G2, and the table says so. A failure
  there is a finding about the adaptive transform slopes, not a level defect.

### m-c3-2 (minor). "Sequential stopping gives exactly the fixed-`M` flags" is false under ties, as specified

**Failure.**

- **The stopping rule.** 2.4 stops a node at `h = 20` redraws with `S* >= S`, "ties broken by the
  same uniform `V`".
- **The fixed-`M` p-value.** It is `(1 + G + V E)/(M + 1)`, with `G` strict exceedances and `E`
  ties. The tie term is fractional, so a binary stopping count cannot reproduce it.
- **A node it gets wrong.** If ties count as exceedances for stopping, take a node with `G = 15`
  and `E = 5`. It stops at 20 "exceedances". Its fixed-`M` p-value, `(16 + 5V)/(M + 1)`, is at or
  below the Bonferroni threshold `20/(M + 1)` whenever `V <= 0.8`.
- **So ties break the claim.** The fixed-`M` test flags that node, and the sequential one stops
  it unflagged.
- **Ties do occur.** They happen with an indicator-only basis on discrete histories, which T5(a)
  includes.

**Fix:**

- **Stopping rule.** Stop on 20 **strict** exceedances, `#{S* > S} >= 20`. A stopped node then has
  fixed-`M` p-value at least `21/(M + 1)`, above the threshold, so the flags agree exactly whether
  or not there are ties.
- **Validity.** A flag's validity is that of the fixed-`M` test, which carries the `V` tie break.
  Ties enlarge only the stopped node's reported `20/L`, which is never a flag. Reporting
  `(20 + E_L)/L` for a stopped node with `E_L` ties is the conservative form (Fischer and
  Ramdas, Remark 1).
- **Tests.** Add a tie case to T5(i): an indicator-only basis, with flags agreeing on every seed.
  Add a mutation that stops on `>=` and disagrees on a constructed tie stream.

The threshold identity `0.05/k = 20/(M + 1)` holds because `M + 1 = 400k` for every `k >= 1`.

### Nits

- **n-c3-1.** "Parametric-bootstrap null" may read as a bootstrap that refits the mechanism on
  each redraw. The test holds `g_hat` fixed and only redraws the labels. Say "a plug-in redraw
  null from the fitted mechanism (no refit)" once in 2.4 and 6.2. That keeps clear why
  cross-fitted parametric fits read conservatively. A true parametric bootstrap would refit, and
  would largely remove that gap.
- **n-c3-2.** R-C11's condition reads `no_censoring_nodes`, which is per eligible sample. On a
  survival IPSI fit, units also leave the risk set through the outcome event. Confirm in the code
  step, with T1's uncensored survival case, that `phi` still telescopes to the outcome indicator
  there. Otherwise restrict R-C11 to end-of-study fits.

## Budget

About 50 CPU-h plus an 8 CPU-h pilot, plus under 0.7 CPU-h for M-new-2. m-c3-1 adds about 0.1
CPU-h, or about 2 CPU-h if G4s moves to the SL pipeline. Cloud placement on four shards stands.
