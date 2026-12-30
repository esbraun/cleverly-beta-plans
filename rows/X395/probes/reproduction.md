# Reproduction on fcae02df915bfdb07c1e94d8c87d6d709453331f

Run reproduce.py with tmle/src and tmle first on PYTHONPATH, one numerical thread.
First 1,000 seeds of set c, law 0. Truth .959596. Of 993 shown supported
intervals, 70 lie above it and 8 below (.92145 coverage). Two shown experimental
intervals both miss above and 5 supported estimates have no inference.
915/1000 covered counting losses as misses. The scope's script compares even
missing endpoints to truth, so it can credit withheld fits.
Severity search started 06:00:48 local, 350 per screen with fresh confirmation
planned on the most adverse candidate.
