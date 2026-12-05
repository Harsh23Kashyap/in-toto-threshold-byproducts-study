# Exposure ledger

What has been run before the seal, so later readers know which cases the design has already seen.

| Date | What ran | Cases | Outcome seen | Log |
|---|---|---|---|---|
| 2026-12-01 | scripts/run_baseline.py (development slice) | clean, interposition, counterfeit, missing_step, reordered, unauthorized_signer | 5 of 5 attacks detected, clean accepted | results/logs/baseline-attempt1.log |
| 2026-12-01 | pytest tests/ (pre-seal) | clean, interposition, runner guards | 8 of 8 tests passed | results/logs/tests-preseal.log |

- No Table 1 case (rows 1 to 5, either arm) has been run before the seal. The evaluation cohort is unseen.
- The threshold-check reading in GAP.md comes from source code, not from a run.
| 2026-12-01 | scripts/run_extension.py (evaluation cohort, after the seal) | 30 cases: 5 Table 1 rows x 2 arms x 3 payloads | 10 of 10 cells as predicted; primary 6 of 6 | results/logs/extension-attempt1.log |
