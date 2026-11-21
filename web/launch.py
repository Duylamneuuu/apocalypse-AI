#!/usr/bin/env python3
"""W1.1: Desktop-browser runner for LastSignal's existing local chat web UI.

Starts a local llama.cpp model server and reuses android.bridge (the existing
browser UI + localhost HTTP/knowledge API). All services bind to loopback.
No remote inference, GPU cloud job, auto-download or public deployment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

REPO = Path(__file__).resolve().parent.parent
MODEL_SHA256 = "29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353"
MODEL_ALIAS = "lastsignal-qwen3-0.6b"
MODEL_PORT = 8080
WEB_PORT = 8000


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def is_port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        # Allow quick restart when closed HTTP connections linger in TIME_WAIT.
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def wait_for_health(url: str, process: subprocess.Popen, timeout: int) -> None:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if process.poll() is not None:
            raise RuntimeError(f"Local service exited early (code {process.returncode})")
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, ValueError):
            pass
        time.sleep(0.5)
    raise TimeoutError(f"Local service did not become ready: {url}")


def stop_process(process: subprocess.Popen | None) -> None:
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=6)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=4)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, required=True, help="The REAL EXP-004 V2 GGUF on local disk")
    p.add_argument("--llama-server", type=Path, required=True, help="Local llama.cpp binary (llama-server or .exe)")
    p.add_argument("--expected-sha256", default=MODEL_SHA256, help="Expected GGUF hash; default pins EXP-004 V2")
    p.add_argument("--ctx-size", type=int, default=2048)
    p.add_argument("--startup-timeout", type=int, default=180)
    p.add_argument("--log-dir", type=Path, default=Path.home() / ".lastsignal" / "logs")
    return p


def run(opts: argparse.Namespace) -> None:
    model = opts.model.expanduser().resolve()
    binary = opts.llama_server.expanduser().resolve()
    if not model.is_file():
        raise FileNotFoundError(f"GGUF model not found: {model}")
    if not binary.is_file():
        raise FileNotFoundError(f"llama-server binary not found: {binary}")
    if opts.ctx_size < 256 or opts.ctx_size > 8192:
        raise ValueError("Context size must be in range 256–8192")
    if opts.startup_timeout < 5 or opts.startup_timeout > 900:
        raise ValueError("Startup timeout must be 5–900 seconds")
    if len(opts.expected_sha256) != 64 or any(x not in "0123456789abcdef" for x in opts.expected_sha256.lower()):
        raise ValueError("Expected SHA256 must be 64 hexadecimal characters")
    observed = sha256_file(model)
    if observed != opts.expected_sha256.lower():
        raise ValueError(f"MODEL HASH MISMATCH: expected {opts.expected_sha256}; got {observed}")
    for port in (MODEL_PORT, WEB_PORT):
        if not is_port_free(port):
            raise RuntimeError(f"Port {port} is in use: stop that service before starting LastSignal")
    opts.log_dir.expanduser().mkdir(parents=True, exist_ok=True)
    llama_log = opts.log_dir.expanduser() / "llama-server.log"
    bridge_log = opts.log_dir.expanduser() / "web-bridge.log"
    llama = None
    bridge = None
    try:
        print(f"Verified model SHA256 {observed} ({model.stat().st_size:,} bytes)", flush=True)
        with llama_log.open("ab") as llama_out, bridge_log.open("ab") as bridge_out:
            llama = subprocess.Popen([
                str(binary), "--model", str(model),
                "--alias", MODEL_ALIAS, "--ctx-size", str(opts.ctx_size),
                "--host", "127.0.0.1", "--port", str(MODEL_PORT),
            ], cwd=REPO, stdout=llama_out, stderr=subprocess.STDOUT)
            wait_for_health(f"http://127.0.0.1:{MODEL_PORT}/health", llama, opts.startup_timeout)
            bridge = subprocess.Popen(
                [sys.executable, "-m", "android.bridge"], cwd=REPO,
                stdout=bridge_out, stderr=subprocess.STDOUT,
            )
            wait_for_health(f"http://127.0.0.1:{WEB_PORT}/health", bridge, 25)
            print(f"Browser app: http://127.0.0.1:{WEB_PORT}/", flush=True)
            print(f"Local model: http://127.0.0.1:{MODEL_PORT}/", flush=True)
            print(f"Logs: {llama_log}, {bridge_log}", flush=True)
            print("Ctrl+C stops both local processes. No AWS inference is used.", flush=True)
            while bridge.poll() is None and llama.poll() is None:
                time.sleep(1)
            raise RuntimeError("Local model or bridge stopped unexpectedly; inspect logs")
    except KeyboardInterrupt:
        print("\nShutting down LastSignal localhost services.", flush=True)
    finally:
        stop_process(bridge)
        stop_process(llama)


def main() -> None:
    try:
        run(parser().parse_args())
    except (OSError, ValueError, RuntimeError, TimeoutError) as exc:
        print(f"LastSignal launcher: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
