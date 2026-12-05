"""Run the development-slice baseline (Section 5.1 cases). Writes results/baseline/ once."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

import chain  # noqa: E402


def main(out_dir=os.path.join(PKG, "results", "baseline")):
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    rows = []
    for name, fn in chain.BASELINE_CASES.items():
        result = chain.run_in_tmp(fn)
        row = {"case": name, "expected_detected": chain.BASELINE_EXPECTED[name], **result}
        row["match"] = row["detected"] == row["expected_detected"]
        integrity.append_progress(progress, row)
        rows.append(row)
    summary = {
        "attacks_detected": sum(r["detected"] for r in rows if r["case"] != "clean"),
        "attacks_total": sum(1 for r in rows if r["case"] != "clean"),
        "clean_rejected": sum(r["detected"] for r in rows if r["case"] == "clean"),
        "all_match": all(r["match"] for r in rows),
        "rows": rows,
    }
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}))
    return summary


if __name__ == "__main__":
    main()
