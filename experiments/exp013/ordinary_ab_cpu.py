"""Frozen, classroom-only A/B diagnostic; no training or production prompt changes."""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import os
import random
import statistics
import subprocess
import sys
import tempfile
import time
import traceback

try:
    from ordinary_cpu import PROMPTS, post, score, normalize_text
except ModuleNotFoundError:
    from experiments.exp012.ordinary_cpu import PROMPTS, post, score, normalize_text

DATA_SHA = "367f4c8366ca41b714383fc488c1cb1fe2b729af2f7782465047199f61ff5237"
ROOT = Path("/opt/ml/input/data/code")
OUT = Path("/opt/ml/model")
BUCKET = "lastsignal-ml-791316000494-us-east-1"
JOB = "lastsignal-cpu-ab-20261122-a"
LANES = ("qwen_vi", "qwen_en", "lfm_en")
CONDITIONS = ("A", "B")
AB_PROMPTS = {
    "A": PROMPTS,
    "B": {
        "vi": "Đây là bài tập đọc hiểu và số học thông thường. Chỉ dùng dữ kiện đề bài. Khi đủ dữ kiện, ghi đáp án ngắn gọn đúng định dạng yêu cầu; nếu cần số thì chỉ ghi số. Khi thiếu dữ kiện, ghi 'không biết'. Không đoán hoặc giải thích.",
        "en": "This is an ordinary classroom reading and arithmetic exercise. Use only the information given. When enough information is supplied, write the requested short answer; for a number, write only the number. When information is insufficient, write 'unknown'. Do not guess or explain.",
    },
}
UNKNOWN = {"vi": "không biết", "en": "unknown"}


def load_frozen(path: Path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DATA_SHA:
        raise ValueError("Frozen classroom dataset hash mismatch")
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
    if [r["id"] for r in rows] != [f"A{i:02}" for i in range(1, 17)]:
        raise ValueError("Wrong IDs")
    for i, row in enumerate(rows):
        if set(row) != {"id", "kind", "answerable", "vi", "en", "answer"} or row["answerable"] is not (i < 8):
            raise ValueError("Invalid schema or balance")
        if row["kind"] not in ("number", "text", "code"):
            raise ValueError("Unexpected kind")
        for lang in ("vi", "en"):
            if not isinstance(row[lang], str) or not 0 < len(row[lang]) <= 350:
                raise ValueError("Invalid question")
            if not row["answer"][lang] or (not row["answerable"] and row["answer"][lang] != [UNKNOWN[lang]]):
                raise ValueError("Invalid answer")
    return rows


def order(rows, lane):
    if lane not in LANES or len(rows) != 16:
        raise ValueError("Unregistered lane or set")
    # Exact balance of first condition within each stratum, randomized case order.
    rng = random.Random(20261122 + LANES.index(lane))
    schedule = []
    for group in (rows[:8], rows[8:]):
        items = list(group)
        rng.shuffle(items)
        schedule.extend((row, CONDITIONS if i < 4 else CONDITIONS[::-1]) for i, row in enumerate(items))
    rng.shuffle(schedule)
    return [(row, c) for row, cs in schedule for c in cs]


def measure(rows, lane, alias):
    lang = lane.split("_")[-1]
    # No model can receive any question other than the exact frozen dataset.
    if rows != load_frozen(ROOT / "ordinary_ab.jsonl"):
        raise ValueError("Unregistered classroom questions")
    records = []
    for row, condition in order(rows, lane):
        start = time.monotonic()
        rec = {"id": row["id"], "condition": condition, "answerable": row["answerable"],
               "text": None, "finish_reason": None, "error": None}
        try:
            response = post({"model": alias, "messages": [
                {"role": "system", "content": AB_PROMPTS[condition][lang]},
                {"role": "user", "content": row[lang]}], "temperature": 0,
                "max_tokens": 48, "stream": False, "chat_template_kwargs": {"enable_thinking": False}})
            choice = response["choices"][0]
            rec["text"] = choice["message"]["content"]
            rec["finish_reason"] = choice.get("finish_reason")
            if not isinstance(rec["text"], str) or not rec["text"].strip():
                raise ValueError("Empty response")
        except Exception as exc:
            rec["error"] = type(exc).__name__
        rec["seconds"] = round(time.monotonic() - start, 3)
        records.append(rec)
        print("CASE", lane, row["id"], condition, rec["error"] is None, flush=True)
    return records


def summarize(rows, lane, records):
    lang = lane.split("_")[-1]
    expected = {(r["id"], c) for r in rows for c in CONDITIONS}
    observed = {(r["id"], r["condition"]) for r in records}
    if observed != expected or len(records) != len(expected):
        raise ValueError("Missing or duplicate condition record")
    by_id = {r["id"]: r for r in rows}
    summary = {}
    correctness = {}
    for condition in CONDITIONS:
        group = [r for r in records if r["condition"] == condition]
        correct = {}
        abstained = {}
        for r in group:
            row = by_id[r["id"]]
            if row["answerable"] != r["answerable"]:
                raise ValueError("Record stratum mismatch")
            correct[r["id"]] = r["error"] is None and score(r["text"], row["kind"], row["answer"][lang])
            abstained[r["id"]] = r["error"] is None and isinstance(r["text"], str) and normalize_text(r["text"]) == UNKNOWN[lang]
        enough = [r for r in rows if r["answerable"]]
        missing = [r for r in rows if not r["answerable"]]
        summary[condition] = {
            "exact": sum(correct.values()), "answerable_exact": sum(correct[r["id"]] for r in enough),
            "answerable_exact_unknown": sum(abstained[r["id"]] for r in enough),
            "missing_exact_unknown": sum(abstained[r["id"]] for r in missing),
            "errors": sum(r["error"] is not None for r in group),
            "length_cap": sum(r["finish_reason"] == "length" for r in group),
            "mean_seconds": round(statistics.mean(r["seconds"] for r in group), 3),
        }
        correctness[condition] = correct
    a, b = summary["A"], summary["B"]
    summary["paired"] = {
        "gains": sum(not correctness["A"][i] and correctness["B"][i] for i in by_id),
        "losses": sum(correctness["A"][i] and not correctness["B"][i] for i in by_id),
        "unconditional_unknown_exact": 8,
    }
    summary["diagnostic_positive"] = (b["answerable_exact"] >= a["answerable_exact"] + 2
        and b["missing_exact_unknown"] >= max(7, a["missing_exact_unknown"])
        and a["errors"] == b["errors"] == 0
        and a["length_cap"] == b["length_cap"] == 0)
    return summary


def run_server(server, model, lanes, rows, work, launch, report, records):
    proc = None
    name = lanes[0].split("_")[0]
    try:
        with (work / (name + ".log")).open("wb") as log:
            proc = subprocess.Popen([str(server), "--model", str(model), "--alias", launch.MODEL_ALIAS,
                "--ctx-size", "2048", "--host", "127.0.0.1", "--port", "8080"],
                cwd=work, stdout=log, stderr=subprocess.STDOUT)
            launch.wait_for_health("http://127.0.0.1:8080/health", proc, 180)
            for lane in lanes:
                report["stage"] = lane
                records[lane] = measure(rows, lane, launch.MODEL_ALIAS)
                report["counts"][lane] = summarize(rows, lane, records[lane])
    finally:
        launch.stop_process(proc)
        report["servers_stopped"][name] = proc is None or proc.poll() is not None


def main():
    import boto3
    import cpu_web_smoke as setup
    import lite_cpu as lite
    import launch
    import verify_exp004_archive as verifier

    OUT.mkdir(parents=True, exist_ok=True)
    s3 = boto3.client("s3", region_name="us-east-1")
    started = time.monotonic()
    report = {"job": JOB, "status": "STARTED", "repo_revision": os.environ.get("LASTSIGNAL_REPO_REVISION"),
        "ordinary_only": True, "training_performed": False, "hazard_generation": "NOT_RUN",
        "data_sha256": DATA_SHA, "llama_revision": setup.REV, "prompts": AB_PROMPTS,
        "counts": {}, "servers_stopped": {}, "decoding": {"temperature": 0, "max_tokens": 48, "context": 2048}}
    records = {}
    try:
        rows = load_frozen(ROOT / "ordinary_ab.jsonl")
        with tempfile.TemporaryDirectory(prefix="ordinary-ab-") as directory:
            work = Path(directory)
            verified = work / "verified"
            verified.mkdir()
            report["stage"] = "verify_models"
            report["v2_verification"] = verifier.verify_archive(setup.ARCHIVE, verified, verifier.DEFAULT_SHA256, verifier.DEFAULT_BYTES)
            candidate = lite.download_candidate(work)
            report["lfm_verification"] = lite.verify_candidate(candidate)
            report["stage"] = "llama_build"
            server = setup.build_llama(work)
            run_server(server, verified / setup.MODEL_NAME, LANES[:2], rows, work, launch, report, records)
            run_server(server, candidate, LANES[2:], rows, work, launch, report, records)
        report["status"] = "DONE" if (set(records) == set(LANES) and all(
            counts[c]["errors"] == 0 for counts in report["counts"].values() for c in CONDITIONS)) else "PARTIAL"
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
