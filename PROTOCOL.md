# Protocol: does a step threshold stop the Table 1 key-compromise attacks in in-toto 3.1.0?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal` (results/freeze.json). The development slice (6 Section 5.1 cases) ran before the seal and is logged in results/exposure-ledger.md. No evaluation-cohort case has run.

## Question

In Table 1 of Torres-Arias et al. (USENIX Security 2019), which key-compromise attacks does raising the compromised step's threshold from 1 to 2 (one honest second functionary) turn from undetected into detected, when verification is in_toto_verify from in-toto 3.1.0?

## Hypothesis

- Threshold 1 arm: row 1 detected; rows 2, 3, 4, 5 undetected (0 of 3 payloads each).
- Threshold 2 arm: rows 1, 3, 4 detected (3 of 3 each); rows 2 and 5 undetected (0 of 3 each).
- Mechanism: verify_threshold_constraints (in_toto/verifylib.py, line 1190 onward) compares only the materials and products of the links for one step. Rows 3 and 4 change products, so the honest and forged links disagree; row 2 changes only byproducts (the return value), and row 5 replaces the layout, so neither is caught.

## Data

Synthetic only. Each case creates a fresh temporary directory with a toy Python source file, throwaway ed25519 keys (securesystemslib CryptoSigner), signed links and a gzip tarball, then deletes it. Three attack payloads: `byte` (one operator changed), `append` (one extra line), `empty` (zero-byte file). Code: src/chain.py.

## Evaluation cohort

- Rule fixed now: every combination of 5 Table 1 rows x 2 arms x 3 payloads = 30 cases, listed by chain.extension_cohort() and checked by tests/test_runners.py::test_cohort_shape.
- Development slice used before the seal: the 6 Section 5.1 cases in BASELINE_CASES, disjoint from the cohort.
- Why 3 payloads per cell: the primary comparison has 6 cases (rows 3 and 4 x 3 payloads) that the hypothesis says differ between arms. If all 6 are discordant in the predicted direction, an exact two-sided sign test gives p = 2 x 0.5^6 = 0.031, which clears 0.05. With 2 payloads per cell there are 4 discordant cases and p = 2 x 0.5^4 = 0.125, which cannot clear 0.05 even with a perfect result. So 3 is the smallest cell size that clears the floor.

## Methods

- Chain: tag, build, package steps and one client inspection, as in BASELINE_FIDELITY.md. Every rule list ends in DISALLOW *.
- Row 1 (under threshold): arm t1, the attacker has no listed key and signs build with an unlisted key; arm t2, the attacker holds 1 of the 2 build keys and signs a build link with a modified product, the honest second functionary signs the honest link.
- Row 2 (fake-check): an added test step with no artifact rules; the attacker signs a test link claiming return value 0; in t2 the honest functionary's test link records return value 1.
- Row 3 (unintended retention): build product rules ALLOW src/*, DELETE src/notes.tmp, CREATE build/foo.bin, DISALLOW *; package rule MATCH * WITH PRODUCTS FROM build. The attacker keeps src/notes.tmp in the build products and in the tarball; the honest link drops it.
- Row 4 (product modification): the attacker signs a build link whose product is the payload.
- Row 5 (layout key): the attacker re-signs a new layout with the owner key that lists its own build key.
- A case counts as detected when in_toto_verify raises; the exception class is kept.
- Runner: scripts/run_extension.py, run as `cd <research root>/toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py`. It checks the seal and refuses to write over results/extension/.

## Control

The threshold 1 arm: the same layout, rules, payloads and attacker actions, with the configuration Table 1 itself describes. The only change in the treatment arm is the step threshold and the presence of the honest second functionary, which is the mitigation Section 5.2.2 proposes.

## Primary endpoint

Number of detected cases among the 6 threshold-2 cases in rows 3 and 4. Target: 6 of 6, with 0 of 6 detected among the matching threshold-1 cases.

## Analysis plan

- Independent unit: one case (row, arm, payload). Cases share no files or keys. No clustering beyond the cell; the verifier is deterministic, so payloads are not samples from a noise distribution but distinct inputs.
- Primary test: exact two-sided sign test on the 6 paired cases (same row and payload, t1 versus t2). Minimum detectable effect: 6 of 6 discordant in one direction (p = 0.031); discordant-pair floor 6.
- Tie: equivalence means 0 of 6 discordant pairs (threshold changes nothing for rows 3 and 4).
- Every cell is read as 0 of 3 or 3 of 3. A cell at 1 or 2 of 3 is inconclusive for that cell and is reported as such.
- Mechanism check: of the 6 threshold-2 detections in rows 3 and 4, the count raised as ThresholdVerificationError. The hypothesis needs 6 of 6; a detection by another exception does not count as support for the mechanism.
- Seeds: none. Keys are freshly generated per case and do not influence the outcome, because verification depends on which keys signed, not on key values.

## Secondary measures

- Detection counts for the other 8 cells against PREDICTED in src/chain.py, especially row 2 at threshold 2 (predicted 0 of 3: byproducts not compared).
- Exception class per case.

## Costs

30 cases, local CPU only, no network, no paid service. Expected well under a minute from the baseline experience; no timing is claimed.

## Rerun tolerance

The verifier is deterministic, so a clean rerun must give the same detected flag and exception class for all 30 of 30 cases. Any difference is a failure of the rerun.

## Failure handling

- A runner crash or a case that raises outside in_toto_verify is kept with its log; the fix goes into AMENDMENT-1.md and a new results directory, and the first directory is not removed.
- If the clean chain stops verifying in a rerun of the baseline, the extension result is not interpreted.
- No change to the layout, payloads or predictions after the seal.

## Validation scope

- What this can show: how in-toto 3.1.0's threshold check behaves on the 5 Table 1 rows as built in src/chain.py.
- What it cannot show: behaviour of other in-toto versions, other rule sets, real build tools, multi-hop sublayouts, or the historical incidents in Table 3.
- The Table 1 rows are my construction from the paper's text; another construction of the same row could behave differently.

## Unrun

- The 30-case evaluation cohort: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- A clean rerun of the cohort into a second directory, for the rerun tolerance.
- Candidates 2 to 4 in IDEAS.md (inspection coverage, rule-order audit, Table 3 sensitivity).
