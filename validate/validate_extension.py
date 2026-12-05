"""Independent validator for the Table 1 threshold cohort and the Section 5.1 baseline.

Built from PROTOCOL.md and the raw outputs only; it imports nothing from src/ or scripts/.
Usage: python3 validate/validate_extension.py [extension_dir baseline_dir]  (prints JSON)
With no arguments it validates results/extension and results/baseline, runs the planted
corruption tests, and writes results/extension-validation.json.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# From PROTOCOL.md: 5 Table 1 rows x 2 arms x 3 payloads, and the hypothesis per cell.
ROWS = ["row1_under_threshold", "row2_fake_check", "row3_unintended_retention",
        "row4_product_modification", "row5_layout_key"]
ARMS = ["t1", "t2"]
PAYLOADS = ["byte", "append", "empty"]
HYPOTHESIS = {
    ("row1_under_threshold", "t1"): True, ("row1_under_threshold", "t2"): True,
    ("row2_fake_check", "t1"): False, ("row2_fake_check", "t2"): False,
    ("row3_unintended_retention", "t1"): False, ("row3_unintended_retention", "t2"): True,
    ("row4_product_modification", "t1"): False, ("row4_product_modification", "t2"): True,
    ("row5_layout_key", "t1"): False, ("row5_layout_key", "t2"): False,
}
PRIMARY_ROWS = ("row3_unintended_retention", "row4_product_modification")
BASELINE_CASES = {"clean": False, "interposition": True, "counterfeit": True,
                  "missing_step": True, "reordered": True, "unauthorized_signer": True}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def sign_test_two_sided(k, n):
    """Exact two-sided sign test, p = min(1, 2 * P(X >= max(k, n-k))) for X ~ Bin(n, 0.5)."""
    m = max(k, n - k)
    tail = sum(math.comb(n, i) for i in range(m, n + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def check(progress, summary, baseline, receipt_summary=None):
    """Return (checks, recomputed). Each check is {name, ok, detail}."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected_order = [(r, a, p) for r in ROWS for a in ARMS for p in PAYLOADS]
    keys = [(x.get("row"), x.get("arm"), x.get("payload")) for x in progress]
    add("cohort size is 30", len(progress) == 30, f"{len(progress)} rows")
    add("no duplicate cases", len(set(keys)) == len(keys), f"{len(set(keys))} unique of {len(keys)}")
    add("membership equals 5 rows x 2 arms x 3 payloads", set(keys) == set(expected_order),
        f"missing {sorted(set(expected_order) - set(keys))}, extra {sorted(set(keys) - set(expected_order))}")
    add("order is row, arm, payload as listed", keys == expected_order)
    bad_pred = [k for k, x in zip(keys, progress) if HYPOTHESIS.get(k[:2]) != x.get("predicted")]
    add("predicted field equals PROTOCOL.md hypothesis", not bad_pred, f"{len(bad_pred)} mismatches")
    bad_exc = [k for k, x in zip(keys, progress)
               if not isinstance(x.get("detected"), bool) or x["detected"] != (x.get("exception") is not None)]
    add("detected is true exactly when an exception class is kept", not bad_exc, f"{len(bad_exc)} mismatches")

    cells = {}
    for (r, a, _), x in zip(keys, progress):
        c = cells.setdefault(f"{r}|{a}", {"detected": 0, "n": 0})
        c["detected"] += int(bool(x.get("detected")))
        c["n"] += 1
    for name, c in cells.items():
        r, a = name.split("|")
        pred = HYPOTHESIS.get((r, a))
        full = c["detected"] in (0, c["n"])
        c["status"] = "inconclusive" if not full else (
            "as predicted" if (c["detected"] == c["n"]) == pred else "contradicts")
    as_pred = sum(c["status"] == "as predicted" for c in cells.values())

    t2 = [x for k, x in zip(keys, progress) if k[0] in PRIMARY_ROWS and k[1] == "t2"]
    t1 = [x for k, x in zip(keys, progress) if k[0] in PRIMARY_ROWS and k[1] == "t1"]
    primary = sum(bool(x.get("detected")) for x in t2)
    control = sum(bool(x.get("detected")) for x in t1)
    mech = sum(x.get("exception") == "ThresholdVerificationError" for x in t2)
    by_pair = {}
    for k, x in zip(keys, progress):
        if k[0] in PRIMARY_ROWS:
            by_pair.setdefault((k[0], k[2]), {})[k[1]] = bool(x.get("detected"))
    disc_t2 = sum(1 for v in by_pair.values() if v.get("t2") and not v.get("t1"))
    disc_t1 = sum(1 for v in by_pair.values() if v.get("t1") and not v.get("t2"))
    p = sign_test_two_sided(disc_t2, disc_t2 + disc_t1) if disc_t2 + disc_t1 else 1.0

    add("summary cells equal recomputed cells",
        {k: {f: v[f] for f in ("detected", "n", "status")} for k, v in summary.get("cells", {}).items()} == cells)
    add("summary primary count equals recomputed", summary.get("primary_t2_detected_rows3_4") == primary,
        f"summary {summary.get('primary_t2_detected_rows3_4')}, recomputed {primary}")
    add("summary primary denominator equals recomputed", summary.get("primary_t2_total_rows3_4") == len(t2),
        f"summary {summary.get('primary_t2_total_rows3_4')}, recomputed {len(t2)}")
    add("summary mechanism count equals recomputed", summary.get("mechanism_threshold_error_rows3_4") == mech,
        f"summary {summary.get('mechanism_threshold_error_rows3_4')}, recomputed {mech}")
    if receipt_summary is not None:
        add("summary.json equals the summary printed in the run receipt", receipt_summary == summary)

    brows = baseline.get("progress", [])
    bkeys = [x.get("case") for x in brows]
    add("baseline has the 6 Section 5.1 cases", sorted(bkeys) == sorted(BASELINE_CASES), f"{bkeys}")
    b_ok = [x for x in brows if x.get("detected") == BASELINE_CASES.get(x.get("case"))
            and x.get("detected") == (x.get("exception") is not None)]
    add("baseline cases match expectation", len(b_ok) == len(BASELINE_CASES), f"{len(b_ok)} of {len(BASELINE_CASES)}")
    b_att = sum(1 for x in brows if x.get("case") != "clean" and x.get("detected"))
    bsum = baseline.get("summary", {})
    add("baseline summary counts equal recomputed",
        bsum.get("attacks_detected") == b_att and bsum.get("attacks_total") == 5
        and bsum.get("clean_rejected") == sum(1 for x in brows if x.get("case") == "clean" and x.get("detected"))
        and bsum.get("rows") == brows, f"recomputed {b_att} of 5 attacks detected")

    recomputed = {
        "primary_endpoint": primary, "primary_denominator": len(t2),
        "control_t1_detected_rows3_4": control, "control_denominator": len(t1),
        "mechanism_threshold_error": mech, "discordant_pairs_t2_only": disc_t2,
        "discordant_pairs_t1_only": disc_t1, "sign_test_p_two_sided": round(p, 5),
        "cells_as_predicted": as_pred, "cells_total": len(cells),
        "baseline_attacks_detected": b_att, "baseline_attacks_total": 5,
    }
    return checks, recomputed


def load(ext_dir, base_dir):
    progress = read_jsonl(os.path.join(ext_dir, "progress.jsonl"))
    with open(os.path.join(ext_dir, "summary.json")) as f:
        summary = json.load(f)
    baseline = {"progress": read_jsonl(os.path.join(base_dir, "progress.jsonl"))}
    with open(os.path.join(base_dir, "summary.json")) as f:
        baseline["summary"] = json.load(f)
    return progress, summary, baseline


def corruptions(progress, summary, baseline):
    """Planted corruptions applied to in-memory copies. Each must make at least one check fail."""
    out = []

    def reorder(p, s, b):
        p[0], p[1] = p[1], p[0]
    out.append(("reorder: swap the first two cases", reorder))

    def score(p, s, b):
        s["primary_t2_detected_rows3_4"] -= 1
    out.append(("score change: primary count in summary minus 1", score))

    def cell_score(p, s, b):
        s["cells"]["row2_fake_check|t2"]["detected"] = 1
    out.append(("score change: one cell count in summary set to 1 of 3", cell_score))

    def membership(p, s, b):
        p[5] = dict(p[4])
    out.append(("membership change: one case replaced by a duplicate of another", membership))

    def drop(p, s, b):
        del p[-1]
    out.append(("membership change: last case dropped", drop))

    def label_flip(p, s, b):
        i = next(i for i, x in enumerate(p) if x["row"] == "row4_product_modification" and x["arm"] == "t2")
        p[i]["detected"] = not p[i]["detected"]
        p[i]["exception"] = None if not p[i]["detected"] else "ThresholdVerificationError"
    out.append(("label flip: one primary t2 case detected flag flipped with matching exception", label_flip))

    def pred_flip(p, s, b):
        p[9]["predicted"] = not p[9]["predicted"]
    out.append(("label flip: one predicted field flipped", pred_flip))

    def base_flip(p, s, b):
        b["progress"][0]["detected"] = True
        b["progress"][0]["exception"] = "RuleVerificationError"
    out.append(("label flip: baseline clean case marked detected", base_flip))

    results = []
    for name, fn in out:
        p, s, b = copy.deepcopy(progress), copy.deepcopy(summary), copy.deepcopy(baseline)
        fn(p, s, b)
        checks, _ = check(p, s, b)
        failed = [c["name"] for c in checks if not c["ok"]]
        results.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    return results


def main():
    if len(sys.argv) == 3:
        progress, summary, baseline = load(sys.argv[1], sys.argv[2])
        checks, recomputed = check(progress, summary, baseline)
        print(json.dumps({"passed": all(c["ok"] for c in checks), "checks": checks, "recomputed": recomputed}, indent=1))
        return
    ext, base = os.path.join(PKG, "results", "extension"), os.path.join(PKG, "results", "baseline")
    progress, summary, baseline = load(ext, base)
    with gzip.open(os.path.join(PKG, "results", "receipts", "extension-run.json.gz"), "rt") as f:
        receipt_summary = json.loads(json.load(f)["stdout"])
    checks, recomputed = check(progress, summary, baseline, receipt_summary)
    tests = corruptions(progress, summary, baseline)
    inputs = {os.path.relpath(p, PKG): sha256(p) for p in (
        os.path.join(ext, "progress.jsonl"), os.path.join(ext, "summary.json"),
        os.path.join(base, "progress.jsonl"), os.path.join(base, "summary.json"),
        os.path.join(PKG, "results", "receipts", "extension-run.json.gz"), os.path.join(PKG, "PROTOCOL.md"))}
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        sealed = json.load(f)["files"]["PROTOCOL.md"]
    checks.append({"name": "PROTOCOL.md hash equals the sealed hash", "ok": inputs["PROTOCOL.md"] == sealed,
                   "detail": inputs["PROTOCOL.md"][:12]})
    rec = {"validator": "validate/validate_extension.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": recomputed}
    with open(os.path.join(PKG, "results", "extension-validation.json"), "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests),
                      "recomputed": recomputed}, indent=1))


if __name__ == "__main__":
    main()
