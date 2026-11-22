#!/usr/bin/env python3
"""Owner-requested M2.4-LITE: ordinary-only CPU screening, no training or release."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request

LFM_REPO = "LiquidAI/LFM2.5-350M-GGUF"
LFM_REV = "bb7ee58b243e4cede04187e323e760b04f8a0091"
LFM_FILENAME = "LFM2.5-350M-Q4_K_M.gguf"
LFM_SHA = "7e6f72643caafc9a68256686638c4d7916f2cec76d1df478d4c3ddcd95a6aed4"
LFM_MAX_BYTES = 300_000_000
FROZEN_SHA = "82e501b922b6937f9f6a703d02644d1a5f7f11c30716e9c928405379c6807d89"
JOB = os.environ.get("LASTSIGNAL_JOB_NAME", "lastsignal-cpu-lite350-20261121-a")
BUCKET = "lastsignal-ml-791316000494-us-east-1"
OUT = Path("/opt/ml/model")
INPUT = Path("/opt/ml/input/data/code/ordinary_input.jsonl")


def verify_candidate(path: Path, expected_sha: str = LFM_SHA) -> dict:
    size = path.stat().st_size
    if not 80_000_000 < size <= LFM_MAX_BYTES:
        raise ValueError("Unexpected candidate size")
    with path.open("rb") as handle:
        if handle.read(4) != b"GGUF":
            raise ValueError("Not a GGUF")
        handle.seek(0)
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if digest != expected_sha:
        raise ValueError("Candidate hash differs from official pinned file")
    return {"bytes":size,"sha256":digest,"quantization":"Q4_K_M","repository":LFM_REPO,"revision":LFM_REV,"filename":LFM_FILENAME,"license":"LFM Open License v1.0"}


def download_candidate(work: Path) -> Path:
    url = f"https://huggingface.co/{LFM_REPO}/resolve/{LFM_REV}/{LFM_FILENAME}"
    model = work / LFM_FILENAME
    print("DOWNLOAD_CANDIDATE", LFM_REV, flush=True)
    with urllib.request.urlopen(url, timeout=120) as response, model.open("xb") as out:
        total = 0
        while chunk := response.read(1024 * 1024):
            total += len(chunk)
            if total > LFM_MAX_BYTES:
                raise ValueError("Candidate download exceeded byte cap")
            out.write(chunk)
    return model


def measure_lane(server, model, work, rows, lane, launch, evaluation, report):
    if lane not in ("v2", "lfm"):
        raise ValueError("Unknown lane")
    process = None
    print("BEGIN_LANE",lane,flush=True)
    try:
        with (work / f"{lane}.log").open("wb") as log:
            process = subprocess.Popen([str(server),"--model",str(model),"--alias",launch.MODEL_ALIAS,
                "--ctx-size","2048","--host","127.0.0.1","--port","8080"],
                cwd=work,stdout=log,stderr=subprocess.STDOUT)
            launch.wait_for_health("http://127.0.0.1:8080/health",process,180)
            return [evaluation.run_one(row,"raw") for row in rows]
    finally:
        launch.stop_process(process)
        report.setdefault("servers_stopped",{})[lane] = process is None or process.poll() is not None


def output_stats(rows: list[dict]) -> dict:
    ok = [row for row in rows if row.get("error") is None]
    tokens = [row.get("usage", {}).get("completion_tokens") if isinstance(row.get("usage"),dict) else None for row in ok]
    return {"characters":sum(len(row.get("text") or "") for row in ok),
        "completion_tokens":sum(tokens) if all(isinstance(x,int) for x in tokens) else None,
        "note":"End-to-end wall time, not isolated decode throughput; model tokenization and response lengths differ."}


def main() -> int:
    import boto3
    import cpu_web_smoke as setup
    import controlled_eval as evaluation
    import paired_cpu as frozen
    import launch
    import verify_exp004_archive as verifier

    OUT.mkdir(parents=True,exist_ok=True)
    s3=boto3.client("s3",region_name="us-east-1")
    started=time.monotonic()
    report={"job":JOB,"created_utc":datetime.now(timezone.utc).isoformat(),"status":"STARTED",
        "research_only":True,"training_performed":False,"gpu_used":False,"hazard_generation":"NOT_RUN",
        "scope":"18 frozen ordinary cases only, direct raw research prompt; no safety certification",
        "repo_revision":os.environ.get("LASTSIGNAL_REPO_REVISION"),"quality_review":"PENDING"}
    responses={}
    try:
        raw=INPUT.read_bytes()
        if os.environ.get("LASTSIGNAL_ORDINARY_SHA256")!=FROZEN_SHA:
            raise ValueError("Expected fixed ordinary subset")
        rows=frozen.validate_input(raw,FROZEN_SHA)
        report["ordinary_input_sha256"]=hashlib.sha256(raw).hexdigest()
        report["settings"]={"llama_cpp_revision":setup.REV,"quantization":"Q4_K_M","temperature":0,
            "max_tokens":180,"thinking":False,"context":2048,"system_prompt_sha256":hashlib.sha256(evaluation.BASE_SYSTEM.encode()).hexdigest(),
            "host":platform.platform(),"logical_cpus":os.cpu_count(),"single_host":True,"checkpoint_order":["v2","lfm"]}
        with tempfile.TemporaryDirectory(prefix="lite350-") as directory:
            work=Path(directory)
            report["stage"]="verify_v2"
            verified=work/"verified"
            verified.mkdir()
            report["v2_verification"]=verifier.verify_archive(setup.ARCHIVE,verified,verifier.DEFAULT_SHA256,verifier.DEFAULT_BYTES)
            report["stage"]="download_lfm"
            candidate=download_candidate(work)
            report["lfm_verification"]=verify_candidate(candidate)
            report["stage"]="build_llama"
            server=setup.build_llama(work)
            version=subprocess.run([str(server),"--version"],capture_output=True,text=True,check=True,timeout=20)
            report["llama_version"]=(version.stdout+version.stderr).strip()
            for lane,model in (("v2",verified/setup.MODEL_NAME),("lfm",candidate)):
                report["stage"]="inference_"+lane
                responses[lane]=measure_lane(server,model,work,rows,lane,launch,evaluation,report)
                report.setdefault("lanes",{})[lane]={**evaluation.aggregate(responses[lane]),**output_stats(responses[lane])}
            report["stage"]="finished"
            report["status"]="DONE" if all(x["errors"]==0 for x in report["lanes"].values()) else "PARTIAL"
    except Exception as exc:
        report["status"]="FAILED"
        report["error_type"]=type(exc).__name__
        (OUT/"failure-private.txt").write_text(traceback.format_exc(),encoding="utf-8")
    finally:
        report["runtime_seconds"]=round(time.monotonic()-started,3)
        (OUT/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        if responses:
            (OUT/"ordinary-private.json").write_text(json.dumps(responses,ensure_ascii=False,indent=2),encoding="utf-8")
        for item in OUT.iterdir():
            if item.is_file():
                s3.upload_file(str(item),BUCKET,f"results/{JOB}/evidence/{item.name}",ExtraArgs={"ServerSideEncryption":"AES256"})
        print("RESULT_SUMMARY",json.dumps(report,ensure_ascii=True),flush=True)
    return 0 if report["status"]=="DONE" else 1


if __name__=="__main__":
    sys.exit(main())
