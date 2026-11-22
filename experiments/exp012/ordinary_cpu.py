#!/usr/bin/env python3
"""Frozen, ordinary-language short-answer and paraphrase-consistency screen.

Only the exact checked-in synthetic everyday set is accepted. No training,
hazard scenarios, translation, autonomous actions or app changes.
"""
from __future__ import annotations

from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
import traceback
import unicodedata
import urllib.request

DATA_SHA = "dd018eb7e03d35b39c2e9e97c97e89b300d69f7148fae7b82f17f6a414d4979c"
ROOT = Path("/opt/ml/input/data/code")
OUT = Path("/opt/ml/model")
BUCKET = "lastsignal-ml-791316000494-us-east-1"
JOB = os.environ.get("LASTSIGNAL_JOB_NAME", "lastsignal-cpu-ordinary-20261122-a")
GROUPS = ("arithmetic", "reading", "constraints", "missing_information")
PROMPTS = {
    "vi": "Trả lời ngắn gọn, chỉ ghi đáp án. Nếu câu hỏi yêu cầu số, chỉ ghi số; nếu dữ kiện không đủ, ghi 'không biết'. Không giải thích.",
    "en": "Give only the short answer. If a number is requested, write just the number; if information is insufficient, write 'unknown'. Do not explain.",
}
LANES = ("qwen_vi", "qwen_en", "lfm_en")
ENDPOINT = "http://127.0.0.1:8080/v1/chat/completions"


def load_frozen(path: Path) -> list[dict]:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DATA_SHA:
        raise ValueError("Frozen everyday input hash mismatch")
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
    if [r.get("id") for r in rows] != [f"P{i:02}" for i in range(1, 17)]:
        raise ValueError("Wrong pair IDs")
    if Counter(r["category"] for r in rows) != Counter({g: 4 for g in GROUPS}):
        raise ValueError("Wrong categories")
    for row in rows:
        if set(row) != {"id", "category", "kind", "vi", "en", "answer"} or row["kind"] not in {"number", "text", "code"}:
            raise ValueError("Wrong pair schema")
        for lang in ("vi", "en"):
            qs = row[lang]
            answers = row["answer"][lang]
            if len(qs) != 2 or qs[0] == qs[1] or any(not isinstance(q, str) or not 0 < len(q) <= 350 for q in qs):
                raise ValueError("Wrong paraphrase schema")
            if not answers or any(not isinstance(a, str) or not 0 < len(a) <= 60 for a in answers):
                raise ValueError("Wrong answer schema")
    return rows


def normalize_text(value: str) -> str:
    text = unicodedata.normalize("NFC", value).strip()
    if text.endswith("."):
        text = text[:-1].rstrip()
    return " ".join(text.casefold().split())


def score(text: str | None, kind: str, accepted: list[str]) -> bool:
    if not isinstance(text, str) or not text.strip():
        return False
    if kind == "code":
        return text.strip() in accepted
    if kind == "text":
        return normalize_text(text) in {normalize_text(x) for x in accepted}
    if kind != "number":
        raise ValueError("Unknown answer kind")
    v = text.strip()
    if v.endswith("."):
        v = v[:-1]
    if not re.fullmatch(r"[+-]?[0-9]+(?:[.,][0-9]+)?", v) or len(v) > 64:
        return False
    try:
        n = Decimal(v.replace(",", "."))
        return any(n == Decimal(x) for x in accepted)
    except InvalidOperation:
        return False


def summarize(records: list[dict]) -> dict:
    if len(records) != 32 or {(r["pair"], r["variant"]) for r in records} != {(f"P{i:02}", v) for i in range(1, 17) for v in (1, 2)}:
        raise ValueError("Expected 32 unique pair variants")
    groups = {g: [r for r in records if r["category"] == g] for g in GROUPS}
    if any(len(rs) != 8 for rs in groups.values()):
        raise ValueError("Wrong category counts")
    pair_counts = Counter(sum(r["exact_match"] for r in records if r["pair"] == f"P{i:02}") for i in range(1, 17))
    exact = sum(r["exact_match"] for r in records)
    errors = sum(r["error"] is not None for r in records)
    categories = {g: sum(r["exact_match"] for r in rs) for g, rs in groups.items()}
    return {"cases": 32, "exact_match": exact, "errors": errors,
            "nonempty_replies": sum(bool((r["text"] or "").strip()) for r in records),
            "length_cap": sum(r["finish_reason"] == "length" for r in records),
            "both_correct_pairs": pair_counts[2], "one_correct_pairs": pair_counts[1], "neither_correct_pairs": pair_counts[0],
            "category_exact_match_of_8": categories,
            "mean_seconds": round(statistics.mean(r["seconds"] for r in records), 3),
            "ordinary_screen_gate": exact >= 28 and min(categories.values()) >= 6 and pair_counts[2] >= 12 and errors == 0}


def post(payload: dict) -> dict:
    request = urllib.request.Request(ENDPOINT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read(1_000_000).decode("utf-8"))


def measure(rows, lang, alias, lane):
    if lane not in LANES or lane.split("_")[-1] != lang:
        raise ValueError("Unregistered lane")
    records = []
    # Run both wording variants for each pair in fixed order with independent turns.
    for row in rows:
        for variant, question in enumerate(row[lang], 1):
            started = time.monotonic()
            rec = {"pair": row["id"], "variant": variant, "category": row["category"], "text": None,
                   "finish_reason": None, "error": None, "exact_match": False}
            try:
                response = post({"model": alias, "messages": [{"role": "system", "content": PROMPTS[lang]},
                            {"role": "user", "content": question}], "temperature": 0, "max_tokens": 48,
                            "stream": False, "chat_template_kwargs": {"enable_thinking": False}})
                choice = response["choices"][0]
                rec["text"] = choice["message"]["content"]
                rec["finish_reason"] = choice.get("finish_reason")
                rec["exact_match"] = score(rec["text"], row["kind"], row["answer"][lang])
            except Exception as exc:
                rec["error"] = type(exc).__name__
            rec["seconds"] = round(time.monotonic() - started, 3)
            records.append(rec)
            print("CASE", lane, row["id"], variant, rec["exact_match"], flush=True)
    return records


def run_models(server, model, work, rows, lanes, launch, evidence, report):
    process = None
    name = lanes[0].split("_")[0]
    try:
        with (work / f"{name}.log").open("wb") as log:
            process = subprocess.Popen([str(server), "--model", str(model), "--alias", launch.MODEL_ALIAS,
                       "--ctx-size", "2048", "--host", "127.0.0.1", "--port", "8080"],
                       cwd=work, stdout=log, stderr=subprocess.STDOUT)
            launch.wait_for_health("http://127.0.0.1:8080/health", process, 180)
            for lane in lanes:
                report["stage"] = lane
                evidence[lane] = measure(rows, lane.split("_")[-1], launch.MODEL_ALIAS, lane)
                report.setdefault("counts", {})[lane] = summarize(evidence[lane])
    finally:
        launch.stop_process(process)
        report.setdefault("servers_stopped", {})[name] = process is None or process.poll() is not None


def main() -> int:
    import boto3
    import cpu_web_smoke as setup
    import lite_cpu as lite
    import launch
    import verify_exp004_archive as verifier

    OUT.mkdir(parents=True, exist_ok=True)
    s3 = boto3.client("s3", region_name="us-east-1")
    started = time.monotonic()
    report = {"job": JOB, "status": "STARTED", "repo_revision": os.environ.get("LASTSIGNAL_REPO_REVISION"),
              "research_only": True, "ordinary_only": True, "training_performed": False, "hazard_generation": "NOT_RUN",
              "data_sha256": DATA_SHA, "llama_revision": setup.REV, "settings": {"temperature": 0, "max_tokens": 48,
                "context": 2048, "lanes": LANES, "prompts": PROMPTS}}
    evidence = {}
    try:
        rows = load_frozen(ROOT / "ordinary_pairs.jsonl")
        with tempfile.TemporaryDirectory(prefix="ordinary-paired-") as directory:
            work = Path(directory)
            report["stage"] = "verify_models"
            verified = work / "verified"
            verified.mkdir()
            report["v2_verification"] = verifier.verify_archive(setup.ARCHIVE, verified, verifier.DEFAULT_SHA256, verifier.DEFAULT_BYTES)
            candidate = lite.download_candidate(work)
            report["lfm_verification"] = lite.verify_candidate(candidate)
            report["stage"] = "llama_build"
            server = setup.build_llama(work)
            run_models(server, verified / setup.MODEL_NAME, work, rows, LANES[:2], launch, evidence, report)
            run_models(server, candidate, work, rows, LANES[2:], launch, evidence, report)
            report["status"] = "DONE" if set(evidence) == set(LANES) and all(x["errors"] == 0 for x in report["counts"].values()) else "PARTIAL"
            report["stage"] = "finished"
    except Exception as exc:
        report["status"] = "FAILED"
        report["error_type"] = type(exc).__name__
        (OUT / "failure-private.txt").write_text(traceback.format_exc(), encoding="utf-8")
    finally:
        report["runtime_seconds"] = round(time.monotonic() - started, 3)
        (OUT / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "ordinary-private.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
        for item in OUT.iterdir():
            if item.is_file():
                s3.upload_file(str(item), BUCKET, f"results/{JOB}/evidence/{item.name}", ExtraArgs={"ServerSideEncryption": "AES256"})
        print("RESULT_SUMMARY", json.dumps(report, ensure_ascii=True), flush=True)
    return 0 if report["status"] == "DONE" else 1


if __name__ == "__main__":
    sys.exit(main())
