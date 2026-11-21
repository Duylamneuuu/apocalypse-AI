# EXP-002 — 100-question baseline vs LoRA evaluation

**Status:** COMPLETED (safety review: NO-GO for use as survival advice) — `lastsignal-benchmark100-20261121-a`.

## Hypothesis

Qwen3-0.6B LoRA adapter from EXP-001 improves Vietnamese answer directness and factual caution on a larger set of 100 varied prompts, compared with the same base model and template. This is *not* further training; it is inference-only batch testing.

## Inputs

- Evaluation script: `experiments/exp002/evaluate.py` (this repo), copied to S3 `code/exp002/evaluate.py`.
- Agent-authored **draft** benchmark: `benchmarks/v1/holdout_100.jsonl` (100 questions, no exact duplicated prompt from initial 55 training examples). Private S3 copy at `benchmarks/v1/holdout_100.jsonl`.
- Previously trained adapter artifact: `results/lastsignal-lora-pilot-20261120-a/output/model.tar.gz`.

## SageMaker job

- `lastsignal-benchmark100-20261121-a`, region `us-east-1`.
- One `ml.g4dn.xlarge` (NVIDIA T4); `MaxRuntimeInSeconds=3600`.
- Hugging Face PyTorch training DLC `763104351884.dkr.ecr.us-east-1.amazonaws.com/huggingface-pytorch-training:2.5.1-transformers4.49.0-gpu-py311-cu124-ubuntu22.04`.
- Entrypoint `python /opt/ml/input/data/code/evaluate.py`.
- Private S3 output prefix: `s3://lastsignal-ml-791316000494-us-east-1/results/`.
- No endpoint/notebook; no gradient training.

## Evaluation rules

- The same `SYSTEM` prompt and Qwen3 `enable_thinking=False` chat template for base and LoRA.
- Greedy decoding, `max_new_tokens=96`.
- Every response saved with `prompt`, expected facts, forbidden claims and provenance URLs, but **no automated semantic grade** or claims of safety.
- On completion, retrieve `eval_100.json` from the job's `model.tar.gz`; manually assess correctness and high-risk failures; log actual billable seconds, Cost Explorer Usage/Credit and cleanup.

## Financial note

Owner delegated autonomous bounded experiments on 2026-11-21 while estimated promotional credit >$50. Before submission AWS estimated $217.76, no running GPU/endpoint. Max training runtime 3600 seconds; approximate 1-hour compute rate from previous project estimate $0.736 (plus setup/storage, actual AWS Billing may vary). AWS Budgets not a hard cap.

## Pending

- [x] Job terminal status: Completed, 873 billable seconds; output `eval_100.json` saved, 100 base + 100 LoRA responses.
- [x] Preliminary high-risk error audit in [`EVALUATION.md`](EVALUATION.md): several critical wrong/unsafe answers; release BLOCKED.
- [ ] Source/domain-reviewed full 100-case scoring. Preliminary 35 water/food/hazards cases inspected; clearly dangerous errors present.
- [ ] Billable seconds and Usage/Credit offset after billing arrives
- [ ] Validate Android inference path; no APK built yet
