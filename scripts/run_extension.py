"""Run the sealed Table 1 threshold experiment. Refuses to start if the seal does not match
or if the output directory already exists."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

import chain  # noqa: E402


def preflight(pkg=PKG, out_dir=None):
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        return ["no seal at results/freeze.json"]
    problems = integrity.check_seal(pkg)
    if out_dir and os.path.exists(out_dir):
        problems.append(f"output exists: {out_dir}")
    return problems


def summarise(rows):
    cells = {}
    for r in rows:
        cell = cells.setdefault(f"{r['row']}|{r['arm']}", {"detected": 0, "n": 0, "predicted": r["predicted"]})
        cell["detected"] += int(r["detected"])
        cell["n"] += 1
    for cell in cells.values():
        full = cell["detected"] in (0, cell["n"])
        cell["status"] = "inconclusive" if not full else (
            "as predicted" if (cell["detected"] == cell["n"]) == cell["predicted"] else "contradicts")
    discordant = [r for r in rows if r["arm"] == "t2" and r["row"] in
                  ("row3_unintended_retention", "row4_product_modification")]
    return {
        "cells": cells,
        "primary_t2_detected_rows3_4": sum(r["detected"] for r in discordant),
        "primary_t2_total_rows3_4": len(discordant),
        "mechanism_threshold_error_rows3_4": sum(r["exception"] == "ThresholdVerificationError" for r in discordant),
    }


def main(out_dir=os.path.join(PKG, "results", "extension")):
    problems = preflight(out_dir=out_dir)
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    rows = []
    for row, arm, payload in chain.extension_cohort():
        result = chain.run_in_tmp(chain.TABLE1_ROWS[row], arm, chain.PAYLOADS[payload])
        rec = {"row": row, "arm": arm, "payload": payload, "predicted": chain.PREDICTED[(row, arm)], **result}
        integrity.append_progress(progress, rec)
        rows.append(rec)
    summary = summarise(rows)
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
