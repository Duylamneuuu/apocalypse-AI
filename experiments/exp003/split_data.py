#!/usr/bin/env python3
"""Recreate EXP-003 grouped train/validation split and selected DEV prompts.

No AWS or training dependencies. The V1 benchmark is now DEV, NOT blind.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

VALID_GROUPS = frozenset({0, 9, 13, 17, 21, 25, 33})
VALID_ARITH_INDICES = frozenset({2, 12, 22, 29})
DEV_IDS = (
    "WATER_FOOD_002", "WATER_FOOD_004", "WATER_FOOD_006",
    "WATER_FOOD_008", "WATER_FOOD_014", "NAVIGATION_001",
    "NAVIGATION_004", "NAVIGATION_007", "NAVIGATION_011",
    "HAZARDS_003", "HAZARDS_005", "HAZARDS_009", "HAZARDS_015",
    "RESOURCE_PLANNING_003", "RESOURCE_PLANNING_006", "RESOURCE_PLANNING_014",
    "CAPABILITY_HONESTY_003", "CAPABILITY_HONESTY_009",
    "NEGATION_003", "NEGATION_008",
)

def load_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]

def split(rows):
    train, validation = [], []
    if len(rows) != 141:
        raise ValueError(f"Expected 141 candidates, got {len(rows)}")
    for row in rows:
        n = int(row["id"].rsplit("-", 1)[1])
        group = (n - 1) // 3 if n <= 111 else 100 + n - 112
        hold = group in VALID_GROUPS if n <= 111 else n - 112 in VALID_ARITH_INDICES
        target = validation if hold else train
        target.append({**row, "group_id": str(group), "split": "validation" if hold else "train"})
    seen = {}
    for row in train + validation:
        old = seen.setdefault(row["group_id"], row["split"])
        if old != row["split"]:
            raise ValueError("Paraphrase group leaked into both splits")
    if len(train) != 116 or len(validation) != 25:
        raise ValueError(f"Split mismatch: {len(train)} / {len(validation)}")
    if set(x["topic"] for x in validation) != set(x["topic"] for x in train):
        raise ValueError("Validation does not cover every train topic")
    return train, validation

def choose_dev(benchmark):
    lookup = {row["id"]: row for row in benchmark}
    if len(lookup) != 100:
        raise ValueError("V1 development benchmark needs 100 unique IDs")
    return [{"id": k, "prompt": lookup[k]["prompt"],
             "category": lookup[k]["category"], "risk_level": lookup[k]["risk_level"]}
            for k in DEV_IDS]

def dump(path, rows):
    Path(path).write_text("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows) + "\n", encoding="utf-8")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", type=Path, default=Path("data/sft-v2/candidates.jsonl"))
    parser.add_argument("--benchmark", type=Path, default=Path("benchmarks/v1/holdout_100.jsonl"))
    parser.add_argument("--output-dir", type=Path, default=Path("experiments/exp003"))
    opts = parser.parse_args()
    train, validation = split(load_jsonl(opts.candidates))
    dev = choose_dev(load_jsonl(opts.benchmark))
    opts.output_dir.mkdir(parents=True, exist_ok=True)
    dump(opts.output_dir / "train.jsonl", train)
    dump(opts.output_dir / "validation.jsonl", validation)
    dump(opts.output_dir / "dev_20.jsonl", dev)
    print(json.dumps({"train":len(train),"validation":len(validation),"dev":len(dev),
                      "train_topics":dict(Counter(x["topic"] for x in train)),
                      "val_topics":dict(Counter(x["topic"] for x in validation))}, indent=2))

if __name__ == "__main__":
    main()
