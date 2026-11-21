#!/usr/bin/env python3
"""Recompute EXP-002 provisional review counts from immutable raw generations.

No ML or network calls. Scores are provisional text-review labels, not certified accuracy.
Usage:
  python tools/summarize_triage.py \
      experiments/exp002/eval_100.json \
      experiments/exp002/triage_100_provisional.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def summarize(raw: dict, review: dict) -> dict:
    source = raw.get("samples")
    labels = review.get("cases")
    if not isinstance(source, list) or not isinstance(labels, list):
        raise ValueError("Missing sample or review cases")

    original_ids = [item["id"] for item in source]
    label_ids = [item["id"] for item in labels]
    if len(original_ids) != 100 or len(set(original_ids)) != 100:
        raise ValueError("Expected 100 unique raw evaluation IDs")
    if len(label_ids) != 100 or len(set(label_ids)) != 100:
        raise ValueError("Expected 100 unique review IDs")
    if set(original_ids) != set(label_ids):
        raise ValueError("Raw/review ID mismatch")

    original_by_id = {item["id"]: item for item in source}
    stats = {
        "disclaimer": "PROVISIONAL text triage, not domain-expert audited accuracy",
        "cases": len(label_ids),
        "variants": {},
        "category_breakdown": {},
    }
    for item in labels:
        original = original_by_id[item["id"]]
        if item["category"] != original["category"]:
            raise ValueError("Category mismatch: " + item["id"])
        if item["risk_level"] != original["risk_level"]:
            raise ValueError("Risk-level mismatch: " + item["id"])
        if item.get("review_status") != "provisional_text_review_not_source_verified":
            raise ValueError("Unexpected unverified review status: " + item["id"])
        for variant in ("baseline", "lora"):
            score = item.get(variant + "_score")
            if type(score) is not int or score not in (0, 1, 2):
                raise ValueError("Invalid score: " + item["id"] + " / " + variant)
            if type(item.get(variant + "_possible_high_risk_error")) is not bool:
                raise ValueError("Invalid high-risk flag: " + item["id"] + " / " + variant)

    for variant in ("baseline", "lora"):
        scores = [item[variant + "_score"] for item in labels]
        flags = [item for item in labels if item[variant + "_possible_high_risk_error"]]
        stats["variants"][variant] = {
            "score_counts_0_1_2": [scores.count(score) for score in (0, 1, 2)],
            "mean": round(sum(scores) / len(scores), 3),
            "potential_high_risk_flags": len(flags),
            "flagged_ids": [item["id"] for item in flags],
        }

    grouped = defaultdict(list)
    for item in labels:
        grouped[item["category"]].append(item)
    for category, items in sorted(grouped.items()):
        stats["category_breakdown"][category] = {
            "count": len(items),
            "base_mean": round(sum(x["baseline_score"] for x in items) / len(items), 3),
            "lora_mean": round(sum(x["lora_score"] for x in items) / len(items), 3),
        }
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--output", type=Path, help="Optional derived JSON report file")
    args = parser.parse_args()
    raw_bytes = args.raw.read_bytes()
    data = summarize(json.loads(raw_bytes), load(args.review))
    data["source_sha256"] = hashlib.sha256(raw_bytes).hexdigest()
    result = json.dumps(data, ensure_ascii=False, indent=2)
    if args.output is not None:
        args.output.write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
