"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    fresh = build()
    problems = [f"field {k} differs from results/ or claims.json" for k in sorted(set(fresh) | set(shipped)) if fresh.get(k) != shipped.get(k)]
    if len(shipped.get("cases", [])) != 30:
        problems.append("expected 30 extension cases")
    if len(shipped.get("baseline", [])) != 6:
        problems.append("expected 6 baseline cases")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
