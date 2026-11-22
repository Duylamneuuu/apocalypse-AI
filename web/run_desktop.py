#!/usr/bin/env python3
"""M1.3/M1.4/W1.2: prepare, verify and test the real V2 desktop app.

Use an already-authorized AWS CLI or an archive privately downloaded by the
owner. A trusted local official llama-server binary is required. The model,
raw smoke replies and logs stay outside this repository. No AWS compute.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import webbrowser

from web import launch, real_model_smoke, verify_exp004_archive as verifier

ARCHIVE_BYTES = 386_138_089
S3_URI = ("s3://lastsignal-ml-791316000494-us-east-1/"
          "results/lastsignal-gguf-export-20261121-a/output/model.tar.gz")


def private_path(path: Path) -> Path:
    path = path.expanduser().resolve()
    if path.is_relative_to(launch.REPO.resolve()):
        raise ValueError("Keep the private archive, model and logs outside Git.")
    return path


def check_archive(path: Path) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Private archive not found: {path}")
    if path.stat().st_size != ARCHIVE_BYTES:
        raise ValueError("Archive byte count differs from the EXP-004 S3 object.")


def download_archive(private_dir: Path) -> Path:
    """Use the explicitly requested existing AWS CLI identity; no auth changes."""
    final = private_dir / "model.tar.gz"
    if final.exists():
        check_archive(final)
        return final
    aws = shutil.which("aws")
    if aws is None:
        raise FileNotFoundError("AWS CLI unavailable; use a private Console download instead.")
    with tempfile.TemporaryDirectory(prefix=".download-", dir=private_dir) as tmp:
        staged = Path(tmp) / "model.tar.gz"
        subprocess.run([aws, "s3", "cp", S3_URI, str(staged), "--region",
                        "us-east-1", "--no-progress"], check=True)
        check_archive(staged)
        if final.exists():
            raise FileExistsError("Refusing to overwrite an existing private archive.")
        staged.rename(final)
    return final


def write_json(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")


def ready_and_smoke(run_dir: Path, timeout: int, stop: threading.Event,
                    failed: threading.Event, open_browser: bool) -> None:
    try:
        deadline = time.monotonic() + 240
        while not stop.is_set() and time.monotonic() < deadline:
            try:
                health = real_model_smoke.request_json("/health", timeout=2)
                model = real_model_smoke.request_json("/model/status", timeout=3)
                if (health.get("local_only") is True and model.get("local_only") is True
                        and model.get("model_ready") is True):
                    break
            except (urllib.error.URLError, RuntimeError, ValueError, TimeoutError):
                pass
            stop.wait(0.5)
        else:
            if not stop.is_set():
                raise TimeoutError("Real local model did not become ready.")
            return
        if stop.is_set():
            return
        result = real_model_smoke.run(timeout)
        write_json(run_dir / "w1-real-smoke.json", result)
        print(f"Smoke: {result['successful_http_replies']}/{result['case_count']} replies; "
              f"{result['errors']} errors. Raw results: {run_dir / 'w1-real-smoke.json'}", flush=True)
        if result["errors"]:
            failed.set()
    except Exception as exc:
        failed.set()
        print(f"Smoke failed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
    if open_browser and not stop.is_set():
        print("Open http://127.0.0.1:8000/ for manual UI checks; Ctrl+C stops services.", flush=True)
        try:
            webbrowser.open("http://127.0.0.1:8000/")
        except (OSError, webbrowser.Error):
            print("Browser could not open automatically; use the localhost address manually.", flush=True)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-dir", type=Path,
                   default=Path.home() / "lastsignal-private" / "exp004")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--archive", type=Path, help="Existing owner-downloaded private model.tar.gz")
    source.add_argument("--download-s3", action="store_true", help="Use an already-authorized AWS CLI")
    p.add_argument("--llama-server", type=Path, required=True, help="Trusted local official llama-server[.exe]")
    p.add_argument("--timeout", type=int, default=120, help="Per-question smoke timeout (10..300 seconds)")
    p.add_argument("--no-browser", action="store_true")
    args = p.parse_args()

    try:
        if not 10 <= args.timeout <= 300:
            raise ValueError("Timeout must be 10..300 seconds.")
        private_dir = private_path(args.private_dir)
        binary = args.llama_server.expanduser().resolve()
        if not binary.is_file():
            raise FileNotFoundError(f"Trusted llama-server not found: {binary}")
        version = subprocess.run([str(binary), "--version"], capture_output=True,
                                 text=True, errors="replace", timeout=15, check=True)
        for port in (launch.MODEL_PORT, launch.WEB_PORT):
            if not launch.is_port_free(port):
                raise RuntimeError(f"Port {port} is already in use; stop that service first.")
        private_dir.mkdir(parents=True, exist_ok=True)
        archive = (download_archive(private_dir) if args.download_s3 else
                   private_path(args.archive or private_dir / "model.tar.gz"))
        check_archive(archive)
        run_dir = Path(tempfile.mkdtemp(prefix="run-", dir=private_dir))
        summary = verifier.verify_archive(archive, run_dir, verifier.DEFAULT_SHA256,
                                          verifier.DEFAULT_BYTES)
        write_json(run_dir / "desktop-runtime.json", {
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "os": platform.platform(), "machine": platform.machine(),
            "logical_cpus": os.cpu_count(),
            "llama_server_version": (version.stdout + version.stderr).strip(),
            "archive_bytes": archive.stat().st_size,
            "verified_gguf_sha256": summary["model_sha256"],
            "verified_gguf_bytes": summary["model_size_bytes"],
            "research_only": True,
        })
        print(f"Verified EXP-004; private run directory: {run_dir}", flush=True)
        stop, failed = threading.Event(), threading.Event()
        worker = threading.Thread(target=ready_and_smoke,
                                  args=(run_dir, args.timeout, stop, failed, not args.no_browser),
                                  daemon=True)
        worker.start()
        try:
            launch.run(launch.parser().parse_args([
                "--model", str(run_dir / verifier.GGUF_NAME),
                "--llama-server", str(binary), "--log-dir", str(run_dir / "logs")]))
        finally:
            stop.set()
            worker.join(timeout=1)
        if failed.is_set():
            raise RuntimeError("Smoke did not complete successfully; inspect private results/logs.")
        if not (run_dir / "w1-real-smoke.json").is_file():
            raise RuntimeError("Stopped before the real ten-question smoke finished.")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Desktop run blocked: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
