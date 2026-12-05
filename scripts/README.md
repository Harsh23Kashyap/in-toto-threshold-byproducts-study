# scripts

- run_baseline.py: the 6 development cases (4 Section 5.1 attack classes, 5 attack cases plus the clean chain). Writes results/baseline/.
- run_extension.py: the sealed 30-case cohort (Table 1 rows 1 to 5, thresholds 1 and 2, 3 payloads). Writes results/extension/.

Both check the seal first, refuse to write over an existing output folder and import the toolkit from ../../toolkit. Run them through `prt heavy` as PROTOCOL.md shows.
