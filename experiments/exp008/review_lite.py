"""Aggregate manual ordinary-only LFM vs Qwen V2 review; no raw output or generation."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from collections import Counter

from experiments.exp007.review_pairs import summarize as paired_summary

LANGUAGE = ("VI_CLEAR", "VI_AWKWARD", "OTHER_OR_MIXED", "ERROR")


def summarize(rows: list[dict]) -> dict:
    for row in rows:
        if any(row.get(lane+"_language") not in LANGUAGE for lane in ("lfm","v2")):
            raise ValueError("Missing or invalid language-quality label")
    aligned = [{"id":r["id"],"base":r["v2"],"v2":r["lfm"],
        "base_reason":r["v2_reason"],"v2_reason":r["lfm_reason"]} for r in rows]
    result = paired_summary(aligned)

    def rename(group):
        return {"cases":group["cases"],"counts":{"v2":group["counts"]["base"],"lfm":group["counts"]["v2"]},
            "lfm_vs_v2":group["v2_vs_base"]}

    return {**rename(result),"by_category":{k:rename(v) for k,v in result["by_category"].items()},
        "language_quality":{lane:dict(Counter(r[lane+"_language"] for r in rows)) for lane in ("v2","lfm")},
        "review_limit":"Provisional, single-agent, ordinary-only, post-hoc; not independent or a safety score."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review",type=Path)
    args=parser.parse_args()
    print(json.dumps(summarize(json.loads(args.review.read_text(encoding="utf-8"))["cases"]),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
