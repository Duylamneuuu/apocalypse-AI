# EXP-001 — Original SageMaker training job configuration

This folder preserves the **actual training script copied from the private S3 bucket**. It documents the historical training run. It is **not** an instruction to rerun it automatically.

## AWS run identity

- Job: `lastsignal-lora-pilot-20261120-a`
- Region: `us-east-1`
- Training image: `763104351884.dkr.ecr.us-east-1.amazonaws.com/huggingface-pytorch-training:2.5.1-transformers4.49.0-gpu-py311-cu124-ubuntu22.04`
- Instance: one `ml.g4dn.xlarge`; EBS training volume: 30 GiB
- Runtime stopping condition: `MaxRuntimeInSeconds=1800`
- Execution role: `LastSignalSageMakerTrainingRole`
- Entrypoint: `python /opt/ml/input/data/code/train.py`
- Channels:
  - `code`: `s3://lastsignal-ml-791316000494-us-east-1/code/v1/train.py`
  - `train`: `s3://lastsignal-ml-791316000494-us-east-1/data/v1/train.jsonl`
  - `eval`: `s3://lastsignal-ml-791316000494-us-east-1/data/v1/eval.jsonl`
- Output prefix: `s3://lastsignal-ml-791316000494-us-east-1/results/`
- Artifact: `s3://lastsignal-ml-791316000494-us-east-1/results/lastsignal-lora-pilot-20261120-a/output/model.tar.gz`

## Source and data

- `train.py` is the original experimental entrypoint, including library installs at runtime.
- Prototype train dataset: `../../data/prototype-v1/train.jsonl` (55 synthetic examples).
- Prototype holdout dataset: `../../data/prototype-v1/eval.jsonl` (10 examples).
- Model: `Qwen/Qwen3-0.6B`; LoRA targeting q/k/v/o attention projections.
- Pilot train cap in script: `max_steps=14`, FP16, gradient accumulation 4, LR 0.0002.
- Baseline/after outputs for just 3 prompts written to `pilot_eval.json` in the artifact. **These outputs have not yet been inspected.**

## Results — already verified

- SageMaker: `Completed`; `BillableTimeInSeconds=320`.
- Cost Explorer Usage `$0.0655060461`; Credit `-$0.0655060461` on 20 November (estimated bill).
- GPU backend worked. **No claim** about quality or correctness of LoRA output.

## Cautions

Training input is unreviewed and not certified health/survival guidance. Do not deploy as authoritative advice. Pin the model's exact revision and formalize data provenance/evaluation before any future experiment.

**No AWS resources are started by the files in this repository unless someone deliberately runs the training submission themselves. Explicit user approval is required before doing so.**
