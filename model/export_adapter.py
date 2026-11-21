#!/usr/bin/env python3
"""Verify, locally merge, optionally quantize an EXP-003 PEFT LoRA archive.

No AWS, inference endpoint, GPU, or upload is used. Heavy ML libraries are loaded
only when --verify-only is omitted. This is a research checkpoint, not safety-certified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tarfile
from pathlib import Path

BASE_MODEL = "Qwen/Qwen3-0.6B"
BASE_REVISION = "c1899de289a04d12100db370d81485cdf75e47ca"
ALLOWED = {"adapter_model.safetensors": 100_000_000, "adapter_config.json": 100_000}


def verify_and_extract(archive: Path, destination: Path) -> dict:
    """Extract only expected PEFT files; never trust paths from an S3 tar archive."""
    if not archive.is_file():
        raise ValueError(f"Adapter archive not found: {archive}")
    if archive.stat().st_size > 150_000_000:
        raise ValueError("Archive too large for small LoRA checkpoint")
    members = {}
    with tarfile.open(archive, "r:gz") as bundle:
        for member in bundle:
            name = member.name.removeprefix("./")
            if name not in ALLOWED:
                continue
            if not member.isfile() or member.issym() or member.islnk():
                raise ValueError("Unsafe adapter entry: " + name)
            if member.size < 1 or member.size > ALLOWED[name] or name in members:
                raise ValueError("Invalid or duplicate adapter file: " + name)
            file = bundle.extractfile(member)
            if file is None:
                raise ValueError("Unreadable adapter entry: " + name)
            data = file.read(ALLOWED[name] + 1)
            if len(data) != member.size:
                raise ValueError("Bad adapter file size: " + name)
            members[name] = data
    missing = set(ALLOWED) - set(members)
    if missing:
        raise ValueError("Missing required PEFT files: " + ", ".join(sorted(missing)))
    config = json.loads(members["adapter_config.json"])
    if not isinstance(config, dict):
        raise ValueError("Unexpected adapter config format")
    if config.get("peft_type") != "LORA":
        raise ValueError("Only LoRA adapters supported")
    if config.get("base_model_name_or_path") != BASE_MODEL:
        raise ValueError("Adapter is not for the expected Qwen3-0.6B base")
    destination.mkdir(parents=True, exist_ok=False)
    for name, data in members.items():
        (destination / name).write_bytes(data)
    return {
        "base_model": BASE_MODEL,
        "base_revision_requested": BASE_REVISION,
        "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "files": {name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                  for name, data in members.items()},
        "adapter": {key: config.get(key) for key in ("r", "lora_alpha", "target_modules", "peft_type")},
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter-archive", type=Path, required=True, help="Local SageMaker model.tar.gz")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true", help="Inspect LoRA metadata; no transformers or model download")
    parser.add_argument("--convert-script", type=Path, help="Local llama.cpp convert_hf_to_gguf.py")
    parser.add_argument("--quantizer", type=Path, help="Local llama.cpp llama-quantize binary")
    return parser


def run(args: argparse.Namespace) -> dict:
    if args.quantizer and not args.convert_script:
        raise ValueError("--quantizer needs --convert-script")
    output = args.output_dir.resolve()
    if output.exists():
        raise ValueError("Output directory already exists; use a new clean output path")
    output.mkdir(parents=True)
    adapter_dir = output / "adapter"
    details = verify_and_extract(args.adapter_archive, adapter_dir)
    details["research_only"] = True
    details["model_card_warning"] = "Experimental model; high-risk factual failures were seen in EXP-003."
    if args.verify_only:
        (output / "manifest.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
        return details

    # Keep imports lazy so --verify-only works on a low-memory laptop.
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, revision=BASE_REVISION, trust_remote_code=False)
    base = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL, revision=BASE_REVISION, torch_dtype=torch.float32, trust_remote_code=False,
        low_cpu_mem_usage=True,
    )
    peft = PeftModel.from_pretrained(base, str(adapter_dir), is_trainable=False)
    merged = peft.merge_and_unload(safe_merge=True)
    merged.to(dtype=torch.float16)
    hf_dir = output / "hf-merged"
    merged.save_pretrained(hf_dir, safe_serialization=True, max_shard_size="2GB")
    tokenizer.save_pretrained(hf_dir)
    details["merged_hf"] = str(hf_dir)
    del peft, merged, base

    if args.convert_script:
        if not args.convert_script.is_file():
            raise ValueError("GGUF conversion script not found")
        gguf = output / "model-f16.gguf"
        subprocess.run([sys.executable, str(args.convert_script.resolve()), str(hf_dir),
                        "--outfile", str(gguf), "--outtype", "f16"], check=True)
        details["gguf_f16"] = str(gguf)
        if args.quantizer:
            if not args.quantizer.is_file():
                raise ValueError("GGUF quantizer not found")
            quantized = output / "lastsignal-qwen3-0.6b-q4_k_m.gguf"
            subprocess.run([str(args.quantizer.resolve()), str(gguf), str(quantized), "Q4_K_M"], check=True)
            details["gguf_q4_k_m"] = str(quantized)
    (output / "manifest.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
    return details


def main() -> None:
    parser = build_parser()
    arguments = parser.parse_args()
    print(json.dumps(run(arguments), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
