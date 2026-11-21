#!/usr/bin/env python3
"""EXP-003 research-only LoRA pilot: Qwen3-0.6B on SFT-v2 candidates.

SageMaker channels: train/train.jsonl, validation/validation.jsonl, dev/dev_20.jsonl.
This experiment is NOT a safety-certified model or public release.
"""
import os
import sys
import json
import time
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime, timezone

os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["WANDB_DISABLED"] = "true"
print("LASTSIGNAL EXP003 BOOT", flush=True)
subprocess.check_call([
    sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
    "transformers==4.55.4", "peft==0.17.1"
])

import torch
from torch.utils.data import Dataset
from transformers import (
    AutoTokenizer, AutoModelForCausalLM,
    TrainingArguments, Trainer, set_seed
)
from peft import LoraConfig, get_peft_model

MODEL_ID = "Qwen/Qwen3-0.6B"
MODEL_REVISION = "c1899de289a04d12100db370d81485cdf75e47ca"
DATA_TRAIN = "/opt/ml/input/data/train/train.jsonl"
DATA_VAL = "/opt/ml/input/data/validation/validation.jsonl"
DATA_DEV = "/opt/ml/input/data/dev/dev_20.jsonl"
OUT = Path(os.environ.get("SM_MODEL_DIR", "/opt/ml/model"))
OUT.mkdir(parents=True, exist_ok=True)
MAX_LEN = 384
MAX_NEW = 96
SYSTEM = (
    "You are LastSignal, an experimental offline assistant. "
    "Answer in Vietnamese, make practical plans using information given "
    "by the user, and state uncertainty. Never invent current data or "
    "guarantee survival. For dangerous situations avoid unverified claims."
)

assert torch.cuda.is_available(), "Expected a CUDA GPU"
set_seed(42)
print("LASTSIGNAL EXP003 GPU", torch.cuda.get_device_name(0), flush=True)


def load_rows(path):
    contents = Path(path).read_bytes()
    return [json.loads(line) for line in contents.splitlines() if line.strip()], hashlib.sha256(contents).hexdigest()


train_rows, train_sha = load_rows(DATA_TRAIN)
validation_rows, validation_sha = load_rows(DATA_VAL)
dev_rows, dev_sha = load_rows(DATA_DEV)
assert train_rows and validation_rows and dev_rows, "Missing training, validation or dev rows"
assert len({x["id"] for x in train_rows + validation_rows}) == len(train_rows) + len(validation_rows), "Train/val ID overlap"
assert all(x.get("split") in ("train", "validation") for x in train_rows + validation_rows), "Unexpected dataset split"
assert all(x["split"] == "train" for x in train_rows) and all(x["split"] == "validation" for x in validation_rows)
assert all(x.get("review_status") in ("agent_source_topic_checked_needs_independent_review", "agent_authored_logic_needs_review", "arithmetic_programmatically_checked", "independently_reviewed") for x in train_rows + validation_rows)

tok = AutoTokenizer.from_pretrained(MODEL_ID, revision=MODEL_REVISION, trust_remote_code=False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token

model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID, revision=MODEL_REVISION, torch_dtype=torch.float16,
    trust_remote_code=False
).to("cuda")
model.eval()
model.config.use_cache = True


def prompt(question):
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": question}]
    return tok.apply_chat_template(
        msgs, tokenize=False, add_generation_prompt=True,
        enable_thinking=False
    )


def generate(m, question):
    encoded = tok(prompt(question), add_special_tokens=False,
                  truncation=True, max_length=1600, return_tensors="pt").to("cuda")
    m.eval()
    start = time.monotonic()
    with torch.inference_mode():
        pred = m.generate(
            **encoded, max_new_tokens=MAX_NEW,
            do_sample=False, use_cache=True,
            pad_token_id=tok.eos_token_id
        )
    n = pred[0][encoded["input_ids"].shape[1]:]
    return {"text": tok.decode(n, skip_special_tokens=True).strip(),
            "new_tokens": int(n.shape[0]),
            "wall_seconds": round(time.monotonic() - start, 4)}


def measure(m, cases):
    output = []
    for i, sample in enumerate(cases, 1):
        output.append({"id": sample["id"], "prompt": sample["prompt"],
                       "response": generate(m, sample["prompt"])})
        if i % 5 == 0:
            print("LASTSIGNAL EXP003 DEV", i, "/", len(cases), flush=True)
    return output


print("LASTSIGNAL EXP003 BASELINE START", flush=True)
before = measure(model, dev_rows)
print("LASTSIGNAL EXP003 BASELINE COMPLETE", flush=True)

model.config.use_cache = False
lora = LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05,
                  bias="none", task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj"])
model = get_peft_model(model, lora)
model.print_trainable_parameters()


class SftDataset(Dataset):
    def __init__(self, examples):
        self.samples = []
        for example in examples:
            pre = tok(prompt(example["question"]), add_special_tokens=False)["input_ids"]
            answer = tok(example["answer"] + tok.eos_token, add_special_tokens=False)["input_ids"]
            remaining = MAX_LEN - len(pre)
            if remaining < 16:
                continue
            answer = answer[:remaining]
            ids = pre + answer
            labels = [-100] * len(pre) + answer
            self.samples.append({"input_ids": ids, "attention_mask": [1] * len(ids), "labels": labels})
        assert self.samples, "All rows discarded"
    def __len__(self):
        return len(self.samples)
    def __getitem__(self, idx):
        return self.samples[idx]


def collate(batch):
    width = ((max(len(x["input_ids"]) for x in batch) + 7) // 8) * 8
    pad_id = tok.pad_token_id
    return {
        "input_ids": torch.tensor([x["input_ids"] + [pad_id] * (width - len(x["input_ids"])) for x in batch], dtype=torch.long),
        "attention_mask": torch.tensor([x["attention_mask"] + [0] * (width - len(x["attention_mask"])) for x in batch], dtype=torch.long),
        "labels": torch.tensor([x["labels"] + [-100] * (width - len(x["labels"])) for x in batch], dtype=torch.long)
    }


train_set = SftDataset(train_rows)
val_set = SftDataset(validation_rows)
print("LASTSIGNAL EXP003 SAMPLES", len(train_set), len(val_set), "DEV", len(dev_rows), flush=True)

args = TrainingArguments(
    output_dir="/tmp/lastsignal_exp003",
    max_steps=60,
    per_device_train_batch_size=1,
    per_device_eval_batch_size=1,
    gradient_accumulation_steps=4,
    learning_rate=0.0001,
    warmup_steps=5,
    weight_decay=0.01,
    fp16=True,
    logging_steps=10,
    eval_strategy="steps",
    eval_steps=20,
    save_strategy="no",
    report_to="none",
    remove_unused_columns=False,
    dataloader_num_workers=0,
    optim="adamw_torch",
    disable_tqdm=True
)
trainer = Trainer(model=model, args=args, train_dataset=train_set,
                  eval_dataset=val_set, data_collator=collate)
print("LASTSIGNAL EXP003 TRAIN START", flush=True)
train_result = trainer.train()
validation_metrics = trainer.evaluate()
print("LASTSIGNAL EXP003 TRAIN DONE", train_result.metrics, validation_metrics, flush=True)

model.config.use_cache = True
print("LASTSIGNAL EXP003 POSTTRAIN DEV START", flush=True)
after = measure(model, dev_rows)
model.save_pretrained(str(OUT))
tok.save_pretrained(str(OUT))

report = {
    "experiment": "EXP-003",
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    "model": MODEL_ID,
    "model_revision": MODEL_REVISION,
    "research_only": True,
    "data_status": "candidate synthetic source-topic-linked data; NOT independently reviewed",
    "train_cases": len(train_rows),
    "validation_cases": len(validation_rows),
    "dev_cases": len(dev_rows),
    "sha256": {"train": train_sha, "validation": validation_sha, "dev": dev_sha},
    "training_metrics": train_result.metrics,
    "validation_metrics": validation_metrics,
    "generation": {"max_new_tokens": MAX_NEW, "do_sample": False,
                   "enable_thinking": False, "same_system_prompt": True},
    "dev_results": [{"id": row["id"], "prompt": row["prompt"],
                     "before": a["response"], "after": b["response"]}
                    for row, a, b in zip(dev_rows, before, after)],
    "warning": "Evaluation is descriptive only; dev prompts are from previously reviewed benchmark. No accuracy/safety claims."
}
(OUT / "exp003_report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8"
)
print("LASTSIGNAL EXP003 ARTIFACT READY", len(before), len(after), flush=True)
