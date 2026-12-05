# Paper selection: Justin Cappos, NYU

Checked 2026-12-01. Speed-first shortlist of 2 candidates (Harsh, 1 Dec): the first that passes the feasibility gate wins and the second is not gated. No paper was named or offered by the professor.

## Candidate 1: in-toto: Providing farm-to-table guarantees for bits and bytes

- Venue and year: 28th USENIX Security Symposium, 2019, pages 1393 to 1410
- Authors (from the paper's first page): Santiago Torres-Arias (New York University, Tandon), Hammad Afzali (New Jersey Institute of Technology), Trishank Karthik Kuppusamy (Datadog), Reza Curtmola (New Jersey Institute of Technology), Justin Cappos (New York University, Tandon). Cappos is the last (senior) author with his NYU address printed on the paper.
- Open access: https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias (PDF https://www.usenix.org/system/files/sec19-torres-arias.pdf, 19 pages, sha256 55024dfc786504863c2d3d1932b5010394e09d9d65489e26afb3b050ef493662)
- Code: https://github.com/in-toto/in-toto, tag v3.1.0, commit c82fe5d21aaa61c7f1a213db20a46f10bb3f411a. LICENSE file read: Apache License 2.0, "Copyright 2018 New York University". On PyPI as a pure-Python wheel (in_toto-3.1.0-py3-none-any.whl), Python 3.9 or newer; dependency securesystemslib 1.x is MIT on PyPI.
- Data: none needed. The security result is about what verification catches, so the experiment builds a small synthetic supply chain on local disk (the three-step tag, build, package layout of the paper's Figure 1) and injects each attack class. The 30 historical attacks of Table 4 are a literature survey, not a dataset.
- Result to reproduce: Section 5.1 (no key compromise: interposition, counterfeit product, missing or reordered steps, unauthorized signer are detected) and Table 1 (key compromise rows: under threshold has no impact; step compromise allows fake-check, unintended retention, product modification; layout key compromise allows arbitrary supply chain control). Output is a count of injected attacks detected out of injected attacks, per row, against the paper's stated expectation. Table 3 and the 83%, 90%, 100% figures are an analytic mapping of historical incidents; they can be checked only by replaying the mapping, not by running code.

### Feasibility gate
- Authorship: pass (Cappos is an author, NYU affiliation printed).
- Access: pass (USENIX open access PDF downloaded).
- Artifact: pass (pip wheel, Apache 2.0, no compile step).
- Data: pass (synthetic local files only; no external data).
- Compute fit: pass. Each verification is a few signature checks and file hashes; the whole attack matrix should finish in well under 30 minutes on a CPU-only Apple laptop. This is an estimate, not a measurement, and no timing will be claimed.
- Scale: pass. Detection versus non-detection is a property of the layout rules and key thresholds, so a 3-step chain with a few files shows the same effect as a large one.
- Excluded on purpose: Table 2 storage overhead (needs a mirror of the Datadog repository) and the 0.6 second verification overhead (wall-clock timing study).
- Gate result: PASS.

### Substance scores
- Scientific value (30): 22. The claim that in-toto degrades gracefully under partial key compromise is the paper's central security argument.
- Centrality (25): 22. in-toto is one of the professor's Linux Foundation projects and he lists it first among his supply-chain contributions on his personal page.
- Headroom (20): 13. Table 1 is stated from design reasoning; the paper reports no executed attack matrix, so a local run that tests each row, including the wildcard ambiguity behind unintended retention, adds evidence.
- Scale invariance (15): 14. The detection logic does not depend on chain size.
- Application and fit (10): 8. Local test repositories only, a correctness count, no live systems.
- Total: 79 of 100.

## Candidate 2: Rethinking Trust in Forge-Based Git Security (gittuf)

- Venue and year: NDSS Symposium 2025 (Distinguished Paper Award per the NYU Tandon news item on the faculty page)
- Authors (from the NYU Tandon news item): Aditya Sirish A Yelgundhalli (NYU), Patrick Zielinski (NYU), Reza Curtmola (New Jersey Institute of Technology), Justin Cappos (NYU)
- Paper page: https://www.ndss-symposium.org/ndss-paper/rethinking-trust-in-forge-based-git-security/
- Not gated: candidate 1 passed first, so per the speed-first rule no license, artifact or compute check was done. Known only from the news item: gittuf is a Go tool, which would mean a release binary or a Go toolchain rather than pip.

## Chosen paper

Chosen paper: in-toto: Providing farm-to-table guarantees for bits and bytes (USENIX Security 2019). It passed every gate item, installs as a pure-Python wheel under Apache 2.0, needs no external data, and its main security result can be tested as a detection count on local synthetic repositories with no wall-clock claim.

## Ethics check

- No live systems: every attack is a file edit or a forged signature on synthetic metadata in a local directory. No network targets, no scanning, no third-party repositories touched.
- No human subjects, no personal data, no credentials in the run environment; keys are throwaway keys generated for the test.
- The historical incidents in the paper are cited from public reports only; nothing in this package reproduces malware or exploit code.
- Contact state hold_until_admission: no email is sent; any draft stays held.
- Result: no ethical issue found.
