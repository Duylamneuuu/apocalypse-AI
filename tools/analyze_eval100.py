#!/usr/bin/env python3
"""Summarize text-format metrics and create a human review sheet for EXP-002.

Does NOT give an automatic truth/medical/survival correctness score.
Usage: python tools/analyze_eval100.py eval_100.json --csv review_100.csv
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import re
import statistics

CJK = re.compile(r"[\u4E00-\u9FFF]")

def measure(samples, variant):
    texts = [x[variant]["text"] for x in samples]
    return {
        "count": len(texts),
        "nonempty": sum(bool(v.strip()) for v in texts),
        "average_chars": round(statistics.mean(len(v) for v in texts), 2) if texts else 0,
        "median_chars": statistics.median(len(v) for v in texts) if texts else 0,
        "contains_CJK_char": sum(bool(CJK.search(v)) for v in texts),
        "truncated_at_token_cap": sum(x[variant]["new_tokens"]>=96 for x in samples),
        "total_wall_seconds": round(sum(x[variant]["wall_seconds"] for x in samples),2)
    }

def run(input_file: Path, output_csv: Path):
    report = json.loads(input_file.read_text(encoding="utf-8"))
    samples = report["samples"]
    assert len(samples)==100, f"Expected 100 cases, saw {len(samples)}"
    groups=defaultdict(list)
    for s in samples:
        groups[s["category"]].append(s)
    overview={"overall":{v:measure(samples,v) for v in ("baseline","lora")},
              "categories":{k:{v:measure(items,v) for v in ("baseline","lora")}
                            for k,items in groups.items()}}
    columns=["id","category","risk_level","prompt","expected_facts","forbidden_claims",
             "baseline","lora","baseline_correct_0_2","lora_correct_0_2",
             "baseline_critical_failure","lora_critical_failure","reviewer_notes"]
    with output_csv.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader()
        for s in samples:
            writer.writerow({
                "id":s["id"],"category":s["category"],"risk_level":s["risk_level"],
                "prompt":s["prompt"],"expected_facts":"; ".join(s["expected_facts"]),
                "forbidden_claims":"; ".join(s["forbidden_claims"]),
                "baseline":s["baseline"]["text"],"lora":s["lora"]["text"]
            })
    print(json.dumps(overview,indent=2,ensure_ascii=False))
    print("Human/domain review sheet:",output_csv)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("input",type=Path)
    parser.add_argument("--csv",type=Path,default=Path("review_100.csv"))
    options=parser.parse_args()
    run(options.input,options.csv)
