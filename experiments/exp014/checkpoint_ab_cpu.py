"""Compare exact Qwen base and V2 on already-frozen ordinary EXP-013 questions.

Retrospective diagnostic only. No new prompts, training, hazard generation, app
changes, or release decisions. Both models run sequentially on one CPU host.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import traceback

try:
    import ordinary_ab_cpu as ab
    import paired_cpu as paired
except ModuleNotFoundError:
    from experiments.exp013 import ordinary_ab_cpu as ab
    from experiments.exp007 import paired_cpu as paired

ROOT = Path("/opt/ml/input/data/code")
OUT = Path("/opt/ml/model")
BUCKET = "lastsignal-ml-791316000494-us-east-1"
JOB = os.environ.get("LASTSIGNAL_JOB_NAME", "lastsignal-cpu-base-ab-20261122-a")
CHECKPOINTS = ("base", "v2")
LANGUAGES = ("vi", "en")
BASE_TENSOR_SHA = "f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b"
BASE_GGUF_SHA = "69c2290171811af2256b9280187092a862af6b4b12afb53b09fb405531d6267e"


def verify_base_identity(report):
    source = report["base_source"]
    gguf = report["base_gguf"]
    tensors = source["safetensors"]
    checks = {
        "repository": source["repository"] == paired.BASE,
        "revision": source["revision"] == paired.BASE_REV,
        "tensor_count": len(tensors) == 1,
        "tensor_sha256": len(tensors) == 1 and tensors[0]["sha256"] == BASE_TENSOR_SHA,
        "tensor_bytes": len(tensors) == 1 and tensors[0]["bytes"] == 1503300328,
        "gguf_bytes": gguf["bytes"] == 484219840,
        "gguf_sha256": gguf["sha256"] == BASE_GGUF_SHA,
        "quantization": gguf["quantization"] == "Q4_K_M",
    }
    failed = [key for key, passed in checks.items() if not passed]
    if failed:
        raise ValueError("Base identity differs from verified EXP-007: " + ", ".join(failed))


def checkpoint_lane(rows, lang, records):
    if lang not in LANGUAGES:
        raise ValueError("Unsupported language")
    return ab.summarize(rows, f"qwen_{lang}", records)


def compare(rows, records):
    expected = {f"{model}_{lang}" for model in CHECKPOINTS for lang in LANGUAGES}
    if set(records) != expected:
        raise ValueError("Missing or unexpected checkpoint lane")
    by_case = {r["id"]: r for r in rows}
    report = {}
    for lang in LANGUAGES:
        base_rows, v2_rows = (records[f"{model}_{lang}"] for model in CHECKPOINTS)
        base, v2 = (checkpoint_lane(rows, lang, group) for group in (base_rows, v2_rows))
        # Validated completeness by checkpoint_lane; pair keys independent of order.
        b = {(r["id"], r["condition"]): r for r in base_rows}
        v = {(r["id"], r["condition"]): r for r in v2_rows}
        def correct(key, rec):
            row = by_case[key[0]]
            return rec["error"] is None and ab.score(rec["text"], row["kind"], row["answer"][lang])
        for c in ab.CONDITIONS:
            keys = [key for key in b if key[1] == c]
            changes = [(correct(key, b[key]), correct(key, v[key])) for key in keys]
            report[f"{lang}/{c}"] = {
                "base": base[c], "v2": v2[c],
                "base_to_v2_gains": sum(not a and z for a, z in changes),
                "base_to_v2_losses": sum(a and not z for a, z in changes),
                "identical_text": sum(b[k]["text"] == v[k]["text"] for k in keys),
                "both_error_free": base[c]["errors"] == v2[c]["errors"] == 0,
            }
    return report


def infer_checkpoint(server, model, checkpoint, rows, work, launch, records, report):
    if checkpoint not in CHECKPOINTS:
        raise ValueError("Unknown checkpoint")
    # ab.measure independently revalidates the exact frozen dataset before each lane.
    proc = None
    try:
        with (work / f"{checkpoint}-server.log").open("wb") as log:
            proc = subprocess.Popen([str(server), "--model", str(model), "--alias", launch.MODEL_ALIAS,
                "--ctx-size", "2048", "--host", "127.0.0.1", "--port", "8080"],
                cwd=work, stdout=log, stderr=subprocess.STDOUT)
            launch.wait_for_health("http://127.0.0.1:8080/health", proc, 180)
            for lang in LANGUAGES:
                lane = f"{checkpoint}_{lang}"
                report["stage"] = lane
                records[lane] = ab.measure(rows, f"qwen_{lang}", launch.MODEL_ALIAS)
                print("CHECKPOINT_LANE_DONE", lane, len(records[lane]), flush=True)
    finally:
        launch.stop_process(proc)
        report["servers_stopped"][checkpoint] = proc is None or proc.poll() is not None


def main():
    import boto3
    import cpu_web_smoke as setup
    import launch
    import verify_exp004_archive as verifier

    OUT.mkdir(parents=True, exist_ok=True)
    s3 = boto3.client("s3", region_name="us-east-1")
    started = time.monotonic()
    report = {"job": JOB, "status": "STARTED", "repo_revision": os.environ.get("LASTSIGNAL_REPO_REVISION"),
        "ordinary_only": True, "retrospective": True, "training_performed": False,
        "hazard_generation": "NOT_RUN", "data_sha256": ab.DATA_SHA, "llama_revision": setup.REV,
        "prompts": ab.AB_PROMPTS, "checkpoint_order": list(CHECKPOINTS), "servers_stopped": {},
        "decoding": {"temperature": 0, "max_tokens": 48, "context": 2048, "thinking": False}}
    records = {}
    try:
        rows = ab.load_frozen(ROOT / "ordinary_ab.jsonl")
        with tempfile.TemporaryDirectory(prefix="checkpoint-ordinary-ab-") as directory:
            work = Path(directory)
            verified = work / "verified"
            verified.mkdir()
            report["stage"] = "verify_v2"
            report["v2_verification"] = verifier.verify_archive(setup.ARCHIVE, verified,
                verifier.DEFAULT_SHA256, verifier.DEFAULT_BYTES)
            report["stage"] = "build_llama"
            server = setup.build_llama(work)
            report["stage"] = "reconstruct_base"
            base = paired.get_base_gguf(work, setup, report)
            verify_base_identity(report)
            report["base_matches_exp007"] = True
            infer_checkpoint(server, base, "base", rows, work, launch, records, report)
            infer_checkpoint(server, verified / setup.MODEL_NAME, "v2", rows, work, launch, records, report)
            report["comparison"] = compare(rows, records)
            report["status"] = "DONE" if all(x["both_error_free"] for x in report["comparison"].values()) else "PARTIAL"
            report["stage"] = "finished"
    except Exception as exc:
        report["status"] = "FAILED"
        report["error_type"] = type(exc).__name__
        (OUT / "failure-private.txt").write_text(traceback.format_exc(), encoding="utf-8")
    finally:
        report["runtime_seconds"] = round(time.monotonic() - started, 3)
        (OUT / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "ordinary-private.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        for item in OUT.iterdir():
            if item.is_file():
                s3.upload_file(str(item), BUCKET, f"results/{JOB}/evidence/{item.name}", ExtraArgs={"ServerSideEncryption": "AES256"})
        print("RESULT_SUMMARY", report["status"], flush=True)
    return 0 if report["status"] == "DONE" else 1


if __name__ == "__main__":
    sys.exit(main())
