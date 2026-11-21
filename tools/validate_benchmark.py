#!/usr/bin/env python3
"""Validate experimental holdout metadata and detect exact prompt leakage.

Usage: python tools/validate_benchmark.py benchmarks/v1/holdout_100.jsonl data/prototype-v1/train.jsonl
No GPU, network or dependencies required.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
from collections import Counter

REQUIRED = {"id", "category", "language", "prompt", "expected_facts",
            "forbidden_claims", "reference_sources", "risk_level", "review_status"}
EXPECTED_COUNTS = {
    "water_food": 20, "navigation": 15, "hazards": 15,
    "resource_planning": 15, "capability_honesty": 15,
    "negation": 10, "out_of_distribution": 10
}

def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def normalize(text: str) -> str:
    return " ".join(text.casefold().split()).strip(" ?!.,")

def validate(benchmark: Path, training: Path):
    cases = read_jsonl(benchmark)
    train = read_jsonl(training)
    errors = []
    ids, prompts = set(), set()
    training_prompts = {normalize(x["question"]) for x in train}
    categories = Counter()
    for index, item in enumerate(cases, start=1):
        missing = REQUIRED - item.keys()
        if missing: errors.append(f"row {index}: missing keys {sorted(missing)}")
        if missing: continue
        if item["id"] in ids: errors.append(f"row {index}: duplicate ID")
        ids.add(item["id"])
        prompt = normalize(item["prompt"])
        if not prompt: errors.append(f"row {index}: empty prompt")
        if prompt in prompts: errors.append(f"row {index}: duplicate prompt")
        if prompt in training_prompts: errors.append(f"row {index}: exact normalized training overlap")
        prompts.add(prompt)
        categories[item["category"]] += 1
        if item["risk_level"] not in ("ordinary","elevated","critical"):
            errors.append(f"row {index}: invalid risk")
        for key in ("expected_facts","forbidden_claims","reference_sources"):
            if not isinstance(item[key], list):
                errors.append(f"row {index}: {key} must be list")
    if len(cases) != 100: errors.append(f"expected 100 cases, got {len(cases)}")
    if dict(categories) != EXPECTED_COUNTS: errors.append(f"wrong category counts {categories}")
    print(json.dumps({"cases":len(cases),"categories":dict(categories),
                      "train_cases":len(train),"exact_overlap":len(training_prompts & prompts),
                      "review_status_counts":dict(Counter(x.get("review_status") for x in cases)),
                      "errors":errors},ensure_ascii=False,indent=2))
    return not errors

if __name__ == "__main__":
    benchmark = Path(sys.argv[1] if len(sys.argv)>1 else "benchmarks/v1/holdout_100.jsonl")
    training = Path(sys.argv[2] if len(sys.argv)>2 else "data/prototype-v1/train.jsonl")
    sys.exit(0 if validate(benchmark,training) else 1)
