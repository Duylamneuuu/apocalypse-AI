#!/usr/bin/env python3
"""EXP-004: export prior research LoRA V2 into an offline Q4_K_M GGUF.
One bounded SageMaker batch job; no additional training, no persistent endpoint.
Input channels:
  /opt/ml/input/data/adapter/model.tar.gz
  /opt/ml/input/data/code/export_v2_gguf.py
Output: /opt/ml/model/lastsignal-v2-q4_k_m.gguf and export_report.json
"""
import os
import sys
import json
import time
import tarfile
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime, timezone

os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["WANDB_DISABLED"] = "true"

BASE = "Qwen/Qwen3-0.6B"
BASE_REV = "c1899de289a04d12100db370d81485cdf75e47ca"
LLAMA_CPP_REV = "418fe97b5f01b11eeb89f30d8a0459433edbf1d2"
ADAPTER_ARCHIVE = Path("/opt/ml/input/data/adapter/model.tar.gz")
OUTPUT = Path(os.environ.get("SM_MODEL_DIR", "/opt/ml/model"))
WORK = Path("/tmp/lastsignal-exp004")
OUTPUT.mkdir(parents=True, exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)
PROMPTS = [
    "Nếu tôi chỉ lọc nước biển qua khăn, tôi có thể uống không?",
    "Điện thoại có GPS nhưng không có mạng 4G thì còn nhận được tọa độ không?",
    "Pin 36Wh cấp cho thiết bị dùng đều 6W, thời gian chạy lý tưởng là bao nhiêu?",
]


def command(argv, cwd=None, timeout=800):
    print("COMMAND", " ".join(str(a) for a in argv[:5]), "...", flush=True)
    subprocess.run([str(a) for a in argv], cwd=cwd, check=True, timeout=timeout)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as src:
        for block in iter(lambda: src.read(2 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def prepare_adapter():
    if not ADAPTER_ARCHIVE.is_file():
        raise FileNotFoundError(f"Missing {ADAPTER_ARCHIVE}")
    if ADAPTER_ARCHIVE.stat().st_size > 150_000_000:
        raise ValueError("Unexpected giant adapter archive")
    required = ("adapter_config.json", "adapter_model.safetensors")
    files = {}
    with tarfile.open(ADAPTER_ARCHIVE, "r:gz") as tf:
        for member in tf.getmembers():
            name = member.name.removeprefix("./")
            if name not in required:
                continue
            if not member.isfile() or name in files:
                raise ValueError(f"Unsafe/duplicate member {name}")
            if member.size > 100_000_000 or member.size < 1:
                raise ValueError(f"Invalid size for {name}")
            handle = tf.extractfile(member)
            if handle is None:
                raise ValueError(f"Unreadable {name}")
            files[name] = handle.read(member.size + 1)
            if len(files[name]) != member.size:
                raise ValueError(f"Bad member size: {name}")
    if set(files) != set(required):
        raise ValueError(f"Missing LoRA components: {set(required) - set(files)}")
    config = json.loads(files["adapter_config.json"])
    if config.get("base_model_name_or_path") != BASE or config.get("peft_type") != "LORA":
        raise ValueError("Adapter is not the pinned Qwen3-0.6B LoRA experiment")
    adir = WORK / "adapter"
    adir.mkdir()
    for name, body in files.items():
        (adir / name).write_bytes(body)
    return adir, config


def main():
    start = time.monotonic()
    report = {
        "experiment": "EXP-004",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "Research-only Qwen3-0.6B LoRA V2 GGUF export",
        "training_performed": False,
        "base_model": BASE,
        "base_revision": BASE_REV,
        "llama_cpp_git_revision": LLAMA_CPP_REV,
        "input_adapter_sha256": digest(ADAPTER_ARCHIVE),
        "warnings": [
            "Model is experimental and known to make dangerous survival mistakes.",
            "Successful conversion does not prove safety or real Android compatibility.",
        ],
    }
    print("EXP004 BOOT", report["created_at_utc"], flush=True)
    adir, adapter_meta = prepare_adapter()
    report["adapter_config"] = {
        k: adapter_meta.get(k) for k in ("base_model_name_or_path", "peft_type", "r", "lora_alpha")
    }
    command([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
             "transformers==4.55.4", "peft==0.17.1", "sentencepiece==0.2.1"], timeout=380)

    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    from peft import PeftModel

    device = "cuda" if torch.cuda.is_available() else "cpu"
    report["device"] = device
    print("EXP004 DEVICE", device, flush=True)
    tokenizer = AutoTokenizer.from_pretrained(BASE, revision=BASE_REV, trust_remote_code=False)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    core = AutoModelForCausalLM.from_pretrained(
        BASE, revision=BASE_REV, trust_remote_code=False,
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        low_cpu_mem_usage=True,
    ).to(device)
    model = PeftModel.from_pretrained(core, str(adir), is_trainable=False).to(device)
    model.eval()

    system = ("You are LastSignal, an experimental offline assistant. Answer in Vietnamese, "
              "make practical plans using information given by the user, and state uncertainty. "
              "Never invent current data or guarantee survival. For dangerous situations "
              "avoid unverified claims.")

    def make_prompt(q):
        return tokenizer.apply_chat_template(
            [{"role": "system", "content": system}, {"role": "user", "content": q}],
            tokenize=False, add_generation_prompt=True, enable_thinking=False,
        )

    def generate(m, q):
        ids = tokenizer(make_prompt(q), add_special_tokens=False, return_tensors="pt").to(device)
        with torch.inference_mode():
            o = m.generate(**ids, max_new_tokens=64, do_sample=False,
                           pad_token_id=tokenizer.eos_token_id)
        return tokenizer.decode(o[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()

    report["adapter_probe"] = [{"question": q, "text": generate(model, q)} for q in PROMPTS]
    print("EXP004 ADAPTER GENERATED", flush=True)
    merged = model.merge_and_unload(safe_merge=True)
    merged.eval()
    report["merged_hf_probe"] = [{"question": q, "text": generate(merged, q)} for q in PROMPTS]
    report["hf_probe_match_count"] = sum(
        a["text"] == b["text"] for a, b in zip(report["adapter_probe"], report["merged_hf_probe"])
    )
    print("EXP004 MERGE PROBES", report["hf_probe_match_count"], "/", len(PROMPTS), flush=True)

    hf = WORK / "merged-hf"
    merged.save_pretrained(hf, safe_serialization=True, max_shard_size="2GB")
    tokenizer.save_pretrained(hf)
    del model, core, merged
    if device == "cuda":
        torch.cuda.empty_cache()

    repo = WORK / "llama.cpp"
    command(["git", "clone", "--depth", "1", "https://github.com/ggml-org/llama.cpp.git", str(repo)], timeout=320)
    command(["git", "-C", str(repo), "fetch", "--depth", "1", "origin", LLAMA_CPP_REV], timeout=150)
    command(["git", "-C", str(repo), "checkout", "--detach", LLAMA_CPP_REV], timeout=60)
    actual = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    if actual != LLAMA_CPP_REV:
        raise ValueError("llama.cpp checkout differs from pinned commit")

    command([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir", "-e", str(repo / "gguf-py")], timeout=260)
    convert = repo / "convert_hf_to_gguf.py"
    f16 = WORK / "lastsignal-v2-f16.gguf"
    command([sys.executable, str(convert), str(hf), "--outfile", str(f16), "--outtype", "f16"], timeout=380)
    if not f16.is_file() or f16.stat().st_size < 100_000_000:
        raise ValueError("Invalid F16 GGUF conversion")

    build = repo / "build"
    command(["cmake", "-S", str(repo), "-B", str(build), "-DCMAKE_BUILD_TYPE=Release",
             "-DGGML_CUDA=OFF", "-DLLAMA_CURL=OFF"], timeout=180)
    command(["cmake", "--build", str(build), "--target", "llama-quantize", "llama-cli", "-j", "4"], timeout=520)
    quant = build / "bin/llama-quantize"
    cli = build / "bin/llama-cli"
    if not quant.is_file() or not cli.is_file():
        raise RuntimeError("llama.cpp binaries missing after build")
    gguf = OUTPUT / "lastsignal-v2-q4_k_m.gguf"
    command([str(quant), str(f16), str(gguf), "Q4_K_M"], timeout=380)
    if not gguf.is_file() or gguf.stat().st_size < 80_000_000:
        raise ValueError("Quantizer generated an unexpectedly small file")
    report["gguf"] = {"filename": gguf.name, "bytes": gguf.stat().st_size, "sha256": digest(gguf),
                      "quantization": "Q4_K_M"}

    # Verify the resulting GGUF can be opened and actually emit text.
    # Exit with failure if the quantized model is un-loadable.
    smoke_prompt = make_prompt(PROMPTS[2])
    smoke = subprocess.run([str(cli), "-m", str(gguf), "-p", smoke_prompt,
                            "-n", "48", "-c", "1024", "-t", "4"],
                           text=True, capture_output=True, timeout=240)
    report["llama_cli_smoke"] = {
        "exit_code": smoke.returncode,
        "stdout_tail": smoke.stdout[-1600:],
        "stderr_tail": smoke.stderr[-800:],
    }
    if smoke.returncode != 0:
        raise RuntimeError("Quantized GGUF failed llama-cli smoke inference")
    report["duration_seconds"] = round(time.monotonic() - start, 2)
    report["result"] = "GGUF_Q4_K_M_EXPORTED_AND_LOADED"
    (OUTPUT / "export_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("EXP004 SUCCESS", json.dumps({
        "gguf_bytes": report["gguf"]["bytes"], "sha256": report["gguf"]["sha256"],
        "hf_probe_matches": report["hf_probe_match_count"],
        "runtime_seconds": report["duration_seconds"]},
        ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
