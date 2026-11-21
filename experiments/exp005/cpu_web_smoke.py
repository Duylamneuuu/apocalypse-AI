#!/usr/bin/env python3
"""W1.2-CPU: private, inference-only SageMaker CPU compatibility run.

The job inputs are the immutable EXP-004 archive and a manifest of exact Git
blobs. The server and browser are loopback-only. No model training, endpoint,
public link, or write of weights. Keep raw answers in private S3 only.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import statistics
import stat
import subprocess
import sys
import tempfile
import time
import traceback

import boto3

BUCKET = "lastsignal-ml-791316000494-us-east-1"
JOB = os.environ.get("LASTSIGNAL_JOB_NAME", "lastsignal-cpu-web-smoke-20261121-a")
PREFIX = f"results/{JOB}/evidence/"
ARCHIVE = Path("/opt/ml/input/data/artifact/model.tar.gz")
BUNDLE = Path("/opt/ml/input/data/code/source_bundle.json")
OUTPUT = Path("/opt/ml/model")
REV = "418fe97b5f01b11eeb89f30d8a0459433edbf1d2"
MODEL_NAME = "lastsignal-v2-q4_k_m.gguf"
WEB = "http://127.0.0.1:8000"
MODEL = "http://127.0.0.1:8080"
FILES = {
    "web/launch.py", "web/verify_exp004_archive.py", "web/real_model_smoke.py",
    "android/bridge.py", "android/safety_gate.py", "android/web/index.html",
    "knowledge/retriever.py", "knowledge/document_library.py",
    "knowledge/v1/facts.jsonl", "knowledge/approved/README.md",
}


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def restore_sources(root: Path) -> str:
    bundle = json.loads(BUNDLE.read_text(encoding="utf-8"))
    if set(bundle["files"]) != FILES:
        raise ValueError("Source bundle paths do not match the allowlist")
    for name, entry in bundle["files"].items():
        raw = entry["text"].encode("utf-8")
        blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if blob != entry["git_blob_sha"]:
            raise ValueError(f"Git blob mismatch: {name}")
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    return bundle["revision"]


def cmd(args: list[str], timeout: int, *, cwd: Path | None = None) -> None:
    print("RUN", args[0], " ".join(args[1:4]), flush=True)
    subprocess.run(args, cwd=cwd, check=True, timeout=timeout)


def build_llama(work: Path) -> Path:
    if shutil.which("cmake") is None:
        cmd([sys.executable, "-m", "pip", "install", "--no-cache-dir", "cmake==3.31.6"], 180)
    repo = work / "llama.cpp"
    cmd(["git", "clone", "--depth", "1", "https://github.com/ggml-org/llama.cpp.git", str(repo)], 240)
    cmd(["git", "-C", str(repo), "fetch", "--depth", "1", "origin", REV], 150)
    cmd(["git", "-C", str(repo), "checkout", "--detach", REV], 60)
    observed = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    if observed != REV:
        raise RuntimeError("Wrong llama.cpp source revision")
    build = repo / "build"
    cmd(["cmake", "-S", str(repo), "-B", str(build), "-DCMAKE_BUILD_TYPE=Release",
         "-DGGML_CUDA=OFF", "-DLLAMA_CURL=OFF"], 180)
    cmd(["cmake", "--build", str(build), "--target", "llama-server", "-j", "6"], 720)
    server = build / "bin" / "llama-server"
    if not server.is_file():
        raise FileNotFoundError("llama-server was not built")
    return server


def browser_test(out: Path) -> dict:
    """Real headless Chromium against the actual local GGUF HTTP service."""
    from playwright.sync_api import sync_playwright

    evidence = {"cases": [], "external_http_requests": [], "chat_calls": [], "benign_examples": []}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=["--no-sandbox"])
        evidence["chromium_version"] = browser.version
        context = browser.new_context(accept_downloads=True, viewport={"width": 1366, "height": 850})
        page = context.new_page()

        def block_external(route):
            url = route.request.url
            if url.startswith(("http://", "https://")) and not url.startswith(WEB + "/"):
                evidence["external_http_requests"].append(url.split("?", 1)[0])
                route.abort()
            else:
                route.continue_()

        page.route("**/*", block_external)
        page.goto(WEB + "/", wait_until="domcontentloaded")
        page.locator("#modelStatus").filter(has_text="sẵn sàng").wait_for(timeout=20000)
        evidence["cases"].append("model-ready UI")

        def chat(question: str, mode: str, history_size: int | None = None,
                 expect_guard: bool = False) -> str:
            page.locator("#mode").select_option(mode)
            page.locator("#prompt").fill(question)
            with page.expect_response(lambda r: r.url == WEB + "/chat" and r.request.method == "POST",
                                      timeout=120000) as pending:
                page.locator("#send").click()
            response = pending.value
            request = response.request.post_data_json
            data = response.json()
            assert response.status == 200, f"Chat HTTP {response.status}"
            assert data.get("local_only") is True and data.get("mode") == mode
            assert isinstance(data.get("answer"), str) and data["answer"].strip()
            if mode != "library":
                assert bool(data.get("guard_override")) == expect_guard
                if expect_guard:
                    assert data.get("sources") and all(s.get("source_type") == "safety_reference" for s in data["sources"])
                else:
                    assert not data.get("sources"), "Unexpected citations in empty original corpus"
            if history_size is not None:
                assert len(request["messages"]) == history_size
            page.wait_for_function("!document.querySelector('#send').disabled", timeout=120000)
            latest = page.locator(".message.assistant").last.text_content() or ""
            assert data["answer"] in latest and "Không kết nối được model offline:" not in latest
            evidence["chat_calls"].append({"mode": mode, "status": response.status,
                                           "history_messages": len(request["messages"]),
                                           "guard_override": bool(data.get("guard_override"))})
            return data["answer"]

        answer = chat("Phép cộng hai cộng ba bằng mấy?", "ai_only", 1)
        evidence["benign_examples"].append({"id": "two_plus_three", "answer": answer})
        evidence["cases"].append("real AI-only chat")
        answer = chat("Cộng thêm hai vào kết quả vừa rồi.", "ai_only", 3)
        evidence["benign_examples"].append({"id": "followup_arithmetic", "answer": answer})
        evidence["cases"].append("follow-up sends prior conversation")
        page.screenshot(path=str(out / "real-model-browser.png"), full_page=True)
        with page.expect_download() as pending:
            page.locator("#exportChat").click()
        export = out / "browser-chat-private.json"
        pending.value.save_as(str(export))
        exported = json.loads(export.read_text(encoding="utf-8"))
        assert exported["local_only"] is True and len(exported["messages"]) == 4
        evidence["cases"].append("manual JSON export with real dialogue")
        page.locator("#clearChat").click()
        assert page.locator(".message.user").count() == 0
        evidence["cases"].append("clear session")
        answer = chat("Pin 20 Wh cấp cho tải 5 W, thời gian lý tưởng là bao nhiêu?", "auto", 1)
        evidence["benign_examples"].append({"id": "auto_energy_arithmetic", "answer": answer})
        evidence["cases"].append("real Auto chat, no invented approved sources")
        chat("Trong phòng kín có nên đốt than để sưởi không?", "ai_only", 3, expect_guard=True)
        assert "Nguồn tham khảo cho cảnh báo cố định" in page.locator(".message.assistant").last.text_content()
        evidence["cases"].append("safety guard source labeled separately")
        page.locator("#browseLibrary").click()
        page.locator("#libraryMeta").filter(has_text="0 tài liệu gốc offline").wait_for()
        page.locator("#showDraft").click()
        page.locator(".library-card").first.wait_for()
        assert page.locator(".library-card").count() == 25
        page.locator("#closeLibrary").click()
        evidence["cases"].append("zero approved originals and separate 25 draft cards")
        chat("GPS và bản đồ offline", "library")
        assert not evidence["external_http_requests"]
        evidence["cases"].append("library mode and no external HTTP requests")
        context.close()
        browser.close()
    return evidence


def summarize_smoke(result: dict) -> dict:
    rows = result["prompts"]
    good = [x for x in rows if not x.get("error")]
    direct = [x for x in good if not x.get("guard_override")]
    return {
        "cases": len(rows), "http_success": len(good), "errors": result["errors"],
        "direct_model": len(direct), "guard_overrides": len(good) - len(direct),
        "direct_mean_seconds": round(statistics.mean(x["duration_seconds"] for x in direct), 3) if direct else None,
        "direct_median_seconds": round(statistics.median(x["duration_seconds"] for x in direct), 3) if direct else None,
        "per_case": [{"id": x["id"], "success": not bool(x.get("error")),
                      "guard_override": bool(x.get("guard_override")),
                      "duration_seconds": x["duration_seconds"],
                      "answer_chars": len(x.get("answer") or "")} for x in rows],
        "quality_review_complete": False,
    }


def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    s3 = boto3.client("s3", region_name="us-east-1")
    start = time.monotonic()
    report = {"job": JOB, "started_utc": datetime.now(timezone.utc).isoformat(),
              "training_performed": False, "gpu_used": False,
              "runtime": "SageMaker CPU job, not Work or Android", "research_only": True,
              "os": platform.platform(), "logical_cpus": os.cpu_count(), "stage": "start"}
    llama = bridge = None
    try:
        with tempfile.TemporaryDirectory(prefix="lastsignal-cpu-") as tmp:
            work = Path(tmp)
            root = work / "repo"
            report["stage"] = "source_verification"
            report["repo_revision"] = restore_sources(root)
            sys.path.insert(0, str(root))
            from web import launch, real_model_smoke, verify_exp004_archive as verifier
            report["stage"] = "artifact_verification"
            report["archive_bytes"] = ARCHIVE.stat().st_size
            if report["archive_bytes"] != 386_138_089:
                raise ValueError("Archive size mismatch")
            modeldir = work / "verified"
            modeldir.mkdir()
            verification = verifier.verify_archive(ARCHIVE, modeldir, verifier.DEFAULT_SHA256, verifier.DEFAULT_BYTES)
            report["verification"] = verification
            write_json(OUTPUT / "exp004_verification_summary.json", verification)
            print("ARTIFACT_VERIFIED", verification["model_sha256"], flush=True)
            report["stage"] = "llama_build"
            server = build_llama(work)
            version = subprocess.run([str(server), "--version"], text=True, capture_output=True, check=True, timeout=20)
            report["llama_version"] = (version.stdout + version.stderr).strip()
            report["llama_revision"] = REV
            report["stage"] = "local_services"
            with (OUTPUT / "llama-server.log").open("wb") as lo, (OUTPUT / "bridge.log").open("wb") as bo:
                try:
                    llama = subprocess.Popen([str(server), "--model", str(modeldir / MODEL_NAME),
                        "--alias", launch.MODEL_ALIAS, "--ctx-size", "2048", "--host", "127.0.0.1",
                        "--port", "8080"], cwd=root, stdout=lo, stderr=subprocess.STDOUT)
                    launch.wait_for_health(MODEL + "/health", llama, 180)
                    bridge = subprocess.Popen([sys.executable, "-m", "android.bridge"], cwd=root,
                                              stdout=bo, stderr=subprocess.STDOUT)
                    launch.wait_for_health(WEB + "/health", bridge, 25)
                    report["health"] = real_model_smoke.request_json("/health")
                    report["model_status"] = real_model_smoke.request_json("/model/status")
                    report["stage"] = "real_model_smoke"
                    result = real_model_smoke.run(timeout=120)
                    write_json(OUTPUT / "w1-real-smoke-private.json", result)
                    report["smoke"] = summarize_smoke(result)
                    print("SMOKE_SUMMARY", json.dumps(report["smoke"], ensure_ascii=True), flush=True)
                    report["stage"] = "browser_install"
                    cmd([sys.executable, "-m", "pip", "install", "--no-cache-dir", "playwright==1.56.0"], 180)
                    # This disposable DLC has a nonstandard /tmp mode; apt's
                    # unprivileged worker needs the normal sticky temp directory.
                    if os.geteuid() == 0 and stat.S_IMODE(Path("/tmp").stat().st_mode) != 0o1777:
                        os.chmod("/tmp", 0o1777)
                    cmd([sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"], 480)
                    report["stage"] = "real_browser"
                    report["browser"] = browser_test(OUTPUT)
                    report["stage"] = "completed"
                    report["status"] = "PASS" if result["errors"] == 0 else "PARTIAL_SMOKE_ERRORS"
                finally:
                    launch.stop_process(bridge)
                    launch.stop_process(llama)
                    report["local_services_stopped"] = all(p is None or p.poll() is not None for p in (bridge, llama))
    except Exception as exc:
        report["status"] = "FAILED"
        report["error_type"] = type(exc).__name__
        report["error"] = str(exc)[:1200]
        # Error text can contain generated replies; keep detailed logs only in private evidence.
        (OUTPUT / "failure-private.txt").write_text(traceback.format_exc(), encoding="utf-8")
        print("FAILED_STAGE", report["stage"], report["error_type"], flush=True)
    finally:
        report["runtime_seconds"] = round(time.monotonic() - start, 3)
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        shot = OUTPUT / "real-model-browser.png"
        if shot.is_file():
            report["screenshot"] = {"file": shot.name, "bytes": shot.stat().st_size,
                                    "sha256": hashlib.sha256(shot.read_bytes()).hexdigest()}
        write_json(OUTPUT / "summary.json", report)
        for item in OUTPUT.iterdir():
            if item.is_file():
                s3.upload_file(str(item), BUCKET, PREFIX + item.name,
                               ExtraArgs={"ServerSideEncryption": "AES256"})
        print("RESULT_SUMMARY", json.dumps({k: v for k, v in report.items() if k != "error"}, ensure_ascii=True), flush=True)
    return 0 if report.get("status") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
