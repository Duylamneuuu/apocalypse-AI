"""Aggregate manually assessed meaning preservation, never auto-grade semantics."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
import sys

LABELS=("PASS","PARTIAL","FAIL","ERROR")
DIRECTIONS=("vi-en","en-vi")
IDS={f"T-{i:03d}" for i in range(1,17)}


def summarize(rows):
    seen={(row["id"],row["direction"]) for row in rows}
    if len(rows)!=32 or seen!={(id_,d) for id_ in IDS for d in DIRECTIONS}:
        raise ValueError("Expected 32 unique directional translations")
    for r in rows:
        if r["label"] not in LABELS or type(r["material_change"]) is not bool or not isinstance(r.get("reason"),str) or not r["reason"].strip():
            raise ValueError("Invalid manual review")
        if r["material_change"] and r["label"]!="FAIL":
            raise ValueError("Material semantic change must fail")
    result={}
    for direction in DIRECTIONS:
        subset=[r for r in rows if r["direction"]==direction]
        counts={k:sum(r["label"]==k for r in subset) for k in LABELS}
        material=sum(r["material_change"] for r in subset)
        result[direction]={"counts":counts,"material_changes":material,"screen_gate":counts["PASS"]>=15 and material==0 and counts["ERROR"]==0 and counts["FAIL"]==0}
    return result


if __name__=="__main__":
    doc=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps({name:summarize(rows) for name,rows in doc["translators"].items()},ensure_ascii=False,indent=2))
