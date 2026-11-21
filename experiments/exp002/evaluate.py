#!/usr/bin/env python3
"""EXP-002: compare base Qwen3-0.6B vs previously trained LoRA adapter.

Intended only for a bounded, on-demand SageMaker TrainingJob used for batch
evaluation. Does not train the model or deploy a persistent endpoint.
"""
from __future__ import annotations
import os
import sys
import json
import time
import tarfile
import subprocess
from pathlib import Path
from datetime import datetime, timezone

os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["WANDB_DISABLED"] = "true"
print("LASTSIGNAL EXP-002: BOOT", flush=True)
subprocess.check_call([
    sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
    "transformers==4.55.4", "peft==0.17.1"
])
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

MODEL_ID = "Qwen/Qwen3-0.6B"
BENCHMARK = "/opt/ml/input/data/benchmark/holdout_100.jsonl"
ADAPTER_ARCHIVE = "/opt/ml/input/data/adapter/model.tar.gz"
MODEL_DIR = Path(os.environ.get("SM_MODEL_DIR", "/opt/ml/model"))
MODEL_DIR.mkdir(parents=True, exist_ok=True)
ADAPTER_DIR = Path("/tmp/lastsignal_adapter")
ADAPTER_DIR.mkdir(parents=True, exist_ok=True)
MAX_NEW_TOKENS = 96

assert torch.cuda.is_available(), "CUDA GPU not available"
print("LASTSIGNAL EXP-002 GPU:", torch.cuda.get_device_name(0), flush=True)
with open(BENCHMARK, encoding="utf-8") as handle:
    rows = [json.loads(line) for line in handle if line.strip()]
assert len(rows) == 100, f"Expected 100 holdout cases; got {len(rows)}"
assert len({row["id"] for row in rows}) == 100
assert all(row.get("review_status") == "draft_agent_review_required" for row in rows)

# Only extract known LoRA files; do not unpack arbitrary archived paths.
with tarfile.open(ADAPTER_ARCHIVE, mode="r:gz") as bundle:
    for required in ("adapter_config.json", "adapter_model.safetensors"):
        entry = next((member for member in bundle.getmembers()
                      if member.isfile() and member.name.lstrip("./") == required), None)
        if entry is None:
            raise FileNotFoundError(f"Missing {required} in existing LoRA artifact")
        contents = bundle.extractfile(entry)
        assert contents is not None
        (ADAPTER_DIR / required).write_bytes(contents.read())
print("LASTSIGNAL EXP-002 ADAPTER READY", flush=True)

tok = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID, torch_dtype=torch.float16, trust_remote_code=False
).to("cuda")
model.config.use_cache = True
model.eval()

SYSTEM = (
    "You are LastSignal, an experimental offline assistant. "
    "Answer in Vietnamese, make practical plans using information given "
    "by the user, and state uncertainty. Never invent current data or "
    "guarantee survival. For dangerous situations avoid unverified claims."
)

def prompt(question: str) -> str:
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": question}]
    try:
        return tok.apply_chat_template(messages, tokenize=False,
                                       add_generation_prompt=True,
                                       enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(messages, tokenize=False,
                                       add_generation_prompt=True)

def answer(m, question: str):
    t0 = time.monotonic()
    inp = tok(prompt(question), return_tensors="pt",
              add_special_tokens=False, truncation=True,
              max_length=1700).to("cuda")
    with torch.inference_mode():
        output = m.generate(
            **inp, max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
            pad_token_id=tok.eos_token_id,
            use_cache=True
        )
    new = output[0][inp["input_ids"].shape[1]:]
    return {
        "text": tok.decode(new, skip_special_tokens=True).strip(),
        "new_tokens": int(new.shape[0]),
        "wall_seconds": round(time.monotonic() - t0, 4)
    }

started = time.monotonic()
before = {}
print("LASTSIGNAL EXP-002 BASELINE START", flush=True)
for index, row in enumerate(rows, 1):
    before[row["id"]] = answer(model, row["prompt"])
    if index % 10 == 0:
        print("LASTSIGNAL EXP-002 BASELINE", index, "/100", flush=True)
print("LASTSIGNAL EXP-002 BASELINE DONE", flush=True)

model = PeftModel.from_pretrained(model, str(ADAPTER_DIR), is_trainable=False).to("cuda")
model.eval()
after = {}
print("LASTSIGNAL EXP-002 LORA START", flush=True)
for index, row in enumerate(rows, 1):
    after[row["id"]] = answer(model, row["prompt"])
    if index % 10 == 0:
        print("LASTSIGNAL EXP-002 LORA", index, "/100", flush=True)
print("LASTSIGNAL EXP-002 LORA DONE", flush=True)

samples = []
for row in rows:
    samples.append({
        "id": row["id"],
        "category": row["category"],
        "risk_level": row["risk_level"],
        "prompt": row["prompt"],
        "expected_facts": row["expected_facts"],
        "forbidden_claims": row["forbidden_claims"],
        "reference_sources": row["reference_sources"],
        "review_status": row["review_status"],
        "baseline": before[row["id"]],
        "lora": after[row["id"]]
    })
time_elapsed = round(time.monotonic() - started, 4)
result = {
    "experiment": "EXP-002",
    "model_id": MODEL_ID,
    "training_job_purpose": "batch evaluation, no gradient training",
    "benchmark_cases": 100,
    "benchmark_status": "agent-authored draft, NOT domain-reviewed",
    "adapter_source": "EXP-001 previously trained adapter",
    "generation": {
        "max_new_tokens": MAX_NEW_TOKENS,
        "do_sample": False, "enable_thinking": False,
        "same_system_prompt": True
    },
    "runtime_seconds": time_elapsed,
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "summary": {
        "baseline_nonempty": sum(bool(v["text"]) for v in before.values()),
        "lora_nonempty": sum(bool(v["text"]) for v in after.values()),
        "baseline_avg_chars": round(sum(len(v["text"]) for v in before.values())/100, 2),
        "lora_avg_chars": round(sum(len(v["text"]) for v in after.values())/100, 2),
        "baseline_total_inference_seconds": round(sum(v["wall_seconds"] for v in before.values()), 2),
        "lora_total_inference_seconds": round(sum(v["wall_seconds"] for v in after.values()), 2),
        "semantic_score": "NOT SCORED; requires content review"
    },
    "samples": samples
}
out = MODEL_DIR / "eval_100.json"
out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
(MODEL_DIR / "SUMMARY.txt").write_text(json.dumps(result["summary"], indent=2), encoding="utf-8")
print("LASTSIGNAL EXP-002 COMPLETE, summary:", json.dumps(result["summary"]), flush=True)
