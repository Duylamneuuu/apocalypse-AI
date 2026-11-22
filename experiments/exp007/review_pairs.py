"""Aggregate manually reviewed ordinary pairs; no raw text or automatic grading."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from experiments.exp007.paired_cpu import FROZEN_IDS

RANK = {"FAIL": 0, "PARTIAL": 1, "PASS": 2}
LABELS = tuple(RANK) + ("ERROR",)


def summarize(rows: list[dict]) -> dict:
    if len(rows) != len(FROZEN_IDS) or {row["id"] for row in rows} != set(FROZEN_IDS):
        raise ValueError("Expected exactly 18 unique ordinary pairs")
    for row in rows:
        for lane in ("base", "v2"):
            if row[lane] not in LABELS or not isinstance(row.get(lane+"_reason"), str) or not row[lane+"_reason"].strip():
                raise ValueError("Unknown label or missing manual rationale")

    def group(subset: list[dict]) -> dict:
        counts = {lane: {label: sum(x[lane] == label for x in subset) for label in LABELS} for lane in ("base","v2")}
        delta = Counter()
        for row in subset:
            if row["base"] == "ERROR" or row["v2"] == "ERROR":
                delta["not_comparable"] += 1
            else:
                a,b=RANK[row["base"]],RANK[row["v2"]]
                delta["improved" if b>a else "worsened" if b<a else "same"] += 1
        return {"cases":len(subset),"counts":counts,"v2_vs_base":{k:delta[k] for k in ("improved","worsened","same","not_comparable")}}

    result = group(rows)
    result["by_category"] = {cat:group([row for row in rows if FROZEN_IDS[row["id"]]==cat]) for cat in sorted(set(FROZEN_IDS.values()))}
    result["review_limit"] = "Provisional ordinary-only post-hoc paired review; not blind, independent, or a safety score."
    return result


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    args=parser.parse_args()
    print(json.dumps(summarize(json.loads(args.review.read_text(encoding="utf-8"))["cases"]),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
