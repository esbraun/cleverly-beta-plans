# Environment for section 1 and step 0

- Machine: cloud container, 4 cores (Intel(R) Xeon(R) Processor @ 2.10GHz), 15 GB.
- Python 3.13.18; numpy 2.5.3; scipy 1.18.1; BLAS: scipy-openblas.
- cleverly-tmle main `f1be1d38`; thread variables unset (BLAS default threads).
- Section 1 table: `python probe.py <n> 3 fit`, one run per row, wall time and the process's maximum resident set size; 400,000 rows was killed by the kernel past 14 GB. Raw stdout was not kept, so the table is the record of those runs.
- Step 0: `python -m cProfile -o prof100.out probe.py 100000 3 fit`; sorted text in `profile-100k-x3.txt` (and 30,000 rows in `profile-30k-x3.txt`).
