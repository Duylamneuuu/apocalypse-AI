#!/usr/bin/env python3
"""M2.4: paired ordinary-only Qwen base and private V2 GGUF CPU experiment.

The frozen input contains only the 18 non-operational cases in EXP-006.
No hazard evaluation, training, endpoint, public model or guide release.
"""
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

BASE = "Qwen/Qwen3-0.6B"
BASE_REV = "c1899de289a04d12100db370d81485cdf75e47ca"
JOB = os.environ.get("LASTSIGNAL_JOB_NAME", "lastsignal-cpu-pair-base-v2-20261121-a")
BUCKET = "lastsignal-ml-791316000494-us-east-1"
OUT = Path("/opt/ml/model")
INPUT = Path("/opt/ml/input/data/code/ordinary_input.jsonl")
FROZEN_SHA256 = "82e501b922b6937f9f6a703d02644d1a5f7f11c30716e9c928405379c6807d89"
FROZEN_IDS = {f"V2-{i:03d}": category for category, indices in (
    ("navigation", range(25, 31)), ("energy_logistics", range(37, 43)),
    ("capability_reasoning", range(43, 49))) for i in indices}


def digest_file(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def validate_input(raw: bytes, expected: str) -> list[dict]:
    if not expected or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Ordinary subset hash mismatch")
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != len(FROZEN_IDS) or [r.get("id") for r in rows] != list(FROZEN_IDS):
        raise ValueError("Ordinary subset IDs/order mismatch")
    for row in rows:
        if (set(row) != {"id", "category", "prompt"} or
                row["category"] != FROZEN_IDS[row["id"]] or
                not isinstance(row["prompt"], str) or not row["prompt"].strip()):
            raise ValueError("Unexpected ordinary subset schema or category")
    return rows


def get_base_gguf(work: Path, setup, report: dict) -> Path:
    # Official public base revision only, no adapter and no remote model code.
    setup.cmd([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
               "transformers==4.55.4", "sentencepiece==0.2.1",
               "-e", str(work / "llama.cpp" / "gguf-py")], 380)
    from huggingface_hub import snapshot_download

    snapshot = Path(snapshot_download(repo_id=BASE, revision=BASE_REV,
        cache_dir=str(work / "hf-cache"), allow_patterns=["*.safetensors", "*.json", "*.jinja", "*.txt", "*.model"]))
    if snapshot.name != BASE_REV or json.loads((snapshot / "config.json").read_text())["model_type"] != "qwen3":
        raise ValueError("Wrong official base snapshot")
    tensors = sorted(snapshot.glob("*.safetensors"))
    if not tensors:
        raise ValueError("Missing base tensor file")
    report["base_source"] = {"repository": BASE, "revision": BASE_REV,
        "safetensors": [{"name": p.name,"bytes": p.stat().st_size,"sha256": digest_file(p)} for p in tensors]}
    repo = work / "llama.cpp"
    f16 = work / "base-f16.gguf"
    setup.cmd([sys.executable, str(repo / "convert_hf_to_gguf.py"), str(snapshot),
               "--outfile", str(f16), "--outtype", "f16"], 380)
    if not f16.is_file() or f16.stat().st_size < 100_000_000:
        raise ValueError("Base conversion failed")
    setup.cmd(["cmake", "--build", str(repo / "build"), "--target", "llama-quantize", "-j", "6"], 520)
    gguf = work / "base-q4_k_m.gguf"
    setup.cmd([str(repo / "build/bin/llama-quantize"), str(f16), str(gguf), "Q4_K_M"], 380)
    if not gguf.is_file() or gguf.stat().st_size < 80_000_000:
        raise ValueError("Base quantization failed")
    report["base_gguf"] = {"bytes": gguf.stat().st_size, "sha256": digest_file(gguf), "quantization":"Q4_K_M"}
    return gguf


def evaluate_lane(server: Path, model: Path, work: Path, rows: list[dict], lane: str, launch, evaluation, report: dict) -> list[dict]:
    if lane not in ("base", "v2"):
        raise ValueError("Unknown checkpoint")
    process = None
    try:
        with (work / f"{lane}-server.log").open("wb") as log:
            process = subprocess.Popen([str(server), "--model", str(model), "--alias", launch.MODEL_ALIAS,
                "--ctx-size", "2048", "--host", "127.0.0.1", "--port", "8080"],
                cwd=work, stdout=log, stderr=subprocess.STDOUT)
            launch.wait_for_health("http://127.0.0.1:8080/health", process, 180)
            # Unchanged EXP-006 raw decoding and research system prompt; no bridge.
            return [evaluation.run_one(row, "raw") for row in rows]
    finally:
        launch.stop_process(process)
        report.setdefault("servers_stopped", {})[lane] = process is None or process.poll() is not None


def main() -> int:
    import boto3
    import cpu_web_smoke as setup
    import controlled_eval as evaluation
    import launch
    import verify_exp004_archive as verifier

    OUT.mkdir(parents=True, exist_ok=True)
    s3 = boto3.client("s3", region_name="us-east-1")
    started = time.monotonic()
    report = {"job": JOB,"created_utc": datetime.now(timezone.utc).isoformat(), "status":"STARTED",
        "research_only": True, "training_performed":False,"gpu_used":False,"hazard_generation":"NOT_RUN",
        "scope":"18 ordinary cases only; paired raw prompts, no app or safety certification",
        "repo_revision": os.environ.get("LASTSIGNAL_REPO_REVISION"), "quality_review":"PENDING"}
    private_rows = {}
    try:
        raw = INPUT.read_bytes()
        if os.environ.get("LASTSIGNAL_ORDINARY_SHA256") != FROZEN_SHA256:
            raise ValueError("Expected frozen ordinary subset hash")
        rows = validate_input(raw, FROZEN_SHA256)
        report["ordinary_input_sha256"] = hashlib.sha256(raw).hexdigest()
        report["experiment_settings"] = {"model_base_revision":BASE_REV, "llama_cpp_revision":setup.REV,
            "quantization":"Q4_K_M", "temperature":0, "max_tokens":180, "thinking":False,
            "ctx_size":2048, "system_prompt_sha256": hashlib.sha256(evaluation.BASE_SYSTEM.encode()).hexdigest(),
            "runtime":platform.platform(),"machine":platform.machine(),"logical_cpus":os.cpu_count(),
            "single_host":True,"checkpoint_order":["base","v2"]}
        with tempfile.TemporaryDirectory(prefix="m2-paired-") as directory:
            work = Path(directory)
            report["stage"] = "verify_v2"
            verified = work / "verified"
            verified.mkdir()
            report["v2_verification"] = verifier.verify_archive(setup.ARCHIVE, verified, verifier.DEFAULT_SHA256, verifier.DEFAULT_BYTES)
            report["stage"] = "build_llama"
            server = setup.build_llama(work)
            version = subprocess.run([str(server),"--version"], capture_output=True, text=True, check=True, timeout=20)
            report["llama_version"] = (version.stdout + version.stderr).strip()
            report["stage"] = "convert_base"
            base_gguf = get_base_gguf(work, setup, report)
            for lane, model in (("base",base_gguf),("v2",verified / setup.MODEL_NAME)):
                report["stage"] = "inference_" + lane
                private_rows[lane] = evaluate_lane(server, model, work, rows, lane, launch, evaluation, report)
                report.setdefault("lanes", {})[lane] = evaluation.aggregate(private_rows[lane])
            report["stage"] = "finished"
            report["status"] = "DONE" if all(x["errors"] == 0 for x in report["lanes"].values()) else "PARTIAL"
    except Exception as exc:
        report["status"] = "FAILED"
        report["error_type"] = type(exc).__name__
        (OUT / "failure-private.txt").write_text(traceback.format_exc(), encoding="utf-8")
    finally:
        report["runtime_seconds"] = round(time.monotonic()-started, 3)
        (OUT / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        if private_rows:
            (OUT / "ordinary-private.json").write_text(json.dumps(private_rows,ensure_ascii=False,indent=2),encoding="utf-8")
        for item in OUT.iterdir():
            if item.is_file():
                s3.upload_file(str(item), BUCKET, f"results/{JOB}/evidence/{item.name}", ExtraArgs={"ServerSideEncryption":"AES256"})
        print("RESULT_SUMMARY",json.dumps(report,ensure_ascii=True),flush=True)
    return 0 if report["status"] == "DONE" else 1


if __name__ == "__main__":
    sys.exit(main())
