#!/usr/bin/env python3
"""Verify and safely unpack the PRIVATE EXP-004 SageMaker artifact.

This reads a local .tar.gz only. It NEVER downloads, connects to AWS, launches
a GPU, modifies model weights, or treats model accuracy as verified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import os
import re
import tarfile
import tempfile

GGUF_NAME = "lastsignal-v2-q4_k_m.gguf"
REPORT_NAME = "export_report.json"
DEFAULT_SHA256 = "29e7b53c8385e11f11d51b18980a5574628291859c5b41c7a9ababeff9f9a353"
DEFAULT_BYTES = 396_704_608
BASE_REV = "c1899de289a04d12100db370d81485cdf75e47ca"
LLAMA_CPP_REV = "418fe97b5f01b11eeb89f30d8a0459433edbf1d2"


def valid_hash(value: str) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value.lower()) is not None


def safe_entries(tar: tarfile.TarFile, expected_size: int) -> dict[str, tarfile.TarInfo]:
    entries = {}
    for member in tar.getmembers():
        # SageMaker's tar archive may contain a top-level "./" directory.
        if member.isdir() and member.name.rstrip("/") in (".", ""):
            continue
        name = member.name[2:] if member.name.startswith("./") else member.name
        if name not in (GGUF_NAME, REPORT_NAME):
            raise ValueError(f"Unexpected TAR member {member.name!r}")
        if not member.isfile() or name in entries:
            raise ValueError(f"Nonregular or duplicate TAR member: {member.name!r}")
        if name == GGUF_NAME and member.size != expected_size:
            raise ValueError(f"GGUF size mismatch: expected {expected_size}, archive says {member.size}")
        if name == REPORT_NAME and not (10 <= member.size <= 250_000):
            raise ValueError("Unexpected report size")
        entries[name] = member
    if set(entries) != {GGUF_NAME, REPORT_NAME}:
        raise ValueError("Archive must contain GGUF and export_report.json")
    return entries


def verify_report(report: object, digest: str, size: int) -> dict:
    if not isinstance(report, dict):
        raise ValueError("Export report must be an object")
    if report.get("experiment") != "EXP-004" or report.get("training_performed") is not False:
        raise ValueError("Wrong experiment or report claims additional training")
    if report.get("base_model") != "Qwen/Qwen3-0.6B" or report.get("base_revision") != BASE_REV:
        raise ValueError("Wrong Qwen3 base or revision")
    if report.get("llama_cpp_git_revision") != LLAMA_CPP_REV:
        raise ValueError("Wrong llama.cpp revision")
    g = report.get("gguf")
    if not isinstance(g, dict) or g.get("filename") != GGUF_NAME:
        raise ValueError("Wrong GGUF manifest entry")
    if g.get("sha256") != digest or g.get("bytes") != size or g.get("quantization") != "Q4_K_M":
        raise ValueError("GGUF manifest fields disagree with extracted artifact")
    if report.get("result") != "GGUF_Q4_K_M_EXPORTED_AND_LOADED":
        raise ValueError("Export report does not confirm GGUF load")
    if report.get("hf_probe_match_count") != 3:
        raise ValueError("Expected three matching PEFT/merged HF smoke responses")
    smoke = report.get("llama_cli_smoke")
    if not isinstance(smoke, dict) or smoke.get("exit_code") != 0:
        raise ValueError("Source job llama-cli smoke did not exit successfully")
    adapter_hash = report.get("input_adapter_sha256")
    if adapter_hash != "8f5e639ee98a56f6d56e271d1eab5ca3c416e477215bd659b8aafa3de79bc9f4":
        raise ValueError("Wrong V2 adapter artifact")
    return {
        "status": "INDEPENDENT_ARTIFACT_BYTES_VERIFIED",
        "research_only": True,
        "archive_provenance": "private EXP-004 S3 artifact, download independently authorized",
        "model_file": GGUF_NAME,
        "model_size_bytes": size,
        "model_sha256": digest,
        "source_experiment": report["experiment"],
        "base_model": report["base_model"],
        "base_revision": report["base_revision"],
        "llama_cpp_revision": report["llama_cpp_git_revision"],
        "quantization": g["quantization"],
        "adapter_sha256": adapter_hash,
        "hf_adapter_merged_probe_matches": report["hf_probe_match_count"],
        "source_job_llama_cli_smoke_exit_code": smoke["exit_code"],
        "note": "This verifies bytes and EXP-004 manifest, NOT local inference or answer safety.",
    }


def verify_archive(archive: Path, output_dir: Path, expected_sha256: str, expected_bytes: int) -> dict:
    expected_sha256 = expected_sha256.lower()
    if not valid_hash(expected_sha256):
        raise ValueError("Expected SHA256 must be exactly 64 hex characters")
    if expected_bytes < 16 or expected_bytes > 2_000_000_000:
        raise ValueError("Expected GGUF bytes must be in range 16..2GB")
    if not archive.is_file():
        raise FileNotFoundError(f"Missing private local SageMaker archive: {archive}")
    if not output_dir.is_dir():
        raise FileNotFoundError(f"Output directory does not exist: {output_dir}")
    destination = output_dir / GGUF_NAME
    summary_path = output_dir / "exp004_verification_summary.json"
    if destination.exists() or summary_path.exists():
        raise FileExistsError("Refusing to overwrite existing model or verification report")

    with tarfile.open(archive, "r:gz") as tf:
        entries = safe_entries(tf, expected_bytes)
        handle = tf.extractfile(entries[REPORT_NAME])
        if handle is None:
            raise ValueError("Missing readable export report")
        data = handle.read(250_001)
        if len(data) != entries[REPORT_NAME].size:
            raise ValueError("Report byte length mismatch")
        try:
            report = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Malformed source export_report.json") from exc

        source = tf.extractfile(entries[GGUF_NAME])
        if source is None:
            raise ValueError("GGUF stream unavailable")
        fd, temp_path = tempfile.mkstemp(prefix=".lastsignal-verified-", dir=output_dir)
        temp = Path(temp_path)
        try:
            digest = hashlib.sha256()
            total = 0
            with os.fdopen(fd, "wb") as out:
                while True:
                    chunk = source.read(2 * 1024 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > expected_bytes:
                        raise ValueError("Unpacked GGUF larger than expected")
                    out.write(chunk)
                    digest.update(chunk)
            observed = digest.hexdigest()
            if total != expected_bytes:
                raise ValueError(f"File length differs from tar metadata: {total} vs {expected_bytes}")
            if observed != expected_sha256:
                raise ValueError(f"GGUF SHA256 mismatch: expected {expected_sha256}, got {observed}")
            summary = verify_report(report, observed, total)
            os.replace(temp, destination)
        finally:
            temp.unlink(missing_ok=True)

    # Save only minimal provenance; the full original model export report remains
    # inside the private archive and is not automatically committed to Git.
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", required=True, type=Path, help="Downloaded local SageMaker model.tar.gz")
    p.add_argument("--output-dir", required=True, type=Path, help="Existing directory for verified GGUF")
    p.add_argument("--expected-sha256", default=DEFAULT_SHA256)
    p.add_argument("--expected-bytes", type=int, default=DEFAULT_BYTES)
    args = p.parse_args()
    print(json.dumps(verify_archive(args.archive.expanduser(), args.output_dir.expanduser(),
                                    args.expected_sha256, args.expected_bytes),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
