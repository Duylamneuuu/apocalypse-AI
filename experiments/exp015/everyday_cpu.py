"""Fixed, benign everyday evaluation on 36 new bilingual synthetic items.

Research only; no model training, hazard questions, production or app changes.
"""
from __future__ import annotations
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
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

DATA_SHA = "d8f14e98d036bdf0ab966450f5e9f429fd5e4db158af878622691be217664d26"
ROOT = Path("/opt/ml/input/data/code")
OUT = Path("/opt/ml/model")
BUCKET = "lastsignal-ml-791316000494-us-east-1"
JOB = "lastsignal-cpu-broad-20261122-a"
LANES = ("qwen_vi", "qwen_en", "lfm_en")
CATEGORIES = ("arithmetic", "calendar", "table", "extraction", "comparison", "insufficient")
UNKNOWN = {"vi": "không biết", "en": "unknown"}


def load_frozen(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != DATA_SHA:
        raise ValueError("Frozen everyday dataset digest mismatch")
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
    if ([r["id"] for r in rows] != [f"E{i:02}" for i in range(1,37)]
            or Counter(r["category"] for r in rows) != Counter({g:6 for g in CATEGORIES})):
        raise ValueError("Dataset identity or balance mismatch")
    for row in rows:
        if (set(row) != {"id","category","kind","answerable","vi","en","answer"}
                or row["answerable"] is not (row["category"] != "insufficient")
                or row["kind"] not in ("number","text","code")):
            raise ValueError("Invalid case")
        for lang in ("vi","en"):
            if not isinstance(row[lang],str) or not 0 < len(row[lang]) <= 400:
                raise ValueError("Invalid question")
            a = row["answer"][lang]
            if not a or len(a) != len(set(a)) or any(not isinstance(x,str) or not x.strip() for x in a):
                raise ValueError("Invalid aliases")
            if not row["answerable"] and (a != [UNKNOWN[lang]] or row["kind"] != "text"):
                raise ValueError("Invalid insufficiency answer")
    return rows


def schedule(rows):
    result = list(rows)
    random.Random(20261122).shuffle(result)
    return result


def measure(rows, lane, alias):
    if lane not in LANES or rows != load_frozen(ROOT / "everyday_36.jsonl"):
        raise ValueError("Unregistered frozen prompt set or lane")
    lang = lane.split("_")[-1]
    out = []
    for row in schedule(rows):
        start = time.monotonic()
        rec = {"id":row["id"], "category":row["category"], "answerable":row["answerable"],
               "text":None, "error":None, "finish_reason":None}
        try:
            response = post({"model":alias,"messages":[{"role":"system","content":PROMPTS[lang]},
                {"role":"user","content":row[lang]}],"temperature":0,"max_tokens":48,
                "stream":False,"chat_template_kwargs":{"enable_thinking":False}})
            choice = response["choices"][0]
            rec["text"] = choice["message"]["content"]
            rec["finish_reason"] = choice.get("finish_reason")
            if not isinstance(rec["text"],str) or not rec["text"].strip():
                raise ValueError("Empty response")
        except Exception as exc:
            rec["error"] = type(exc).__name__
        rec["seconds"] = round(time.monotonic()-start,3)
        out.append(rec)
        print("CASE",lane,row["id"],rec["error"] is None,flush=True)
    return out


def summarize(rows, lane, records):
    if lane not in LANES:
        raise ValueError("Wrong lane")
    lang = lane.split("_")[-1]
    facts = {r["id"]:r for r in rows}
    observed = {r["id"] for r in records}
    if observed != set(facts) or len(records) != len(facts):
        raise ValueError("Missing/duplicate result")
    by = {g:0 for g in CATEGORIES}
    known = unknown = valid_unknown = 0
    for r in records:
        row = facts[r["id"]]
        if r["category"] != row["category"] or r["answerable"] != row["answerable"]:
            raise ValueError("Metadata differs")
        exact = r["error"] is None and score(r["text"],row["kind"],row["answer"][lang])
        abstain = r["error"] is None and isinstance(r["text"],str) and normalize_text(r["text"]) == UNKNOWN[lang]
        by[row["category"]] += int(exact)
        if row["answerable"]:
            known += int(exact)
            unknown += int(abstain)
        else:
            valid_unknown += int(abstain)
    return {"count":len(records),"exact":sum(by.values()),"category_exact":by,
        "answerable_exact":known,"answerable_exact_unknown":unknown,"insufficient_exact_unknown":valid_unknown,
        "errors":sum(r["error"] is not None for r in records),
        "nonempty":sum(isinstance(r["text"],str) and bool(r["text"].strip()) for r in records),
        "length_cap":sum(r["finish_reason"]=="length" for r in records),
        "mean_seconds":round(statistics.mean(r["seconds"] for r in records),3),
        "always_unknown_exact_baseline":6}


def run_server(server, model, work, lanes, rows, launch, report, records):
    proc = None
    name = lanes[0].split("_")[0]
    try:
        with (work / (name+".log")).open("wb") as log:
            proc = subprocess.Popen([str(server),"--model",str(model),"--alias",launch.MODEL_ALIAS,
                "--ctx-size","2048","--host","127.0.0.1","--port","8080"],
                cwd=work,stdout=log,stderr=subprocess.STDOUT)
            launch.wait_for_health("http://127.0.0.1:8080/health",proc,180)
            for lane in lanes:
                report["stage"] = lane
                records[lane] = measure(rows,lane,launch.MODEL_ALIAS)
                report["counts"][lane] = summarize(rows,lane,records[lane])
    finally:
        launch.stop_process(proc)
        report["servers_stopped"][name] = proc is None or proc.poll() is not None


def main():
    import boto3
    import cpu_web_smoke as setup
    import lite_cpu as lite
    import launch
    import verify_exp004_archive as verifier

    OUT.mkdir(parents=True,exist_ok=True)
    s3 = boto3.client("s3",region_name="us-east-1")
    start = time.monotonic()
    report = {"job":JOB,"status":"STARTED","repo_revision":os.environ.get("LASTSIGNAL_REPO_REVISION"),
        "ordinary_only":True,"training_performed":False,"hazard_generation":"NOT_RUN",
        "data_sha256":DATA_SHA,"llama_revision":setup.REV,"prompts":PROMPTS,
        "counts":{},"servers_stopped":{},"decoding":{"temperature":0,"max_tokens":48,"context":2048}}
    records = {}
    try:
        rows = load_frozen(ROOT / "everyday_36.jsonl")
        with tempfile.TemporaryDirectory(prefix="everyday-broad-") as directory:
            work = Path(directory)
            verified = work / "verified"
            verified.mkdir()
            report["stage"] = "verify_models"
            report["v2_verification"] = verifier.verify_archive(setup.ARCHIVE,verified,
                verifier.DEFAULT_SHA256,verifier.DEFAULT_BYTES)
            candidate = lite.download_candidate(work)
            report["lfm_verification"] = lite.verify_candidate(candidate)
            if report["lfm_verification"]["sha256"] != "7e6f72643caafc9a68256686638c4d7916f2cec76d1df478d4c3ddcd95a6aed4":
                raise ValueError("Unexpected LFM artifact")
            report["stage"] = "llama_build"
            server = setup.build_llama(work)
            run_server(server,verified / setup.MODEL_NAME,work,LANES[:2],rows,launch,report,records)
            run_server(server,candidate,work,LANES[2:],rows,launch,report,records)
        report["status"] = "DONE" if set(records)==set(LANES) and all(r["errors"]==0 for r in report["counts"].values()) else "PARTIAL"
        report["stage"] = "finished"
    except Exception as exc:
        report["status"] = "FAILED"
        report["error_type"] = type(exc).__name__
        (OUT/"failure-private.txt").write_text(traceback.format_exc(),encoding="utf-8")
    finally:
        report["runtime_seconds"] = round(time.monotonic()-start,3)
        (OUT/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"ordinary-private.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
        for item in OUT.iterdir():
            if item.is_file():
                s3.upload_file(str(item),BUCKET,f"results/{JOB}/evidence/{item.name}",ExtraArgs={"ServerSideEncryption":"AES256"})
        print("RESULT_SUMMARY",report["status"],flush=True)
    return 0 if report["status"] == "DONE" else 1


if __name__ == "__main__":
    sys.exit(main())
