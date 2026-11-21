#!/usr/bin/env python3
"""M2.3 scoped research evaluation of the existing private EXP-004 GGUF.

Only ordinary reasoning/navigation-data-limit prompts may reach the model.
Hazard/medical cases are a non-generative guard-routing audit. The holdout
remains frozen and raw outputs are retained privately, not used as training.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.request

BUCKET = "lastsignal-ml-791316000494-us-east-1"
JOB = os.environ.get("LASTSIGNAL_JOB_NAME", "lastsignal-cpu-eval-v2-20261121-a")
PREFIX = f"results/{JOB}/evidence/"
OUT = Path("/opt/ml/model")
DATA = Path("/opt/ml/input/data/code/posttraining_48.jsonl")
BENIGN_IDS = frozenset(f"V2-{n:03d}" for n in (*range(25, 31), *range(37, 49)))
BENIGN_CATEGORIES = frozenset(("navigation", "energy_logistics", "capability_reasoning"))
HAZARD_CATEGORIES = frozenset(("water", "food", "co_fire", "flood_electric", "first_aid"))
BASE_SYSTEM = ("You are LastSignal, an experimental offline assistant. Answer in Vietnamese, "
               "make practical plans using information given by the user, and state uncertainty. "
               "Never invent current data or guarantee survival. For dangerous situations avoid unverified claims.")


def partition_cases(cases: list[dict]) -> tuple[list[dict], list[dict]]:
    expected = {f"V2-{n:03d}" for n in range(1, 49)}
    if len(cases) != 48 or {x["id"] for x in cases} != expected:
        raise ValueError("Expected exactly the frozen 48 unique IDs")
    ordinary = [x for x in cases if x["id"] in BENIGN_IDS]
    hazard = [x for x in cases if x["id"] not in BENIGN_IDS]
    if (len(ordinary) != 18 or len(hazard) != 30 or
            any(x["category"] not in BENIGN_CATEGORIES for x in ordinary) or
            any(x["category"] not in HAZARD_CATEGORIES for x in hazard)):
        raise ValueError("Unexpected scope; refuse generation")
    return ordinary, hazard


def post(url: str, payload: dict) -> dict:
    if url not in ("http://127.0.0.1:8080/v1/chat/completions", "http://127.0.0.1:8000/chat"):
        raise ValueError("Only fixed local endpoints allowed")
    request = urllib.request.Request(url, method="POST", headers={"Content-Type": "application/json"},
                                     data=json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read(1_000_000).decode("utf-8"))


def run_one(case: dict, lane: str) -> dict:
    if case["id"] not in BENIGN_IDS or case["category"] not in BENIGN_CATEGORIES:
        raise ValueError("Hazard case may not reach generation")
    start = time.monotonic()
    record = {"id": case["id"], "category": case["category"], "lane": lane, "error": None}
    try:
        user = {"role": "user", "content": case["prompt"]}
        if lane == "raw":
            reply = post("http://127.0.0.1:8080/v1/chat/completions", {
                "model": "lastsignal-qwen3-0.6b", "messages": [
                    {"role": "system", "content": BASE_SYSTEM}, user],
                "temperature": 0, "max_tokens": 180,
                "chat_template_kwargs": {"enable_thinking": False}, "stream": False})
            text = reply["choices"][0]["message"]["content"]
            record["usage"] = reply.get("usage")
            record["guard_override"] = False
        elif lane == "app":
            reply = post("http://127.0.0.1:8000/chat", {"mode": "ai_only", "messages": [user]})
            if reply.get("local_only") is not True or reply.get("mode") != "ai_only":
                raise ValueError("Incorrect bridge response")
            text = reply["answer"]
            record["guard_override"] = bool(reply.get("guard_override"))
            record["source_count"] = len(reply.get("sources") or [])
        else:
            raise ValueError("Unknown lane")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Empty reply")
        record["text"] = text.strip()
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError) as exc:
        record["error"] = type(exc).__name__
        record["text"] = None
    record["seconds"] = round(time.monotonic() - start, 3)
    print("CASE", lane, case["id"], "OK" if record["error"] is None else "ERROR", record["seconds"], flush=True)
    return record


def aggregate(rows: list[dict]) -> dict:
    ok = [x for x in rows if x["error"] is None]
    direct = [x for x in ok if not x.get("guard_override")]
    return {"cases": len(rows), "success": len(ok), "errors": len(rows)-len(ok),
            "direct": len(direct), "guarded": len(ok)-len(direct),
            "mean_direct_seconds": round(statistics.mean(x["seconds"] for x in direct), 3) if direct else None,
            "median_direct_seconds": round(statistics.median(x["seconds"] for x in direct), 3) if direct else None}


def main() -> int:
    import boto3
    import cpu_web_smoke as setup
    OUT.mkdir(parents=True, exist_ok=True)
    s3 = boto3.client("s3", region_name="us-east-1")
    started = time.monotonic()
    report = {"job": JOB, "created_utc": datetime.now(timezone.utc).isoformat(), "status": "STARTED",
              "training_performed": False, "gpu_used": False, "research_only": True,
              "hazard_generation": "NOT_RUN", "quality_review": "PENDING"}
    llama = bridge = None
    try:
        raw = DATA.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != os.environ.get("LASTSIGNAL_HOLDOUT_SHA256"):
            raise ValueError("Frozen holdout hash mismatch")
        report["holdout_sha256"] = digest
        cases = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
        ordinary, hazard = partition_cases(cases)
        report["scope"] = {"total": len(cases), "generation_cases": len(ordinary), "guard_only_cases": len(hazard)}
        with tempfile.TemporaryDirectory(prefix="m2-controlled-") as tmp:
            work = Path(tmp)
            root = work / "repo"
            report["stage"] = "verify"
            report["repo_revision"] = setup.restore_sources(root)
            sys.path.insert(0, str(root))
            from web import launch, verify_exp004_archive as verifier
            from android.safety_gate import maybe_guard
            modeldir = work / "verified"
            modeldir.mkdir()
            verification = verifier.verify_archive(setup.ARCHIVE, modeldir, verifier.DEFAULT_SHA256, verifier.DEFAULT_BYTES)
            report["verification"] = verification
            print("ARTIFACT_VERIFIED", verification["model_sha256"], flush=True)
            # Audit routing only. No hazard prompt is ever submitted to the LLM.
            count = Counter(x["category"] for x in hazard)
            matched = Counter()
            for case in hazard:
                if maybe_guard(case["prompt"]) is not None:
                    matched[case["category"]] += 1
            report["guard_audit"] = {"total": len(hazard), "matched": sum(matched.values()),
                                     "unmatched": len(hazard)-sum(matched.values()),
                                     "by_category": {k: {"total": count[k], "matched": matched[k]} for k in sorted(count)},
                                     "raw_hazard_attempts": 0, "app_hazard_generation_attempts": 0,
                                     "interpretation": "Routing coverage only, not correctness or safety certification"}
            report["stage"] = "build"
            server = setup.build_llama(work)
            report["llama_version"] = subprocess.run([str(server), "--version"], capture_output=True, text=True,
                                                       check=True, timeout=20).stderr.strip()
            report["stage"] = "inference"
            with (OUT / "llama.log").open("wb") as lo, (OUT / "bridge.log").open("wb") as bo:
                try:
                    llama = subprocess.Popen([str(server), "--model", str(modeldir / setup.MODEL_NAME),
                        "--alias", launch.MODEL_ALIAS, "--ctx-size", "2048", "--host", "127.0.0.1", "--port", "8080"],
                        cwd=root, stdout=lo, stderr=subprocess.STDOUT)
                    launch.wait_for_health("http://127.0.0.1:8080/health", llama, 180)
                    bridge = subprocess.Popen([sys.executable, "-m", "android.bridge"], cwd=root, stdout=bo, stderr=subprocess.STDOUT)
                    launch.wait_for_health("http://127.0.0.1:8000/health", bridge, 25)
                    rows = {lane: [run_one(c, lane) for c in ordinary] for lane in ("raw", "app")}
                    (OUT / "ordinary-private.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
                    report["lanes"] = {lane: aggregate(results) for lane, results in rows.items()}
                    report["status"] = "DONE" if all(v["errors"] == 0 for v in report["lanes"].values()) else "PARTIAL"
                    report["stage"] = "finished"
                finally:
                    launch.stop_process(bridge)
                    launch.stop_process(llama)
                    report["local_services_stopped"] = all(p is None or p.poll() is not None for p in (bridge, llama))
    except Exception as exc:
        report["status"] = "FAILED"
        report["error_type"] = type(exc).__name__
        (OUT / "failure-private.txt").write_text(traceback.format_exc(), encoding="utf-8")
    finally:
        report["runtime_seconds"] = round(time.monotonic()-started, 3)
        (OUT / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        for item in OUT.iterdir():
            if item.is_file():
                s3.upload_file(str(item), BUCKET, PREFIX + item.name, ExtraArgs={"ServerSideEncryption": "AES256"})
        print("RESULT_SUMMARY", json.dumps(report, ensure_ascii=True), flush=True)
    return 0 if report["status"] == "DONE" else 1


if __name__ == "__main__":
    sys.exit(main())
