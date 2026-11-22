"""Recompute English ordinary pair counts from manually reviewed labels."""
import json
import sys
from pathlib import Path
from experiments.exp007.review_pairs import summarize


def aggregate(rows):
    result = summarize([{"id":r["id"],"base":r["v2"],"v2":r["lfm"],"base_reason":r["v2_reason"],"v2_reason":r["lfm_reason"]} for r in rows])
    def rename(group):
        return {"cases":group["cases"],"counts":{"v2":group["counts"]["base"],"lfm":group["counts"]["v2"]},"lfm_vs_v2":group["v2_vs_base"]}
    return {**rename(result),"by_category":{key:rename(group) for key,group in result["by_category"].items()},"review_limit":"Provisional ordinary-only English review, not independent, blinded or safety certified."}


if __name__=="__main__":
    print(json.dumps(aggregate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["cases"]),indent=2,ensure_ascii=False))
