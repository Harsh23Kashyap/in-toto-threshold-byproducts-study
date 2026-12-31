# Step thresholds in in-toto 3.1.0 against the Table 1 attacks

[Study website](https://harsh23kashyap.github.io/in-toto-threshold-byproducts-study/)

A small local study of one mitigation from Torres-Arias, Afzali, Kuppusamy, Curtmola and Cappos, "in-toto: Providing farm-to-table guarantees for bits and bytes", USENIX Security 2019. All data is synthetic and generated on one laptop.

## Question

Table 1 of the paper lists attacks on a supply chain that a single compromised functionary can mount, and the paper names step thresholds as a mitigation. Does raising a step's threshold to 2 in the in-toto 3.1.0 verifier detect those attacks, and which ones does it miss?

## Finding

- With the compromised build step's threshold at 2 and one honest second functionary, 6 of 6 cases in Table 1 rows 3 (unintended retention) and 4 (product modification) were detected. All 6 raised ThresholdVerificationError.
- Control: the same layout, payloads and attacker actions at threshold 1 detected 0 of the 6. Exact two-sided sign test on the 6 discordant pairs: p = 0.031.
- Fake-check (row 2) was detected in 0 of 3 cases at both thresholds. In 3.1.0, verify_threshold_constraints compares materials and products, not byproducts, so a forged test return value passes.
- 10 of 10 cells (5 rows x 2 thresholds, 3 payloads each) matched the predictions sealed before the run.

Main limit: I built the Table 1 rows from the paper's text on a toy 3-step chain. A layout that records the test report as a product, or adds an inspection that reruns the tests, could catch row 2. The verifier is deterministic, so the p value describes these 6 constructed pairs, not attacks in general.

## What was reproduced, extended and measured

- Reproduced (actual local execution): the 4 Section 5.1 attack classes on a local version of the Figure 1 chain. 5 of 5 attack cases detected, the clean chain accepted.
- Extended and measured (actual local execution, then clean rerun): a 30-case cohort, Table 1 rows 1 to 5 x thresholds 1 and 2 x 3 payloads (`byte`, `append`, `empty`).
- Checked (separately implemented local validation): validate/validate_extension.py passed 15 of 15 checks and rejected 8 of 8 planted corruptions.
- Clean rerun: 30 of 30 extension cases and 6 of 6 baseline cases gave the same detected flag and exception class.

## What the site does

website/ is a static page that shows the question, the paper's setting beside ours, one saved case drawn as a chain with its verdict, a case bench (row, payload, threshold) that replays the saved results, a ten-cell detection chart and a JSON export of any case. It replays saved results and does not run in-toto in the browser.

## Install and run

Needs Python 3.12, uv (tested with 0.11.31) and Node (tested with 24.18.0).

```
cd environment && uv sync --frozen -p 3.12 && cd ..
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
python3 -B validate/validate_extension.py results/extension results/baseline
PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
```

The sealed runners are scripts/run_baseline.py and scripts/run_extension.py. Both refuse to write over existing results; HANDOFF.md gives the rerun command that writes into a new folder.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

Preview binds 127.0.0.1. Set SITE_BASE before the build when the host serves the site under a subpath.

## Evidence labels

actual local execution (baseline and extension runs), locally frozen (PROTOCOL.md and code sealed in results/freeze.json), separately implemented local validation (validator), clean rerun (same locked environment, new output folder), locally QA checked (site, 41 of 41 QA checks), awaiting deployment (site), unrun (a rerun in a freshly built environment, other in-toto versions, IDEAS.md candidates 2 to 4).

## Limits

- One in-toto version (3.1.0), one rule set, a toy 3-step chain and throwaway keys. No sublayouts, no real build tools, no Table 3 incidents.
- The clean rerun reused the existing environment; a rerun after a fresh `uv sync` has not run.
- No novelty search was done.

## Licenses and credits

Our code and text: MIT (LICENSE). in-toto 3.1.0 is Apache-2.0 and is used unmodified as a dependency; see THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Written by Harsh Kashyap with AI assistance; every number comes from the saved results in results/. This project is not affiliated with or endorsed by the in-toto project, the paper's authors or New York University.
