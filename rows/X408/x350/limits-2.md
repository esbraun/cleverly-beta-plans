# X350: the second and last test, written before any of its draws

2026-12-30. The first test missed its limit B1. That stays on record as a miss ([limits.md](limits.md), [stopped.md](stopped.md)). I found the reason only afterwards, so an independent reader judges this page **before** the test runs. The coordinator allowed this rerun; Eric can still stop it. The rule and the prototype (`probes/prototype.patch` in the X350 commit) have not changed since the first test.

**Questions to the reader**

1. Is the old B1 wrong for a reason that has nothing to do with the repair?
2. Is the new B1 strict enough to catch a real change? You may set a stricter one.

If you disagree on either, the row closes with a documented limit.

## Why the old limit was wrong

It asked that two runs of the hazard fit, on main and on the prototype, agree to 1e-9. Main does not agree with itself to 1e-9. On 200 new random samples (seeds 77000 to 77003, three runs of main, spread.out (`probes/spread.out` in the X350 commit)):

- two runs differ by more than 1e-9 standard errors in 17 to 24 of the 200 samples, by up to .0036;
- where two runs agree, a third departs in 3 of 176, 3 of 176 and 10 of 183;
- most of these fits did not converge and are full and weighted. One converged, was not full and had no weights, so my first account ("full and weighted") was too narrow. The cause inside the walk is not established.

Over 200 samples the iterated mean repeats itself exactly.

## The new B1

| limit | must hold |
| --- | --- |
| B1a | In every fit of both models, **the same fitted object** with and without the record gives bit-identical estimates, variances and curves, and for reported estimates the same status, label and degrees of freedom. The same for four functions of the risks and the restricted mean, whose status alone may differ. Tolerance 0 |
| B1b | Between main and the prototype no reported estimate changes its status or label, in any fit |
| B1c | Iterated mean: the largest gap between main and the prototype is at most 1e-12 standard errors |
| B1d | Hazard: the largest gap is at most .02 standard errors (main against itself so far: .0085) |
| B1e | Hazard: among the fits in which two runs of main agree within 1e-9, the prototype departs by more than 1e-9 in at most 10% (main's third run: 2% to 5%) |

B1a is the strict one: it has no run-to-run noise, and it covers the only step at which the prototype touches an estimate. B1c to B1e guard the fit itself, which the patch does not edit.

**Deliberate faults** (controls.out (`probes/controls.out` in the X350 commit), seeds 77011 and 77012):

| fault | caught by |
| --- | --- |
| the record step multiplies a variance by 1 + 1e-12 | B1a, in 73 of 100 and 17 of 30 fits (the full ones) |
| the hazard fit stops at a tolerance of 1e-8 or 1e-6 in place of 1e-10 | B1e, 16 and 17 of 27 fits |
| the same in the iterated mean | nothing, and nothing moved: these fits solve exactly |
| none (the prototype itself) | nothing: 0 fits by B1a, 1 of 27 by B1e |

**What B1 cannot catch:** a change of the hazard fit below .02 standard errors that touches fewer than about one fit in ten.

## The other six limits: unchanged

A1, A2, A3, B2, B3 and B4 as in [limits.md](limits.md). One change of wording: the numbers of B2 are judged by B1a, because the old comparison across two runs has the same flaw as B1. The statuses of B2 are compared across the runs as before, with no exception.

## The rerun

final2.sh (`probes/final2.sh` in the X350 commit), once, seed **20270101**: 24 cells of 2,000 full samples, 400 fits by the iterated mean and 60 by the hazard model, with a second run of main on the same samples. All seven limits are judged again. The rows are kept.

**Any miss closes the row** with a documented limit, however small it is and whatever its reason. There is no third test. A crash of a script is repaired and the same seeds run again.
