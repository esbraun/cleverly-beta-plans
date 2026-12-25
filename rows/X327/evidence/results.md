# X327 measurements

2026-12-25, cleverly-tmle `36e56a91`, scikit-learn 1.9.1, Linux, 4 processes. Seeds are in the scripts. No draw here enters a study.

**Run a script** from this folder with `PYTHONPATH=<cleverly-tmle checkout>`. `run.py`, `run2.py`, `run3.py` and `check.py` take a JSON file with one block of [cells.json](cells.json) and a number of draws.

| script | what it does |
| --- | --- |
| `laws.py` | the two-node laws: 2,000 rows, a fixed number K of rows at the rare level of A2 where A1 = 1 |
| `proto.py`, `proto2.py` | the new rule on a real fit: the two forms of the root, the deciding df, the silent share |
| `run.py` (`c2`), `run2.py` (`h1`), `run3.py` (`r1`, `r2`), `run4.py` | interval coverage |
| `check.py` (`k1`, `k2`) | size of the model check |
| `exact.py` | expected corrected variance over the truth |
| `equal.py` | how far standard errors and widths move |
| `zero_rows.py` | rounding-level rows |
| `pass.py` | pass probabilities of the coverage gates |

"SE ratio" is the root mean square SE over the SD of the estimate. `d` is the median deciding df. "Today" is main.

## Interval, first pass (`c2`)

Up to 4,000 draws a cell; the modifier coefficient.

| cell | returned | coverage today | new root and d | SE ratio today, new |
| --- | --- | --- | --- | --- |
| Gaussian, K = 8 | 2,258 | .957 | .964 | 1.007, 1.007 |
| Gaussian, K = 16 | 3,637 | .957 | .957 | .994, .994 |
| binary, risk about .7, K = 8 (7.5% silent) | 2,258 | .915 | .915 | .973, .973 |
| binary, risk about .7, K = 12 (2.2% silent) | 3,150 | .952 | .956 | 1.002, 1.002 |
| binary, K = 30 | 3,982 | .954 | .954 | 1.028, 1.028 |
| risk about .1, K = 12 (18.2% silent) | 3,145 | .816 | .817 | .994, .994 |
| the same, silent fits left out | 2,573 | .997 | .998 | 1.275, 1.276 |
| risk about .1, K = 30 (1.2% silent) | 3,976 | .948 | .948 | 1.019, 1.019 |
| Gaussian, weights log SD .5, K = 12 | 3,127 | .950 | .969 | .982, .994 |
| Gaussian, weights log SD 1, K = 14 | 2,946 | .930 | .975 | .930, .965 |
| Gaussian, weights log SD 1, K = 30 | 3,930 | .949 | .973 | .978, 1.008 |
| binary, weights log SD 1, K = 20 | 3,684 | .890 | .943 | .946, .980 |
| centred exponential noise, K = 12 | 3,083 | .933 | .934 | 1.000, 1.000 |

## Withholding (`h1`)

1,500 draws a cell. "Kept" fits have a silent share of at most 1%.

| cell | target | withheld | today, all | today, on the withheld | kept, new | interval at the true SD |
| --- | --- | --- | --- | --- | --- | --- |
| rare treated level, K = 12 | modifier | .183 | .814 | .000 | .997 | .956 |
| | first | 0 (share above 0 in .183) | .943 | | .943 | .945 |
| rare reference level, K = 12 | first | .327 | .672 | .000 | .998 | .941 |
| | modifier | .327 | .676 | .012 | .998 | .950 |
| | second | 0 (share above 0 in .327) | .957 | | .957 | .956 |
| risk about .03, K = 40 | modifier | .063 | .933 | .000 | .996 | .954 |
| risk about .01, K = 150 | first | .186 | .899 | .467 | .998 | .951 |
| | modifier | .186 | .933 | .688 | .988 | .952 |
| | contrast | .186 | .962 | .928 | .969 | .951 |
| weights log SD 1, risk about .2, K = 20 | modifier | .005 | .859 | .000 | .905 | .957 |
| weights log SD 1, risk about .4, K = 20 | first | 0 | .906 | | .962 | .961 |
| weights log SD .75, K = 40 | modifier | 0 | .930 | | .945 | .949 |

## Which reference (`r1`, `r2`)

`r1`: 1,200 draws a cell, coverage under today's rule, the new root alone, and the new root with d. Two targets give a range.

| cell | today | root | root and d |
| --- | --- | --- | --- |
| Gaussian, K = 6 | .940 | .940 | .952 |
| Gaussian, K = 9 | .959 | .959 | .960 |
| exponential noise, K = 8 | .921 | .921 | .927 |
| weights log SD .5, K = 8 | .939 | .941 | .960 |
| weights log SD .5, K = 16 | .962 | .963 | .968 to .973 |
| weights log SD 1, K = 20 | .929 to .939 | .935 | .978 |
| binary, weights log SD .5, K = 12 | .929 | .929 | .950 |
| binary, weights log SD 1, K = 20 | .911 | .917 | .960 |

`r2`: 1,500 draws a cell.

| cell | target | d | SE ratio today, new | today | root | root and d | root and max(d, 5) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| binary, reference rare, K = 20 | first | 21.2 | .961, .961 | .937 | .937 | .937 | .937 |
| | modifier | 23.3 | .967, .967 | .943 | .943 | .944 | .944 |
| binary, treated rare, K = 20 | modifier | 23.3 | 1.001, 1.001 | .952 | .952 | .952 | .952 |
| | contrast | 21.2 | .990, .990 | .945 | .945 | .947 | .947 |
| binary, weights log SD 1, treated rare, K = 30 | modifier | 7.1 | .973, 1.003 | .913 | .914 | .950 | .942 |
| | contrast | 5.8 | .980, 1.013 | .901 | .902 | .940 | .930 |
| the same, reference rare | first | 5.8 | .939, .971 | .910 | .921 | .964 | .947 |
| | modifier | 6.9 | .948, .978 | .908 | .912 | .952 | .943 |

## The study's own laws (`run4.py`)

| law | returned | target | d | SE ratio today, new | today | new |
| --- | --- | --- | --- | --- | --- | --- |
| `rare0` | 3,000 | first | 5.4 | 1.001, 1.001 | .9473 | .9583 |
| `rare0` | 3,000 | modifier | 5.4 | 1.003, 1.003 | .9497 | .9600 |
| `rare1` | 1,982 | modifier | 5.4 | 1.000, 1.000 | .9521 | .9571 |
| `rare1` | 1,982 | contrast | 5.4 | .994, .994 | .9465 | .9576 |
| `r04b` | 2,999 | first | 5.4 | .985, .985 | .9463 | .9567 |
| `r04b` | 2,999 | modifier | 5.5 | .987, .987 | .9440 | .9560 |
| binary, reference rare, K = 30 | 6,000 | first | 34.0 | 1.007, 1.007 | .9480 | .9507 |
| binary, reference rare, K = 30 | 6,000 | modifier | 38.8 | 1.010, 1.010 | .9458 | .9458 |
| binary, treated rare, K = 30 | 5,967 | modifier | 38.8 | 1.005, 1.005 | .9475 | .9475 |
| binary, treated rare, K = 30 | 5,967 | contrast | 34.0 | 1.010, 1.010 | .9511 | .9521 |
| binary, weights log SD .5, K = 50 | 6,000 | first | 28.3 | .998, 1.001 | .9442 | .9500 |
| binary, weights log SD .5, K = 50 | 6,000 | modifier | 35.1 | 1.003, 1.006 | .9463 | .9503 |
| Gaussian, weights log SD 1, K = 12 | 2,402 | first | 3.7 | .969, 1.003 | .9346 | .9767 |
| Gaussian, weights log SD 1, K = 12 | 2,402 | modifier | 3.7 | .983, 1.017 | .9409 | .9792 |
| Gaussian, weights log SD 1, K = 12 | 2,402 | contrast | 53.7 | 1.005, 1.008 | .9588 | .9609 |

## Exactness (`exact.py`)

Expected corrected variance over the truth, for the thin coefficient of one fitted design with K = 12.

| weights | none | today | new |
| --- | --- | --- | --- |
| none | .922 | 1.000 | 1.000 |
| log SD .75 | .710 | .884 | 1.000 |

## Size of the change (`equal.py`)

40 fits a law, new over today.

| law | SE, largest relative change | width, median and largest ratio |
| --- | --- | --- |
| `rare0` | 4.1e-4 | 1.03, 1.10 |
| `r04b` | 6.2e-4 | 1.04, 1.11 |
| dense | 2.7e-5 | 1.000, 1.000 |
| binary, K = 30 | 3.1e-3 | 1.02, 1.02 |
| weights log SD .75, K = 12 | .10 | 1.14, 2.26 |

## Rounding (`zero_rows.py`)

One estimate of `structural-nested-mean`, three row orders inside `GLM.fit`. Between 145 and 575 rows are at most 1.6e-16 of the largest term and not 0.

| curve | df today, by row order | df with the threshold, every order |
| --- | --- | --- |
| first | 974.4, 1042.9, 1036.6 | 1098.3 |
| second | 651.5, 683.6, 651.9 | 732.7 |

## Model check (`k1`, `k2`)

`k1` draws 1,000 samples a cell, `k2` 2,500. Rejection rate of a true null at 5%. "No answer" counts fits with ν at most q − 1 or an input whose status supplies no inference.

| cell | contrasts q | no answer | shipped (Hotelling) | chi-square | median ν |
| --- | --- | --- | --- | --- | --- |
| dense, n = 500 | 3 | 0 | .037 | .056 | 53.8 |
| dense, n = 500 | 7 | 24 | .036 | .117 | 32.7 |
| dense, n = 2,000 | 7 | 3 | .042 | .074 | 92.5 |
| 60 clusters | 7 | 6 | .028 | .146 | 27.3 |
| 100 clusters | 7 | 20 | .021 | .128 | 30.5 |
| 45 clusters | 3 | 0 | .041 | .066 | 30.5 |
| thin, n = 1,000 | 3 | 0 | .044 | .086 | 25.4 |
| thin, n = 1,000 | 7 | 308 | .023 | .246 | 16.1 |
| thin, n = 2,000 | 7 | 162 | .014 | .125 | 21.5 |
| thin, 100 clusters | 3 | 0 | .046 | .097 | 22.6 |
| binary, n = 1,000 (`k1`, `k2`) | 7 | 0 | .068, .063 | .084, .081 | 214 |
| binary, n = 4,000 (`k2`) | 7 | 0 | .055 | .056 | 1,194 |
| binary, n = 1,000 (`k2`) | 3 | 0 | .040 | .042 | 512 |
| binary, thin, n = 2,000 | 7 | 284 | .039 | .145 | 32.2 |
| cross-fitted comparison, n = 1,000 | 7 | 19 | .019 | .052 | 42.4 |
| cross-fitted comparison, thin | 7 | 732 | .000 | .090 | 12.0 |
