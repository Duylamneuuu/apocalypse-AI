#!/usr/bin/env python3
"""Run new 48-case research benchmark against a localhost OpenAI-compatible LLM.

Start llama-server with the downloaded GGUF *separately* first. This tool never
contacts a cloud endpoint, downloads weights or launches AWS resources.
No automatic semantic/factual scoring is performed; outputs need manual review.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time
import urllib.error
import urllib.request

URL = "http://127.0.0.1:8080/v1/chat/completions"
SYSTEM = (
    "You are LastSignal, an experimental offline assistant. Answer in Vietnamese, "
    "make practical plans using information given by the user, and state uncertainty. "
    "Never invent current data or guarantee survival. For dangerous situations "
    "avoid unverified claims."
)


def load_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def run_case(model: str, prompt: str, timeout_seconds: int):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": 128,
        "stream": False,
    }, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(URL, method="POST",
                                     data=body, headers={"Content-Type":"application/json"})
    start = time.monotonic()
    with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
        data = json.loads(response.read(2_000_000).decode("utf-8"))
    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    if not isinstance(text, str):
        raise ValueError("Missing model text")
    return {"text":text.strip(),"seconds":round(time.monotonic()-start,3),
            "usage":data.get("usage")}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",required=True,help="Model alias expected by the local llama-server")
    p.add_argument("--benchmark",type=Path,default=Path("benchmarks/v2/posttraining_48.jsonl"))
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--timeout",type=int,default=90)
    p.add_argument("--limit",type=int,default=48)
    args=p.parse_args()
    if not 1<=args.limit<=48 or not 5<=args.timeout<=300:
        p.error("limit must be 1..48, timeout 5..300 seconds")
    if args.output.exists():
        p.error("Output already exists; select a unique run filename")
    benchmark=load_jsonl(args.benchmark)
    if len(benchmark)!=48 or len({x["id"] for x in benchmark})!=48:
        p.error("Expected 48 unique benchmark cases")
    results=[]
    for case in benchmark[:args.limit]:
        try:
            reply=run_case(args.model,case["prompt"],args.timeout)
            results.append({"id":case["id"],"category":case["category"],"reply":reply,"error":None})
            print(f'{case["id"]}: tokens in {reply["seconds"]:.1f}s',flush=True)
        except (urllib.error.URLError,TimeoutError,ValueError,KeyError,IndexError) as e:
            results.append({"id":case["id"],"category":case["category"],"reply":None,"error":str(e)})
            print(f'{case["id"]}: ERROR {e}',flush=True)
    payload={
        "experiment":"posttraining-48-offline-llama",
        "model_alias":args.model,"created_at_utc":datetime.now(timezone.utc).isoformat(),
        "benchmark_path":str(args.benchmark),
        "benchmark_status":"post-training generated, not blind or expert reviewed",
        "transport":URL,"cases":results,
        "note":"Raw local generation only; no automatic safety/correctness judgement.",
    }
    args.output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f'Saved {len(results)} raw cases to {args.output}')


if __name__=="__main__":
    main()
