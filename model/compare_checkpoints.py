#!/usr/bin/env python3
"""Cross-check EXP-002 vs EXP-003 outputs/ordinal triage; research-only."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def compare(exp002: dict, triage: dict, exp003: dict, review: dict) -> dict:
    def by_id(items: list[dict]) -> dict:
        result = {x["id"]: x for x in items}
        if len(result) != len(items):
            raise ValueError("Duplicate case ID")
        return result

    older = by_id(exp002["samples"])
    old_scores = by_id(triage["cases"])
    new_scores = by_id(review["rows"])
    latest = exp003["dev_results"]
    if len(latest) != 20 or len({x["id"] for x in latest}) != 20:
        raise ValueError("Expected 20 unique EXP-003 dev cases")
    rows = []
    for entry in latest:
        id_ = entry["id"]
        if id_ not in older or id_ not in old_scores or id_ not in new_scores:
            raise ValueError("Missing checkpoint or review case: " + id_)
        old, scores, newer = older[id_], old_scores[id_], new_scores[id_]
        if old["prompt"] != entry["prompt"]:
            raise ValueError("Prompts differ for " + id_)
        if old["baseline"]["text"] != entry["before"]["text"]:
            raise ValueError("Base outputs differ: not comparable for " + id_)
        if scores["baseline_score"] != newer["baseline_score"]:
            raise ValueError("Baseline ordinal reviews disagree for " + id_)
        values = (scores["baseline_score"], scores["lora_score"], newer["v2_score"])
        if any(type(v) is not int or v not in (0, 1, 2) for v in values):
            raise ValueError("Unexpected ordinal score for " + id_)
        rows.append({"id": id_, "base": values[0], "lora_v1": values[1], "lora_v2": values[2]})
    n = len(rows)
    def changes(reference: str) -> dict:
        return {
            "improved": sum(x["lora_v2"] > x[reference] for x in rows),
            "worsened": sum(x["lora_v2"] < x[reference] for x in rows),
            "same": sum(x["lora_v2"] == x[reference] for x in rows),
        }

    return {
        "disclaimer": "Provisional non-blind 20-case draft-review comparison, not certified model accuracy",
        "rubric": "historical ordinal central-claim review: 0 wrong, 1 partial, 2 correct; no regrading",
        "same_prompt_and_base_response": n,
        "means": {key: round(sum(row[key] for row in rows) / n, 3)
                  for key in ("base", "lora_v1", "lora_v2")},
        "counts": {key: [sum(row[key] == score for row in rows) for score in (0, 1, 2)]
                   for key in ("base", "lora_v1", "lora_v2")},
        "v2_vs_base": changes("base"),
        "v2_vs_v1": changes("lora_v1"),
        "rows": rows,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("exp002", type=Path)
    p.add_argument("triage", type=Path)
    p.add_argument("exp003", type=Path)
    p.add_argument("review", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    paths = [args.exp002, args.triage, args.exp003, args.review]
    data = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    result = json.dumps(compare(*data), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
