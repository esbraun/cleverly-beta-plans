# X345 study count: files

The report is [study-count.md](../../study-count.md). `commands.ps1` runs everything again.

- `blocks.tar.gz` holds the small files of the run: the block logs (`*.tsv`, `*.pre`, `*.expected`, `*.P.json`, `*.G.json`), `registry/` and `verify/`. Unpack it here to resume the count.
- Not in the repository, for their size: `freeze/` (362 MB of columns copied from the committed study rows; `freeze.py` writes it) and `split*.npz` (96 MB of fitted split scores; `split.py` writes them). `availability.csv` and `public.csv` are the summaries of `freeze/`.
